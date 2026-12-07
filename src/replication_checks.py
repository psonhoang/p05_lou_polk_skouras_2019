"""Compare pipeline results with the paper using the committed tolerances.

Produces ``results/replication_checks.parquet`` (one row per comparison) and
``results/update_verdicts.parquet`` (did each headline result hold up in the
post-2013 sample?). Both feed the empirical tests and the report.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import tolerances as tol
from exhibit_common import RESULTS_DIR, TABLES_DIR, ensure_dirs, load_monthly_factors
from latex_tables import generic_latex
from persistence import summarize_portfolios
from settings import METHOD_PARAMS, config
from strategies import table2


def table1_cell_ok(est: float, tstat: float, p_est: float, p_t: float, leg: str) -> bool:
    """Apply the original Table 1 criteria to a single published cell."""
    if not np.isfinite([est, tstat]).all():
        return False
    if leg != "ls":
        return bool(np.sign(est) == np.sign(p_est) or abs(p_t) < 1.96)
    return bool(
        np.sign(est) == np.sign(p_est)
        and abs(tstat) > tol.TABLE1_MIN_ABS_T
        and abs(est - p_est) / abs(p_est) <= tol.TABLE1_LS_REL_TOL
    )


def table2_cell_ok(est: float, p_est: float, p_t: float) -> bool:
    """Apply the original Table 2 significance and two-standard-error rule."""
    if not np.isfinite(est):
        return False
    side = abs(p_t) < 1.96 or np.sign(est) == np.sign(p_est)
    return bool(side and abs(est - p_est) <= tol.TABLE2_SE_BAND * abs(p_est / p_t))


def dominant_leg(overnight: float, intraday: float) -> str | None:
    """Return the larger premium's leg, "tie" for equality, or None if unknown.

    >>> dominant_leg(0.0098, -0.0002), dominant_leg(-0.0010, 0.0048), dominant_leg(np.nan, 0.01)
    ('overnight', 'intraday', None)
    """
    if not np.isfinite([overnight, intraday]).all():
        return None
    if overnight == intraday:
        return "tie"
    return "overnight" if overnight > intraday else "intraday"


def table1_checks(res: pd.DataFrame) -> list[dict]:
    """10-1 cells: same sign, |t| > 2, estimate within 50% of the paper."""
    rows = []
    for (panel, comp, leg, model), (p_est, p_t) in tol.TABLE1_PAPER.items():
        r = res[
            (res.panel == panel) & (res.component == comp) & (res.leg == leg) & (res.model == model)
        ]
        est, t = r[["estimate", "tstat"]].iloc[0] if len(r) == 1 else (np.nan, np.nan)
        ok = table1_cell_ok(est, t, p_est, p_t, leg)
        crit = "sign, |t|>2, within 50%" if leg == "ls" else "sign (informational)"
        rows.append(
            {
                "exhibit": "Table 1",
                "item": f"{panel} {comp} {leg} {model}",
                "ours": est,
                "ours_t": t,
                "paper": p_est,
                "paper_t": p_t,
                "criterion": crit,
                "passed": bool(ok),
                "binding": leg == "ls",
            }
        )
    return rows


def figure2_checks(t: pd.DataFrame) -> list[dict]:
    """Share of lags whose t-statistic has the paper's sign."""
    rows = []
    for test, sign in tol.FIG2_SIGNS.items():
        rows_in_curve = t[t.test == test].set_index("lag")
        expected = range(1, 61)
        complete = rows_in_curve.index.is_unique and set(rows_in_curve.index) == set(expected)
        s = rows_in_curve["tstat"] if complete else pd.Series(dtype=float)
        share = float((np.sign(s) == sign).sum() / len(expected))
        rows.append(
            {
                "exhibit": "Figure 2",
                "item": test,
                "ours": share,
                "ours_t": np.nan,
                "paper": 1.0,
                "paper_t": np.nan,
                "criterion": ">= 90% of lags with paper sign",
                "passed": share >= tol.FIG2_MIN_SIGN_SHARE,
                "binding": True,
            }
        )
    return rows


def table2_checks(res: pd.DataFrame) -> list[dict]:
    """Same side (where paper significant) and within 2 paper standard errors."""
    rows = []
    for strat, comps in tol.TABLE2_PAPER.items():
        for comp, (p_est, p_t) in comps.items():
            r = res[(res.strategy == strat) & (res.component == comp)]
            if r.empty:
                rows.append(
                    {
                        "exhibit": "Table 2",
                        "item": f"{strat} {comp}",
                        "ours": np.nan,
                        "ours_t": np.nan,
                        "paper": p_est,
                        "paper_t": p_t,
                        "criterion": "not computed (data unavailable)",
                        "passed": False,
                        "binding": True,
                    }
                )
                continue
            est, t = r["estimate"].iloc[0], r["tstat"].iloc[0]
            rows.append(
                {
                    "exhibit": "Table 2",
                    "item": f"{strat} {comp}",
                    "ours": est,
                    "ours_t": t,
                    "paper": p_est,
                    "paper_t": p_t,
                    "criterion": "same side, within 2 SE",
                    "passed": table2_cell_ok(est, p_est, p_t),
                    "binding": True,
                }
            )
    return rows + table2_dominant_checks(res)


