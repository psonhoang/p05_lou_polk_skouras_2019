"""Figure rendering (matplotlib PNG for LaTeX, optional plotly HTML for ChartBook).

Plotting functions take tidy DataFrames produced by the pipeline and never
compute statistics themselves.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

FIG2_STYLES = {
    "overnight->overnight": {"color": "#555555", "linestyle": ":", "marker": None},
    "overnight->intraday": {"color": "#1f4e9c", "linestyle": "--", "marker": "o", "markersize": 3},
    "intraday->overnight": {"color": "#c0262d", "linestyle": "--", "marker": "s", "markersize": 3},
    "intraday->intraday": {"color": "#d9822b", "linestyle": "--", "marker": None},
}
BUCKET_LABELS = [
    f"{(570 + 30 * i) // 60:02d}:{(570 + 30 * i) % 60:02d}" for i in range(13)
]  # 09:30..15:30


def save_plotly_html(fig_builder, path: Path) -> None:
    """Write a plotly HTML chart if plotly is installed (it is in requirements)."""
    try:
        import plotly.graph_objects as go  # noqa: F401
    except ImportError:
        path.write_text("<p>plotly not installed; see the PNG version.</p>")
        return
    fig_builder().write_html(path, include_plotlyjs="cdn")


def plot_figure2(t: pd.DataFrame, path_png: Path, title: str) -> None:
    """Four t-statistic curves across event months with +/-1.96 bands."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for test, style in FIG2_STYLES.items():
        s = t[t.test == test].sort_values("lag")
        ax.plot(s["lag"], s["tstat"], label=test.replace("->", r" $\rightarrow$ "), **style)
    for y in (1.96, -1.96):
        ax.axhline(y, color="grey", linewidth=1)
    ax.axhline(0, color="black", linewidth=0.5)
    ax.set_xlabel("Event month (lag between ranking and holding month)")
    ax.set_ylabel("t-statistic, 10-1 excess return")
    ax.set_title(title)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path_png, dpi=200)
    plt.close(fig)


def plot_figure2_html(t: pd.DataFrame, path: Path) -> None:
    """Interactive Fig. 2 for ChartBook."""

    def build():
        import plotly.graph_objects as go

        fig = go.Figure()
        for test in FIG2_STYLES:
            s = t[t.test == test].sort_values("lag")
            fig.add_trace(go.Scatter(x=s["lag"], y=s["tstat"], mode="lines+markers", name=test))
        for y in (1.96, -1.96):
            fig.add_hline(y=y, line_dash="dot", line_color="grey")
        fig.update_layout(xaxis_title="Event month", yaxis_title="t-statistic")
        return fig

    save_plotly_html(build, path)


def plot_volume_shares(
    shares: pd.DataFrame, cols: list[str], labels: list[str], path_png: Path, title: str
) -> None:
    """Bar chart of time-averaged dollar-volume shares across 13 windows."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    width = 0.8 / len(cols)
    colors = ["#c0262d", "#888888", "#1f4e9c"]
    for i, (c, lab) in enumerate(zip(cols, labels, strict=False)):
        ax.bar(
            [b + i * width for b in range(13)],
            shares[c] * 100,
            width=width,
            label=lab,
            color=colors[i % len(colors)],
        )
    ax.set_xticks([b + width * (len(cols) - 1) / 2 for b in range(13)])
    ax.set_xticklabels(BUCKET_LABELS, fontsize=7)
    ax.set_xlabel("Half-hour window (start time)")
    ax.set_ylabel("Fraction of total volume (%)")
    ax.set_title(title)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path_png, dpi=200)
    plt.close(fig)


def plot_lines(
    df: pd.DataFrame,
    path_png: Path,
    title: str,
    ylabel: str,
    hlines: tuple[float, ...] = (),
) -> None:
    """Generic multi-line time-series chart (validation and extension)."""
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for c in df.columns:
        ax.plot(df.index, df[c], label=str(c), linewidth=1.2)
    for y in hlines:
        ax.axhline(y, color="grey", linewidth=0.8, linestyle=":")
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path_png, dpi=200)
    plt.close(fig)
