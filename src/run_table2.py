"""Produce the strategy return series (once) and Table 2 for each window.

Usage:
    python src/run_table2.py series                       (once, all months)
    python src/run_table2.py table --window=paper|full|post

Outputs: results/strategy_series.parquet (every strategy's monthly
ret/ret_on/ret_id long-short returns; also used by the extension),
results/table2_<w>.parquet and tables/table2_<w>.tex.
"""

from __future__ import annotations

import sys

import pandas as pd

from exhibit_common import (
    DATA_DIR,
    RESULTS_DIR,
    TABLES_DIR,
    ensure_dirs,
    in_window,
    load_monthly_factors,
    window_from_argv,
)
from latex_tables import table2_latex
from settings import METHOD_PARAMS
from strategies import TABLE2_ORDER, all_strategy_returns, table2


def build_series() -> None:
    """Compute every strategy's monthly long-short series (window-free)."""
    chars = pd.read_parquet(DATA_DIR / "characteristics.parquet")
    series = all_strategy_returns(chars, METHOD_PARAMS)
    long = pd.concat(series, names=["strategy", "month"]).reset_index()
    long.to_parquet(RESULTS_DIR / "strategy_series.parquet", index=False)


def build_table(window: str) -> None:
    """Summarize the series into Table 2 for ``window``."""
    long = pd.read_parquet(RESULTS_DIR / "strategy_series.parquet")
    series = {
        k: g.set_index("month")[["ret", "ret_on", "ret_id"]] for k, g in long.groupby("strategy")
    }
    factors = load_monthly_factors()
    months = in_window(factors.index, window)
    res = table2(series, factors, months, METHOD_PARAMS)
    res.to_parquet(RESULTS_DIR / f"table2_{window}.parquet", index=False)
    order = [s for s in TABLE2_ORDER if s in series]
    (TABLES_DIR / f"table2_{window}.tex").write_text(table2_latex(res, order))


if __name__ == "__main__":
    ensure_dirs()
    if sys.argv[1] == "series":
        build_series()
    else:
        build_table(window_from_argv(sys.argv))
