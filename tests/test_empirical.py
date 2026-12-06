"""Empirical data validation and original-sample coverage checks."""

from pathlib import Path

import pandas as pd
import pytest

from settings import config

RESULTS = Path(config("OUTPUT_DIR")) / "results"
pytestmark = pytest.mark.data


def _load(name: str) -> pd.DataFrame:
    path = RESULTS / f"{name}.parquet"
    if not path.exists():
        pytest.skip(f"{name} not generated (run doit with WRDS access)")
    return pd.read_parquet(path)


def _validation_rows() -> list:
    path = RESULTS / "validation_checks.parquet"
    if not path.exists():
        return [
            pytest.param(None, marks=pytest.mark.skip(reason="validation checks not generated"))
        ]
    checks = pd.read_parquet(path)
    if "binding" not in checks:  # outputs written before diagnostic rows were flagged
        checks["binding"] = True
    return [pytest.param(row, id=row["check"]) for _, row in checks.iterrows()]


@pytest.mark.parametrize("row", _validation_rows())
def test_data_validation_check(row):
    """Each binding data-validation check meets its original tolerance."""
    if not row["binding"]:
        pytest.skip("diagnostic row; reported, not tested")
    assert row["passed"], f"{row['check']}: value={row['value']:.5f}, needs {row['threshold']}"


@pytest.mark.parametrize(
    ("exhibit", "item"),
    [
        ("Figure 1", "complete original sample"),
        ("Figure 3", "1993-2000 trade-size coverage"),
    ],
    ids=["figure1", "figure3"],
)
def test_original_volume_coverage(exhibit, item):
    """The original-volume date window has the source observations it needs."""
    scorecard = _load("replication_checks")
    coverage = scorecard.loc[scorecard["exhibit"].eq(exhibit) & scorecard["item"].eq(item)]
    if coverage.empty:
        assert exhibit == "Figure 3"
        volume = _load("volume_shares_paper")
        assert {"small_9300", "large_9300"}.issubset(volume.columns)
    else:
        assert coverage["passed"].item(), coverage["criterion"].item()
