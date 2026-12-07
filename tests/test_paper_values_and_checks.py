"""Transcription checks on paper_values.py, and tests of the check/report helpers."""

import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from synthetic import synthetic_factors, synthetic_monthly_panel

import paper_values as pv
import tolerances as tol
from replication_checks import (
    dominant_leg,
    figure2_checks,
    table1_checks,
    table2_checks,
    volume_checks,
)
from strategies import OVERNIGHT_STRATEGIES
from tugofwar_cli import load_library
from tugofwar_cli import main as monitor_main
from validation import coverage_by_year, filter_counts_by_year

SRC = Path(__file__).resolve().parent.parent / "src"


# ---------------------------------------------------------------- transcription hazards
def test_paper_values_imports_nothing_from_pipeline():
    """paper_values.py is data: no imports at all."""
    tree = ast.parse((SRC / "paper_values.py").read_text())
    assert not [n for n in ast.walk(tree) if isinstance(n, ast.Import | ast.ImportFrom)]


def test_table1_has_all_36_cells():
    """2 panels x 2 components x 3 legs x 3 models."""
    assert len(pv.TABLE1_PAPER) == 36


@pytest.mark.parametrize("key", list(pv.TABLE1_PAPER))
def test_table1_t_sign_matches_estimate(key):
    """A typo that flips a sign shows up as an estimate/t-stat sign mismatch."""
    est, t = pv.TABLE1_PAPER[key]
    assert np.sign(est) == np.sign(t)


@pytest.mark.parametrize("panel", ["A", "B"])
@pytest.mark.parametrize("comp", ["overnight", "intraday"])
def test_table1_excess_spread_equals_decile_difference(panel, comp):
    """Excess-return 10-1 equals decile 10 minus decile 1 up to rounding (1bp)."""
    d10 = pv.TABLE1_PAPER[(panel, comp, "10", "excess")][0]
    d1 = pv.TABLE1_PAPER[(panel, comp, "1", "excess")][0]
    ls = pv.TABLE1_PAPER[(panel, comp, "ls", "excess")][0]
    assert ls == pytest.approx(d10 - d1, abs=1.5e-4)


@pytest.mark.parametrize("strategy", list(pv.TABLE2_PAPER))
def test_table2_t_sign_matches_estimate(strategy):
    """Signs of estimates and t-statistics agree in every Table 2 cell."""
    for est, t in pv.TABLE2_PAPER[strategy].values():
        assert np.sign(est) == np.sign(t)


def test_table2_has_crsp_and_13_strategies():
    """CRSP + 13 strategies, each with an overnight and an intraday cell."""
    assert len(pv.TABLE2_PAPER) == 14
    assert all(set(v) == {"overnight", "intraday"} for v in pv.TABLE2_PAPER.values())


def test_figure2_lag1_matches_table1_excess_t():
    """The transcribed Fig. 2 lag-1 points equal Table 1's excess t-statistics."""
    pairs = {
        "overnight->overnight": ("A", "overnight"),
        "overnight->intraday": ("A", "intraday"),
        "intraday->overnight": ("B", "overnight"),
        "intraday->intraday": ("B", "intraday"),
    }
    for test, (panel, comp) in pairs.items():
        assert pv.FIG2_LAG1_T[test] == pv.TABLE1_PAPER[(panel, comp, "ls", "excess")][1]


def test_known_deviations_refer_to_real_cells():
    """Every documented deviation names an existing Table 2 cell."""
    cells = {f"{s} {c}" for s, v in pv.TABLE2_PAPER.items() for c in v}
    assert set(tol.KNOWN_DEVIATIONS) <= cells


# ---------------------------------------------------------------- check logic
def _table1_like(scale: float) -> pd.DataFrame:
    rows = [
        {
            "panel": p,
            "component": c,
            "leg": leg,
            "model": m,
            "estimate": e * scale,
            "tstat": t,
            "nobs": 252,
        }
        for (p, c, leg, m), (e, t) in pv.TABLE1_PAPER.items()
    ]
    return pd.DataFrame(rows)


def test_table1_checks_pass_on_paper_values_and_fail_on_halved_spreads():
    """Feeding the paper's own numbers passes; shrinking them by 60% fails the 10-1 cells."""
    ok = table1_checks(_table1_like(1.0))
    assert all(r["passed"] for r in ok)
    bad = table1_checks(_table1_like(0.4))
    assert not any(r["passed"] for r in bad if r["binding"])


