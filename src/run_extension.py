"""Extension: overnight/intraday factor library, OOS TugOfWar test, regimes, monitor.

Scope is the README's Extension section, which records what was agreed with
the instructor and how it departs from context/pitch.md.

Usage: python src/run_extension.py

Outputs (``_output``):
  factor_library.csv / results/factor_library.parquet  monthly close/overnight/intraday
      long-short returns of every strategy, 1993..END_DATE (aggregated
      portfolio returns only; no firm-level data)
  results/ext_table5_insample.parquet   Table-5-style fit, paper window
  results/ext_oos.parquet               frozen-coefficient OOS test, post window
  results/ext_regime_alphas.parquet     CAPM alphas by regime and component
  results/ext_regime_shift.parquet      alpha shifts after Oct 2019 / in 2020-21
  results/ext_regime_tow.parquet        TugOfWar x post-Oct-2019 interaction
  results/ext_monitor.parquet           latest readings (ChartBook monitor)
  results/ext_joint_tests.parquet       joint Wald tests
  tables/ext_*.tex, figures/ext_*.png / .html
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from exhibit_common import (
    FIGURES_DIR,
    OUTPUT_DIR,
    RESULTS_DIR,
    WINDOWS,
    annualized_sharpe,
    ensure_dirs,
    in_window,
    load_monthly_factors,
)
from latex_tables import generic_latex
from plots import plot_lines, save_plotly_html
from settings import METHOD_PARAMS, config
from strategies import OVERNIGHT_STRATEGIES
from tugofwar import (
    PAPER_OVERNIGHT_SIGN,
    TABLE5_STRATEGIES,
    component_alpha_shift,
    fit_forecast,
    forecast_comparison,
    forecasting_frame,
    joint_test,
    monitor_snapshot,
    oos_evaluation,
    regime_alphas,
    regime_interaction,
)

LAGS = METHOD_PARAMS["NW_LAGS"]
HL = METHOD_PARAMS["EWMA_HALF_LIFE"]


def load_series() -> dict[str, pd.DataFrame]:
    """Strategy long-short series (full window) keyed by strategy name."""
    long = pd.read_parquet(RESULTS_DIR / "strategy_series.parquet")
    out = {
        k: g.set_index("month")[["ret", "ret_on", "ret_id"]].sort_index()
        for k, g in long.groupby("strategy")
    }
    t1 = RESULTS_DIR / "table1_series_full.parquet"
    if t1.exists():
        s = pd.read_parquet(t1)
        for panel, name in (("A", "ON_REV"), ("B", "ID_REV")):
            # Table 1 hedge portfolios as factors: 10-1 on last month's component
            out[name] = pd.DataFrame({c: s[f"{panel}_{c}_ls"] for c in ("ret", "ret_on", "ret_id")})
    return out


def build_factor_library(series: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Tidy long table: month, strategy, close, overnight, intraday, interaction."""
    frames = []
    for name, s in series.items():
        if name == "CRSP":
            continue
        f = s.rename(columns={"ret": "close", "ret_on": "overnight", "ret_id": "intraday"}).copy()
        f["interaction"] = f["close"] - f["overnight"] - f["intraday"]
        f.insert(0, "strategy", name)
        frames.append(f.rename_axis("month").reset_index())
    lib = pd.concat(frames, ignore_index=True).dropna(subset=["close"])
    start, end = WINDOWS["full"]
    return lib[(lib["month"] >= pd.Timestamp(start)) & (lib["month"] <= pd.Timestamp(end))]