def table2_dominant_checks(res: pd.DataFrame) -> list[dict]:
    """Each strategy's larger CAPM-alpha leg matches the paper's (pitch.md, spec T2).

    ``ours`` and ``paper`` hold intraday minus overnight alpha, so a positive
    value means the intraday leg dominates. The CRSP row is the market, not a
    strategy, and is excluded.
    """
    rows = []
    for strat, comps in tol.TABLE2_PAPER.items():
        if strat == "CRSP":
            continue
        paper_on, paper_id = comps["overnight"][0], comps["intraday"][0]
        est = {
            comp: res.loc[(res.strategy == strat) & (res.component == comp), "estimate"]
            for comp in ("overnight", "intraday")
        }
        on, idr = (float(e.iloc[0]) if len(e) == 1 else np.nan for e in est.values())
        ours, paper = dominant_leg(on, idr), dominant_leg(paper_on, paper_id)
        criterion = f"{paper} leg dominates"
        if ours == "tie":
            criterion += " (our alphas tie)"
        rows.append(
            {
                "exhibit": "Table 2",
                "item": f"{strat} dominant leg",
                "ours": idr - on,
                "ours_t": np.nan,
                "paper": paper_id - paper_on,
                "paper_t": np.nan,
                "criterion": criterion,
                "passed": ours == paper,
                "binding": True,
            }
        )
    return rows


def volume_checks(shares: pd.DataFrame, covered: bool = True) -> list[dict]:
    """Fig. 1 first-bucket level and U-shape; Fig. 3 open/close ordering."""
    a = shares.set_index("bucket")["all"]
    mid = a.loc[list(tol.FIG1_MIDDAY_BUCKETS)].max()
    rows = [
        {
            "exhibit": "Figure 1",
            "item": "first half-hour share",
            "ours": a.loc[0],
            "ours_t": np.nan,
            "paper": tol.FIG1_FIRST_BUCKET_PAPER,
            "paper_t": np.nan,
            "criterion": "within 2pp" if covered else "partial window; comparison only",
            "passed": abs(a.loc[0] - tol.FIG1_FIRST_BUCKET_PAPER) <= tol.FIG1_FIRST_BUCKET_TOL,
            "binding": covered,
        },
        {
            "exhibit": "Figure 1",
            "item": "U-shape",
            "ours": min(a.loc[0], a.loc[12]) - mid,
            "ours_t": np.nan,
            "paper": np.nan,
            "paper_t": np.nan,
            "criterion": "first and last windows exceed every midday window",
            "passed": a.loc[0] > mid and a.loc[12] > mid,
            "binding": True,
        },
    ]
    rows.append(
        {
            "exhibit": "Figure 1",
            "item": "complete original sample",
            "ours": float(covered),
            "ours_t": np.nan,
            "paper": 1.0,
            "paper_t": np.nan,
            "criterion": "every original month has sampled trades",
            "passed": covered,
            "binding": True,
        }
    )
    if "small_9300" not in shares:
        rows.append(
            {
                "exhibit": "Figure 3",
                "item": "1993-2000 trade-size coverage",
                "ours": np.nan,
                "ours_t": np.nan,
                "paper": np.nan,
                "paper_t": np.nan,
                "criterion": "historical TAQ required",
                "passed": False,
                "binding": True,
            }
        )
    else:
        s, lg = (
            shares.set_index("bucket")["small_9300"],
            shares.set_index("bucket")["large_9300"],
        )
        rows.append(
            {
                "exhibit": "Figure 3",
                "item": "small trades skew to open, large to close",
                "ours": (s.loc[0] - lg.loc[0]) + (lg.loc[12] - s.loc[12]),
                "ours_t": np.nan,
                "paper": np.nan,
                "paper_t": np.nan,
                "criterion": "small > large at 9:30 and large > small at 15:30",
                "passed": bool(s.loc[0] > lg.loc[0] and lg.loc[12] > s.loc[12]),
                "binding": True,
            }
        )
    return rows


