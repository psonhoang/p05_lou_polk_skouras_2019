"""WRDS-side TAQ aggregation for Figures 1 and 3 and for open-price validation.

Downloading every historical TAQ trade is infeasible (billions of rows), so
all aggregation happens inside WRDS PostgreSQL and only small results come
back. For each SAMPLED trading day we run two queries restricted to the
tickers of CRSP common stocks trading that day:

1. Bucket query: dollar volume by 30-minute window (13 windows, 9:30-16:00)
   and by trade-size class (small < $5,000, large > $50,000, mid otherwise).
   The 9:30 window includes the opening auction; prints stamped 16:00:00 up to
   16:00 + TAQ_CLOSE_GRACE_SECONDS (closing-auction reports) go to the 15:30
   window, matching the paper's Fig. 1 caption.
2. Symbol query: per symbol, the 9:30-10:00 VWAP (the paper's open price),
   first-half-hour share volume, and total share volume. Used to validate
   CRSP opens against the paper's definition and TAQ volume against CRSP.
   Run on the first selected trading day of each calendar quarter.

Sampling: TAQ_DAYS_PER_MONTH days per month drawn without replacement from
the CRSP trading calendar with a fixed seed (TAQ_SEED). This is a documented
approximation to the paper's all-days aggregation. Each day is cached as its
own parquet file, so the pull is resumable.

WRDS connections sometimes drop mid-pull. TCP keepalives and a per-query
timeout turn a dead connection into an error instead of a hang; the day is
then retried on a fresh connection, up to MAX_ATTEMPTS times. If WRDS stays
unreachable, the batch stops, the remaining days are reported as failed, and
rerunning `doit` resumes from the cached days. A canceled query can also be
retried, but repeated cancellations fail only that date.

Trades with correction codes other than "regular" are dropped. Sale
conditions are not filtered (documented limitation).
"""

from __future__ import annotations

import contextlib
import time
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from settings import config
from wrds_sources import (
    CRSP_COMMON_STOCK_FILTER,
    CRSP_DAILY_TABLE,
    TAQ_MONTHLY_COLUMNS,
    TAQ_MONTHLY_TABLE,
    TAQM_COLUMNS,
    TAQM_FIRST_DATE,
    TAQM_TABLE,
    get_wrds_connection,
)

DATA_DIR = Path(config("DATA_DIR"))
TAQ_DIR = DATA_DIR / "taq_daily_agg"
OPEN_SECONDS = 9 * 3600 + 30 * 60  # 34200
MAX_ATTEMPTS = 4  # one try plus three retries per day
RETRY_WAIT_SECONDS = 20  # waits grow linearly: 20 s, 40 s, 60 s
# Keepalives notice a dead link (e.g. after the machine sleeps) within about
# two minutes; the server cancels any single query after 15 minutes.
TAQ_CONNECT_ARGS = {
    "keepalives": 1,
    "keepalives_idle": 60,
    "keepalives_interval": 15,
    "keepalives_count": 4,
    "options": "-c statement_timeout=900000",
}


def sample_trading_days(
    calendar: pd.Series, days_per_month: int, seed: int, start, end
) -> list[pd.Timestamp]:
    """Deterministically sample trading days per calendar month.

    Each month uses its own RNG seeded by (seed, year*100 + month), so adding
    months at the end never changes the days already sampled earlier.

    >>> cal = pd.Series(pd.bdate_range("2000-01-01", "2000-02-29"))
    >>> d1 = sample_trading_days(cal, 2, 1, "2000-01-01", "2000-02-29")
    >>> d2 = sample_trading_days(cal, 2, 1, "2000-01-01", "2000-01-31")
    >>> len(d1), d1[:2] == d2
    (4, True)
    """
    cal = pd.Series(pd.to_datetime(calendar)).drop_duplicates().sort_values()
    cal = cal[(cal >= pd.Timestamp(start)) & (cal <= pd.Timestamp(end))]
    out = []
    for period, days in cal.groupby(cal.dt.to_period("M")):
        rng = np.random.default_rng([seed, period.year * 100 + period.month])
        k = min(days_per_month, len(days))
        picks = rng.choice(days.to_numpy(), size=k, replace=False)
        out.extend(sorted(pd.to_datetime(picks)))
    return out


