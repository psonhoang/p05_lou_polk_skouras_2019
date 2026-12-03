"""Tests for characteristic construction (rolling regressions, timing, industries)."""

import numpy as np
import pandas as pd
import pytest

from build_characteristics import (
    mg_industry,
    rolling_compound,
    rolling_mean_months,
    rolling_ols_month_ends,
)
from clean_compustat import book_equity, discretionary_accruals


def test_rolling_ols_matches_direct_regression_and_window():
    """Cumulative-sum OLS equals lstsq on exactly the trailing 12-month window."""
    rng = np.random.default_rng(0)
    dates = pd.bdate_range("2000-01-03", "2001-12-31").to_numpy()
    X = rng.normal(size=(len(dates), 2))
    y = 0.001 + X @ np.array([1.2, -0.4]) + rng.normal(0, 0.01, len(dates))
    y[50] = np.nan  # missing day inside the window
    me = np.array([np.datetime64("2001-06-30")])
    coefs, sd = rolling_ols_month_ends(dates, y, X, me, min_obs=100)
    in_win = (dates > np.datetime64("2000-06-30")) & (dates <= me[0]) & ~np.isnan(y)
    Z = np.column_stack([np.ones(in_win.sum()), X[in_win]])
    b, *_ = np.linalg.lstsq(Z, y[in_win], rcond=None)
    resid = y[in_win] - Z @ b
    assert coefs[0] == pytest.approx(b, rel=1e-8)
    assert sd[0] == pytest.approx(np.sqrt(resid @ resid / (in_win.sum() - 3)), rel=1e-8)


def test_rolling_ols_requires_min_obs():
    """Too few days in the window gives NaN, not a noisy estimate."""
    dates = pd.bdate_range("2000-01-03", periods=30).to_numpy()
    X = np.arange(30.0)[:, None]
    coefs, sd = rolling_ols_month_ends(dates, X[:, 0] * 2, X, np.array([dates[-1]]), min_obs=120)
    assert np.isnan(coefs).all() and np.isnan(sd).all()


def test_dimson_beta_sum_recovers_lagged_exposure():
    """A stock that reacts to the market with a one-day lag has Dimson beta ~1
    even though its contemporaneous beta is ~0."""
    rng = np.random.default_rng(1)
    dates = pd.bdate_range("2000-01-03", "2000-12-29").to_numpy()
    mkt = rng.normal(0, 0.01, len(dates))
    lagged = np.r_[np.nan, mkt[:-1]]
    y = lagged + rng.normal(0, 0.001, len(dates))
    X = np.column_stack(
        [mkt, lagged, np.r_[np.nan, np.nan, mkt[:-2]], np.r_[[np.nan] * 3, mkt[:-3]]]
    )
    coefs, _ = rolling_ols_month_ends(dates, y, X, np.array([dates[-1]]), min_obs=100)
    assert coefs[0, 1] == pytest.approx(0, abs=0.05)
    assert coefs[0, 1:].sum() == pytest.approx(1.0, abs=0.05)


def test_momentum_skips_most_recent_month():
    """mom at t compounds t-11..t-1; the month-t return must not enter."""
    months = pd.period_range("2000-01", periods=13, freq="M").to_timestamp("M")
    panel = pd.DataFrame({"permno": 1, "month": months, "ret": [0.01] * 12 + [0.50]})
    mom = rolling_compound(panel, "ret", 11, 1, 11)
    assert mom.iloc[-1] == pytest.approx(1.01**11 - 1)
    assert np.isnan(mom.iloc[5])  # not enough history


def test_rolling_mean_months_calendar_exact():
    """A gap month is not filled by an older observation."""
    panel = pd.DataFrame(
        {
            "permno": 1,
            "month": pd.to_datetime(["2000-01-31", "2000-03-31"]),
            "turnover": [1.0, 3.0],
        }
    )
    out = rolling_mean_months(panel, "turnover", 2, 2)
    assert np.isnan(out.iloc[1])  # Feb missing -> only 1 obs in the 2-month window


def test_mg_industry_mapping():
    """SIC codes map to Moskowitz-Grinblatt industries; unmapped codes are Other."""
    out = mg_industry(pd.Series([1311, 6021, 4911, 9999, 5311]))
    assert out.tolist() == [1, 19, 16, 20, 17]


def test_book_equity_fama_french_hierarchy():
    """SEQ first, then CEQ+PS, then AT-LT; subtract preferred; add deferred taxes."""
    df = pd.DataFrame(
        {
            "seq": [100.0, np.nan, np.nan],
            "ceq": [90.0, 80.0, np.nan],
            "at": [500.0, 400.0, 300.0],
            "lt": [400.0, 330.0, 250.0],
            "txditc": [5.0, np.nan, 2.0],
            "pstkrv": [10.0, np.nan, np.nan],
            "pstkl": [np.nan, 4.0, np.nan],
            "pstk": [np.nan, np.nan, np.nan],
        }
    )
    assert book_equity(df).tolist() == [95.0, 80.0, 52.0]


def test_discretionary_accruals_are_residuals():
    """Residuals are orthogonal to the regressors within each SIC2-year group."""
    rng = np.random.default_rng(2)
    n = 40
    df = pd.DataFrame(
        {
            "lag_at": rng.uniform(50, 500, n),
            "act": rng.uniform(10, 100, n),
            "lag_act": rng.uniform(10, 100, n),
            "che": rng.uniform(1, 10, n),
            "lag_che": rng.uniform(1, 10, n),
            "lct": rng.uniform(5, 50, n),
            "lag_lct": rng.uniform(5, 50, n),
            "dlc": rng.uniform(0, 5, n),
            "lag_dlc": rng.uniform(0, 5, n),
            "txp": rng.uniform(0, 2, n),
            "lag_txp": rng.uniform(0, 2, n),
            "dp": rng.uniform(1, 10, n),
            "sale": rng.uniform(50, 500, n),
            "lag_sale": rng.uniform(50, 500, n),
            "rect": rng.uniform(5, 50, n),
            "lag_rect": rng.uniform(5, 50, n),
            "ppegt": rng.uniform(10, 300, n),
            "sich": 3571,
            "fyear": 2005,
        }
    )
    r = discretionary_accruals(df)
    X = np.column_stack(
        [
            1 / df.lag_at,
            ((df.sale - df.lag_sale) - (df.rect - df.lag_rect)) / df.lag_at,
            df.ppegt / df.lag_at,
        ]
    )
    assert np.abs(X.T @ r.to_numpy()).max() < 1e-8
    assert discretionary_accruals(df.iloc[:5]).isna().all()  # < 10 firms -> no estimate