def main(series: dict[str, pd.DataFrame] | None = None, out_dir: Path | None = None) -> None:
    """Run the same extension on the WRDS panel or a supplied factor library."""
    if out_dir is None:
        ensure_dirs()
    out_dir = OUTPUT_DIR if out_dir is None else out_dir
    results, tables, figures = (out_dir / name for name in ("results", "tables", "figures"))
    for directory in (results, tables, figures):
        directory.mkdir(parents=True, exist_ok=True)
    factors = load_monthly_factors()
    series = load_series() if series is None else series
    # drop strategies whose data are unavailable or degenerate (reported, not faked)
    usable = {k: v for k, v in series.items() if v["ret"].notna().sum() >= 60}
    for k in sorted(set(series) - set(usable)):
        print(f"extension: {k} skipped (fewer than 60 monthly returns)")
    series = usable
    market = series["CRSP"]["ret"]

    lib = build_factor_library(series)
    lib.to_parquet(results / "factor_library.parquet", index=False)
    lib.to_csv(out_dir / "factor_library.csv", index=False, float_format="%.6f")

    is_m = in_window(factors.index, "paper")
    oos_m = in_window(factors.index, "post")
    full_m = in_window(factors.index, "full")
    strategies = [s for s in TABLE5_STRATEGIES if s in series]

    ins, oos, fits_is, fits_post = [], [], [], []
    predictions = {}
    for name in strategies:
        frame = forecasting_frame(series[name], market, name in PAPER_OVERNIGHT_SIGN, HL)
        fit = fit_forecast(frame, is_m, LAGS)
        fits_is.append(fit)
        sd_tow = frame.reindex(is_m)["tow"].std()
        ins.append(
            {
                "strategy": name,
                "b_tow": fit.params["tow"],
                "t_tow": fit.tstat["tow"],
                "b_ewma_ret": fit.params["ewma_ret"],
                "t_ewma_ret": fit.tstat["ewma_ret"],
                "b_ewma_vol": fit.params["ewma_vol"],
                "t_ewma_vol": fit.tstat["ewma_vol"],
                "one_sd_effect": fit.params["tow"] * sd_tow,
                "nobs": fit.nobs,
            }
        )
        o = oos_evaluation(frame, fit, is_m, oos_m, LAGS)
        predictions[name] = forecast_comparison(frame, fit, is_m, oos_m, LAGS)
        fits_post.append(fit_forecast(frame, oos_m, LAGS, controls=[]))
        oos.append({"strategy": name, **o})
    ins, oos = pd.DataFrame(ins), pd.DataFrame(oos)
    timing = timing_portfolio(predictions)
    timing.to_csv(out_dir / "factor_timing.csv", index_label="month")
    timing.to_parquet(results / "ext_timing.parquet")
    plot_timing(timing, figures)
    sharpe = timing.apply(annualized_sharpe)
    timing_summary = pd.DataFrame(
        {
            "series": timing.columns,
            "months": len(timing),
            "mean monthly percent": timing.mean().to_numpy() * 100,
            "annualized Sharpe": sharpe.astype(object).where(sharpe.notna(), "n/a").to_numpy(),
        }
    )
    (tables / "ext_timing.tex").write_text(generic_latex(timing_summary))
    j_is = joint_test(fits_is, LAGS)
    j_post = joint_test(fits_post, LAGS)
    joint = pd.DataFrame(
        [
            {"sample": "in-sample (paper window)", "chi2": j_is[0], "p_value": j_is[1]},
            {
                "sample": "post-sample univariate",
                "chi2": j_post[0],
                "p_value": j_post[1],
            },
        ]
    )

    zc = pd.Timestamp(config("ZERO_COMMISSION_DATE"))
    rs, re_ = (
        pd.Timestamp(config("RETAIL_REGIME_START")),
        pd.Timestamp(config("RETAIL_REGIME_END")),
    )
    post_zc = pd.Series(full_m >= zc, index=full_m)
    retail = pd.Series((full_m >= rs) & (full_m <= re_), index=full_m)
    regimes = {
        "pre_zero_commission": full_m[full_m < zc],
        "post_zero_commission": full_m[full_m >= zc],
        "retail_2020_21": full_m[(full_m >= rs) & (full_m <= re_)],
    }
    ralpha, rshift, rtow = [], [], []
    for name, s in series.items():
        if name == "CRSP":
            continue
        a = regime_alphas(s, factors, regimes, LAGS)
        a.insert(0, "strategy", name)
        ralpha.append(a)
        for label, d in (("post_oct2019", post_zc), ("retail_2020_21", retail)):
            sh = component_alpha_shift(s, factors, full_m, d, LAGS)
            sh.insert(0, "regime", label)
            sh.insert(0, "strategy", name)
            rshift.append(sh)
        if name in strategies:
            frame = forecasting_frame(s, market, name in PAPER_OVERNIGHT_SIGN, HL)
            r = regime_interaction(frame, full_m, post_zc, LAGS)
            rtow.append(
                {
                    "strategy": name,
                    "b_tow": r.params["tow"],
                    "t_tow": r.tstat["tow"],
                    "b_tow_x_post": r.params["tow_x_d"],
                    "t_tow_x_post": r.tstat["tow_x_d"],
                    "nobs": r.nobs,
                }
            )
    ralpha, rshift, rtow = pd.concat(ralpha), pd.concat(rshift), pd.DataFrame(rtow)

    mon_series = {k: v.reindex(full_m) for k, v in series.items() if k != "CRSP"}
    monitor = monitor_snapshot(
        mon_series, HL, OVERNIGHT_STRATEGIES | {"ON_REV"}, factors=factors, lags=LAGS
    )

    for name, df in (
        ("ext_table5_insample", ins),
        ("ext_oos", oos),
        ("ext_joint_tests", joint),
        ("ext_regime_alphas", ralpha),
        ("ext_regime_shift", rshift),
        ("ext_regime_tow", rtow),
        ("ext_monitor", monitor),
    ):
        df.to_parquet(results / f"{name}.parquet", index=False)

    (tables / "ext_table5_insample.tex").write_text(
        generic_latex(
            ins[
                [
                    "strategy",
                    "b_tow",
                    "t_tow",
                    "b_ewma_ret",
                    "t_ewma_ret",
                    "one_sd_effect",
                    "nobs",
                ]
            ]
        )
    )
    (tables / "ext_oos.tex").write_text(generic_latex(oos))
    (tables / "ext_regime_tow.tex").write_text(generic_latex(rtow))
    sh = rshift[rshift.component != "close"].pivot_table(
        index="strategy", columns=["regime", "component"], values="t_shift"
    )
    sh.columns = [f"t {a} {b}" for a, b in sh.columns]
    (tables / "ext_regime_shift.tex").write_text(generic_latex(sh.reset_index(), "{:.2f}"))
    mon = monitor.copy()
    mon["as_of"] = mon["as_of"].dt.strftime("%Y-%m")
    (tables / "ext_monitor.tex").write_text(generic_latex(mon, "{:.4f}"))

    plot_rolling_components(mon_series, figure_dir=figures)
    plot_tow_history(series, market, figures)


