"""Clean Compustat fundamentals into dated firm characteristics (tidy only).

Output ``_data/compustat_characteristics.parquet`` has one row per
(permno, datadate) with the date from which each value may be used:

* be       : book equity, Fama-French (1993): SEQ (else CEQ + PS, else AT - LT)
             + TXDITC - PS, with PS = PSTKRV, else PSTKL, else PSTK
* roe      : IB / lagged BE (profitability)
* inv      : AT / lagged AT - 1 (asset growth, Cooper-Gulen-Schill)
* issue    : log(CSHO*AJEX / lagged CSHO*AJEX) (net share issuance, prior year)
* accruals : discretionary accruals, modified Jones model residual estimated
             by (2-digit SIC, fiscal year) cross-section, >= 10 firms
* available_from : June 30 of the calendar year after datadate's year
             (Fama-French timing: fiscal year ending in y-1 is used from
             the end of June of year y onward, so no look-ahead)

The paper does not spell out every accounting definition; these are the
standard ones from the cited source papers and are listed in the README as
assumptions.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from pull_compustat import load_compustat
from settings import config

DATA_DIR = Path(config("DATA_DIR"))


def book_equity(df: pd.DataFrame) -> pd.Series:
    """Fama-French book equity; non-positive values are set to missing."""
    ps = df["pstkrv"].fillna(df["pstkl"]).fillna(df["pstk"]).fillna(0.0)
    se = df["seq"].fillna(df["ceq"] + ps).fillna(df["at"] - df["lt"])
    be = se + df["txditc"].fillna(0.0) - ps
    return be.where(be > 0)


def add_lags(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Add prior-fiscal-year values (requires consecutive fiscal years)."""
    df = df.sort_values(["gvkey", "fyear"]).copy()
    g = df.groupby("gvkey")
    consecutive = g["fyear"].diff() == 1
    for c in cols:
        df[f"lag_{c}"] = g[c].shift(1).where(consecutive)
    return df


def discretionary_accruals(df: pd.DataFrame, min_obs: int = 10) -> pd.Series:
    """Modified Jones (Dechow-Sloan-Sweeney 1995) residuals by SIC2-year.

    TA/A_{t-1} = b0 (1/A_{t-1}) + b1 (dSALE - dREC)/A_{t-1} + b2 PPE/A_{t-1} + e
    with balance-sheet total accruals (Sloan 1996):
    TA = (dACT - dCHE) - (dLCT - dDLC - dTXP) - DP.
    """
    a = df["lag_at"]
    ta = (
        (df["act"] - df["lag_act"])
        - (df["che"] - df["lag_che"])
        - (
            (df["lct"] - df["lag_lct"])
            - (df["dlc"].fillna(0) - df["lag_dlc"].fillna(0))
            - (df["txp"].fillna(0) - df["lag_txp"].fillna(0))
        )
        - df["dp"]
    ) / a
    X = pd.DataFrame(
        {
            "inv_a": 1.0 / a,
            "dsale_drec": ((df["sale"] - df["lag_sale"]) - (df["rect"] - df["lag_rect"])) / a,
            "ppe": df["ppegt"] / a,
        }
    )
    sic2 = (df["sich"] // 100).astype("Int64")
    data = pd.concat([ta.rename("ta"), X, sic2.rename("sic2"), df["fyear"]], axis=1)
    data = data.replace([np.inf, -np.inf], np.nan).dropna()
    data = data[a.reindex(data.index) > 0]
    resid = pd.Series(np.nan, index=df.index)
    for _, g in data.groupby(["sic2", "fyear"]):
        if len(g) < min_obs:
            continue
        Xg = g[["inv_a", "dsale_drec", "ppe"]].to_numpy(dtype=float)
        beta, *_ = np.linalg.lstsq(Xg, g["ta"].to_numpy(dtype=float), rcond=None)
        resid.loc[g.index] = g["ta"].to_numpy(dtype=float) - Xg @ beta
    return resid


def link_to_permno(df: pd.DataFrame, link: pd.DataFrame) -> pd.DataFrame:
    """Attach CRSP permno valid at datadate via the CCM link table."""
    link = link.copy()
    link["linkenddt"] = link["linkenddt"].fillna(pd.Timestamp("2099-12-31"))
    m = df.merge(link, on="gvkey", how="inner")
    m = m[(m["datadate"] >= m["linkdt"]) & (m["datadate"] <= m["linkenddt"])]
    m = m.sort_values(["permno", "datadate", "linkprim"])  # 'C' sorts before 'P'
    return m.drop_duplicates(["permno", "datadate"], keep="last")


def build_characteristics(funda: pd.DataFrame, link: pd.DataFrame) -> pd.DataFrame:
    """Compute dated annual characteristics keyed by permno."""
    df = funda.copy()
    df["sich"] = pd.to_numeric(df["sich"], errors="coerce")
    df = df.dropna(subset=["fyear"]).drop_duplicates(["gvkey", "fyear"], keep="last")
    df["be"] = book_equity(df)
    df["adj_shares"] = df["csho"] * df["ajex"]
    df = add_lags(
        df,
        ["be", "at", "adj_shares", "act", "che", "lct", "dlc", "txp", "sale", "rect"],
    )
    df["roe"] = df["ib"] / df["lag_be"]
    df["inv"] = df["at"] / df["lag_at"].where(df["lag_at"] > 0) - 1.0
    ratio = df["adj_shares"] / df["lag_adj_shares"]
    df["issue"] = np.log(ratio.where(ratio > 0))
    df["accruals"] = discretionary_accruals(df)
    df["available_from"] = pd.to_datetime((df["datadate"].dt.year + 1).astype(str) + "-06-30")
    out = link_to_permno(
        df[
            [
                "gvkey",
                "datadate",
                "available_from",
                "be",
                "roe",
                "inv",
                "issue",
                "accruals",
                "sich",
            ]
        ],
        link,
    )
    return out.replace([np.inf, -np.inf], np.nan)


def main() -> None:
    """Build and save the characteristics file."""
    funda, link = load_compustat()
    build_characteristics(funda, link).to_parquet(
        DATA_DIR / "compustat_characteristics.parquet", index=False
    )


if __name__ == "__main__":
    main()
