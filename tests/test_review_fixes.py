"""Independent checks for the peer-review fixes (OOS benchmark, timing rules, open gap).

Each test recomputes the quantity from first principles with explicit loops
over the raw inputs, rather than reusing the function under test.
"""

import numpy as np
import pandas as pd
import pytest

from run_extension import TIMING_RULES, timing_portfolio, timing_summary
from tugofwar import fit_forecast, forecast_comparison, forecasting_frame, oos_evaluation, tugofwar
from validation import open_gaps


@pytest.fixture(scope="module")
def setup():
    """A strategy with a planted TugOfWar effect; 1990-2004 training, 2005-2019 test."""
    idx = pd.period_range("1990-01", periods=360, freq="M").to_timestamp("M")
    rng = np.random.default_rng(11)
    s = pd.DataFrame(
        {"ret_on": rng.normal(0, 0.03, 360), "ret_id": rng.normal(0, 0.03, 360)}, index=idx
    )
    s["ret"] = 0.004 + 2.0 * tugofwar(s, True, 60).shift(1).fillna(0) + rng.normal(0, 0.02, 360)
    frame = forecasting_frame(s, pd.Series(rng.normal(0.005, 0.04, 360), index=idx), True, 60)
    is_m, oos_m = idx[13:180], idx[180:]
    return frame, fit_forecast(frame, is_m, 12), is_m, oos_m


def test_oos_r2_matches_brute_force_expanding_mean(setup):
    """Campbell-Thompson R^2: benchmark at t is the mean of y from training start to t-1."""
    frame, fit, is_m, oos_m = setup
    cols = [c for c in fit.params.index if c != "const"]
    sse_model = sse_hist = 0.0
    for t in oos_m:
        x = frame.loc[t]
        if x[["y", *cols]].isna().any():
            continue
        past = frame.loc[(frame.index >= is_m[0]) & (frame.index < t), "y"].dropna()
        forecast = fit.params["const"] + sum(fit.params[c] * x[c] for c in cols)
        sse_model += (x["y"] - forecast) ** 2
        sse_hist += (x["y"] - past.mean()) ** 2
    expected = 1 - sse_model / sse_hist
    assert oos_evaluation(frame, fit, is_m, oos_m, 12)["oos_r2"] == pytest.approx(expected)


def test_historical_mean_benchmark_has_no_look_ahead(setup):
    """Changing a late realized return leaves the benchmark at and before that month unchanged."""
    frame, fit, is_m, oos_m = setup
    base = forecast_comparison(frame, fit, is_m, oos_m, 12)["mean"]
    shocked = frame.copy()
    k = oos_m[100]
    shocked.loc[k, "y"] = 5.0
    after = forecast_comparison(shocked, fit, is_m, oos_m, 12)["mean"]
    pd.testing.assert_series_equal(base.loc[:k], after.loc[:k])
    assert (after.loc[oos_m[101] :] != base.loc[oos_m[101] :]).all()


def test_training_mean_r2_still_reported(setup):
    """The old fixed-mean benchmark is kept as a separate, differently named metric."""
    frame, fit, is_m, oos_m = setup
    out = oos_evaluation(frame, fit, is_m, oos_m, 12)
    train_mean = frame.reindex(is_m).dropna()["y"].mean()
    f = forecast_comparison(frame, fit, is_m, oos_m, 12).dropna()
    expected = (
        1 - ((f["realized"] - f["full"]) ** 2).sum() / ((f["realized"] - train_mean) ** 2).sum()
    )
    assert out["oos_r2_vs_training_mean"] == pytest.approx(expected)


