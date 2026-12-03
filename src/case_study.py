"""Case study: the tug of war during the 2019-2021 retail-participation shock.

The paper's mechanism is that individual investors trade at the open and
institutions during the day. Zero commissions (October 2019) and the 2020-21
retail boom motivate two descriptive comparisons in the post-paper sample.
This script shows, at DAILY frequency, how the overnight and intraday legs
behaved through that period:

1. Market: cumulative value-weighted overnight and intraday returns of all
   CRSP common stocks, CASE_STUDY_START..END_DATE, with the zero-commission
   date and the January 2021 episode marked.
2. Retail names: cumulative overnight and intraday returns of the committed
   CASE_STUDY_TICKERS (GameStop and AMC) over the episode window.

Output: results/case_study_daily.parquet, results/case_study_summary.parquet,
tables/case_study_summary.tex, figures/case_study.png and .html.
"""

from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd

from exhibit_common import FIGURES_DIR, RESULTS_DIR, TABLES_DIR, ensure_dirs
from latex_tables import generic_latex
from plots import plot_lines, save_plotly_html
from settings import config


def vw_daily_components(comp: pd.DataFrame) -> pd.DataFrame:
    """Value-weighted daily ret_on / ret_id using previous-day market caps.

    >>> c = pd.DataFrame({"permno": [1, 2, 1, 2],
    ...     "date": pd.to_datetime(["2020-01-02"] * 2 + ["2020-01-03"] * 2),
    ...     "ret_on": [0.0, 0.0, 0.01, 0.03], "ret_id": [0.0, 0.0, 0.0, 0.0],
    ...     "prc": [10.0, 10.0, 10.0, 10.0], "shrout": [3.0, 1.0, 3.0, 1.0]})
    >>> round(float(vw_daily_components(c)["ret_on"].iloc[-1]), 4)
    0.015
    """
    c = comp.sort_values(["permno", "date"]).copy()
    c["me"] = c["prc"] * c["shrout"]
    market_dates = pd.DatetimeIndex(c["date"].unique()).sort_values()
    prior = pd.Series(market_dates, index=market_dates).shift()
    securities = c.groupby("permno", sort=False)
    consecutive = securities["date"].shift().eq(c["date"].map(prior))
    c["w"] = securities["me"].shift().where(consecutive)
    c = c.loc[c["w"] > 0].dropna(subset=["ret_on", "ret_id"])
    out = {}
    for col in ("ret_on", "ret_id"):
        out[col] = (c[col] * c["w"]).groupby(c["date"]).sum() / c.groupby("date")["w"].sum()
    return pd.DataFrame(out)


def cumulate(df: pd.DataFrame) -> pd.DataFrame:
    """Add cumulative (compounded) overnight and intraday columns.

    >>> cumulate(pd.DataFrame({"ret_on": [0.1, 0.1], "ret_id": [0.0, -0.5]})).round(3).values.tolist()
    [[0.1, 0.0, 0.1, 0.0], [0.1, -0.5, 0.21, -0.5]]
    """
    out = df.copy()
    out["cum_on"] = np.expm1(np.log1p(df["ret_on"]).cumsum())
    out["cum_id"] = np.expm1(np.log1p(df["ret_id"]).cumsum())
    return out


def period_summary(daily: pd.DataFrame, periods: dict[str, tuple]) -> pd.DataFrame:
    """Compounded overnight and intraday returns of each series within each period."""
    rows = []
    for series, g in daily.groupby("series"):
        g = g.set_index("date").sort_index()
        for label, (a, b) in periods.items():
            x = g.loc[pd.Timestamp(a) : pd.Timestamp(b)]
            if x.empty:
                continue
            rows.append(
                {
                    "series": series,
                    "period": label,
                    "overnight": float(np.expm1(np.log1p(x["ret_on"]).sum())),
                    "intraday": float(np.expm1(np.log1p(x["ret_id"]).sum())),
                    "days": len(x),
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    """Build the case-study series, table and figure."""
    from clean_crsp import load_components
    from pull_crsp import load_crsp_daily_year

    ensure_dirs()
    start, end = pd.Timestamp(config("CASE_STUDY_START")), pd.Timestamp(config("END_DATE"))
    years = range(start.year, end.year + 1)
    cols = ["permno", "date", "ret_on", "ret_id", "prc", "shrout"]
    comp = pd.concat([load_components(y, cols) for y in years], ignore_index=True)
    prior = load_components(start.year - 1, cols)
    last_day = prior["date"].max()
    comp = pd.concat([prior[prior["date"].eq(last_day)], comp], ignore_index=True)
    comp = comp[comp["date"] <= end]

    frames = [cumulate(vw_daily_components(comp).loc[start:end]).assign(series="Market (VW)")]
    ep_a, ep_b = pd.Timestamp(config("EPISODE_START")), pd.Timestamp(config("EPISODE_END"))
    tick = pd.concat([load_crsp_daily_year(y, ["permno", "date", "ticker"]) for y in years])
    for t in config("CASE_STUDY_TICKERS"):
        permnos = tick.loc[
            (tick["ticker"] == t) & tick["date"].between(ep_a, ep_b), "permno"
        ].unique()
        if len(permnos) != 1:
            print(f"case study: ticker {t} maps to {len(permnos)} permnos in the episode; skipped")
            continue
        s = comp[(comp["permno"] == permnos[0]) & comp["date"].between(ep_a, ep_b)]
        s = s.set_index("date")[["ret_on", "ret_id"]].sort_index()
        frames.append(cumulate(s).assign(series=t))
    daily = pd.concat(frames).rename_axis("date").reset_index()
    daily.to_parquet(RESULTS_DIR / "case_study_daily.parquet", index=False)

    zc = pd.Timestamp(config("ZERO_COMMISSION_DATE"))
    periods = {
        "before zero commissions": (start, zc - timedelta(days=1)),
        "zero commissions to episode": (zc, ep_a - timedelta(days=1)),
        "Jan-Feb 2021 episode": (ep_a, ep_b),
        "after episode": (ep_b + timedelta(days=1), end),
    }
    summary = period_summary(daily, periods)
    summary.to_parquet(RESULTS_DIR / "case_study_summary.parquet", index=False)
    (TABLES_DIR / "case_study_summary.tex").write_text(generic_latex(summary, "{:.4f}"))

    mkt = daily[daily["series"] == "Market (VW)"].set_index("date")
    plot_lines(
        (mkt[["cum_on", "cum_id"]] * 100).rename(
            columns={"cum_on": "Overnight (cumulative %)", "cum_id": "Intraday (cumulative %)"}
        ),
        FIGURES_DIR / "case_study.png",
        "Market overnight vs intraday returns through the retail-participation shock",
        "%",
        (0.0,),
    )

    # The interactive chart uses market aggregates. Firm-day observations
    # remain in the local, license-restricted dataframe.
    def build():
        import plotly.graph_objects as go

        fig = go.Figure()
        for name, g in daily[daily["series"].eq("Market (VW)")].groupby("series"):
            fig.add_trace(go.Scatter(x=g["date"], y=g["cum_on"] * 100, name=f"{name} overnight"))
            fig.add_trace(
                go.Scatter(
                    x=g["date"], y=g["cum_id"] * 100, name=f"{name} intraday", line={"dash": "dot"}
                )
            )
        for d in (zc, ep_a):
            fig.add_vline(x=d, line_dash="dot")
        fig.update_layout(yaxis_title="Cumulative return (%)")
        return fig

    save_plotly_html(build, FIGURES_DIR / "case_study.html")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
