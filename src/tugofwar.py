"""TugOfWar forecasting, out-of-sample tests, regime tests and monitor.

Paper Sec. 4.4, Eq. (1) (p. 205) and Table 5 (p. 206):

    e_on,t = lam r_on,t + (1 - lam) e_on,t-1     (half-life 60 months)
    e_id,t = lam r_id,t + (1 - lam) e_id,t-1
    TugOfWar_t = e_on,t - e_id,t   for overnight strategies (MOM, STR)
    TugOfWar_t = e_id,t - e_on,t   for intraday strategies
    r_{t+1} = a + b TugOfWar_t + controls_t + e_{t+1},   b predicted > 0

Controls in the paper: EWMA of the lagged factor return, EWMA of lagged
monthly factor volatility (from daily strategy returns), lagged 12-month
market return and volatility, characteristic spread, short-interest spread.

Deviations (documented in README): we use the EWMA of squared monthly
strategy returns as the volatility control (we do not build daily strategy
returns), and we omit the characteristic-spread and short-interest controls.
The extension (pitch.md) adds: a frozen-coefficient out-of-sample test on
2014-2025, regime tests around zero commissions (Oct 2019) and the 2020-21
retail episode, and a monitor of each factor's current TugOfWar reading.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from econometrics import (
    OLSResult,
    ewma_halflife,
    joint_wald_zero,
    ols_nw,
    risk_adjusted,
)

TABLE5_STRATEGIES = [
    "MOM",
    "ME",
    "BM",
    "ROE",
    "INV",
    "BETA",
    "IVOL",
    "ISSUE",
    "ACCRUALS",
    "TURNOVER",
    "STR",
]
PAPER_OVERNIGHT_SIGN = {"MOM", "STR"}  # Table 5 caption


def tugofwar(series: pd.DataFrame, overnight_strategy: bool, half_life: float) -> pd.Series:
    """TugOfWar_t from monthly ret_on and ret_id of one strategy (Eq. 1)."""
    e_on = ewma_halflife(series["ret_on"], half_life)
    e_id = ewma_halflife(series["ret_id"], half_life)
    return (e_on - e_id) if overnight_strategy else (e_id - e_on)


def forecasting_frame(
    series: pd.DataFrame, market: pd.Series, overnight_strategy: bool, half_life: float
) -> pd.DataFrame:
    """Dependent variable r_{t+1} and regressors dated t, aligned on month t+1.

    Columns: y (close-to-close r_{t+1}), tow, ewma_ret, ewma_vol, mkt12, mktvol
    (all regressors measured at t). Index = month t+1.
    """
    months = pd.date_range(series.index.min(), series.index.max(), freq="ME")
    s = series.reindex(months)
    x = pd.DataFrame(index=s.index)
    x["tow"] = tugofwar(s, overnight_strategy, half_life)
    x["ewma_ret"] = ewma_halflife(s["ret"], half_life)
    x["ewma_vol"] = np.sqrt(ewma_halflife(s["ret"] ** 2, half_life))
    mkt = market.reindex(s.index)
    x["mkt12"] = np.expm1(np.log1p(mkt).rolling(12, min_periods=12).sum())
    x["mktvol"] = mkt.rolling(12, min_periods=12).std()
    # A missing predictor month is ineligible. Smoothing can still carry its
    # prior state into later months without substituting a stale observation.
    x = x.where(s[["ret", "ret_on", "ret_id"]].notna().all(axis=1), axis=0)
    out = x.shift(1)
    out.insert(0, "y", s["ret"])
    return out


CONTROLS = ["ewma_ret", "ewma_vol", "mkt12", "mktvol"]


def fit_forecast(
    frame: pd.DataFrame, months: pd.Index, lags: int, controls: list[str] | None = None
) -> OLSResult:
    """In-sample forecasting regression over the given dependent months."""
    controls = CONTROLS if controls is None else controls
    f = frame.reindex(months).dropna(subset=["y", "tow", *controls])
    return ols_nw(f["y"], f[["tow", *controls]], lags=lags)


def expanding_mean_forecast(y: pd.Series, start) -> pd.Series:
    """Historical-mean forecast of y_t: mean of y over [start, t-1] (Campbell-Thompson).

    ``y`` must be on a regular monthly index. Missing months are skipped.

    >>> y = pd.Series([1.0, 3.0, 5.0], index=pd.date_range("2000-01-31", periods=3, freq="ME"))
    >>> expanding_mean_forecast(y, "2000-01-01").tolist()
    [nan, 1.0, 2.0]
    """
    hist = y[y.index >= pd.Timestamp(start)]
    return hist.expanding(min_periods=1).mean().shift(1).reindex(y.index)


def forecast_comparison(
    frame: pd.DataFrame, fit: OLSResult, is_months: pd.Index, oos_months: pd.Index, lags: int
) -> pd.DataFrame:
    """Frozen forecasts on ``oos_months`` with their benchmarks.

    Columns: realized; full (frozen TugOfWar model); controls (frozen
    controls-only model fitted on identical training months); mean (expanding
    historical mean from the start of the training window, the
    Campbell-Thompson benchmark); training_mean (fixed training-window mean);
    full_scale (standard deviation of the full model's fitted values over the
    training months, used to express forecasts as z-scores without look-ahead).
    """
    cols = fit.params.drop("const").index.tolist()
    control_cols = [name for name in cols if name != "tow"]
    training = frame.reindex(is_months).dropna(subset=["y", *cols])
    restricted = ols_nw(training["y"], training[control_cols], lags=lags)
    fitted = fit.params["const"] + training[cols] @ fit.params[cols]
    test = frame.reindex(oos_months)
    return pd.DataFrame(
        {
            "realized": test["y"],
            "full": fit.params["const"] + test[cols] @ fit.params[cols],
            "controls": restricted.params["const"]
            + test[control_cols] @ restricted.params[control_cols],
            "mean": expanding_mean_forecast(frame["y"], is_months.min()).reindex(oos_months),
            "training_mean": training["y"].mean(),
            "full_scale": fitted.std(),
        }
    )


def oos_evaluation(
    frame: pd.DataFrame,
    fit: OLSResult,
    is_months: pd.Index,
    oos_months: pd.Index,
    lags: int,
) -> dict:
    """Frozen-coefficient OOS test (no refitting) on ``oos_months``.

    Returns the Campbell-Thompson OOS R^2 against the expanding historical
    mean (``oos_r2``), against the fixed training mean and against the
    controls-only model, the Clark-West (2007) MSPE-adjusted statistic versus
    the controls-only model, and the OOS univariate slope of r_{t+1} on
    TugOfWar_t with its Newey-West t-statistic.
    """
    f = forecast_comparison(frame, fit, is_months, oos_months, lags).dropna()
    err = (f[["full", "mean", "training_mean", "controls"]].sub(f["realized"], axis=0)) ** 2
    r2 = 1.0 - err["full"].sum() / err["mean"].sum()
    training_r2 = 1.0 - err["full"].sum() / err["training_mean"].sum()
    control_r2 = 1.0 - err["full"].sum() / err["controls"].sum()
    cw = err["controls"] - err["full"] + (f["full"] - f["controls"]) ** 2
    cw_res = ols_nw(cw, None, lags=lags)
    uni = ols_nw(f["realized"], frame.loc[f.index, ["tow"]], lags=lags)
    return {
        "oos_r2": float(r2),
        "oos_r2_vs_training_mean": float(training_r2),
        "oos_r2_vs_controls": float(control_r2),
        "cw_t": cw_res.alpha_t,
        "n_oos": len(f),
        "oos_slope": float(uni.params["tow"]),
        "oos_slope_t": float(uni.tstat["tow"]),
    }


def regime_interaction(
    frame: pd.DataFrame, months: pd.Index, dummy: pd.Series, lags: int
) -> OLSResult:
    """r_{t+1} on TugOfWar_t, D_{t+1}, TugOfWar_t x D_{t+1} and controls."""
    f = frame.reindex(months).copy()
    f["d"] = dummy.reindex(f.index).astype(float)
    f["tow_x_d"] = f["tow"] * f["d"]
    f = f.dropna(subset=["y", "tow", "d", *CONTROLS])
    return ols_nw(f["y"], f[["tow", "d", "tow_x_d", *CONTROLS]], lags=lags)


def component_alpha_shift(
    series: pd.DataFrame,
    factors: pd.DataFrame,
    months: pd.Index,
    dummy: pd.Series,
    lags: int,
) -> pd.DataFrame:
    """Change in CAPM alpha of each component when ``dummy`` = 1.

    Regression: r_k,t = a + d D_t + b mkt_rf_t + e_t; reports a (alpha when
    D = 0), d (shift) and their t-statistics for k in {overnight, intraday}.
    """
    rows = []
    for comp, col in (
        ("overnight", "ret_on"),
        ("intraday", "ret_id"),
        ("close", "ret"),
    ):
        y = series[col].reindex(months)
        X = pd.DataFrame(
            {
                "d": dummy.reindex(months).astype(float),
                "mkt_rf": factors["mkt_rf"].reindex(months),
            }
        )
        r = ols_nw(y, X, lags=lags)
        rows.append(
            {
                "component": comp,
                "alpha_base": r.params["const"],
                "t_base": r.tstat["const"],
                "shift": r.params["d"],
                "t_shift": r.tstat["d"],
                "nobs": r.nobs,
            }
        )
    return pd.DataFrame(rows)


def regime_alphas(
    series: pd.DataFrame, factors: pd.DataFrame, regimes: dict[str, pd.Index], lags: int
) -> pd.DataFrame:
    """CAPM alpha of each component within each named regime."""
    rows = []
    for regime, months in regimes.items():
        for comp, col in (
            ("overnight", "ret_on"),
            ("intraday", "ret_id"),
            ("close", "ret"),
        ):
            y = series[col].reindex(months).dropna()
            if len(y) < 15:
                continue
            r = risk_adjusted(y, factors, "capm", lags=min(lags, len(y) // 3))
            rows.append(
                {
                    "regime": regime,
                    "component": comp,
                    "alpha": r.alpha,
                    "tstat": r.alpha_t,
                    "nobs": r.nobs,
                }
            )
    return pd.DataFrame(rows)


def monitor_snapshot(
    series: dict[str, pd.DataFrame],
    half_life: float,
    overnight_set: set[str],
    window: int = 60,
    factors: pd.DataFrame | None = None,
    lags: int = 12,
) -> pd.DataFrame:
    """Latest TugOfWar reading and which leg currently drives each factor.

    With factors supplied, the driver is the leg with higher CAPM alpha over
    the last complete window. Without them, use paired raw means.
    """
    rows = []
    for name, s in series.items():
        s = s.sort_index()
        dates = s[["ret_on", "ret_id"]].dropna().index
        if dates.empty:
            continue
        as_of = dates[-1]
        trailing = pd.date_range(end=as_of, periods=window, freq="ME")
        pair = s.reindex(trailing)[["ret_on", "ret_id"]].dropna()
        tow = tugofwar(s.loc[:as_of], name in overnight_set, half_life)
        z = (tow.iloc[-1] - tow.mean()) / tow.std()
        on, idr = pair.mean()
        nobs = len(pair)
        if factors is not None:
            pair = pair.join(factors[["mkt_rf"]]).dropna()
            nobs = len(pair)
            on, idr = (
                [
                    risk_adjusted(pair[col], factors, "capm", lags=lags).alpha
                    for col in ("ret_on", "ret_id")
                ]
                if nobs == window
                else (np.nan, np.nan)
            )
        rows.append(
            {
                "strategy": name,
                "as_of": as_of,
                "tugofwar": tow.iloc[-1],
                "tugofwar_z": z,
                f"{'alpha' if factors is not None else 'mean'}_on_{window}m": on,
                f"{'alpha' if factors is not None else 'mean'}_id_{window}m": idr,
                "nobs": nobs,
                "driver": (
                    "unavailable"
                    if pd.isna(on) or pd.isna(idr)
                    else "overnight"
                    if on > idr
                    else "intraday"
                ),
                "paper_classification": "overnight" if name in overnight_set else "intraday",
            }
        )
    return pd.DataFrame(rows)


def joint_test(fits: list[OLSResult], lags: int) -> tuple[float, float]:
    """Joint Wald test that the TugOfWar coefficients are all zero."""
    return joint_wald_zero(fits, "tow", lags=lags)
