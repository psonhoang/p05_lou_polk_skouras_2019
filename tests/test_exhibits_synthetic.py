"""Run the exhibit functions end to end on SYNTHETIC data.

These tests prove the code paths behind Table 1, Fig. 2, Table 2 and the
extension execute and produce the documented shapes. They say nothing about
empirical results.
"""

import numpy as np
import pandas as pd
import pytest
from synthetic import synthetic_factors, synthetic_monthly_panel

from persistence import figure2_series, figure2_tstats, table1
from settings import METHOD_PARAMS
from strategies import industry_quintiles, strategy_returns, table2
from tugofwar import (
    fit_forecast,
    forecasting_frame,
    monitor_snapshot,
    oos_evaluation,
    regime_interaction,
    tugofwar,
)

PARAMS = {**METHOD_PARAMS, "MIN_PRICE": 0.0}


@pytest.fixture(scope="module")
def data():
    """Synthetic panel with planted overnight persistence and factors."""
    m = synthetic_monthly_panel(n_stocks=250, n_months=84, persistence=0.4)
    f = synthetic_factors(pd.DatetimeIndex(sorted(m.month.unique())))
    return m, f


def test_table1_structure_and_sign(data):
    """36 cells (2 panels x 2 components x 3 legs x 3 models) with planted sign."""
    m, f = data
    res, series = table1(m, f, f.index[1:], PARAMS)
    assert len(res) == 36
    a_on = res[
        (res.panel == "A")
        & (res.component == "overnight")
        & (res.leg == "ls")
        & (res.model == "ff3")
    ]
    assert a_on["estimate"].iloc[0] > 0 and a_on["tstat"].iloc[0] > 2
    assert set(series) == {"A", "B"}


def test_figure2_produces_four_curves_per_lag(data):
    """4 tests x L lags rows; lag-1 equals Table 1's excess 10-1 t-statistic."""
    m, f = data
    series = figure2_series(m, PARAMS, max_lag=3)
    t = figure2_tstats(series, f, f.index[1:], PARAMS)
    assert len(t) == 12 and t.groupby("lag").size().eq(4).all()
    res, _ = table1(m, f, f.index[1:], PARAMS)
    t1 = res[
        (res.panel == "A")
        & (res.component == "overnight")
        & (res.leg == "ls")
        & (res.model == "excess")
    ]["tstat"].iloc[0]
    fig = t[(t.lag == 1) & (t.test == "overnight->overnight")]["tstat"].iloc[0]
    assert fig == pytest.approx(t1)


def test_strategy_orientation_long_low(data):
    """A 'long low' strategy is the negative of the 'long high' spread."""
    m, _ = data
    chars = m.assign(str=m["ret"], mom=m["ret"])
    s_low = strategy_returns(chars, "STR", PARAMS)  # long low past return
    s_high = strategy_returns(chars, "MOM", PARAMS)  # long high (same signal here)
    pd.testing.assert_series_equal(s_low["ret_on"], -s_high["ret_on"], check_names=False)


def test_industry_quintiles_rank_industries_not_stocks():
    """Each industry counted once: 10 industries -> 2 per quintile regardless of size."""
    rows = []
    for ind in range(10):
        n_stocks = 50 if ind == 0 else 2  # a huge industry must not take extra buckets
        rows += [{"month": pd.Timestamp("2000-01-31"), "sig": float(ind)}] * n_stocks
    p = pd.DataFrame(rows)
    q = industry_quintiles(p, "sig", 5)
    per_ind = p.assign(q=q).drop_duplicates("sig").set_index("sig")["q"]
    assert per_ind.value_counts().eq(2).all()


def test_table2_crsp_uses_excess_others_capm(data):
    """CRSP row is a mean; strategy rows are CAPM alphas."""
    m, f = data
    chars = m.assign(str=m["ret"])
    series = {
        "CRSP": pd.DataFrame(
            {
                "ret": f["mkt_rf"] + f["rf"],
                "ret_on": f["mkt_rf"] / 2 + f["rf"],
                "ret_id": f["mkt_rf"] / 2 + f["rf"],
            }
        ),
        "STR": strategy_returns(chars, "STR", PARAMS),
    }
    res = table2(series, f, f.index[1:], PARAMS)
    crsp_on = res[(res.strategy == "CRSP") & (res.component == "overnight")]["estimate"].iloc[0]
    assert crsp_on == pytest.approx((f["mkt_rf"] / 2).iloc[1:].mean())


