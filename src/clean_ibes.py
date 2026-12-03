"""Clean I/B/E/S data into dated standardized unexpected earnings (tidy only).

SUE_q = (actual EPS_q - median consensus for quarter q) / price, where the
consensus is the last I/B/E/S statistical period strictly before the
announcement date, and price is the stock's CRSP month-end price for the
month before the announcement (unadjusted, same basis as unadjusted EPS).
Output ``_data/sue.parquet``: permno, anndats, sue.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from settings import config

DATA_DIR = Path(config("DATA_DIR"))


def consensus_before_announcement(cons: pd.DataFrame, act: pd.DataFrame) -> pd.DataFrame:
    """Match each announcement to the last consensus before it, same quarter."""
    act = act.dropna(subset=["actual", "anndats"]).sort_values("anndats")
    cons = cons.dropna(subset=["medest"]).sort_values("statpers")
    merged = pd.merge_asof(
        act,
        cons.rename(columns={"fpedats": "pends"}),
        left_on="anndats",
        right_on="statpers",
        by=["ticker", "pends"],
        allow_exact_matches=False,
    )
    return merged.dropna(subset=["medest"])


def attach_permno(df: pd.DataFrame, link: pd.DataFrame) -> pd.DataFrame:
    """Map IBES ticker to permno using the WRDS link (best score wins)."""
    m = df.merge(link, on="ticker", how="inner")
    m = m[(m["anndats"] >= m["sdate"]) & (m["anndats"] <= m["edate"])]
    return m.sort_values("score").drop_duplicates(["ticker", "anndats"], keep="first")


def build_sue(cons, act, link, monthly_panel) -> pd.DataFrame:
    """Return permno, anndats, sue."""
    df = attach_permno(consensus_before_announcement(cons, act), link)
    df["price_month"] = (df["anndats"] - pd.offsets.MonthEnd(1)).dt.normalize()
    px = monthly_panel[["permno", "month", "prc"]].rename(columns={"month": "price_month"})
    df = df.merge(px, on=["permno", "price_month"], how="left")
    df["sue"] = (df["actual"] - df["medest"]) / df["prc"]
    df = df.replace([np.inf, -np.inf], np.nan).dropna(subset=["sue"])
    return df[["permno", "anndats", "sue"]]


def main() -> None:
    """Build and save SUE."""
    from clean_crsp import load_monthly_panel

    cons = pd.read_parquet(DATA_DIR / "ibes_consensus.parquet")
    act = pd.read_parquet(DATA_DIR / "ibes_actuals.parquet")
    link = pd.read_parquet(DATA_DIR / "ibes_link.parquet")
    build_sue(cons, act, link, load_monthly_panel()).to_parquet(
        DATA_DIR / "sue.parquet", index=False
    )


if __name__ == "__main__":
    main()