def timing_portfolio(predictions: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Equal budgets per factor. Positive predicted excess over its mean goes long."""
    panel = pd.concat(predictions, names=["strategy", "month"])
    realized = panel["realized"].unstack("strategy")
    out = {"static": realized.mean(axis=1, skipna=False)}
    for model in ("full", "controls"):
        sign = np.sign(panel[model] - panel["mean"]).fillna(0).unstack("strategy")
        out[model] = (sign * realized).mean(axis=1, skipna=False)
    return pd.DataFrame(out).dropna()


def plot_timing(timing: pd.DataFrame, figure_dir: Path = FIGURES_DIR) -> None:
    """Show compounded wealth for the three paired gross-return series."""
    wealth = (1 + timing).cumprod()
    plot_lines(
        wealth,
        figure_dir / "ext_factor_timing.png",
        "Frozen factor-timing forecasts and static allocation",
        "Growth of one dollar",
        (1.0,),
    )

    def build():
        import plotly.graph_objects as go

        fig = go.Figure([go.Scatter(x=wealth.index, y=wealth[col], name=col) for col in wealth])
        fig.update_layout(yaxis_title="Growth of one dollar")
        return fig

    save_plotly_html(build, figure_dir / "ext_factor_timing.html")


def plot_rolling_components(
    series: dict[str, pd.DataFrame], window: int = 36, figure_dir: Path = FIGURES_DIR
) -> None:
    """Trailing mean overnight minus intraday return of every factor."""
    spread = pd.DataFrame(
        {
            k: (s["ret_on"] - s["ret_id"]).rolling(window, min_periods=24).mean()
            for k, s in series.items()
        }
    )
    plot_lines(
        spread * 100,
        figure_dir / "ext_rolling_on_minus_id.png",
        f"{window}-month mean overnight minus intraday return (pp/month)",
        "pp",
        (0.0,),
    )

    def build():
        import plotly.graph_objects as go

        fig = go.Figure()
        for c in spread.columns:
            fig.add_trace(go.Scatter(x=spread.index, y=spread[c] * 100, name=c, mode="lines"))
        fig.update_layout(yaxis_title="Overnight minus intraday, pp/month")
        return fig

    save_plotly_html(build, figure_dir / "ext_rolling_on_minus_id.html")


def plot_tow_history(
    series: dict[str, pd.DataFrame], market: pd.Series, figure_dir: Path = FIGURES_DIR
) -> None:
    """TugOfWar time series (standardized) for the Table 5 strategies."""
    tows = {}
    for name in TABLE5_STRATEGIES:
        if name in series:
            f = forecasting_frame(series[name], market, name in PAPER_OVERNIGHT_SIGN, HL)
            t = f["tow"]
            tows[name] = (t - t.mean()) / t.std()
    df = pd.DataFrame(tows)
    zc = pd.Timestamp(config("ZERO_COMMISSION_DATE"))
    plot_lines(
        df,
        figure_dir / "ext_tugofwar_history.png",
        "Standardized TugOfWar by strategy",
        "z-score",
        (0.0,),
    )

    def build():
        import plotly.graph_objects as go

        fig = go.Figure()
        for c in df.columns:
            fig.add_trace(go.Scatter(x=df.index, y=df[c], name=c, mode="lines"))
        fig.add_vline(x=zc, line_dash="dot")
        fig.update_layout(yaxis_title="TugOfWar (z-score)")
        return fig

    save_plotly_html(build, figure_dir / "ext_tugofwar_history.html")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