def table_and_columns(day: pd.Timestamp) -> tuple[str, dict]:
    """Pick the TAQ product (monthly vs millisecond) for a date."""
    if day >= pd.Timestamp(TAQM_FIRST_DATE):
        return TAQM_TABLE.format(year=day.year, ymd=f"{day:%Y%m%d}"), TAQM_COLUMNS
    return TAQ_MONTHLY_TABLE.format(ymd=f"{day:%Y%m%d}"), TAQ_MONTHLY_COLUMNS


def bucket_sql(table: str, c: dict, grace_seconds: int, small: float, large: float) -> str:
    """SQL that aggregates dollar volume to 13 half-hour windows x size class."""
    suffix = f"AND {c['suffix']} IS NULL" if c["suffix"] else ""
    secs = f"EXTRACT(EPOCH FROM {c['time']})"
    return f"""
        SELECT bucket, size_class, SUM(dv) AS dollar_volume, COUNT(*) AS n_trades
        FROM (
            SELECT LEAST(FLOOR(({secs} - {OPEN_SECONDS}) / 1800), 12)::int AS bucket,
                   CASE WHEN {c["price"]} * {c["size"]} < {small} THEN 'small'
                        WHEN {c["price"]} * {c["size"]} > {large} THEN 'large'
                        ELSE 'mid' END AS size_class,
                   {c["price"]} * {c["size"]} AS dv
            FROM {table}
            WHERE {secs} >= {OPEN_SECONDS}
              AND {secs} <= {16 * 3600 + grace_seconds}
              AND {c["corr"]} = {c["corr_ok"]}
              AND {c["price"]} > 0 AND {c["size"]} > 0
              {suffix}
              AND {c["sym"]} = ANY(%(syms)s)
        ) t
        GROUP BY bucket, size_class
    """


def symbol_sql(table: str, c: dict, grace_seconds: int) -> str:
    """SQL for per-symbol first-half-hour VWAP and share volumes."""
    suffix = f"AND {c['suffix']} IS NULL" if c["suffix"] else ""
    secs = f"EXTRACT(EPOCH FROM {c['time']})"
    first = f"{secs} < {OPEN_SECONDS + 1800}"
    return f"""
        SELECT {c["sym"]} AS symbol,
               SUM(CASE WHEN {first} THEN {c["price"]} * {c["size"]} END)
                 / NULLIF(SUM(CASE WHEN {first} THEN {c["size"]} END), 0) AS vwap_first30,
               SUM(CASE WHEN {first} THEN {c["size"]} ELSE 0 END) AS shares_first30,
               SUM({c["size"]}) AS shares_total
        FROM {table}
        WHERE {secs} >= {OPEN_SECONDS}
          AND {secs} <= {16 * 3600 + grace_seconds}
          AND {c["corr"]} = {c["corr_ok"]}
          AND {c["price"]} > 0 AND {c["size"]} > 0
          {suffix}
          AND {c["sym"]} = ANY(%(syms)s)
        GROUP BY {c["sym"]}
    """


def available_trade_dates(db) -> pd.Series:
    """Discover trading dates exposed by the configured WRDS TAQ products."""
    names = db.raw_sql(
        """
        SELECT table_name FROM information_schema.tables
        WHERE (table_schema ~ '^taqm_[0-9]{4}$' AND table_name ~ '^ctm_[0-9]{8}$')
           OR (table_schema = 'taq' AND table_name ~ '^ct_[0-9]{8}$')
        """
    )
    return pd.to_datetime(names["table_name"].str[-8:], format="%Y%m%d")


def cache_version() -> str:
    """Key aggregates by the code and all settings that affect each day's values."""
    keys = ("TAQ_SMALL_TRADE_USD", "TAQ_LARGE_TRADE_USD", "TAQ_CLOSE_GRACE_SECONDS")
    version = sha256(Path(__file__).read_bytes())
    version.update(Path(__file__).with_name("wrds_sources.py").read_bytes())
    version.update(repr([config(key) for key in keys]).encode())
    return version.hexdigest()[:12]


def taq_connection():
    """WRDS connection for the TAQ pull, with keepalives and a query timeout."""
    return get_wrds_connection(connect_args=TAQ_CONNECT_ARGS)


def is_query_canceled(exc: BaseException) -> bool:
    """Recognize PostgreSQL query cancellation, including statement timeouts."""
    original = getattr(exc, "orig", exc)
    # psycopg2 exposes pgcode and psycopg exposes sqlstate.
    return (getattr(original, "pgcode", None) or getattr(original, "sqlstate", None)) == "57014"


