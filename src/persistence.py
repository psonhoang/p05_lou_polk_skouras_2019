"""Overnight/intraday persistence and reversal tests (Table 1 and Fig. 2).

Table 1 (p. 197): at the end of each month t-1, sort stocks into NYSE-
breakpoint deciles on the overnight (Panel A) or intraday (Panel B) return of
month t-1; hold value-weighted deciles over month t; report the overnight and
intraday returns of decile 1, decile 10 and 10-1 as excess returns, CAPM
alphas and three-factor alphas with Newey-West(12) t-statistics.

Fig. 2 (p. 199): the same sorts with the signal lagged k = 1..60 months
(signal from month t-k; filters and weights still from t-1). We plot the
t-statistic of the 10-1 EXCESS return. Evidence that the figure uses excess
returns rather than alphas: at k = 1 the plotted values match Table 1's excess
t-statistics (16.57, -9.34, -8.44, 6.72) for all four curves.
"""

from __future__ import annotations

import pandas as pd

from econometrics import component_excess, risk_adjusted
from portfolios import (
    apply_microcap_filters,
    assign_portfolios,
    build_formation_panel,
    long_short,
    sort_and_form,
    value_weighted_returns,
)

COMPONENTS = {"overnight": "ret_on", "intraday": "ret_id"}
MODELS = ("excess", "capm", "ff3")


def persistence_portfolios(
    monthly: pd.DataFrame, sort_col: str, lag: int, params: dict
) -> pd.DataFrame:
    """Monthly VW returns of deciles 1, 10 and 10-1 for both components.

    Returns columns like 'ret_on_1', 'ret_on_10', 'ret_on_ls', 'ret_id_1', ...
    indexed by holding month.
    """
    # An overnight-only imputation does not reveal the ranking signal when
    # every day in a stock-month lacks an observable opening price.
    if {"n_days", "n_open_missing"}.issubset(monthly):
        signal = monthly[sort_col].where(monthly["n_days"] > monthly["n_open_missing"])
        monthly = monthly.assign(ranking_return=signal)
        sort_col = "ranking_return"
    rets, _ = sort_and_form(
        monthly,
        sort_col,
        signal_lag=lag,
        n=params["N_PORTFOLIOS"],
        min_price=params["MIN_PRICE"],
        nyse_cutoff_pct=params["NYSE_SIZE_CUTOFF_PCT"],
    )
    n = params["N_PORTFOLIOS"]
    ls = long_short(rets, n, 1)
    out = {}
    for comp in ("ret", "ret_on", "ret_id"):
        out[f"{comp}_1"] = rets[(comp, 1)]
        out[f"{comp}_{n}"] = rets[(comp, n)]
        out[f"{comp}_ls"] = ls[comp]
    return pd.DataFrame(out)


def summarize_portfolios(
    ports: pd.DataFrame, factors: pd.DataFrame, months: pd.Index, params: dict
) -> pd.DataFrame:
    """Excess/CAPM/FF3 estimates for deciles 1, n and n-1 of each component.

    Long-short spreads are not rf-adjusted (rf cancels); single deciles use
    ``component_excess`` with the committed RF_COMPONENT_CONVENTION.
    """
    n = params["N_PORTFOLIOS"]
    rows = []
    for comp_name, col in COMPONENTS.items():
        for leg in ("1", str(n), "ls"):
            y = ports[f"{col}_{leg}"].reindex(months)
            if leg != "ls":
                y = component_excess(y, factors["rf"], params["RF_COMPONENT_CONVENTION"])
            for model in MODELS:
                res = risk_adjusted(y.dropna(), factors, model, lags=params["NW_LAGS"])
                rows.append(
                    {
                        "component": comp_name,
                        "leg": leg,
                        "model": model,
                        "estimate": res.alpha,
                        "tstat": res.alpha_t,
                        "nobs": res.nobs,
                    }
                )
    return pd.DataFrame(rows)


def table1(
    monthly: pd.DataFrame, factors: pd.DataFrame, months: pd.Index, params: dict
) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    """Both panels of Table 1. Returns (long results, monthly portfolio series)."""
    results, series = [], {}
    for panel, sort_col in (("A", "ret_on"), ("B", "ret_id")):
        ports = persistence_portfolios(monthly, sort_col, 1, params)
        series[panel] = ports
        res = summarize_portfolios(ports, factors, months, params)
        res.insert(0, "panel", panel)
        results.append(res)
    return pd.concat(results, ignore_index=True), series


def figure2_series(monthly: pd.DataFrame, params: dict, max_lag: int) -> pd.DataFrame:
    """Monthly 10-1 returns of the four tests for lags 1..max_lag (all months).

    This is the expensive step (2 sorts per lag); it is window-independent,
    so it is computed once and summarized per window by ``figure2_tstats``.
    Returns a long frame: lag, test, month, ls_return.
    """
    legs = ["ret_on", "ret_id"]
    eligible = apply_microcap_filters(
        build_formation_panel(monthly, []),
        min_price=params["MIN_PRICE"],
        nyse_cutoff_pct=params["NYSE_SIZE_CUTOFF_PCT"],
    )
    key_months = eligible["month"].dt.to_period("M").astype("int64")
    lookup = monthly[legs].copy()
    if {"n_days", "n_open_missing"}.issubset(monthly):
        lookup = lookup.where(monthly["n_days"] > monthly["n_open_missing"], axis=0)
    lookup.index = pd.MultiIndex.from_arrays(
        [monthly["permno"], monthly["month"].dt.to_period("M").astype("int64")]
    )
    n = params["N_PORTFOLIOS"]
    frames = []
    for lag in range(1, max_lag + 1):
        keys = pd.MultiIndex.from_arrays([eligible["permno"], key_months - lag])
        signals = lookup.reindex(keys)
        for sort_name, sort_col in COMPONENTS.items():
            pool = eligible.assign(signal=signals[sort_col].to_numpy()).dropna(subset=["signal"])
            if pool.empty:
                continue
            pool["port"] = assign_portfolios(pool, "signal", n=n)
            returns = long_short(value_weighted_returns(pool, ret_cols=tuple(legs)), n, 1)
            for hold_name, hold_col in COMPONENTS.items():
                frames.append(
                    pd.DataFrame(
                        {
                            "lag": lag,
                            "test": f"{sort_name}->{hold_name}",
                            "month": returns.index,
                            "ls_return": returns[hold_col].to_numpy(),
                        }
                    )
                )

    return pd.concat(frames, ignore_index=True)


def figure2_tstats(
    series: pd.DataFrame, factors: pd.DataFrame, months: pd.Index, params: dict
) -> pd.DataFrame:
    """10-1 excess-return t-statistic per (lag, test) over the given months."""
    paired = series.pivot(index="month", columns=["lag", "test"], values="ls_return")
    common = paired.reindex(months).dropna().index
    rows = []
    for (lag, test), g in series.groupby(["lag", "test"], sort=True):
        y = g.set_index("month")["ls_return"].reindex(months).dropna()
        res = risk_adjusted(y, factors, "excess", lags=params["NW_LAGS"])
        common_t = (
            risk_adjusted(y.loc[common], factors, "excess", lags=params["NW_LAGS"]).alpha_t
            if len(common) > 1
            else float("nan")
        )
        rows.append(
            {
                "lag": lag,
                "test": test,
                "estimate": res.alpha,
                "tstat": res.alpha_t,
                "nobs": res.nobs,
                "common_nobs": len(common),
                "common_tstat": common_t,
                "first_month": y.index.min(),
                "last_month": y.index.max(),
            }
        )
    return pd.DataFrame(rows)
