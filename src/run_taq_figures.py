"""Produce Figures 1 and 3 (TAQ dollar-volume shares) for one sample window.

Usage: python src/run_taq_figures.py --window=paper|full|post

Fig. 1 uses the whole window. Fig. 3 (small vs large trades) is produced for
the paper window only, over START_DATE..FIG3_END_DATE (1993-2000), because
the paper argues trade size stops identifying institutions after 2000.
Outputs: results/volume_shares_<w>.parquet, figures/figure1_<w>.png,
figures/figure3_paper.png, results/volume_shares_monthly_<w>.parquet.
"""

from __future__ import annotations

import sys

import pandas as pd

from exhibit_common import (
    FIGURES_DIR,
    RESULTS_DIR,
    TABLES_DIR,
    WINDOWS,
    ensure_dirs,
    window_from_argv,
)
from latex_tables import generic_latex
from plots import BUCKET_LABELS, plot_volume_shares, save_plotly_html
from pull_taq import load_taq_buckets
from settings import config
from volume_shares import average_shares, monthly_shares


def main(window: str) -> None:
    """Compute and save volume-share exhibits."""
    b = load_taq_buckets()
    start, end = WINDOWS[window]
    all_months = monthly_shares(b)
    m = all_months.loc[pd.Timestamp(start) : pd.Timestamp(end)]
    if m.empty:
        raise ValueError(f"No sampled TAQ trades in the {window} window")
    trading_dates = pd.to_datetime(b["date"].drop_duplicates())
    trading_dates = trading_dates[trading_dates.between(pd.Timestamp(start), pd.Timestamp(end))]
    wanted = pd.period_range(start, end, freq="M")
    observed = m.index.to_period("M")
    coverage = pd.DataFrame(
        {
            "month": wanted.to_timestamp("M"),
            "sampled_days": trading_dates.dt.to_period("M")
            .value_counts()
            .reindex(wanted, fill_value=0)
            .to_numpy(),
        }
    )
    coverage.to_parquet(RESULTS_DIR / f"volume_coverage_{window}.parquet", index=False)
    shares = pd.DataFrame({"bucket": range(13), "label": BUCKET_LABELS})
    shares["all"] = average_shares(b, start, end).to_numpy()
    title = f"Sampled dollar-volume shares, {m.index.min():%b %Y} to {m.index.max():%b %Y}"
    f3_end = pd.Timestamp(config("FIG3_END_DATE"))
    if window == "paper":
        f3_months = pd.period_range(start, f3_end, freq="M")
        f3_available = f3_months.isin(observed).all()
        status = (
            "The historical trade-size exhibit was generated from covered months."
            if f3_available
            else "Figure 3 is unavailable for the paper's January 1993--December 2000 sample. "
            "The authorized Daily TAQ files begin in September 2003."
        )
        (TABLES_DIR / "figure3_status.tex").write_text(status)
    if window == "paper" and f3_available:
        shares["small_9300"] = average_shares(b, start, f3_end, "small").to_numpy()
        shares["large_9300"] = average_shares(b, start, f3_end, "large").to_numpy()
        plot_volume_shares(
            shares,
            ["small_9300", "large_9300"],
            ["Small trades (< $5,000)", "Large trades (> $50,000)"],
            FIGURES_DIR / "figure3_paper.png",
            f"Small vs large trades, {start:%Y}-{f3_end:%Y} (sampled days)",
        )
    plot_volume_shares(
        shares, ["all"], ["Dollar volume"], FIGURES_DIR / f"figure1_{window}.png", title
    )
    shares.to_parquet(RESULTS_DIR / f"volume_shares_{window}.parquet", index=False)

    def build():
        import plotly.graph_objects as go

        cols = [c for c in ("all", "small_9300", "large_9300") if c in shares]
        fig = go.Figure([go.Bar(x=shares["label"], y=shares[c] * 100, name=c) for c in cols])
        fig.update_layout(yaxis_title="Share of dollar volume (%)", barmode="group", title=title)
        return fig

    save_plotly_html(build, FIGURES_DIR / f"figure1_{window}.html")
    m = m.copy()
    m.columns = [str(c) for c in m.columns]
    m.to_parquet(RESULTS_DIR / f"volume_shares_monthly_{window}.parquet")