def test_tugofwar_sign_convention():
    """Overnight strategies: e_on - e_id; intraday strategies: the reverse."""
    s = pd.DataFrame({"ret_on": [0.02] * 5, "ret_id": [-0.01] * 5, "ret": [0.01] * 5})
    assert tugofwar(s, True, 60).iloc[-1] == pytest.approx(0.03)
    assert tugofwar(s, False, 60).iloc[-1] == pytest.approx(-0.03)


def test_forecasting_frame_has_no_look_ahead():
    """Regressors in row t+1 use data through t only."""
    idx = pd.period_range("2000-01", periods=30, freq="M").to_timestamp("M")
    rng = np.random.default_rng(0)
    s = pd.DataFrame({"ret_on": rng.normal(size=30), "ret_id": rng.normal(size=30)}, index=idx)
    s["ret"] = s["ret_on"] + s["ret_id"]
    f = forecasting_frame(s, pd.Series(rng.normal(size=30), index=idx), True, 60)
    s2 = s.copy()
    s2.iloc[-1] = 99.0  # change only the last month
    f2 = forecasting_frame(s2, pd.Series(rng.normal(size=30), index=idx), True, 60)
    assert f["tow"].iloc[-1] == f2["tow"].iloc[-1]  # last row's regressor unaffected


def test_oos_r2_positive_when_signal_is_real():
    """Frozen coefficients forecast well OOS when the relation is stable."""
    idx = pd.period_range("1990-01", periods=360, freq="M").to_timestamp("M")
    rng = np.random.default_rng(3)
    on, idr = rng.normal(0, 0.03, 360), rng.normal(0, 0.03, 360)
    s = pd.DataFrame({"ret_on": on, "ret_id": idr}, index=idx)
    tow = tugofwar(s, True, 60)
    s["ret"] = 0.0 + 3.0 * tow.shift(1).fillna(0) + rng.normal(0, 0.01, 360)
    frame = forecasting_frame(s, pd.Series(rng.normal(0.005, 0.04, 360), index=idx), True, 60)
    is_m, oos_m = idx[13:240], idx[240:]
    fit = fit_forecast(frame, is_m, 12)
    o = oos_evaluation(frame, fit, is_m, oos_m, 12)
    assert o["oos_r2"] > 0.1 and o["oos_slope"] > 0
    r = regime_interaction(frame, idx[13:], pd.Series(idx >= idx[300], index=idx), 12)
    assert abs(r.tstat["tow_x_d"]) < 3  # no planted regime change


def test_monitor_snapshot_columns():
    """Monitor reports the latest reading and a driver label per factor."""
    idx = pd.period_range("2000-01", periods=60, freq="M").to_timestamp("M")
    s = pd.DataFrame({"ret_on": 0.01, "ret_id": -0.005, "ret": 0.005}, index=idx)
    mon = monitor_snapshot({"MOM": s, "BM": s}, 60, {"MOM"})
    assert mon.set_index("strategy").loc["MOM", "driver"] == "overnight"
    assert mon.set_index("strategy").loc["BM", "paper_classification"] == "intraday"


def test_forecast_after_missing_month_has_no_stale_predictor():
    """April cannot silently use February's signal when March is unobserved."""
    months = pd.to_datetime(["2024-01-31", "2024-02-29", "2024-04-30", "2024-05-31"])
    data = pd.DataFrame(
        {"ret": [0.1, 0.2, 0.3, 0.4], "ret_on": [0.1, 0.2, 0.3, 0.4], "ret_id": 0.0}, index=months
    )
    frame = forecasting_frame(data, data["ret"], True, 60)
    assert pd.isna(frame.loc["2024-04-30", "tow"])
    assert frame.loc["2024-05-31", "tow"] > 0


def test_factor_library_preserves_holdings_month_when_index_is_named_date():
    """French factor date indexes must not drop the two persistence factors."""
    from run_extension import build_factor_library

    months = pd.date_range("2005-01-31", periods=3, freq="ME", name="date")
    series = pd.DataFrame({"ret": 0.05, "ret_on": 0.02, "ret_id": 0.03}, index=months)
    library = build_factor_library({"ON_REV": series})
    assert library["month"].tolist() == months.tolist()
    assert library["strategy"].eq("ON_REV").all()
