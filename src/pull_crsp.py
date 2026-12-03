"""Pull CRSP CIZ daily/monthly stock data and delistings from WRDS.

Daily data are pulled one calendar year at a time (memory-bounded) and cached
as ``_data/crsp_daily/crsp_daily_<year>.parquet``. Only common stocks listed on
NYSE, AMEX or Nasdaq are pulled (see ``wrds_sources.CRSP_COMMON_STOCK_FILTER``).
A year whose file exists is skipped unless ``--force`` is given.

Usage:  python src/pull_crsp.py [daily|monthly|delist|all] [--force]
"""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from settings import config
from wrds_sources import (
    CRSP_COMMON_STOCK_FILTER,
    CRSP_DAILY_COLUMNS,
    CRSP_DAILY_TABLE,
    CRSP_DELIST_COLUMNS,
    CRSP_DELIST_TABLE,
    CRSP_MONTHLY_COLUMNS,
    CRSP_MONTHLY_TABLE,
    get_wrds_connection,
    select_list,
)

DATA_DIR = Path(config("DATA_DIR"))
DAILY_DIR = DATA_DIR / "crsp_daily"
PULL_START = config("PULL_START_DATE")
END_DATE = config("END_DATE")


def daily_years() -> list[int]:
    """Calendar years covered by the daily pull."""
    return list(range(PULL_START.year, END_DATE.year + 1))


def daily_path(year: int) -> Path:
    """Cache path of one year of CRSP daily data."""
    return DAILY_DIR / f"crsp_daily_{year}.parquet"


def pull_crsp_daily_year(db, year: int) -> pd.DataFrame:
    """Pull one calendar year of CRSP daily common-stock records."""
    start = max(pd.Timestamp(year, 1, 1), pd.Timestamp(PULL_START))
    end = min(pd.Timestamp(year, 12, 31), pd.Timestamp(END_DATE))
    sql = f"""
        SELECT {select_list(CRSP_DAILY_COLUMNS)}
        FROM {CRSP_DAILY_TABLE}
        WHERE {CRSP_DAILY_COLUMNS["date"]} BETWEEN '{start:%Y-%m-%d}' AND '{end:%Y-%m-%d}'
          AND (({CRSP_COMMON_STOCK_FILTER}) OR dlydelflg = 'Y')
    """
    df = db.raw_sql(sql, date_cols=["date"])
    return _downcast_daily(df)


def _downcast_daily(df: pd.DataFrame) -> pd.DataFrame:
    """Use compact dtypes so a year of daily data stays small in memory."""
    df["permno"] = df["permno"].astype("int32")
    for c in ("ret", "prc", "openprc", "closeprc", "low", "high", "vol", "shrout"):
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce").astype("float64")
    for c in ("primaryexch", "ticker"):
        if c in df:
            df[c] = df[c].astype("string")
    if "siccd" in df:
        df["siccd"] = pd.to_numeric(df["siccd"], errors="coerce").astype("Int32")
    return df


def pull_daily_batch(years: list[int], force: bool) -> None:
    """Pull a nonoverlapping set of years, using an independent connection."""
    db = get_wrds_connection()
    try:
        for year in years:
            path = daily_path(year)
            # the END_DATE year is always refreshed: it may have been pulled
            # under an earlier END_DATE and be incomplete
            if path.exists() and not force and year != END_DATE.year:
                print(f"skip {year} (cached)")
                continue
            df = pull_crsp_daily_year(db, year)
            tmp = path.with_suffix(".tmp")
            df.to_parquet(tmp, index=False)
            tmp.replace(path)
            print(f"{year}: {len(df):,} rows")
    finally:
        db.close()


def pull_crsp_daily(force: bool = False) -> None:
    """Pull calendar-year partitions across three independent connections."""
    DAILY_DIR.mkdir(parents=True, exist_ok=True)
    years = daily_years()
    workers = min(3, len(years))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        jobs = [pool.submit(pull_daily_batch, years[i::workers], force) for i in range(workers)]
        for job in jobs:
            job.result()


def pull_crsp_monthly() -> pd.DataFrame:
    """Pull CRSP monthly returns (used only to validate daily compounding)."""
    db = get_wrds_connection()
    try:
        sql = f"""
            SELECT {select_list(CRSP_MONTHLY_COLUMNS)}
            FROM {CRSP_MONTHLY_TABLE}
            WHERE {CRSP_MONTHLY_COLUMNS["date"]} BETWEEN '{PULL_START:%Y-%m-%d}' AND '{END_DATE:%Y-%m-%d}'
              AND (({CRSP_COMMON_STOCK_FILTER}) OR mthdelflg = 'Y')
        """
        df = db.raw_sql(sql, date_cols=["date"])
    finally:
        db.close()
    df["permno"] = df["permno"].astype("int32")
    df.to_parquet(DATA_DIR / "crsp_monthly.parquet", index=False)
    return df


def pull_crsp_delistings() -> pd.DataFrame:
    """Pull CRSP delisting events and returns."""
    db = get_wrds_connection()
    try:
        sql = f"""
            SELECT {select_list(CRSP_DELIST_COLUMNS)}
            FROM {CRSP_DELIST_TABLE}
            WHERE {CRSP_DELIST_COLUMNS["date"]} BETWEEN '{PULL_START:%Y-%m-%d}' AND '{END_DATE:%Y-%m-%d}'
        """
        df = db.raw_sql(sql, date_cols=["date"])
    finally:
        db.close()
    df.to_parquet(DATA_DIR / "crsp_delist.parquet", index=False)
    return df


def load_crsp_daily_year(year: int, columns: list[str] | None = None) -> pd.DataFrame:
    """Load one cached year of CRSP daily data."""
    return pd.read_parquet(daily_path(year), columns=columns)


def load_crsp_monthly() -> pd.DataFrame:
    """Load cached CRSP monthly returns."""
    return pd.read_parquet(DATA_DIR / "crsp_monthly.parquet")


def load_crsp_delistings() -> pd.DataFrame:
    """Load cached CRSP delistings."""
    return pd.read_parquet(DATA_DIR / "crsp_delist.parquet")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "all"
    force = "--force" in sys.argv
    if what in ("daily", "all"):
        pull_crsp_daily(force=force)
    if what in ("monthly", "all"):
        pull_crsp_monthly()
    if what in ("delist", "all"):
        pull_crsp_delistings()