def test_table2_checks_flag_missing_strategy():
    """A strategy absent from results is a named failure, not a silent skip."""
    res = pd.DataFrame(
        [
            {"strategy": "MOM", "component": c, "estimate": e, "tstat": t}
            for c, (e, t) in pv.TABLE2_PAPER["MOM"].items()
        ]
    )
    rows = {r["item"]: r for r in table2_checks(res)}
    assert rows["MOM overnight"]["passed"]
    assert not rows["SUE overnight"]["passed"]
    assert "not computed" in rows["SUE overnight"]["criterion"]
    assert rows["MOM dominant leg"]["passed"]
    assert not rows["SUE dominant leg"]["passed"]


def test_table2_dominant_legs_agree_with_paper_classification():
    """Transcribed alphas imply the paper's overnight/intraday labels (Table 2 text)."""
    derived = {
        s: dominant_leg(c["overnight"][0], c["intraday"][0])
        for s, c in pv.TABLE2_PAPER.items()
        if s != "CRSP"
    }
    assert {s for s, leg in derived.items() if leg == "overnight"} == OVERNIGHT_STRATEGIES


def test_table2_equal_alphas_are_a_tie():
    assert dominant_leg(0.0, 0.0) == "tie"


def test_table2_dominant_check_catches_swapped_legs_within_se_band():
    """ME legs inside both 2-SE bands but with overnight > intraday fail the dominant check."""
    res = pd.DataFrame(
        [
            {"strategy": "ME", "component": "overnight", "estimate": 0.0035, "tstat": 2.0},
            {"strategy": "ME", "component": "intraday", "estimate": 0.0025, "tstat": 1.0},
        ]
    )
    rows = {r["item"]: r for r in table2_checks(res)}
    assert rows["ME overnight"]["passed"] and rows["ME intraday"]["passed"]
    assert not rows["ME dominant leg"]["passed"]
    assert rows["ME dominant leg"]["criterion"] == "intraday leg dominates"
    assert "CRSP dominant leg" not in rows


def test_figure2_and_volume_checks():
    """Sign-share and U-shape checks evaluate correctly on constructed inputs."""
    t = pd.DataFrame(
        [
            {"test": k, "lag": lag, "tstat": s * 3.0}
            for k, s in pv.FIG2_SIGNS.items()
            for lag in range(1, 61)
        ]
    )
    assert all(r["passed"] for r in figure2_checks(t))
    shape = np.array([14.25, 9, 8, 7, 6.5, 5.7, 5.1, 5, 5.3, 6, 6.5, 7.8, 12.9]) / 100
    v = pd.DataFrame(
        {
            "bucket": range(13),
            "all": shape / shape.sum(),
            "small_9300": shape[::-1],
            "large_9300": shape,
        }
    )
    rows = {r["item"]: r["passed"] for r in volume_checks(v)}
    assert rows["U-shape"] and rows["first half-hour share"]
    assert not rows["small trades skew to open, large to close"]  # reversed on purpose


# ---------------------------------------------------------------- validation helpers
def test_filter_counts_by_year_shares_between_zero_and_one():
    """Screens keep a fraction of names and a larger fraction of market cap."""
    m = synthetic_monthly_panel(n_stocks=200, n_months=36)
    out = filter_counts_by_year(m)
    assert out["keep_share"].between(0, 1).all()
    assert (out["me_keep_share"] >= out["keep_share"]).all()


def test_coverage_by_year_uses_price_screened_days():
    """Open coverage is computed on stock-days priced at or above $5."""
    log = pd.DataFrame(
        {
            "year": [2000],
            "stock_days": [100],
            "stock_days_price_ge5": [80],
            "open_missing_price_ge5": [4],
            "open_rejected_range": [2],
        }
    )
    out = coverage_by_year(log)
    assert out["open_coverage"].iloc[0] == pytest.approx(0.95)


# ---------------------------------------------------------------- tugofwar-monitor CLI
def test_monitor_cli_reads_library_and_reports_every_factor(tmp_path, capsys):
    """The installable CLI prints one row per factor from a library CSV."""
    idx = synthetic_factors(
        pd.period_range("1993-01", periods=48, freq="M").to_timestamp("M")
    ).index
    rows = [
        {"month": d, "strategy": s, "close": 0.01, "overnight": 0.02, "intraday": -0.01}
        for s in ("MOM", "BM")
        for d in idx
    ]
    path = tmp_path / "lib.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    assert monitor_main([str(path)]) == 0
    out = capsys.readouterr().out
    assert "MOM" in out and "BM" in out and "overnight" in out


def test_monitor_cli_rejects_malformed_library(tmp_path):
    """A library without the required columns is rejected with a clear error."""
    path = tmp_path / "bad.csv"
    pd.DataFrame({"month": ["2000-01-31"], "strategy": ["MOM"]}).to_csv(path, index=False)
    with pytest.raises(ValueError, match="missing columns"):
        load_library(str(path))
