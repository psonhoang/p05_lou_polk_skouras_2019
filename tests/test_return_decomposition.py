"""Unit tests for the overnight/intraday decomposition (synthetic data only)."""

import numpy as np
import pandas as pd
import pytest
from synthetic import synthetic_daily_crsp

from return_decomposition import (
    apply_delisting_returns,
    clean_open_price,
    compound_to_monthly,
    decompose_daily_returns,
    identity_error,
    normalize_crsp_price,
)


def test_daily_identity_holds_exactly():
    """(1+on)(1+id) = 1+ret for every stock-day, including split/dividend days."""
    d = synthetic_daily_crsp(n_stocks=10)
    out = decompose_daily_returns(d["ret"], normalize_crsp_price(d["openprc"]), d["prc"])
    err = identity_error(d["ret"], out["ret_on"], out["ret_id"])
    assert err.max() < 1e-12


def test_split_day_is_assigned_overnight():
    """A 2-for-1 split must not show up as a -50% intraday return.

    Open and close on the split day are both post-split, so the intraday
    return is a normal-sized move and the split factor sits in the overnight
    return through CRSP's adjusted close-to-close return.
    """
    d = synthetic_daily_crsp(n_stocks=1, missing_open_rate=0.0)
    out = decompose_daily_returns(d["ret"], d["openprc"], d["prc"])
    raw_overnight = d["openprc"] / d["prc"].shift(1) - 1  # unadjusted: wrong on split day
    split_idx = len(d) // 3
    assert raw_overnight.iloc[split_idx] < -0.4  # the naive calculation is broken
    assert abs(out["ret_id"].iloc[split_idx]) < 0.1
    assert abs(out["ret_on"].iloc[split_idx]) < 0.1  # adjusted overnight is normal


def test_dividend_is_assigned_overnight():
    """On an ex-dividend day the dividend is earned overnight, not intraday."""
    d = synthetic_daily_crsp(n_stocks=2, missing_open_rate=0.0)
    d = d[d["permno"] == 10001].reset_index(drop=True)
    out = decompose_daily_returns(d["ret"], d["openprc"], d["prc"])
    i = len(d) // 2
    o, c, c_prev, div = (
        d["openprc"].iloc[i],
        d["prc"].iloc[i],
        d["prc"].iloc[i - 1],
        0.5,
    )
    # intraday is the pure open-to-close price change: no dividend in it
    assert out["ret_id"].iloc[i] == pytest.approx(c / o - 1, rel=1e-12)
    # the identity treats the dividend as reinvested at the close, so the
    # overnight return is o*(c+D)/(c*c_prev) - 1 exactly ...
    assert out["ret_on"].iloc[i] == pytest.approx(o * (c + div) / (c * c_prev) - 1, rel=1e-12)
    # ... which differs from the "cash at the open" view only by D/c_prev * r_id
    naive = (o + div) / c_prev - 1
    assert abs(out["ret_on"].iloc[i] - naive) <= div / c_prev * abs(c / o - 1) + 1e-12


def test_missing_open_rolls_overnight_to_next_open():
    """Paper p.196: overnight position held from close s-1 to the next open."""
    close = pd.Series([100.0, 102.0, 101.0, 104.0])
    opn = pd.Series([99.0, np.nan, 103.0, 103.5])
    ret = close / close.shift(1) - 1
    ret.iloc[0] = 0.0
    out = decompose_daily_returns(ret, opn, close)
    assert out["ret_id"].iloc[1] == 0.0
    assert bool(out["open_missing"].iloc[1])
    two_day_overnight = (1 + out["ret_on"].iloc[1]) * (1 + out["ret_on"].iloc[2]) - 1
    assert two_day_overnight == pytest.approx(103.0 / 100.0 - 1, rel=1e-12)


def test_negative_crsp_price_uses_absolute_value():
    """Legacy CRSP bid/ask midpoints are negative; magnitude is the price."""
    assert normalize_crsp_price(pd.Series([-12.5])).iloc[0] == 12.5
    assert np.isnan(normalize_crsp_price(pd.Series([0.0])).iloc[0])