def _predictions():
    idx = pd.period_range("2014-01", periods=6, freq="M").to_timestamp("M")
    return {
        # forecast positive every month but below the training mean (0.01) in the
        # first three: the old rule shorted these months, the sign rule must not
        "A": pd.DataFrame(
            {
                "realized": [0.02, -0.01, 0.03, 0.01, -0.02, 0.04],
                "full": [0.002, 0.004, 0.006, 0.02, -0.01, 0.03],
                "controls": [0.01, -0.01, 0.01, 0.01, 0.01, -0.01],
                "mean": 0.01,
                "training_mean": 0.01,
                "full_scale": 0.004,
            },
            index=idx,
        ),
        "B": pd.DataFrame(
            {
                "realized": [-0.01, 0.02, 0.01, -0.03, 0.02, 0.01],
                "full": [-0.008, 0.001, 0.002, -0.001, 0.0, 0.016],
                "controls": [0.0, 0.01, 0.01, -0.01, 0.01, 0.01],
                "mean": 0.0,
                "training_mean": 0.0,
                "full_scale": 0.004,
            },
            index=idx,
        ),
    }


def test_timing_rules_match_hand_computation():
    """Pooled returns equal the average over strategies of weight x realized, by hand."""
    preds = _predictions()
    pooled = timing_portfolio(preds)
    for t in pooled.index:
        rows = [p.loc[t] for p in preds.values()]
        hand = {
            "buy_hold": np.mean([r.realized for r in rows]),
            "full_sign": np.mean([np.sign(r.full) * r.realized for r in rows]),
            "full_zscore": np.mean(
                [min(1.0, max(-1.0, r.full / r.full_scale)) * r.realized for r in rows]
            ),
            "controls_sign": np.mean([np.sign(r.controls) * r.realized for r in rows]),
        }
        for rule in TIMING_RULES:
            assert pooled.loc[t, rule] == pytest.approx(hand[rule]), (t, rule)


def test_sign_rule_never_shorts_a_positive_forecast():
    """Regression: forecasts above zero but below the training mean are held long."""
    preds = _predictions()
    only_a = timing_portfolio({"A": preds["A"]})
    first3 = preds["A"].index[:3]
    pd.testing.assert_series_equal(
        only_a.loc[first3, "full_sign"],
        preds["A"].loc[first3, "realized"],
        check_names=False,
    )


def test_timing_summary_reports_each_strategy_and_pooled():
    """One Sharpe row per strategy plus a pooled row, every rule on the same months."""
    preds = _predictions()
    table = timing_summary(preds, timing_portfolio(preds))
    assert table["strategy"].tolist() == ["A", "B", "pooled"]
    assert set(TIMING_RULES).issubset(table.columns)
    r = preds["A"]["realized"]
    assert table.set_index("strategy").loc["A", "buy_hold"] == pytest.approx(
        np.sqrt(12) * r.mean() / r.std()
    )


def test_open_gap_uses_opening_print_and_flags_old_cache():
    """The binding gap is vs the opening print; a cache without it yields NaN, not a pass."""
    j = pd.DataFrame(
        {
            "openprc": [50.0, 50.0, 50.0],
            "first_price": [50.0, 50.1, 49.9],
            "vwap_first30": [52.0, 52.0, 52.0],
            "shares_first30": [10_000, 10_000, 10_000],
        }
    )
    first, vwap = open_gaps(j)
    assert first == pytest.approx(abs(np.log(50.0 / 50.1)))
    assert vwap == pytest.approx(abs(np.log(50.0 / 52.0)))
    first_old, _ = open_gaps(j.drop(columns="first_price"))
    assert np.isnan(first_old) and not (first_old <= 0.005)


def test_zero_training_scale_keeps_pooled_months():
    preds = _predictions()
    months = preds["A"].index
    preds["A"]["full"] = 0.0
    preds["A"]["full_scale"] = 0.0
    pooled = timing_portfolio({"A": preds["A"]})
    pd.testing.assert_index_equal(pooled.index, months)
    assert pooled["full_zscore"].eq(0.0).all()
    assert pooled["full_sign"].eq(0.0).all()

    preds["A"]["full"] = 0.01
    pooled = timing_portfolio({"A": preds["A"]})
    assert pooled["full_zscore"].eq(0.0).all()
    pd.testing.assert_series_equal(
        pooled["full_sign"], preds["A"]["realized"], check_names=False
    )
