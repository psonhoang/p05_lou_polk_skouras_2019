"""Produce Table 1 and Figure 2 for one sample window.

Usage:
    python src/run_persistence.py table1         --window=paper|full|post
    python src/run_persistence.py figure2_series  (once; all lags, all months)
    python src/run_persistence.py figure2        --window=paper|full|post

Outputs (``_output``):
    results/table1_<w>.parquet, tables/table1_<w>.tex,
    results/table1_series_<w>.parquet (monthly decile and 10-1 returns)
    results/figure2_<w>.parquet, figures/figure2_<w>.png, figures/figure2_<w>.html
"""

from __future__ import annotations

import sys

import pandas as pd

from exhibit_common import (
    FIGURES_DIR,
    RESULTS_DIR,
    TABLES_DIR,
    ensure_dirs,
    in_window,
    load_monthly_factors,
    window_from_argv,
)
from latex_tables import table1_latex
from persistence import figure2_series, figure2_tstats, table1
from plots import plot_figure2, plot_figure2_html
from settings import METHOD_PARAMS, config


def load_inputs():
    """Monthly stock panel and monthly factors."""
    from clean_crsp import load_monthly_panel

    panel = load_monthly_panel()
    return panel, load_monthly_factors()


def run_table1(window: str) -> pd.DataFrame:
    """Compute and save Table 1 for ``window``."""
    panel, factors = load_inputs()
    months = in_window(factors.index, window)
    res, series = table1(panel, factors, months, METHOD_PARAMS)
    res.to_parquet(RESULTS_DIR / f"table1_{window}.parquet", index=False)
    flat = pd.concat({f"{k}_{c}": v[c] for k, v in series.items() for c in v.columns}, axis=1)
    flat.reindex(months).to_parquet(RESULTS_DIR / f"table1_series_{window}.parquet")
    (TABLES_DIR / f"table1_{window}.tex").write_text(
        table1_latex(res, METHOD_PARAMS["N_PORTFOLIOS"])
    )
    return res


def run_figure2_series(_window: str = "") -> pd.DataFrame:
    """Compute the 10-1 return series for all 4 tests x 60 lags (window-free)."""
    panel, _ = load_inputs()
    series = figure2_series(panel, METHOD_PARAMS, config("FIG2_MAX_LAG"))
    series.to_parquet(RESULTS_DIR / "figure2_series.parquet", index=False)
    return series


def run_figure2(window: str) -> pd.DataFrame:
    """Summarize the 240 Fig. 2 t-statistics for ``window`` and plot them."""
    factors = load_monthly_factors()
    months = in_window(factors.index, window)
    series = pd.read_parquet(RESULTS_DIR / "figure2_series.parquet")
    t = figure2_tstats(series, factors, months, METHOD_PARAMS)
    t.to_parquet(RESULTS_DIR / f"figure2_{window}.parquet", index=False)
    start, end = months.min(), months.max()
    plot_figure2(
        t,
        FIGURES_DIR / f"figure2_{window}.png",
        f"Persistence/reversal t-statistics by event month, {start:%Y}-{end:%Y}",
    )
    plot_figure2_html(t, FIGURES_DIR / f"figure2_{window}.html")
    return t


if __name__ == "__main__":
    ensure_dirs()
    which = sys.argv[1]
    w = window_from_argv(sys.argv)
    {"table1": run_table1, "figure2": run_figure2, "figure2_series": run_figure2_series}[which](w)
