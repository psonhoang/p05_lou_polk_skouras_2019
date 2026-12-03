"""Portfolio construction for the Tug of War replication (pure functions).

Conventions (Lou, Polk, Skouras 2019, Sec. 3, p. 196, and Table 1 caption):

* Formation at the end of month t-1; holding period is month t.
* Exclude stocks priced below $5 and stocks in the bottom NYSE size quintile,
  both measured at formation (end of t-1).
* Decile breakpoints are NYSE percentiles ("breakpoints are always based on
  NYSE percentiles"), computed from NYSE stocks in the filtered universe.
* Value weights are formation-date market capitalizations.
* Long-short = top decile minus bottom decile (sign flipped later where the
  paper's strategy is long the low decile).

The input is a *monthly panel* with one row per (permno, month) holding the
month's returns and the end-of-month formation variables. Signals must already
be measured with information available at the end of the formation month;
:func:`build_formation_panel` performs the one-month shift explicitly so that
no look-ahead is possible downstream.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

FORMATION_COLS = ("prc", "me", "is_nyse")


def build_formation_panel(
    monthly: pd.DataFrame,
    signal_cols: list[str],
    signal_lag: int = 1,
    id_col: str = "permno",
    month_col: str = "month",
) -> pd.DataFrame:
    """Attach formation-date information to each holding month.

    For holding month t the returned frame carries:
      * ``prc_f``, ``me_f``, ``is_nyse_f``: end of month t-1 values (filters, weights)
      * ``<signal>_f``: the signal measured at month t - ``signal_lag``
    together with the holding-month returns (``ret``, ``ret_on``, ``ret_id``).

    The holding-month keys include every name present at formation, even if
    it has no holding-month observation. Its missing return is handled when
    computing the portfolio return, after the cross-sectional sort.
    """
    returns = [c for c in ("ret", "ret_on", "ret_id") if c in monthly]
    required = list(dict.fromkeys([*FORMATION_COLS, *signal_cols, *returns]))
    base = monthly[required].set_axis(
        pd.MultiIndex.from_arrays(
            [monthly[id_col], _month_index(monthly[month_col])], names=[id_col, "_mi"]
        )
    )
    mi = base.index.get_level_values("_mi")
    ids = base.index.get_level_values(id_col)
    known = mi < mi.max()
    formed = pd.MultiIndex.from_arrays([ids[known], mi[known] + 1], names=base.index.names)
    holding = base.index.union(formed, sort=False)
    years_months = holding.get_level_values("_mi")
    ordinals = years_months.to_numpy(dtype="int64") - 1970 * 12 - 1
    months = pd.PeriodIndex.from_ordinals(ordinals, freq="M").to_timestamp("M")
    out = base[returns].reindex(holding).reset_index()
    out[month_col] = months
    ids = holding.get_level_values(id_col)
    prev = pd.MultiIndex.from_arrays([ids, years_months - 1])
    for name, values in base[list(FORMATION_COLS)].reindex(prev).items():
        out[f"{name}_f"] = values.to_numpy()
    signal_keys = (
        prev if signal_lag == 1 else pd.MultiIndex.from_arrays([ids, years_months - signal_lag])
    )
    for name, values in base[signal_cols].reindex(signal_keys).items():
        out[f"{name}_f"] = values.to_numpy()
    return out.drop(columns="_mi")


def _month_index(months: pd.Series) -> pd.Series:
    """Integer month counter (year*12 + month) for exact calendar shifts."""
    p = pd.to_datetime(months).dt.to_period("M")
    return p.dt.year * 12 + p.dt.month


def apply_microcap_filters(
    panel: pd.DataFrame,
    min_price: float = 5.0,
    nyse_cutoff_pct: float = 20.0,
    month_col: str = "month",
) -> pd.DataFrame:
    """Drop stocks priced below ``min_price`` or below the NYSE size cutoff.

    Both screens use formation-date (end of t-1) values ``prc_f`` and ``me_f``.
    The NYSE cutoff is the ``nyse_cutoff_pct`` percentile of ``me_f`` across
    NYSE stocks in month t's formation cross-section. Stocks without a valid
    formation price or market cap are dropped.
    """
    p = panel.dropna(subset=["prc_f", "me_f"])
    p = p[p["me_f"] > 0]
    cut = (
        p[p["is_nyse_f"].astype(bool)]
        .groupby(month_col)["me_f"]
        .quantile(nyse_cutoff_pct / 100.0)
        .rename("_nyse_cut")
    )
    p = p.join(cut, on=month_col)
    keep = (p["prc_f"] >= min_price) & (p["me_f"] >= p["_nyse_cut"])
    return p.loc[keep].drop(columns="_nyse_cut")


def nyse_breakpoints(values: pd.Series, is_nyse: pd.Series, n: int = 10) -> np.ndarray:
    """Interior NYSE percentile breakpoints (length n-1) for one cross-section.

    >>> v = pd.Series(np.arange(1, 101, dtype=float))
    >>> nyse_breakpoints(v, pd.Series([True] * 100), n=4).tolist()
    [25.75, 50.5, 75.25]
    """
    nyse_vals = values[is_nyse.astype(bool) & values.notna()]
    if nyse_vals.empty:
        return np.full(n - 1, np.nan)
    qs = np.arange(1, n) / n
    return np.quantile(nyse_vals.to_numpy(dtype=float), qs)


def assign_portfolios(
    panel: pd.DataFrame,
    signal_col: str,
    n: int = 10,
    month_col: str = "month",
    nyse_col: str = "is_nyse_f",
) -> pd.Series:
    """Assign portfolio numbers 1..n per month using NYSE breakpoints.

    Stocks equal to a breakpoint go to the lower bucket (right-closed bins),
    values below the 1st breakpoint are portfolio 1, above the last are n.
    Months in which NYSE stocks have no valid signal get NaN.
    """
    ref = panel.loc[panel[nyse_col].eq(True), [month_col, signal_col]]
    thresholds = ref.groupby(month_col)[signal_col].quantile(np.arange(1, n) / n).unstack()
    bounds = thresholds.reindex(panel[month_col]).to_numpy(dtype=float)
    signal = panel[signal_col].to_numpy(dtype=float, na_value=np.nan)
    valid = np.isfinite(signal) & np.isfinite(bounds).all(axis=1)
    result = np.full(len(panel), np.nan)
    result[valid] = 1 + (signal[valid, None] > bounds[valid]).sum(axis=1)
    return pd.Series(result, index=panel.index)


def value_weighted_returns(
    panel: pd.DataFrame,
    port_col: str = "port",
    weight_col: str = "me_f",
    ret_cols: tuple[str, ...] = ("ret", "ret_on", "ret_id"),
    month_col: str = "month",
) -> pd.DataFrame:
    """Value-weighted portfolio returns by (month, portfolio), wide by return type.

    Weights are renormalized within each (month, portfolio, return column)
    over stocks with a non-missing return, so a stock that disappears does
    not mechanically pull the portfolio return toward zero.

    Returns a DataFrame indexed by month with MultiIndex columns
    (ret_col, portfolio).
    """
    p = panel.dropna(subset=[port_col, weight_col])
    frames = {}
    for c in ret_cols:
        q = p.dropna(subset=[c])
        w = q[weight_col].astype(float)
        num = (q[c] * w).groupby([q[month_col], q[port_col]]).sum()
        den = w.groupby([q[month_col], q[port_col]]).sum()
        frames[c] = (num / den).unstack(port_col)
    out = pd.concat(frames, axis=1)
    out.columns = out.columns.set_names(["ret_type", "port"])
    return out.sort_index()


def long_short(port_returns: pd.DataFrame, long_port: int, short_port: int) -> pd.DataFrame:
    """Long-minus-short returns for each return type (columns ret, ret_on, ret_id).

    A portfolio that is never populated (e.g. a degenerate signal with no
    cross-sectional spread) yields NaN rather than an error.
    """
    types = port_returns.columns.get_level_values("ret_type").unique()
    nan = pd.Series(np.nan, index=port_returns.index)
    return pd.DataFrame(
        {
            t: port_returns.get((t, long_port), nan) - port_returns.get((t, short_port), nan)
            for t in types
        }
    )


def sort_and_form(
    monthly: pd.DataFrame,
    signal_col: str,
    signal_lag: int = 1,
    n: int = 10,
    min_price: float = 5.0,
    nyse_cutoff_pct: float = 20.0,
    apply_filters: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """End-to-end: formation panel -> filters -> NYSE deciles -> VW returns.

    Returns (port_returns, assigned_panel). ``port_returns`` has columns
    (ret_type, port) indexed by holding month.
    """
    panel = build_formation_panel(monthly, [signal_col], signal_lag=signal_lag)
    if apply_filters:
        panel = apply_microcap_filters(panel, min_price, nyse_cutoff_pct)
    sig = f"{signal_col}_f"
    panel = panel.dropna(subset=[sig])
    panel["port"] = assign_portfolios(panel, sig, n=n)
    rets = value_weighted_returns(panel)
    return rets, panel


def market_value_weighted(
    monthly: pd.DataFrame, ret_cols: tuple[str, ...] = ("ret", "ret_on", "ret_id")
) -> pd.DataFrame:
    """Value-weighted market return of all stocks in ``monthly`` (no screens).

    Weights are end-of-previous-month market caps (formation convention).
    """
    panel = build_formation_panel(monthly, [], signal_lag=1)
    panel["port"] = 1
    rets = value_weighted_returns(panel, ret_cols=ret_cols)
    return rets.xs(1, axis=1, level="port")
