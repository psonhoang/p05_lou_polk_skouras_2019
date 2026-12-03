"""Unit tests for portfolio construction (synthetic data only)."""

import numpy as np
import pandas as pd
import pytest
from synthetic import synthetic_monthly_panel

from portfolios import (
    apply_microcap_filters,
    assign_portfolios,
    build_formation_panel,
    long_short,
    nyse_breakpoints,
    sort_and_form,
    value_weighted_returns,
)


def test_formation_uses_previous_month_only():
    """Filters/weights come from t-1 and the signal from t-lag: no look-ahead."""
    m = pd.DataFrame(
        {
            "permno": [1, 1, 1],
            "month": pd.to_datetime(["2000-01-31", "2000-02-29", "2000-03-31"]),
            "ret": [0.1, 0.2, 0.3],
            "ret_on": [0.01, 0.02, 0.03],
            "ret_id": [0.0, 0.0, 0.0],
            "prc": [10.0, 20.0, 30.0],
            "me": [100.0, 200.0, 300.0],
            "is_nyse": [True, True, True],
        }
    )
    p = build_formation_panel(m, ["ret_on"], signal_lag=1)
    mar = p[p["month"] == pd.Timestamp("2000-03-31")].iloc[0]
    assert mar["me_f"] == 200.0 and mar["prc_f"] == 20.0 and mar["ret_on_f"] == 0.02
    assert mar["ret"] == 0.3  # holding-month return is the contemporaneous one
    p2 = build_formation_panel(m, ["ret_on"], signal_lag=2)
    assert p2[p2["month"] == pd.Timestamp("2000-03-31")]["ret_on_f"].iloc[0] == 0.01


def test_formation_respects_gaps_in_history():
    """A missing month must not shift a stale value into the wrong month."""
    m = pd.DataFrame(
        {
            "permno": [1, 1],
            "month": pd.to_datetime(["2000-01-31", "2000-03-31"]),
            "ret": [0.1, 0.3],
            "ret_on": [0.01, 0.03],
            "ret_id": [0.0, 0.0],
            "prc": [10.0, 30.0],
            "me": [100.0, 300.0],
            "is_nyse": [True, True],
        }
    )
    p = build_formation_panel(m, ["ret_on"])
    assert np.isnan(p[p["month"] == pd.Timestamp("2000-03-31")]["me_f"].iloc[0])


def test_nyse_breakpoints_ignore_non_nyse_stocks():
    """Breakpoints come from NYSE stocks only; Nasdaq outliers do not move them."""
    v = pd.Series([1.0, 2.0, 3.0, 4.0, 1000.0, 2000.0])
    nyse = pd.Series([True, True, True, True, False, False])
    assert nyse_breakpoints(v, nyse, n=2).tolist() == [2.5]


def test_assign_portfolios_extremes_and_bounds():
    """Non-NYSE values beyond the NYSE range land in the extreme portfolios."""
    panel = pd.DataFrame(
        {
            "month": [pd.Timestamp("2000-01-31")] * 6,
            "sig": [1.0, 2.0, 3.0, 4.0, -100.0, 100.0],
            "is_nyse_f": [True, True, True, True, False, False],
        }
    )
    ports = assign_portfolios(panel, "sig", n=2)
    assert ports.tolist() == [1, 1, 2, 2, 1, 2]


def test_microcap_filters_use_nyse_quintile_and_price():
    """Bottom NYSE size quintile and sub-$5 stocks are removed at formation."""
    n = 100
    panel = pd.DataFrame(
        {
            "month": [pd.Timestamp("2000-01-31")] * n,
            "me_f": np.arange(1, n + 1, dtype=float),
            "prc_f": [4.0] + [10.0] * (n - 1),
            "is_nyse_f": [True] * n,
        }
    )
    out = apply_microcap_filters(panel, min_price=5.0, nyse_cutoff_pct=20)
    cut = np.quantile(np.arange(1, n + 1), 0.2)
    assert out["me_f"].min() >= cut
    assert (out["prc_f"] >= 5).all()
    assert len(out) == int((np.arange(1, n + 1) >= cut).sum())


def test_value_weights_sum_to_one_and_match_manual():
    """VW return equals sum(w*r)/sum(w) over stocks with returns."""
    panel = pd.DataFrame(
        {
            "month": [pd.Timestamp("2000-01-31")] * 3,
            "port": [1, 1, 1],
            "me_f": [1.0, 3.0, 6.0],
            "ret": [0.1, 0.2, np.nan],
            "ret_on": [0.0, 0.1, 0.3],
            "ret_id": [0.1, 0.1, 0.1],
        }
    )
    vw = value_weighted_returns(panel)
    assert vw[("ret", 1)].iloc[0] == pytest.approx((0.1 * 1 + 0.2 * 3) / 4)
    assert vw[("ret_on", 1)].iloc[0] == pytest.approx((0.1 * 3 + 0.3 * 6) / 10)


def test_sort_recovers_planted_overnight_persistence():
    """With planted overnight persistence the 10-1 overnight spread is positive
    and the cross-period intraday spread negative; without it both are ~0."""
    m = synthetic_monthly_panel(persistence=0.5, n_months=60)
    rets, _ = sort_and_form(m, "ret_on", apply_filters=False)
    ls = long_short(rets, 10, 1)
    assert ls["ret_on"].mean() > 0.01
    assert ls["ret_id"].mean() < 0
    m0 = synthetic_monthly_panel(persistence=0.0, n_months=60, seed=5)
    rets0, _ = sort_and_form(m0, "ret_on", apply_filters=False)
    ls0 = long_short(rets0, 10, 1)
    assert abs(ls0["ret_on"].mean()) < abs(ls["ret_on"].mean()) / 2


def test_every_decile_populated():
    """Each month has all 10 portfolios when the cross-section is large."""
    m = synthetic_monthly_panel(n_months=24)
    rets, panel = sort_and_form(m, "ret_on", apply_filters=False)
    assert rets["ret"].shape[1] == 10
    assert rets["ret"].iloc[1:].notna().all().all()
    counts = panel.groupby(["month", "port"]).size()
    assert counts.min() >= 1


def test_holding_month_disappearance_cannot_move_breakpoints():
    """Remove half of next month's holdings without changing today's portfolio assignments."""
    panel = synthetic_monthly_panel(n_stocks=100, n_months=3)
    panel["is_nyse"] = True
    first, holding, _ = sorted(panel["month"].unique())
    exits = panel[panel.month == first].nlargest(30, "me").permno
    reduced = panel[~((panel.month == holding) & panel.permno.isin(exits))]

    assignments = []
    for monthly in (panel, reduced):
        _, assigned = sort_and_form(monthly, "ret_on")
        assignments.append(assigned.loc[assigned.month == holding].set_index("permno")["port"])
    pd.testing.assert_series_equal(assignments[0].sort_index(), assignments[1].sort_index())
