"""Pytest configuration: put src/ and tests/ on the path, register markers.

Markers
-------
wrds : test needs a live WRDS connection (credentials in .env); skipped in CI.
data : test needs pulled empirical data in DATA_DIR/OUTPUT_DIR; skipped when absent.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))


def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "wrds: requires WRDS credentials (skipped in CI)")
    config.addinivalue_line("markers", "data: requires pulled empirical data (skipped if absent)")
