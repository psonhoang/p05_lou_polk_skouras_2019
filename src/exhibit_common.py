"""Shared helpers for exhibits: sample windows, factor loading, output paths.

Sample windows (all committed in settings.py):
  paper : START_DATE .. PAPER_END_DATE   (1993-01 .. 2013-12, replication)
  full  : START_DATE .. END_DATE         (update, full sample)
  post  : POST_START_DATE .. END_DATE    (update, after the paper's original sample)

A window restricts HOLDING months. Signals may come from earlier months
(e.g., a 60-month lag in Fig. 2), as long as the data exist.
"""

from __future__ import annotations

from math import isfinite, sqrt
from pathlib import Path

import pandas as pd

from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
DATA_DIR = Path(config("DATA_DIR"))
RESULTS_DIR = OUTPUT_DIR / "results"
TABLES_DIR = OUTPUT_DIR / "tables"
FIGURES_DIR = OUTPUT_DIR / "figures"

WINDOWS = {
    "paper": (config("START_DATE"), config("PAPER_END_DATE")),
    "full": (config("START_DATE"), config("END_DATE")),
    "post": (config("POST_START_DATE"), config("END_DATE")),
}


def ensure_dirs() -> None:
    """Create output subdirectories."""
    for d in (RESULTS_DIR, TABLES_DIR, FIGURES_DIR):
        d.mkdir(parents=True, exist_ok=True)


def in_window(index: pd.Index, window: str) -> pd.Index:
    """Subset a DatetimeIndex of month ends to a named window."""
    start, end = WINDOWS[window]
    idx = pd.DatetimeIndex(index)
    return idx[(idx >= pd.Timestamp(start)) & (idx <= pd.Timestamp(end))]


def load_monthly_factors() -> pd.DataFrame:
    """Monthly mkt_rf, smb, hml, rf (decimals, month-end index)."""
    from pull_fama_french import load_french

    return load_french("ff3_monthly")[["mkt_rf", "smb", "hml", "rf"]]


def window_from_argv(argv: list[str]) -> str:
    """Parse ``--window=<name>`` (default 'paper')."""
    for a in argv[1:]:
        if a.startswith("--window="):
            w = a.split("=", 1)[1]
            if w not in WINDOWS:
                raise ValueError(f"unknown window {w}")
            return w
    return "paper"


def annualized_sharpe(returns: pd.Series) -> float:
    """Annualized Sharpe for monthly returns with finite mean and positive volatility."""
    observed = returns.dropna()
    if observed.empty:
        return float("nan")
    low, high = observed.min(), observed.max()
    if not (isfinite(low) and isfinite(high) and low < high):
        return float("nan")
    mean, volatility = observed.mean(), observed.std()
    if not (isfinite(mean) and isfinite(volatility) and volatility > 0):
        return float("nan")
    ratio = sqrt(12) * float(mean) / float(volatility)
    return ratio if isfinite(ratio) else float("nan")


def fmt_pct(x: float, digits: int = 2) -> str:
    """Format a decimal return as a LaTeX percentage string.

    >>> fmt_pct(0.0347)
    '3.47\\\\%'
    >>> fmt_pct(-0.0302)
    '$-$3.02\\\\%'
    """
    if pd.isna(x):
        return "--"
    s = f"{abs(x) * 100:.{digits}f}\\%"
    return f"$-${s}" if x < 0 else s


def fmt_t(t: float) -> str:
    """Format a t-statistic in parentheses with a LaTeX minus.

    >>> fmt_t(-9.74)
    '($-$9.74)'
    """
    if pd.isna(t):
        return "(--)"
    return f"($-${abs(t):.2f})" if t < 0 else f"({t:.2f})"


def bold_if_significant(cell: str, t: float, crit: float = 1.96) -> str:
    """Bold a cell when |t| exceeds the 5% critical value (paper's convention)."""
    return f"\\textbf{{{cell}}}" if pd.notna(t) and abs(t) > crit else cell
