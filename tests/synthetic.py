"""SYNTHETIC test fixtures. Never used by the empirical pipeline.

Everything here is simulated with fixed seeds so that tests are deterministic
and run in CI without WRDS credentials. Nothing in this module is, or should
be presented as, an empirical result.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def synthetic_daily_crsp(
    n_stocks: int = 60,
    start: str = "2000-01-03",
    end: str = "2001-12-31",
    seed: int = 7,
    missing_open_rate: float = 0.01,
) -> pd.DataFrame:
    """Daily CRSP-like panel with opens, closes, returns, shares, exchange.

    Prices follow a random walk with separate overnight and intraday shocks,
    one 2-for-1 split and one cash dividend so corporate-action handling is
    exercised. Returns are computed from adjusted prices exactly like CRSP:
        r_s = (P_close,s * f_s + D_s) / P_close,s-1 - 1
    where f_s is the split factor taking effect on day s.
    """
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start, end)
    rows = []
    for i in range(n_stocks):
        permno = 10000 + i
        close_prev = float(rng.uniform(8, 80))
        shrout = float(rng.uniform(1e3, 1e5))
        exch = "N" if i % 3 == 0 else ("Q" if i % 3 == 1 else "A")
        split_day = dates[len(dates) // 3] if i == 0 else None
        div_day = dates[len(dates) // 2] if i == 1 else None
        for d in dates:
            on = rng.normal(0.0003, 0.01)
            idr = rng.normal(0.0002, 0.015)
            factor, div = 1.0, 0.0
            open_p = close_prev * (1 + on)
            if d == split_day:
                factor = 2.0  # 2-for-1: post-split prices are half
                open_p = open_p / factor
                shrout *= factor
            if d == div_day:
                div = 0.5
                open_p = open_p - div
            close_p = open_p * (1 + idr)
            ret = (close_p * factor + div) / close_prev - 1
            o = np.nan if rng.uniform() < missing_open_rate else open_p
            rows.append(
                (
                    permno,
                    d,
                    o,
                    close_p,
                    min(o, close_p) if not np.isnan(o) else close_p * 0.99,
                    max(o, close_p) if not np.isnan(o) else close_p * 1.01,
                    ret,
                    shrout,
                    exch,
                    float(rng.uniform(1e4, 1e6)),
                )
            )
            close_prev = close_p
    df = pd.DataFrame(
        rows,
        columns=[
            "permno",
            "date",
            "openprc",
            "prc",
            "low",
            "high",
            "ret",
            "shrout",
            "exchcd_alpha",
            "vol",
        ],
    )
    return df


def synthetic_monthly_panel(
    n_stocks: int = 300, n_months: int = 120, seed: int = 11, persistence: float = 0.0
) -> pd.DataFrame:
    """Monthly panel with ret, ret_on, ret_id, prc, me, is_nyse.

    With ``persistence`` > 0 a stock's overnight return loads on its own
    lagged overnight return, so sorts on lagged overnight returns should
    produce a positive overnight long-short spread.
    """
    rng = np.random.default_rng(seed)
    months = pd.period_range("2000-01", periods=n_months, freq="M").to_timestamp("M")
    permnos = np.arange(n_stocks) + 50000
    me = rng.lognormal(7, 1.5, n_stocks)
    is_nyse = rng.uniform(size=n_stocks) < 0.4
    alpha_on = rng.normal(0, 0.01, n_stocks)
    prev_on = np.zeros(n_stocks)
    rows = []
    for m in months:
        on = persistence * prev_on + alpha_on + rng.normal(0, 0.03, n_stocks)
        idr = -0.5 * persistence * prev_on + rng.normal(0, 0.04, n_stocks)
        ret = (1 + on) * (1 + idr) - 1
        me = me * (1 + ret)
        prc = np.abs(rng.normal(30, 20, n_stocks)) + 1
        for j in range(n_stocks):
            rows.append((permnos[j], m, ret[j], on[j], idr[j], prc[j], me[j], is_nyse[j]))
        prev_on = on - alpha_on
    return pd.DataFrame(
        rows,
        columns=["permno", "month", "ret", "ret_on", "ret_id", "prc", "me", "is_nyse"],
    )


def synthetic_factors(months: pd.DatetimeIndex, seed: int = 3) -> pd.DataFrame:
    """Monthly mkt_rf, smb, hml, rf factor series (decimal)."""
    rng = np.random.default_rng(seed)
    n = len(months)
    return pd.DataFrame(
        {
            "mkt_rf": rng.normal(0.006, 0.045, n),
            "smb": rng.normal(0.001, 0.03, n),
            "hml": rng.normal(0.002, 0.03, n),
            "rf": np.full(n, 0.002),
        },
        index=months,
    )