def test_open_outside_daily_range_is_rejected():
    """A CRSP open outside [low, high] is treated as missing."""
    o = clean_open_price(pd.Series([50.0, 10.0]), pd.Series([9.0, 9.0]), pd.Series([11.0, 11.0]))
    assert np.isnan(o.iloc[0]) and o.iloc[1] == 10.0
    o2 = clean_open_price(pd.Series([50.0]), pd.Series([9.0]), pd.Series([11.0]), range_check=False)
    assert o2.iloc[0] == 50.0


def test_monthly_compounding_matches_direct_product_and_identity():
    """Monthly components compound daily ones; month identity holds exactly."""
    d = synthetic_daily_crsp(n_stocks=5)
    comp = decompose_daily_returns(d["ret"], d["openprc"], d["prc"])
    daily = pd.concat([d[["permno", "date", "ret"]], comp], axis=1)
    m = compound_to_monthly(daily)
    one = daily[(daily.permno == 10002) & (daily.date.dt.to_period("M") == "2000-03")]
    row = m[(m.permno == 10002) & (m.month == pd.Timestamp("2000-03-31"))].iloc[0]
    assert row["ret"] == pytest.approx(np.prod(1 + one["ret"]) - 1, rel=1e-12)
    assert row["ret_on"] == pytest.approx(np.prod(1 + one["ret_on"]) - 1, rel=1e-12)
    assert identity_error(m["ret"], m["ret_on"], m["ret_id"]).max() < 1e-12
    assert (m["n_days"] > 15).all()


def test_month_boundaries_do_not_leak():
    """A return dated the first trading day of a month belongs to that month."""
    daily = pd.DataFrame(
        {
            "permno": [1, 1],
            "date": pd.to_datetime(["2000-01-31", "2000-02-01"]),
            "ret": [0.10, 0.20],
            "ret_on": [0.10, 0.20],
            "ret_id": [0.0, 0.0],
        }
    )
    m = compound_to_monthly(daily)
    assert m["ret"].tolist() == pytest.approx([0.10, 0.20])


def test_delisting_return_goes_to_overnight_and_keeps_identity():
    """Delisting returns multiply ret and ret_on only; identity is preserved."""
    monthly = pd.DataFrame(
        {
            "permno": [1],
            "month": [pd.Timestamp("2000-01-31")],
            "ret": [0.10],
            "ret_on": [0.04],
            "ret_id": [(1.10 / 1.04) - 1],
        }
    )
    delist = pd.DataFrame({"permno": [1], "month": [pd.Timestamp("2000-01-31")], "dlret": [-0.30]})
    out = apply_delisting_returns(monthly, delist)
    assert out["ret"].iloc[0] == pytest.approx(1.10 * 0.70 - 1)
    assert out["ret_on"].iloc[0] == pytest.approx(1.04 * 0.70 - 1)
    assert identity_error(out["ret"], out["ret_on"], out["ret_id"]).max() < 1e-12


def test_ciz_delisting_event_is_investable_return_but_not_a_new_formation():
    """An event-only month retains the realized loss and cannot form a new holding."""
    from clean_crsp import clean_daily_year, monthly_from_components

    panel = pd.DataFrame(
        {
            "permno": [10001, 10001],
            "date": pd.to_datetime(["2025-11-28", "2025-12-01"]),
            "ret": [0.0, -0.70],
            "prc": [10.0, 1.0],
            "openprc": [10.0, 2.0],
            "closeprc": [10.0, 1.0],
            "shrout": [1000, 1000],
            "vol": [100, 0],
            "primaryexch": ["N", "N"],
            "siccd": [1000, 1000],
            "is_delist": ["N", "Y"],
        }
    )
    daily, log = clean_daily_year(panel)
    december = monthly_from_components(daily).sort_values("month").iloc[-1]
    assert december["ret"] == pytest.approx(-0.70)
    assert december["ret_on"] == pytest.approx(-0.70)
    assert december["ret_id"] == 0
    assert pd.isna(december["me"])
    assert log["delisting_returns_present"] == 1
