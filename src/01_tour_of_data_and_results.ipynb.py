# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # A tour of the Tug of War data and results
#
# This notebook walks through the cleaned data and the main results of the
# replication of Lou, Polk and Skouras (2019). It only reads files the
# pipeline already produced (`doit`), and it shows **aggregates only**: the
# firm-level CRSP panel is licensed and is never printed here, because this
# notebook is published on the project website.
#
# **1. The decomposition.** For each stock-day,
# $r^{id}_s = P^{close}_s / P^{open}_s - 1$ and
# $r^{on}_s = (1 + r_s)/(1 + r^{id}_s) - 1$, so dividends and splits land in the
# overnight leg and $(1+r^{on})(1+r^{id}) = 1 + r$ exactly.

# %%
import sys
from pathlib import Path

import pandas as pd

for candidate in (Path.cwd() / "src", Path.cwd().parent / "src", Path.cwd()):
    if (candidate / "settings.py").exists():
        sys.path.insert(0, str(candidate))
        break
from return_decomposition import decompose_daily_returns  # noqa: E402
from settings import config  # noqa: E402

OUT = Path(config("OUTPUT_DIR")) / "results"
DATA = Path(config("DATA_DIR"))

# A worked example with made-up prices: a 2-for-1 split day. Yesterday's close
# was 100 (pre-split). Today the stock opens at 50.5 and closes at 51.0
# (post-split), so CRSP's split-adjusted return is 51 * 2 / 100 - 1 = 2%.
example = decompose_daily_returns(
    ret=pd.Series([0.02]), open_price=pd.Series([50.5]), close_price=pd.Series([51.0])
)
example

# %% [markdown]
# On a 2-for-1 split day the raw open looks like a 50% overnight crash. The
# CRSP return already includes the split factor, and the decomposition gives a
# small overnight return, as it should.
#
# ## 2. The cleaned monthly panel, in aggregate

# %%
panel = pd.read_parquet(
    DATA / "crsp_monthly_panel.parquet", columns=["month", "ret", "ret_on", "ret_id", "me"]
)
summary = (
    panel.groupby(panel["month"].dt.year)
    .agg(
        stocks=("ret", "size"),
        mean_ret=("ret", "mean"),
        mean_on=("ret_on", "mean"),
        mean_id=("ret_id", "mean"),
    )
    .rename_axis("year")
)
month_counts = panel["month"].drop_duplicates().dt.year.value_counts()
summary["stocks"] = summary["stocks"].div(month_counts)
summary.round(4)

# %% [markdown]
# ## 3. Data validation

# %%
pd.read_parquet(OUT / "validation_checks.parquet")[["check", "value", "threshold", "passed"]]

# %% [markdown]
# ## 4. Table 1: persistence and reversal (10-1 spreads)

# %%
t1 = pd.read_parquet(OUT / "table1_paper.parquet")
t1[t1.leg == "ls"].pivot_table(
    index=["panel", "component"], columns="model", values=["estimate", "tstat"]
).round(4)

# %% [markdown]
# ## 5. Figure 2: does it last for years?

# %%
f2 = pd.read_parquet(OUT / "figure2_paper.parquet")
f2.pivot(index="lag", columns="test", values="tstat").plot(
    figsize=(9, 4), title="t-statistics by lag"
)

# %% [markdown]
# ## 6. Table 2 and the factor library (extension)

# %%
t2 = pd.read_parquet(OUT / "table2_paper.parquet")
t2.pivot(index="strategy", columns="component", values="estimate").round(4)

# %%
lib = pd.read_parquet(OUT / "factor_library.parquet")
cum = lib.pivot_table(index="month", columns="strategy", values=["overnight", "intraday"])
shown = cum["overnight"].columns.intersection(["MOM", "IVOL"])
(1 + cum["overnight"][shown]).cumprod().plot(
    figsize=(9, 4), logy=True, title="Overnight legs, growth of $1"
)

# %% [markdown]
# ## 7. The monitor: which half of the day is each factor earning now?

# %%
pd.read_parquet(OUT / "ext_monitor.parquet")

# %% [markdown]
# ## 8. Replication scorecard (tolerances fixed in advance in `src/tolerances.py`)

# %%
pd.read_parquet(OUT / "replication_checks.parquet")


# %% [markdown]
# ## 9. What can TAQ establish?
#
# The historical comparison begins in the first covered full month. Count
# the covered months before comparing the half-hour profile with the paper.
# The separate regime profiles describe trading volume and do not identify
# the effect of commission changes.

# %%
coverage = pd.read_parquet(OUT / "volume_coverage_paper.parquet")
months = coverage.loc[coverage["sampled_days"].gt(0), "month"]
pd.Series(
    {
        "first observed month": months.min(),
        "last observed month": months.max(),
        "covered months": len(months),
        "requested months": len(coverage),
    }
)

# %%
pd.read_parquet(OUT / "taq_regimes.parquet").round(3)

# %% [markdown]
# ## 10. Did the factor forecast add information?
#
# The full and controls-only forecasting models use the same training months.
# Out-of-sample R² is positive when the full model makes smaller squared errors
# than a benchmark. The timing portfolio is a separate, gross-return test.

# %%
pd.read_parquet(OUT / "ext_oos.parquet")[
    ["strategy", "n_oos", "oos_r2", "oos_r2_vs_training_mean", "oos_r2_vs_controls", "cw_t"]
].round(3)

# %%
timing = pd.read_parquet(OUT / "ext_timing.parquet")
(1 + timing).cumprod().plot(figsize=(9, 4), title="Out-of-sample factor timing")

# %%
pd.read_parquet(OUT / "ext_timing_sharpe.parquet").round(2)