def is_connection_error(exc: BaseException) -> bool:
    """True when ``exc`` means the WRDS link failed, so a fresh connection may succeed.

    >>> is_connection_error(EOFError())  # wrds asks for a password when login fails
    True
    >>> is_connection_error(ValueError("No matching trades"))
    False
    """
    if getattr(exc, "connection_invalidated", False):
        return True
    if is_query_canceled(exc):
        return False
    from sqlalchemy import exc as sa_exc

    transient = (
        sa_exc.OperationalError,
        sa_exc.InterfaceError,
        sa_exc.PendingRollbackError,  # a session left unusable by a disconnect
        EOFError,
        ConnectionError,
        TimeoutError,
    )
    return isinstance(exc, transient)


def close_quietly(db) -> None:
    """Close a connection that may already be broken; returns None for reassignment."""
    if db is not None:
        # a dead connection can fail to close; it is discarded either way
        with contextlib.suppress(Exception):
            db.close()


def connect_with_retries(connect=taq_connection, wait=time.sleep):
    """Open a connection, retrying transient failures like the per-day pulls do."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return connect()
        except Exception as exc:
            if not is_connection_error(exc) or attempt == MAX_ATTEMPTS:
                raise
            print(f"WRDS connection failed ({type(exc).__name__}); retrying", flush=True)
            wait(RETRY_WAIT_SECONDS * attempt)


def day_outputs(day, cache: Path, validation_days, force: bool) -> tuple[Path | None, ...]:
    """Cache files still to be written for ``day`` (None where nothing is needed)."""
    out_b = cache / f"buckets_{day:%Y%m%d}.parquet"
    out_s = cache / f"symbols_{day:%Y%m%d}.parquet"
    need_buckets = force or not out_b.exists()
    need_symbols = day in validation_days and (force or not out_s.exists())
    return (out_b if need_buckets else None, out_s if need_symbols else None)


def pull_day(db, day: pd.Timestamp, out_b: Path | None, out_s: Path | None) -> list[str]:
    """Run the bucket and/or symbol query for one day and cache each result."""
    table, cols = table_and_columns(day)
    tickers = db.raw_sql(
        f"""
        SELECT DISTINCT ticker FROM {CRSP_DAILY_TABLE}
        WHERE dlycaldt = %(day)s AND ticker IS NOT NULL
          AND ({CRSP_COMMON_STOCK_FILTER})
        """,
        params={"day": day.date()},
    )
    params = {"syms": sorted(tickers["ticker"].tolist())}
    grace = config("TAQ_CLOSE_GRACE_SECONDS")
    jobs = []
    if out_b is not None:
        small, large = config("TAQ_SMALL_TRADE_USD"), config("TAQ_LARGE_TRADE_USD")
        jobs.append((out_b, bucket_sql(table, cols, grace, small, large)))
    if out_s is not None:
        jobs.append((out_s, symbol_sql(table, cols, grace)))
    counts = []
    for out, query in jobs:
        data = db.raw_sql(query, params=params)
        if data.empty:
            raise ValueError(f"No matching trades for {out.stem}")
        tmp = out.with_suffix(".tmp")
        data.assign(date=day).to_parquet(tmp, index=False)
        tmp.replace(out)
        counts.append(f"{len(data)} {out.name.split('_')[0]}")
    return counts


def pull_one_batch(
    days: list[pd.Timestamp],
    validation_days: set[pd.Timestamp],
    cache: Path,
    force: bool,
    connect=taq_connection,
    wait=time.sleep,
) -> list[dict]:
    """Pull each required aggregate, reconnecting after a dropped WRDS connection.

    A day that still fails with a connection error after MAX_ATTEMPTS ends the
    batch: it and the batch's remaining days are reported as failed, so a
    rerun resumes from the cache. Other errors are recorded and the batch
    moves on to the next day.
    """
    db, errors = None, []
    try:
        for i, day in enumerate(days):
            out_b, out_s = day_outputs(day, cache, validation_days, force)
            if out_b is None and out_s is None:
                continue
            for attempt in range(1, MAX_ATTEMPTS + 1):
                try:
                    if db is None:
                        db = connect()
                    counts = pull_day(db, day, out_b, out_s)
                    print(f"{day:%Y-%m-%d}: {', '.join(counts)}", flush=True)
                    break
                except Exception as exc:  # every failure is recorded, not raised
                    lost = is_connection_error(exc)
                    if not isinstance(exc, ValueError):  # discard a possibly broken session
                        db = close_quietly(db)
                    if (lost or is_query_canceled(exc)) and attempt < MAX_ATTEMPTS:
                        reason = "connection lost" if lost else "query canceled"
                        print(
                            f"{day:%Y-%m-%d}: {reason} ({type(exc).__name__}); "
                            f"retry {attempt} of {MAX_ATTEMPTS - 1}",
                            flush=True,
                        )
                        wait(RETRY_WAIT_SECONDS * attempt)
                        continue
                    table = table_and_columns(day)[0]
                    errors.append({"date": day, "table": table, "error": str(exc)[:220]})
                    if lost:
                        errors += [
                            {
                                "date": later,
                                "table": table_and_columns(later)[0],
                                "error": "not attempted: WRDS connection kept failing",
                            }
                            for later in days[i + 1 :]
                            if day_outputs(later, cache, validation_days, force) != (None, None)
                        ]
                        return errors
                    break
    finally:
        close_quietly(db)
    return errors


def pull_taq(force: bool = False) -> None:
    """Aggregate sampled trades remotely and record every requested date."""
    cache = TAQ_DIR / cache_version()
    cache.mkdir(parents=True, exist_ok=True)
    start, end = (pd.Timestamp(config(key)) for key in ("TAQ_START_DATE", "END_DATE"))
    db = connect_with_retries()
    try:
        calendar = available_trade_dates(db)
    finally:
        db.close()
    days_per_month = config("TAQ_DAYS_PER_MONTH")
    days = sample_trading_days(calendar, days_per_month, config("TAQ_SEED"), start, end)
    observed = pd.Series(days, dtype="datetime64[ns]").dt.to_period("M").value_counts()
    expected = pd.period_range(start, end, freq="M")
    missing = observed.reindex(expected, fill_value=0) < days_per_month
    if missing.any():
        raise ValueError(
            f"TAQ has too few eligible days in: {', '.join(map(str, expected[missing]))}"
        )
    calendar = pd.Series(days)
    validation_days = set(calendar.groupby(calendar.dt.to_period("Q")).min())
    pending = [
        day
        for day in days
        if force
        or not (cache / f"buckets_{day:%Y%m%d}.parquet").is_file()
        or (day in validation_days and not (cache / f"symbols_{day:%Y%m%d}.parquet").is_file())
    ]
    # Put the dates requiring both queries together so round-robin assignment
    # shares the heavier requests across connections.
    pending.sort(key=lambda day: (day not in validation_days, day))
    errors = []
    if pending:
        workers = min(6, len(pending))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [
                pool.submit(pull_one_batch, pending[i::workers], validation_days, cache, force)
                for i in range(workers)
            ]
            errors = [error for job in futures for error in job.result()]
    pd.DataFrame(errors, columns=["date", "table", "error"]).sort_values("date").to_csv(
        DATA_DIR / "taq_pull_errors.csv", index=False
    )
    if errors:
        raise RuntimeError(
            f"TAQ aggregation failed on {len(errors)} dates; see taq_pull_errors.csv"
        )
    manifest = pd.DataFrame(
        {"date": sorted(days), "cache": cache.name, "has_symbol": calendar.isin(validation_days)}
    )
    manifest.to_parquet(DATA_DIR / "taq_sampled_days.parquet", index=False)


def load_taq_aggregates(kind: str) -> pd.DataFrame:
    """Read only the aggregates named in the successful pull's manifest."""
    manifest = pd.read_parquet(DATA_DIR / "taq_sampled_days.parquet")
    if "cache" not in manifest.columns:  # synthetic and previous offline fixtures
        return pd.concat(
            [pd.read_parquet(f) for f in sorted(TAQ_DIR.glob(f"{kind}_*.parquet"))],
            ignore_index=True,
        )
    if kind == "symbols" and "has_symbol" in manifest:
        manifest = manifest[manifest["has_symbol"]]
    files = [
        TAQ_DIR / row.cache / f"{kind}_{row.date:%Y%m%d}.parquet"
        for row in manifest.itertuples(index=False)
    ]
    return pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)


def load_taq_buckets() -> pd.DataFrame:
    """Load the sampled half-hour aggregates."""
    return load_taq_aggregates("buckets")


def load_taq_symbols() -> pd.DataFrame:
    """Load the sampled opening VWAP and share volume by symbol."""
    return load_taq_aggregates("symbols")


if __name__ == "__main__":
    import sys

    pull_taq(force="--force" in sys.argv)
