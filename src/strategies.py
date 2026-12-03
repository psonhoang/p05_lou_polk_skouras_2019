"""Cross-sectional strategy decomposition (Table 2) and strategy return series.

Each strategy is long one extreme value-weighted decile (quintile for
INDMOM) and short the other, oriented so that the paper expects a positive
close-to-close premium (Table 2 caption, p. 200). Sorting uses month t-1
characteristics (``build_characteristics.py``), NYSE breakpoints, and the
same microcap screens as Table 1.

Table 2 reports CAPM alphas of the overnight and intraday legs of each
long-short strategy, and plain excess returns for the CRSP value-weighted
market. All t-statistics are Newey-West with 12 lags.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from econometrics import component_excess, risk_adjusted
from portfolios import (
    apply_microcap_filters,
    build_formation_panel,
    long_short,
    market_value_weighted,
    sort_and_form,
    value_weighted_returns,
)

STRATEGIES: dict[str, dict] = {
    "ME": {"signal": "me", "long": "low"},
    "BM": {"signal": "bm", "long": "high"},
    "MOM": {"signal": "mom", "long": "high"},
    "SUE": {"signal": "sue", "long": "high"},
    "INDMOM": {"signal": "indmom", "long": "high", "industry": True, "n": 5},
    "ROE": {"signal": "roe", "long": "high"},
    "INV": {"signal": "inv", "long": "low"},
    "BETA": {"signal": "beta", "long": "low"},
    "IVOL": {"signal": "ivol", "long": "low"},
    "ISSUE": {"signal": "issue", "long": "low"},
    "ACCRUALS": {"signal": "accruals", "long": "low"},
    "TURNOVER": {"signal": "turnover", "long": "low"},
    "STR": {"signal": "str", "long": "low"},
}
# Paper's Table 2 order (two columns read row by row)
TABLE2_ORDER = [
    "CRSP",
    "BM",
    "SUE",
    "ROE",
    "BETA",
    "ISSUE",
    "TURNOVER",
    "ME",
    "MOM",
    "INDMOM",
    "INV",
    "IVOL",
    "ACCRUALS",
    "STR",
]
OVERNIGHT_STRATEGIES = {
    "MOM",
    "STR",
    "SUE",
    "INDMOM",
}  # premia earned overnight in the paper


def industry_quintiles(panel: pd.DataFrame, sig: str, n: int = 5) -> pd.Series:
    """Rank industries (identified by their common signal value) into n groups.

    INDMOM sorts INDUSTRIES, not stocks, so breakpoints come from the
    cross-section of industry signals, each industry counted once.
    """
    out = pd.Series(np.nan, index=panel.index)
    for _, g in panel.groupby("month", sort=False):
        vals = g[sig].dropna()
        uniq = np.sort(vals.unique())
        if len(uniq) < n:
            continue
        ranks = pd.Series(np.arange(len(uniq)), index=uniq)
        grp = np.floor(ranks * n / len(uniq)).astype(int) + 1
        out.loc[vals.index] = grp.reindex(vals.to_numpy()).to_numpy()
    return out


def strategy_returns(chars: pd.DataFrame, name: str, params: dict) -> pd.DataFrame:
    """Monthly long-short returns (ret, ret_on, ret_id) of one strategy."""
    spec = STRATEGIES[name]
    n = spec.get("n", params["N_PORTFOLIOS"])
    if spec.get("industry"):
        panel = build_formation_panel(chars, [spec["signal"]], signal_lag=1)
        panel = apply_microcap_filters(panel, params["MIN_PRICE"], params["NYSE_SIZE_CUTOFF_PCT"])
        sig = f"{spec['signal']}_f"
        panel = panel.dropna(subset=[sig])
        panel["port"] = industry_quintiles(panel, sig, n)
        rets = value_weighted_returns(panel)
    else:
        rets, _ = sort_and_form(
            chars,
            spec["signal"],
            signal_lag=1,
            n=n,
            min_price=params["MIN_PRICE"],
            nyse_cutoff_pct=params["NYSE_SIZE_CUTOFF_PCT"],
        )
    long_p, short_p = (n, 1) if spec["long"] == "high" else (1, n)
    return long_short(rets, long_p, short_p)


def all_strategy_returns(chars: pd.DataFrame, params: dict) -> dict[str, pd.DataFrame]:
    """Long-short series for every strategy plus the CRSP VW market."""
    out = {"CRSP": market_value_weighted(chars)}
    for name, spec in STRATEGIES.items():
        if chars[spec["signal"]].notna().sum() == 0:
            print(f"{name}: signal unavailable, skipped")
            continue
        out[name] = strategy_returns(chars, name, params)
    return out


def table2(
    series: dict[str, pd.DataFrame],
    factors: pd.DataFrame,
    months: pd.Index,
    params: dict,
) -> pd.DataFrame:
    """CAPM alphas (excess returns for CRSP) of overnight and intraday legs."""
    rows = []
    for name, s in series.items():
        for comp, col in (
            ("overnight", "ret_on"),
            ("intraday", "ret_id"),
            ("close", "ret"),
        ):
            y = s[col].reindex(months).dropna()
            if len(y) < 24:  # degenerate or unavailable strategy: report, do not fake
                rows.append(
                    {
                        "strategy": name,
                        "component": comp,
                        "estimate": np.nan,
                        "tstat": np.nan,
                        "nobs": len(y),
                    }
                )
                continue
            if name == "CRSP":
                y = component_excess(y, factors["rf"], params["RF_COMPONENT_CONVENTION"])
                res = risk_adjusted(y, factors, "excess", lags=params["NW_LAGS"])
            else:
                res = risk_adjusted(y, factors, "capm", lags=params["NW_LAGS"])
            rows.append(
                {
                    "strategy": name,
                    "component": comp,
                    "estimate": res.alpha,
                    "tstat": res.alpha_t,
                    "nobs": res.nobs,
                }
            )
    return pd.DataFrame(rows)
