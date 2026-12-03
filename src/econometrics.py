"""Time-series econometrics used by every exhibit (pure numpy/pandas).

* OLS with Newey-West (1987) HAC standard errors, Bartlett kernel, L lags.
  The paper reports t-statistics "based on standard errors corrected for
  serial-dependence with 12 lags" (Tables 1, 2, 5). We use the classic
  Newey-West estimator with weights 1 - l/(L+1) and no small-sample degrees
  of freedom correction (statsmodels: cov_type="HAC", use_correction=False).
* Mean / CAPM / three-factor alphas of a return series.
* Exponentially weighted moving averages with a half-life (TugOfWar, Eq. 1).
* A joint Wald test of several coefficients estimated in separate regressions
  (stacked/SUR-style with a HAC cross-covariance), used for Table 5 style
  "jointly zero" tests.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats


@dataclass
class OLSResult:
    """Coefficients, HAC standard errors and t-statistics of one regression."""

    params: pd.Series
    se: pd.Series
    tstat: pd.Series
    nobs: int
    r2: float
    resid: pd.Series
    scores: np.ndarray  # X_t * e_t, used for joint tests
    X: np.ndarray  # design matrix rows aligned with resid.index

    @property
    def alpha(self) -> float:
        """Intercept estimate."""
        return float(self.params["const"])

    @property
    def alpha_t(self) -> float:
        """Intercept t-statistic."""
        return float(self.tstat["const"])


def newey_west_cov(X: np.ndarray, resid: np.ndarray, lags: int) -> np.ndarray:
    """Newey-West HAC covariance of OLS coefficients.

    V = (X'X)^-1 S (X'X)^-1 with
    S = sum_t u_t u_t' + sum_{l=1}^{L} w_l sum_t (u_t u_{t-l}' + u_{t-l} u_t'),
    u_t = x_t e_t, w_l = 1 - l/(L+1).
    """
    u = X * resid[:, None]
    S = u.T @ u
    for lag in range(1, lags + 1):
        w = 1.0 - lag / (lags + 1.0)
        gamma = u[lag:].T @ u[:-lag]
        S += w * (gamma + gamma.T)
    xtx_inv = np.linalg.inv(X.T @ X)
    return xtx_inv @ S @ xtx_inv


def ols_nw(
    y: pd.Series, X: pd.DataFrame | None = None, lags: int = 12, add_const: bool = True
) -> OLSResult:
    """OLS of y on X (plus a constant) with Newey-West standard errors.

    Rows with any missing value are dropped. With no regressors this is the
    sample mean with a HAC standard error.
    """
    if X is None:
        X = pd.DataFrame(index=y.index)
    df = pd.concat([y.rename("_y"), X], axis=1).dropna()
    if add_const:
        df.insert(1, "const", 1.0)
    cols = [c for c in df.columns if c != "_y"]
    Xm = df[cols].to_numpy(dtype=float)
    ym = df["_y"].to_numpy(dtype=float)
    if len(ym) <= len(cols):
        raise ValueError("Not enough observations for regression")
    beta, *_ = np.linalg.lstsq(Xm, ym, rcond=None)
    resid = ym - Xm @ beta
    V = newey_west_cov(Xm, resid, lags)
    se = np.sqrt(np.diag(V))
    tss = ((ym - ym.mean()) ** 2).sum()
    r2 = 1.0 - (resid**2).sum() / tss if tss > 0 else np.nan
    return OLSResult(
        params=pd.Series(beta, index=cols),
        se=pd.Series(se, index=cols),
        tstat=pd.Series(beta / se, index=cols),
        nobs=len(ym),
        r2=float(r2),
        resid=pd.Series(resid, index=df.index),
        scores=Xm * resid[:, None],
        X=Xm,
    )


def risk_adjusted(
    ret: pd.Series,
    factors: pd.DataFrame,
    model: str,
    rf: pd.Series | None = None,
    lags: int = 12,
) -> OLSResult:
    """Mean ("excess"), CAPM or three-factor regression of a return series.

    ``factors`` has columns mkt_rf, smb, hml (decimal monthly returns).
    If ``rf`` is given it is subtracted from ``ret`` first (use for single
    portfolios; leave None for long-short spreads, where rf cancels).
    """
    y = ret if rf is None else ret - rf.reindex(ret.index)
    if model == "excess":
        return ols_nw(y, None, lags)
    if model == "capm":
        return ols_nw(y, factors[["mkt_rf"]].reindex(y.index), lags)
    if model == "ff3":
        return ols_nw(y, factors[["mkt_rf", "smb", "hml"]].reindex(y.index), lags)
    raise ValueError(f"unknown model {model!r}")


def component_excess(ret_component: pd.Series, rf: pd.Series, convention: str) -> pd.Series:
    """Excess return of an overnight or intraday component.

    convention:
      "full": subtract the full monthly risk-free rate (literal Table 1 wording)
      "none": no adjustment (raw component return)
    """
    if convention == "full":
        return ret_component - rf.reindex(ret_component.index)
    if convention == "none":
        return ret_component
    raise ValueError(f"unknown rf convention {convention!r}")


def ewma_halflife(x: pd.Series, half_life: float) -> pd.Series:
    """Recursive EWMA e_t = lam x_t + (1 - lam) e_{t-1}, initialized at x_0.

    lam = 1 - 0.5 ** (1 / half_life), so a shock's weight halves after
    ``half_life`` periods. Missing x_t carries e_{t-1} forward. This matches
    Eq. (1) and footnote 16 of the paper (initial value = first observation).

    >>> ewma_halflife(pd.Series([1.0, 1.0, 1.0]), 60).tolist()
    [1.0, 1.0, 1.0]
    """
    lam = 1.0 - 0.5 ** (1.0 / half_life)
    vals = x.to_numpy(dtype=float)
    out = np.full_like(vals, np.nan)
    prev = np.nan
    for i, v in enumerate(vals):
        if np.isnan(prev):
            prev = v
        elif not np.isnan(v):
            prev = lam * v + (1.0 - lam) * prev
        out[i] = prev
    return pd.Series(out, index=x.index)


def joint_wald_zero(results: list[OLSResult], coef: str, lags: int = 12) -> tuple[float, float]:
    """Wald test that ``coef`` is jointly zero across separate regressions.

    The regressions are treated as a seemingly-unrelated system on their
    common dates; the cross-equation covariance of the stacked coefficient
    vector is estimated with Newey-West using each equation's scores.
    Returns (chi2 statistic, p-value).
    """
    idx = results[0].resid.index
    for r in results[1:]:
        idx = idx.intersection(r.resid.index)
    idx = idx.sort_values()
    k = len(results)
    blocks_inv, scores, coef_on_common_sample = [], [], []
    for r in results:
        pos = r.resid.index.get_indexer(idx)
        X = r.X[pos]
        # Recover the original dependent variable and refit on the dates
        # used to estimate the cross-equation covariance.
        y = r.resid.to_numpy()[pos] + X @ r.params.to_numpy()
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        blocks_inv.append(np.linalg.inv(X.T @ X))
        scores.append(X * (y - X @ beta)[:, None])
        coef_on_common_sample.append(beta[r.params.index.get_loc(coef)])
    U = np.hstack(scores)
    S = U.T @ U
    for lag in range(1, lags + 1):
        w = 1.0 - lag / (lags + 1.0)
        g = U[lag:].T @ U[:-lag]
        S += w * (g + g.T)
    sizes = [b.shape[0] for b in blocks_inv]
    B = np.zeros((sum(sizes), sum(sizes)))
    o = 0
    for b in blocks_inv:
        B[o : o + b.shape[0], o : o + b.shape[0]] = b
        o += b.shape[0]
    V = B @ S @ B
    sel, o = [], 0
    for r, n in zip(results, sizes, strict=False):
        sel.append(o + list(r.params.index).index(coef))
        o += n
    b = np.asarray(coef_on_common_sample)
    Vs = V[np.ix_(sel, sel)]
    stat = float(b @ np.linalg.pinv(Vs) @ b)
    return stat, float(stats.chi2.sf(stat, df=k))
