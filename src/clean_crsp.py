"""Clean CRSP daily data into tidy daily components and a monthly stock panel.

This file only tidies data; it performs no analysis. For each year of cached
CRSP daily data it:

1. normalizes prices (absolute value, non-positive -> missing);
2. cleans the open (missing / non-positive / outside [low, high] -> missing);
3. decomposes daily returns into overnight and intraday parts
   (``return_decomposition.decompose_daily_returns``);
4. writes ``_data/crsp_daily_components/components_<year>.parquet``.

It then compounds daily components into calendar months and attaches
end-of-month formation variables, writing ``_data/crsp_monthly_panel.parquet``:

    permno, month, ret, ret_on, ret_id, n_days, n_open_missing,
    prc (|close| on the month's last trading day), shrout, me ($ millions),
    is_nyse, primaryexch, siccd, turnover (mean daily volume / shares out)

A per-year cleaning log (stock-days, missing opens, rejected opens, missing
returns) goes to ``_data/crsp_clean_log.parquet`` for the coverage checks.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from pull_crsp import daily_years, load_crsp_daily_year, load_crsp_delistings
from return_decomposition import (
    apply_delisting_returns,
    clean_open_price,
    compound_to_monthly,
    decompose_daily_returns,
    normalize_crsp_price,
)
from settings import config
from wrds_sources import CIZ_DAILY_INCLUDES_DELISTING

DATA_DIR = Path(config("DATA_DIR"))
COMP_DIR = DATA_DIR / "crsp_daily_components"


def components_path(year: int) -> Path:
    """Path of one year of cleaned daily components."""
    return COMP_DIR / f"components_{year}.parquet"


def clean_daily_year(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean one year of raw CRSP daily rows; return (components, log)."""
    df = raw.sort_values(["permno", "date"]).drop_duplicates(["permno", "date"]).copy()
    prc = normalize_crsp_price(df["prc"])
    close = normalize_crsp_price(df["closeprc"]) if "closeprc" in df else prc
    raw_open = normalize_crsp_price(df["openprc"])
    opn = clean_open_price(
        df["openprc"],
        df.get("low"),
        df.get("high"),
        range_check=config("OPEN_RANGE_CHECK"),
    )
    delist = df.get("is_delist", pd.Series(False, index=df.index)).eq("Y").fillna(False)
    comp = decompose_daily_returns(df["ret"], opn.mask(delist), close)
    comp.loc[delist, "open_missing"] = False
    out = pd.DataFrame(
        {
            "permno": df["permno"].astype("int32"),
            "date": df["date"],
            "ret": df["ret"].astype(float),
            "ret_on": comp["ret_on"],
            "ret_id": comp["ret_id"],
            "open_missing": comp["open_missing"],
            "is_delist": delist,
            "prc": prc.mask(delist),
            "shrout": df["shrout"].astype(float).mask(delist),
            "vol": df["vol"].astype(float).mask(delist),
            "primaryexch": df["primaryexch"].astype("string"),
            "siccd": df.get("siccd", pd.NA),
        }
    )
    eligible = out["prc"].ge(config("MIN_PRICE"))
    unusable_open = out["open_missing"] | out["ret_id"].isna()
    log = {
        "stock_days": int((~delist).sum()),
        "delisting_rows": int(delist.sum()),
        "delisting_returns_present": int((delist & out["ret"].notna()).sum()),
        "ret_missing": int((~delist & out["ret"].isna()).sum()),
        "open_raw_missing": int((raw_open.isna() & ~delist).sum()),
        "open_rejected_range": int((raw_open.notna() & opn.isna() & ~delist).sum()),
        "open_missing_used": int(out["open_missing"].sum()),
        "stock_days_price_ge5": int(eligible.sum()),
        "open_missing_price_ge5": int((eligible & unusable_open).sum()),
    }
    return out, log


