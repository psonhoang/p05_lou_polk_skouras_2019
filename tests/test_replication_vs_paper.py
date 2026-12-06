"""One named test per published cell: our results vs Lou, Polk and Skouras (2019).

Needs the pipeline outputs (marker ``data``); skipped in CI and when missing.
Targets come from paper_values.py and the original criteria from tolerances.py.
Convention caveats are reported separately from outcomes.

Test ids read like ``table1[A-overnight-ls-ff3]`` so a failure names the cell.
"""

from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import paper_values as pv
import tolerances as tol
from replication_checks import dominant_leg, table1_cell_ok, table2_cell_ok
from settings import config

RESULTS = Path(config("OUTPUT_DIR")) / "results"
pytestmark = pytest.mark.data


@cache
def _results(name: str) -> pd.DataFrame:
    path = RESULTS / f"{name}.parquet"
    if not path.exists():
        pytest.skip(f"{name} not generated (run doit with WRDS access)")
    return pd.read_parquet(path)


TABLE1_CELLS = [pytest.param(k, v, id="-".join(k)) for k, v in pv.TABLE1_PAPER.items()]


@pytest.mark.parametrize(("cell", "target"), TABLE1_CELLS)
def test_table1(cell, target):
    """Table 1 cell meets the committed criterion (10-1 binding; deciles: sign)."""
    panel, comp, leg, model = cell
    r = _results("table1_paper")
    x = r[(r.panel == panel) & (r.component == comp) & (r.leg == leg) & (r.model == model)]
    assert len(x) == 1, "cell missing from results"
    est, t = float(x["estimate"].iloc[0]), float(x["tstat"].iloc[0])
    assert table1_cell_ok(est, t, *target, leg), (
        f"ours {est:.4f} (t={t:.2f}) vs paper {target[0]:.4f} (t={target[1]:.2f})"
    )


TABLE2_CELLS = [
    pytest.param(s, c, v, id=f"{s}-{c}")
    for s, comps in pv.TABLE2_PAPER.items()
    for c, v in comps.items()
]


@pytest.mark.parametrize(("strategy", "component", "target"), TABLE2_CELLS)
def test_table2(strategy, component, target):
    """Table 2 cell: within 2 paper SEs, and on the paper's side if significant."""
    r = _results("table2_paper")
    x = r[(r.strategy == strategy) & (r.component == component)]
    assert len(x) == 1 and x["estimate"].notna().all(), "strategy not computed"
    est = float(x["estimate"].iloc[0])
    assert table2_cell_ok(est, *target), f"ours {est:.4f} vs paper {target[0]:.4f} (t={target[1]})"


@pytest.mark.parametrize("strategy", [s for s in pv.TABLE2_PAPER if s != "CRSP"])
def test_table2_dominant_leg(strategy):
    """The strategy's larger CAPM-alpha leg is the paper's (overnight vs intraday)."""
    r = _results("table2_paper")
    x = r[r.strategy == strategy].set_index("component")["estimate"]
    assert {"overnight", "intraday"}.issubset(x.index), "strategy not computed"
    paper = pv.TABLE2_PAPER[strategy]
    expected = dominant_leg(paper["overnight"][0], paper["intraday"][0])
    assert dominant_leg(x["overnight"], x["intraday"]) == expected, (
        f"ours: overnight {x['overnight']:.4f}, intraday {x['intraday']:.4f}; paper: {expected}"
    )


@pytest.mark.parametrize("test_name", list(pv.FIG2_SIGNS))
def test_figure2_sign_share(test_name):
    """Each Fig. 2 curve has the paper's sign at >= 90% of the 60 lags."""
    t = _results("figure2_paper")
    s = t[t.test == test_name]["tstat"]
    assert len(s) == config("FIG2_MAX_LAG")
    share = float((np.sign(s) == pv.FIG2_SIGNS[test_name]).mean())
    assert share >= tol.FIG2_MIN_SIGN_SHARE, f"sign share {share:.2f}"


@pytest.mark.parametrize("test_name", list(pv.FIG2_LAG1_T))
def test_figure2_lag1_equals_table1_excess(test_name):
    """Internal consistency: Fig. 2 at lag 1 is exactly Table 1's excess 10-1 t-statistic."""
    t = _results("figure2_paper")
    r = _results("table1_paper")
    sort, hold = test_name.split("->")
    panel = "A" if sort == "overnight" else "B"
    t1 = r[(r.panel == panel) & (r.component == hold) & (r.leg == "ls") & (r.model == "excess")]
    f2 = t[(t.test == test_name) & (t.lag == 1)]
    assert float(f2["tstat"].iloc[0]) == pytest.approx(float(t1["tstat"].iloc[0]))


def test_figure2_has_240_estimates():
    """4 tests x 60 lags = 240 finite t-statistics."""
    t = _results("figure2_paper")
    assert len(t) == 4 * config("FIG2_MAX_LAG")
    assert np.isfinite(t["tstat"]).all()


def test_figure1_first_half_hour_share():
    """First half hour carries 14.25% +/- 2pp of dollar volume (p. 195)."""
    coverage = _results("volume_coverage_paper")
    if not coverage["sampled_days"].gt(0).all():
        pytest.skip("Full 1993-2013 volume coverage is tested in the replication scorecard")
    v = _results("volume_shares_paper").set_index("bucket")["all"]
    assert abs(v.loc[0] - pv.FIG1_FIRST_BUCKET) <= tol.FIG1_FIRST_BUCKET_TOL, f"{v.loc[0]:.4f}"


def test_figure1_u_shape():
    """Open and close windows each exceed every midday window."""
    v = _results("volume_shares_paper").set_index("bucket")["all"]
    mid = v.loc[list(tol.FIG1_MIDDAY_BUCKETS)].max()
    assert v.loc[0] > mid and v.loc[12] > mid


def test_figure3_small_open_large_close():
    """1993-2000: small trades over-weight the open, large trades the close."""
    v = _results("volume_shares_paper").set_index("bucket")
    if "small_9300" not in v:
        pytest.skip("1993-2000 coverage is tested separately in the replication scorecard")
    assert v.loc[0, "small_9300"] > v.loc[0, "large_9300"]
    assert v.loc[12, "large_9300"] > v.loc[12, "small_9300"]
