"""Unit tests for Newey-West regressions, EWMA and joint tests."""

import numpy as np
import pandas as pd
import pytest
from synthetic import synthetic_factors

from econometrics import (
    ewma_halflife,
    joint_wald_zero,
    newey_west_cov,
    ols_nw,
    risk_adjusted,
)


def _hand_nw_mean_se(x: np.ndarray, L: int) -> float:
    """Newey-West standard error of a sample mean, written out by hand."""
    e = x - x.mean()
    T = len(x)
    s = (e @ e) / T
    for lag in range(1, L + 1):
        s += 2 * (1 - lag / (L + 1)) * (e[lag:] @ e[:-lag]) / T
    return np.sqrt(s / T)


def test_nw_mean_matches_hand_computation():
    """HAC SE of an intercept-only regression equals the textbook formula."""
    rng = np.random.default_rng(0)
    x = rng.normal(0.01, 0.05, 250)
    res = ols_nw(pd.Series(x), None, lags=12)
    assert res.alpha == pytest.approx(x.mean())
    assert res.se["const"] == pytest.approx(_hand_nw_mean_se(x, 12), rel=1e-10)


def test_nw_zero_lags_is_white():
    """With L=0 Newey-West collapses to White heteroskedasticity-robust SEs."""
    rng = np.random.default_rng(1)
    X = np.column_stack([np.ones(200), rng.normal(size=200)])
    e = rng.normal(size=200) * (1 + np.abs(X[:, 1]))
    V = newey_west_cov(X, e, 0)
    xtx = np.linalg.inv(X.T @ X)
    white = xtx @ (X * e[:, None]).T @ (X * e[:, None]) @ xtx
    assert np.allclose(V, white)


def test_nw_matches_statsmodels_if_available():
    """Cross-check against statsmodels HAC without small-sample correction."""
    sm = pytest.importorskip("statsmodels.api")
    rng = np.random.default_rng(2)
    f = synthetic_factors(pd.period_range("1993-01", periods=252, freq="M").to_timestamp("M"))
    y = 0.003 + 1.1 * f["mkt_rf"] + rng.normal(0, 0.02, len(f))
    ours = risk_adjusted(y, f, "capm", lags=12)
    ref = sm.OLS(y, sm.add_constant(f[["mkt_rf"]])).fit(
        cov_type="HAC", cov_kwds={"maxlags": 12, "use_correction": False}
    )
    assert ours.params["const"] == pytest.approx(ref.params["const"])
    assert ours.se["const"] == pytest.approx(ref.bse["const"], rel=1e-8)


def test_ff3_alpha_recovers_planted_alpha():
    """A series built as alpha + betas*factors + noise returns alpha."""
    idx = pd.period_range("1993-01", periods=600, freq="M").to_timestamp("M")
    f = synthetic_factors(idx)
    rng = np.random.default_rng(4)
    y = 0.01 + 0.9 * f["mkt_rf"] + 0.3 * f["smb"] - 0.2 * f["hml"] + rng.normal(0, 0.002, 600)
    res = risk_adjusted(y, f, "ff3")
    assert res.alpha == pytest.approx(0.01, abs=5e-4)
    assert res.params["smb"] == pytest.approx(0.3, abs=0.02)


def test_ewma_half_life_weight_halves():
    """An impulse decays to half its initial EWMA weight after half_life steps."""
    x = pd.Series([0.0] + [1.0] + [0.0] * 70)
    e = ewma_halflife(x, 60)
    lam = 1 - 0.5 ** (1 / 60)
    assert e.iloc[1] == pytest.approx(lam)
    assert e.iloc[61] / e.iloc[1] == pytest.approx(0.5, rel=1e-10)


def test_ewma_initialized_at_first_observation_and_skips_nan():
    """Footnote 16: initial value equals the first observation; NaN carries forward."""
    e = ewma_halflife(pd.Series([np.nan, 2.0, np.nan, 2.0]), 10)
    assert np.isnan(e.iloc[0])
    assert e.iloc[1:].tolist() == [2.0, 2.0, 2.0]


def test_joint_wald_rejects_when_effects_exist_and_not_under_null():
    """Joint test has power when slopes are non-zero and is calm under the null."""
    rng = np.random.default_rng(5)
    n = 400
    xs = [pd.Series(rng.normal(size=n)) for _ in range(3)]
    ys_alt = [0.3 * x + pd.Series(rng.normal(size=n)) for x in xs]
    res_alt = [ols_nw(y, x.to_frame("tow"), lags=12) for y, x in zip(ys_alt, xs, strict=False)]
    _, p_alt = joint_wald_zero(res_alt, "tow")
    assert p_alt < 1e-4
    ys_null = [pd.Series(rng.normal(size=n)) for _ in xs]
    res_null = [ols_nw(y, x.to_frame("tow"), lags=12) for y, x in zip(ys_null, xs, strict=False)]
    _, p_null = joint_wald_zero(res_null, "tow")
    assert p_null > 0.001