def regime_volume() -> None:
    """Compare the opening and closing shares across prespecified periods."""
    b = load_taq_buckets()
    months = monthly_shares(b)
    change = pd.Timestamp(config("ZERO_COMMISSION_DATE"))
    retail_start = pd.Timestamp(config("RETAIL_REGIME_START"))
    retail_end = pd.Timestamp(config("RETAIL_REGIME_END"))
    periods = {
        "Before Oct 2019": months[months.index < change],
        "Oct 2019 onward": months[months.index >= change],
        "Retail episode 2020-21": months.loc[retail_start:retail_end],
    }
    shares = pd.DataFrame({"label": BUCKET_LABELS})
    summary = []
    for label, values in periods.items():
        if values.empty:
            raise ValueError(f"No TAQ observations for {label}")
        series = values.mean()
        shares[label] = series.to_numpy()
        summary.append(
            {
                "period": label,
                "first month": values.index.min().strftime("%Y-%m"),
                "last month": values.index.max().strftime("%Y-%m"),
                "months": len(values),
                "opening percent": series.iloc[0] * 100,
                "closing percent": series.iloc[-1] * 100,
            }
        )
    summary = pd.DataFrame(summary)
    summary.to_parquet(RESULTS_DIR / "taq_regimes.parquet", index=False)
    (TABLES_DIR / "taq_regimes.tex").write_text(generic_latex(summary))
    plot_volume_shares(
        shares,
        list(periods),
        list(periods),
        FIGURES_DIR / "figure1_regimes.png",
        "Average half-hour dollar-volume shares by regime",
    )

    def build():
        import plotly.graph_objects as go

        fig = go.Figure(
            [go.Bar(x=shares["label"], y=shares[label] * 100, name=label) for label in periods]
        )
        fig.update_layout(yaxis_title="Share of dollar volume (%)", barmode="group")
        return fig

    save_plotly_html(build, FIGURES_DIR / "figure1_regimes.html")
    modern_trade_size(b, change)


def modern_trade_size(buckets: pd.DataFrame, start: pd.Timestamp) -> None:
    """Show the two nominal trade-size classes on the covered modern sample."""
    end = pd.Timestamp(config("END_DATE"))
    curves = pd.DataFrame({"bucket": range(13), "label": BUCKET_LABELS})
    for size_class in ("small", "large"):
        sample = monthly_shares(buckets, size_class).loc[start:end]
        if sample.empty:
            raise ValueError(f"No modern TAQ data for the {size_class} size class")
        curves[size_class] = sample.mean().to_numpy()
    curves["from_month"] = start.to_period("M").to_timestamp("M")
    curves["to_month"] = end.to_period("M").to_timestamp("M")
    curves.to_parquet(RESULTS_DIR / "trade_size_modern.parquet", index=False)

    labels = {
        "small": f"Below ${config('TAQ_SMALL_TRADE_USD'):,.0f}",
        "large": f"Above ${config('TAQ_LARGE_TRADE_USD'):,.0f}",
    }
    title = f"Trade size and time of day, {start:%b %Y} to {end:%b %Y}"
    plot_volume_shares(
        curves, list(labels), list(labels.values()), FIGURES_DIR / "trade_size_modern.png", title
    )

    def build():
        import plotly.graph_objects as go

        fig = go.Figure(
            [
                go.Bar(x=curves["label"], y=curves[key] * 100, name=label)
                for key, label in labels.items()
            ]
        )
        fig.update_layout(
            yaxis_title="Share of class dollar volume (%)", barmode="group", title=title
        )
        return fig

    save_plotly_html(build, FIGURES_DIR / "trade_size_modern.html")


if __name__ == "__main__":
    ensure_dirs()
    if "--regimes" in sys.argv:
        regime_volume()
    else:
        main(window_from_argv(sys.argv))