def drop_delisting_only(panel: pd.DataFrame, regular_permnos: set[int]) -> pd.DataFrame:
    """Keep securities that have at least one regular (non-delisting) day in the pull.

    The pull keeps every CIZ delisting row, even when other filters fail on
    that day (README, CRSP CIZ and delistings), so the delisting rows of
    non-common securities (ETFs, ADRs, units) also arrive. They have no
    common-stock history, so they are dropped here.

    >>> p = pd.DataFrame({"permno": [1, 1, 2], "ret": [0.1, -0.5, -0.3]})
    >>> drop_delisting_only(p, {1})["permno"].tolist()
    [1, 1]
    """
    return panel[panel["permno"].isin(regular_permnos)]


def monthly_from_components(comp: pd.DataFrame) -> pd.DataFrame:
    """Compound to months and attach last-trading-day formation variables."""
    m = compound_to_monthly(comp)
    comp = comp.assign(month=comp["date"].dt.to_period("M").dt.to_timestamp("M"))
    comp["turn_d"] = comp["vol"] / (comp["shrout"] * 1000.0)
    last = comp.sort_values("date").groupby(["permno", "month"]).tail(1)
    last = last[["permno", "month", "prc", "shrout", "primaryexch", "siccd"]]
    turn = comp.groupby(["permno", "month"])["turn_d"].mean().rename("turnover").reset_index()
    out = m.merge(last, on=["permno", "month"], how="left").merge(
        turn, on=["permno", "month"], how="left"
    )
    out["me"] = out["prc"] * out["shrout"] / 1000.0  # shrout in thousands -> $ millions
    out["is_nyse"] = out["primaryexch"] == "N"
    return out


def main() -> None:
    """Clean every cached year, then build the monthly panel."""
    COMP_DIR.mkdir(parents=True, exist_ok=True)
    monthly, logs, exch_logs = [], [], []
    regular_permnos: set[int] = set()
    for year in daily_years():
        comp, log = clean_daily_year(load_crsp_daily_year(year))
        regular_permnos.update(comp.loc[~comp["is_delist"], "permno"].astype(int))
        comp.to_parquet(components_path(year), index=False)
        monthly.append(monthly_from_components(comp))
        eligible = comp.loc[comp["prc"].ge(config("MIN_PRICE"))]
        unusable_open = eligible["open_missing"] | eligible["ret_id"].isna()
        exchange = unusable_open.groupby(eligible["primaryexch"])
        exch_logs.append(
            exchange.agg(stock_days="size", missing_open="sum").assign(year=year).reset_index()
        )
        logs.append({"year": year, **log})
        print(year, log)
    panel = pd.concat(monthly, ignore_index=True)
    n_before = panel["permno"].nunique()
    panel = drop_delisting_only(panel, regular_permnos)
    print(f"dropped {n_before - panel['permno'].nunique():,} delisting-only securities")
    if not CIZ_DAILY_INCLUDES_DELISTING:
        d = load_crsp_delistings()
        d["month"] = d["date"].dt.to_period("M").dt.to_timestamp("M")
        panel = apply_delisting_returns(panel, d)
    panel = panel.sort_values(["permno", "month"]).reset_index(drop=True)
    panel["permno"] = panel["permno"].astype("int32")
    panel.to_parquet(DATA_DIR / "crsp_monthly_panel.parquet", index=False)
    pd.DataFrame(logs).to_parquet(DATA_DIR / "crsp_clean_log.parquet", index=False)
    pd.concat(exch_logs, ignore_index=True).to_parquet(
        DATA_DIR / "crsp_exchange_coverage.parquet", index=False
    )


def load_monthly_panel() -> pd.DataFrame:
    """Load the cleaned monthly stock panel."""
    return pd.read_parquet(DATA_DIR / "crsp_monthly_panel.parquet")


def load_components(year: int, columns: list[str] | None = None) -> pd.DataFrame:
    """Load one year of cleaned daily components."""
    return pd.read_parquet(components_path(year), columns=columns)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