def update_verdicts(t1: pd.DataFrame, t2: pd.DataFrame) -> pd.DataFrame:
    """Compare the selected Table 1 and Table 2 estimates with the original paper."""
    rows = []
    if not t1.empty:
        r = t1
        for panel, comp in (
            ("A", "overnight"),
            ("A", "intraday"),
            ("B", "overnight"),
            ("B", "intraday"),
        ):
            x = r[
                (r.panel == panel) & (r.component == comp) & (r.leg == "ls") & (r.model == "ff3")
            ].iloc[0]
            p_est, _ = tol.TABLE1_PAPER[(panel, comp, "ls", "ff3")]
            rows.append(
                {
                    "result": f"Table 1 {panel} {comp} 10-1 FF3",
                    "post_estimate": x["estimate"],
                    "post_t": x["tstat"],
                    "paper_estimate": p_est,
                    "held_up": bool(
                        np.sign(x["estimate"]) == np.sign(p_est) and abs(x["tstat"]) > 1.96
                    ),
                }
            )
    if not t2.empty:
        r = t2
        for strat, comps in tol.TABLE2_PAPER.items():
            for comp, (p_est, p_t) in comps.items():
                x = r[(r.strategy == strat) & (r.component == comp)]
                if x.empty or abs(p_t) < 1.96:
                    continue
                rows.append(
                    {
                        "result": f"Table 2 {strat} {comp}",
                        "post_estimate": x["estimate"].iloc[0],
                        "post_t": x["tstat"].iloc[0],
                        "paper_estimate": p_est,
                        "held_up": bool(
                            np.sign(x["estimate"].iloc[0]) == np.sign(p_est)
                            and abs(x["tstat"].iloc[0]) > 1.96
                        ),
                    }
                )
    return pd.DataFrame(rows)


def publication_window() -> pd.DataFrame:
    """Repeat the headline comparisons beginning with the October 2019 journal issue."""
    factors = load_monthly_factors()
    start = pd.Timestamp(config("PUBLICATION_WINDOW_START_DATE"))
    end = pd.Timestamp(config("END_DATE"))
    months = factors.loc[start:end].index
    series = pd.read_parquet(RESULTS_DIR / "table1_series_full.parquet")
    t1 = []
    for panel in ("A", "B"):
        ports = series.filter(regex=f"^{panel}_").rename(columns=lambda c: c[2:])
        estimates = summarize_portfolios(ports, factors, months, METHOD_PARAMS)
        t1.append(estimates.assign(panel=panel))
    source = pd.read_parquet(RESULTS_DIR / "strategy_series.parquet")
    strategies = {name: g.set_index("month") for name, g in source.groupby("strategy")}
    t2 = table2(strategies, factors, months, METHOD_PARAMS)
    return update_verdicts(pd.concat(t1, ignore_index=True), t2)


def main() -> None:
    """Assemble all replication checks that have inputs available."""
    ensure_dirs()
    rows = []
    loaders = [
        ("table1_paper.parquet", table1_checks),
        ("figure2_paper.parquet", figure2_checks),
        ("table2_paper.parquet", table2_checks),
    ]
    for fname, fn in loaders:
        path = RESULTS_DIR / fname
        if path.exists():
            rows += fn(pd.read_parquet(path))
    coverage_file = RESULTS_DIR / "volume_coverage_paper.parquet"
    if coverage_file.exists():
        coverage = pd.read_parquet(coverage_file)
        volume = pd.read_parquet(RESULTS_DIR / "volume_shares_paper.parquet")
        rows += volume_checks(volume, bool(coverage["sampled_days"].gt(0).all()))
    checks = pd.DataFrame(rows)
    checks["diagnostic_note"] = checks["item"].map(tol.KNOWN_DEVIATIONS).fillna("")
    misses = checks[checks["binding"] & ~checks["passed"]].copy()
    misses.to_parquet(RESULTS_DIR / "replication_misses.parquet", index=False)
    detail = misses[["exhibit", "item", "criterion", "diagnostic_note"]].copy()
    detail["diagnostic_note"] = detail["diagnostic_note"].replace(
        "", "See coverage and method notes."
    )
    (TABLES_DIR / "replication_misses.tex").write_text(generic_latex(detail))
    checks.to_parquet(RESULTS_DIR / "replication_checks.parquet", index=False)
    v = update_verdicts(
        pd.read_parquet(RESULTS_DIR / "table1_post.parquet"),
        pd.read_parquet(RESULTS_DIR / "table2_post.parquet"),
    )
    v.to_parquet(RESULTS_DIR / "update_verdicts.parquet", index=False)
    published = publication_window()
    published.to_parquet(RESULTS_DIR / "update_verdicts_publication.parquet", index=False)
    summary = (
        checks[checks.binding]
        .groupby("exhibit")["passed"]
        .agg(["sum", "count"])
        .rename(columns={"sum": "passed", "count": "checks"})
        .reset_index()
    )
    (TABLES_DIR / "replication_summary.tex").write_text(generic_latex(summary))
    if not v.empty:
        (TABLES_DIR / "update_verdicts.tex").write_text(
            generic_latex(v.assign(held_up=v["held_up"].map({True: "yes", False: "no"})), "{:.4f}")
        )


if __name__ == "__main__":
    main()
