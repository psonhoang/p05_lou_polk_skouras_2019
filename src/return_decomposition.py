"""Overnight/intraday decomposition of CRSP daily returns (pure functions).

Implements Section 3 of Lou, Polk, and Skouras (2019, JFE 134, pp. 195-196):

    r_intraday,s  = P_close,s / P_open,s - 1
    r_overnight,s = (1 + r_close-to-close,s) / (1 + r_intraday,s) - 1

so (1 + r_overnight,s)(1 + r_intraday,s) = 1 + r_s holds exactly for every
stock-day. Dividends, splits and every other price-moving corporate event are
therefore assigned to the overnight period (paper, footnote 9).

Missing open prices (paper, p. 196): "we hold the overnight position from the
closing of day s - 1 to the next available open price". On a day with no
usable open we set r_intraday,s = 0 and r_overnight,s = r_s. Compounded with
the next day's overnight return this gives exactly P_open,s+1 / P_close,s-1
(adjusted), which is the paper's rule.

Monthly components compound the daily components within each calendar month:
    1 + r_k,t = prod_{s in t} (1 + r_k,s),  k in {overnight, intraday}
and the month identity (1 + r_on,t)(1 + r_id,t) = 1 + r_t holds by construction.

IMPORTANT: the paper's open is the TAQ 9:30-10:00 VWAP (p. 195, requiring at
least 1,000 shares in the first half hour). This module is agnostic about the
source of the open price; the pipeline feeds it CRSP's daily open, which the
paper lists only as a robustness alternative (footnote 8). See README.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def normalize_crsp_price(price: pd.Series) -> pd.Series:
    """Return absolute CRSP prices with non-positive or missing values as NaN.

    Legacy CRSP (SIZ) stores a bid/ask midpoint as a *negative* price when no
    trade occurred; the magnitude is still the best price estimate. Zero means
    no price at all.

    >>> normalize_crsp_price(pd.Series([10.0, -9.5, 0.0, None])).tolist()
    [10.0, 9.5, nan, nan]
    """
    out = price.astype(float).abs()
    return out.where(out > 0)


def clean_open_price(
    open_price: pd.Series,
    low: pd.Series | None = None,
    high: pd.Series | None = None,
    range_check: bool = True,
) -> pd.Series:
    """Return a usable open price, NaN where it is missing or implausible.

    An open is unusable if it is missing or non-positive, or (when
    ``range_check`` and the day's low/high are available) if it lies outside
    [low, high]. Such days are later treated as missing-open days.

    >>> clean_open_price(pd.Series([10, 0, 12]), pd.Series([9, 9, 9]),
    ...                  pd.Series([11, 11, 11])).tolist()
    [10.0, nan, nan]
    """
    o = normalize_crsp_price(open_price)
    if range_check and low is not None and high is not None:
        lo = normalize_crsp_price(low)
        hi = normalize_crsp_price(high)
        has_range = lo.notna() & hi.notna()
        outside = has_range & ((o < lo * (1 - 1e-9)) | (o > hi * (1 + 1e-9)))
        o = o.where(~outside)
    return o


def decompose_daily_returns(
    ret: pd.Series, open_price: pd.Series, close_price: pd.Series
) -> pd.DataFrame:
    """Split daily close-to-close returns into overnight and intraday parts.

    Parameters
    ----------
    ret : CRSP daily holding-period return (includes distributions).
    open_price, close_price : same-day open and close (unadjusted, positive).
        Use :func:`clean_open_price` / :func:`normalize_crsp_price` first.

    Returns
    -------
    DataFrame with columns ``ret_id`` (intraday), ``ret_on`` (overnight) and
    ``open_missing`` (bool). Rows with missing ``ret`` get NaN components.

    >>> out = decompose_daily_returns(pd.Series([0.10, 0.05]),
    ...                               pd.Series([100.0, np.nan]),
    ...                               pd.Series([105.0, 50.0]))
    >>> out.round(6).values.tolist()
    [[0.05, 0.047619, False], [0.0, 0.05, True]]
    """
    ret = ret.astype(float)
    intraday = close_price.astype(float) / open_price.astype(float) - 1.0
    open_missing = intraday.isna() | ~np.isfinite(intraday)
    intraday = intraday.where(~open_missing, 0.0)
    overnight = (1.0 + ret) / (1.0 + intraday) - 1.0
    has_ret = ret.notna()
    return pd.DataFrame(
        {
            "ret_id": intraday.where(has_ret),
            "ret_on": overnight.where(has_ret),
            "open_missing": open_missing & has_ret,
        },
        index=ret.index,
    )


def compound(returns: pd.Series) -> float:
    """Compound simple returns: prod(1 + r) - 1, ignoring NaN.

    >>> round(compound(pd.Series([0.1, -0.1, np.nan])), 10)
    -0.01
    """
    r = returns.dropna()
    if r.empty:
        return np.nan
    return float(np.prod(1.0 + r.to_numpy()) - 1.0)


def compound_to_monthly(
    daily: pd.DataFrame,
    id_col: str = "permno",
    date_col: str = "date",
    cols: tuple[str, ...] = ("ret", "ret_on", "ret_id"),
) -> pd.DataFrame:
    """Compound daily return columns into calendar-month returns per security.

    Uses log-sums for speed: exp(sum(log1p(r))) - 1. A month with no valid
    daily return for a column is NaN for that column. The output has one row
    per (id, month_end) with the month end as a Timestamp, plus ``n_days``
    (valid daily returns) and ``n_open_missing`` when available.
    """
    df = daily[[id_col, date_col, *cols]].copy()
    df["month"] = df[date_col].dt.to_period("M").dt.to_timestamp("M")
    logs = {}
    for c in cols:
        logs[f"_log_{c}"] = np.log1p(df[c].astype(float))
        logs[f"_n_{c}"] = df[c].notna().astype(int)
    df = pd.concat([df[[id_col, "month"]], pd.DataFrame(logs, index=df.index)], axis=1)
    g = df.groupby([id_col, "month"], sort=True)
    summed = g.sum(min_count=1)
    out = pd.DataFrame(index=summed.index)
    for c in cols:
        out[c] = np.expm1(summed[f"_log_{c}"]).where(summed[f"_n_{c}"] > 0)
    out["n_days"] = summed[f"_n_{cols[0]}"].astype(int)
    if "open_missing" in daily.columns:
        om = daily.assign(month=daily[date_col].dt.to_period("M").dt.to_timestamp("M"))
        out["n_open_missing"] = om.groupby([id_col, "month"])["open_missing"].sum().astype(int)
    return out.reset_index()


def apply_delisting_returns(
    monthly: pd.DataFrame,
    delist: pd.DataFrame,
    id_col: str = "permno",
) -> pd.DataFrame:
    """Fold delisting returns into the month of delisting (overnight leg).

    ``delist`` has columns [id_col, 'month', 'dlret']. Consistent with the
    paper's convention that corporate events occur overnight, the delisting
    return multiplies both the close-to-close and the overnight component:
        1 + ret <- (1 + ret)(1 + dlret),  1 + ret_on <- (1 + ret_on)(1 + dlret)
    so the identity (1 + ret_on)(1 + ret_id) = 1 + ret still holds.
    Months whose delisting return is missing are left unchanged (and should be
    counted by the caller).
    """
    d = delist[[id_col, "month", "dlret"]].dropna(subset=["dlret"])
    d = d.groupby([id_col, "month"], as_index=False)["dlret"].apply(compound)
    out = monthly.merge(d, on=[id_col, "month"], how="left")
    has = out["dlret"].notna()
    for c in ("ret", "ret_on"):
        base = out[c].where(out[c].notna(), 0.0)
        out.loc[has, c] = (1.0 + base[has]) * (1.0 + out.loc[has, "dlret"]) - 1.0
    # a delisting month with no regular trading days still gets ret_id = 0
    out.loc[has & out["ret_id"].isna(), "ret_id"] = 0.0
    return out


def identity_error(ret: pd.Series, ret_on: pd.Series, ret_id: pd.Series) -> pd.Series:
    """Absolute error in (1 + r_on)(1 + r_id) - (1 + r). Zero by construction."""
    return ((1.0 + ret_on) * (1.0 + ret_id) - (1.0 + ret)).abs()
