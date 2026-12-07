"""Write every statistic quoted in the LaTeX report as a macro in _output/stats.tex.

The report text never contains a typed number: it uses macros such as
``\\TabOneAOvernightLsFfThreeEst``. A missing input produces the macro value
``n/a`` so the document still compiles and the gap is visible.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from exhibit_common import OUTPUT_DIR, RESULTS_DIR, fmt_pct
from settings import config

NA = "n/a"


def macro_name(*parts: str) -> str:
    """Build a letters-only LaTeX macro name from parts.

    >>> macro_name("TabOne", "A", "overnight", "ls", "ff3", "est")
    'TabOneAOvernightLsFfThreeEst'
    """
    words = {
        "0": "Zero",
        "1": "One",
        "2": "Two",
        "3": "Three",
        "4": "Four",
        "5": "Five",
        "6": "Six",
        "7": "Seven",
        "8": "Eight",
        "9": "Nine",
    }
    out = ""
    for p in parts:
        p = re.sub(r"\d", lambda m: words[m.group()], str(p))
        out += "".join(w[:1].upper() + w[1:] for w in re.split(r"[^A-Za-z]+", p) if w)
    return out


def num(x: float, digits: int = 2) -> str:
    """Plain number with LaTeX minus sign."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return NA
    s = f"{abs(x):.{digits}f}"
    return f"$-${s}" if x < 0 else s


def load(name: str) -> pd.DataFrame | None:
    """Load a results parquet if it exists."""
    p = RESULTS_DIR / f"{name}.parquet"
    return pd.read_parquet(p) if p.exists() else None


def table1_macros(m: dict) -> None:
    """Headline Table 1 cells for each window."""
    for w in ("paper", "full", "post"):
        r = load(f"table1_{w}")
        for panel in ("A", "B"):
            for comp in ("overnight", "intraday"):
                for model in ("excess", "ff3"):
                    key = ("TabOne", w, panel, comp, "ls", model)
                    if r is None:
                        m[macro_name(*key, "est")] = NA
                        m[macro_name(*key, "t")] = NA
                        continue
                    x = r[
                        (r.panel == panel)
                        & (r.component == comp)
                        & (r.leg == "ls")
                        & (r.model == model)
                    ]
                    m[macro_name(*key, "est")] = fmt_pct(x["estimate"].iloc[0]) if len(x) else NA
                    m[macro_name(*key, "t")] = num(x["tstat"].iloc[0]) if len(x) else NA


def figure2_macros(m: dict) -> None:
    """Share of lags with |t| > 1.96 for each test and window."""
    for w in ("paper", "full", "post"):
        t = load(f"figure2_{w}")
        for test in (
            "overnight->overnight",
            "overnight->intraday",
            "intraday->overnight",
            "intraday->intraday",
        ):
            name = macro_name("FigTwo", w, test, "sigshare")
            if t is None:
                m[name] = NA
                continue
            s = t[t.test == test]["tstat"]
            m[name] = f"{(s.abs() > 1.96).mean() * 100:.0f}\\%"
        m[macro_name("FigTwo", w, "ntstats")] = str(len(t)) if t is not None else NA


def table2_macros(m: dict) -> None:
    """Counts of strategies whose overnight/intraday split matches the paper."""
    import tolerances as tol

    for w in ("paper", "post"):
        r = load(f"table2_{w}")
        if r is None:
            m[macro_name("TabTwo", w, "signmatch")] = NA
            m[macro_name("TabTwo", w, "ncells")] = NA
            continue
        hits = n = 0
        for strat, comps in tol.TABLE2_PAPER.items():
            for comp, (p_est, p_t) in comps.items():
                x = r[(r.strategy == strat) & (r.component == comp)]
                if x.empty or abs(p_t) < 1.96:
                    continue
                n += 1
                hits += int(np.sign(x["estimate"].iloc[0]) == np.sign(p_est))
        m[macro_name("TabTwo", w, "signmatch")] = str(hits)
        m[macro_name("TabTwo", w, "ncells")] = str(n)
        for strat in ("MOM", "IVOL", "CRSP"):
            for comp in ("overnight", "intraday"):
                x = r[(r.strategy == strat) & (r.component == comp)]
                m[macro_name("TabTwo", w, strat, comp, "est")] = (
                    fmt_pct(x["estimate"].iloc[0]) if len(x) else NA
                )
                m[macro_name("TabTwo", w, strat, comp, "t")] = (
                    num(x["tstat"].iloc[0]) if len(x) else NA
                )


def volume_macros(m: dict) -> None:
    """First and last half-hour shares per window."""
    for w in ("paper", "full", "post"):
        v = load(f"volume_shares_{w}")
        coverage = load(f"volume_coverage_{w}")
        months = (
            coverage.loc[coverage["sampled_days"].gt(0), "month"]
            if coverage is not None
            else pd.Series(dtype="datetime64[ns]")
        )
        for key, value in (("from", months.min()), ("to", months.max())):
            m[macro_name("Vol", w, key)] = value.strftime("%B %Y") if pd.notna(value) else NA
        m[macro_name("Vol", w, "months")] = str(len(months))
        for b, label in ((0, "first"), (12, "last")):
            m[macro_name("Vol", w, label)] = (
                fmt_pct(v.set_index("bucket")["all"].loc[b]) if v is not None else NA
            )


def check_macros(m: dict) -> None:
    """Replication / validation pass counts and update verdicts."""
    rc = load("replication_checks")
    if rc is not None and len(rc):
        b = rc[rc.binding]
        m["RepPassed"], m["RepTotal"] = str(int(b.passed.sum())), str(len(b))
    else:
        m["RepPassed"] = m["RepTotal"] = NA
    vc = load("validation_checks")
    if vc is not None:
        m["ValPassed"], m["ValTotal"] = str(int(vc.passed.sum())), str(len(vc))
        for key, pat in (
            ("ValMktCorr", "VW market vs French Mkt, correlation"),
            ("ValOpenGap", "CRSP open vs TAQ"),
        ):
            x = vc[vc.check.str.startswith(pat)]
            m[key] = num(x["value"].iloc[0], 3) if len(x) else NA
    else:
        m["ValPassed"] = m["ValTotal"] = m["ValMktCorr"] = m["ValOpenGap"] = NA
    dl = load("delisting_coverage")
    m["DelistingReturns"] = f"{dl['delisting_returns_present'].sum():,}" if dl is not None else NA
    published = load("update_verdicts_publication")
    m["PublishedHeld"] = str(int(published["held_up"].sum())) if published is not None else NA
    m["PublishedTotal"] = str(len(published)) if published is not None else NA
    uv = load("update_verdicts")
    if uv is not None and len(uv):
        m["UpdHeld"], m["UpdTotal"] = str(int(uv.held_up.sum())), str(len(uv))
    else:
        m["UpdHeld"] = m["UpdTotal"] = NA


def extension_macros(m: dict) -> None:
    """Extension headline statistics."""
    ins, oos, joint, mon = (
        load(n) for n in ("ext_table5_insample", "ext_oos", "ext_joint_tests", "ext_monitor")
    )
    m["ExtInsPositive"] = str(int((ins.b_tow > 0).sum())) if ins is not None else NA
    m["ExtInsSig"] = str(int((ins.t_tow > 1.96).sum())) if ins is not None else NA
    m["ExtN"] = str(len(ins)) if ins is not None else NA
    m["ExtOosRsqMedian"] = f"{oos.oos_r2.median() * 100:.2f}\\%" if oos is not None else NA
    m["ExtOosPositiveRsq"] = str(int((oos.oos_r2 > 0).sum())) if oos is not None else NA
    m["ExtOosPositiveSlope"] = str(int((oos.oos_slope > 0).sum())) if oos is not None else NA
    if joint is not None:
        m["ExtJointPIns"] = num(joint.p_value.iloc[0], 3)
        m["ExtJointPPost"] = num(joint.p_value.iloc[1], 3)
    else:
        m["ExtJointPIns"] = m["ExtJointPPost"] = NA
    if mon is not None:
        m["ExtMonitorAsOf"] = pd.Timestamp(mon.as_of.max()).strftime("%B %Y")
        available = mon[mon.driver != "unavailable"]
        m["ExtMonitorFlipped"] = str(
            int((available.driver != available.paper_classification).sum())
        )
        m["ExtMonitorN"] = str(len(available))
    else:
        m["ExtMonitorAsOf"] = m["ExtMonitorFlipped"] = m["ExtMonitorN"] = NA
    m.update(
        extension_result_macros(
            oos, load("ext_timing"), load("ext_regime_tow"), load("ext_regime_shift")
        )
    )


def extension_result_macros(
    oos: pd.DataFrame | None,
    timing: pd.DataFrame | None,
    rtow: pd.DataFrame | None,
    rshift: pd.DataFrame | None,
) -> dict[str, str]:
    """Counts and Sharpe ratios quoted as takeaways in the extension captions.

    A missing input gives ``n/a`` for its macros, as elsewhere in this module.
    """
    m = {}
    m["ExtOosBeatControls"] = (
        str(int((oos.oos_r2_vs_controls > 0).sum())) if oos is not None else NA
    )
    for col, label in (("full", "Full"), ("controls", "Controls"), ("static", "Static")):
        if timing is not None and col in timing:
            r = timing[col]
            m[f"ExtTimingSharpe{label}"] = num(np.sqrt(12) * r.mean() / r.std())
        else:
            m[f"ExtTimingSharpe{label}"] = NA
    m["ExtTimingMonths"] = str(len(timing)) if timing is not None else NA
    if rtow is not None:
        m["ExtRegTowSig"] = str(int((rtow.t_tow_x_post.abs() > 1.96).sum()))
        m["ExtRegTowN"] = str(len(rtow))
    else:
        m["ExtRegTowSig"] = m["ExtRegTowN"] = NA
    if rshift is not None:
        post = rshift[(rshift.regime == "post_oct2019") & (rshift.component != "close")]
        m["ExtShiftPostSig"] = str(int((post.t_shift.abs() > 1.96).sum()))
        m["ExtShiftPostN"] = str(len(post))
    else:
        m["ExtShiftPostSig"] = m["ExtShiftPostN"] = NA
    return m


def months_inclusive(start: pd.Timestamp, end: pd.Timestamp) -> int:
    """Number of calendar months from ``start`` to ``end``, both included.

    >>> months_inclusive(pd.Timestamp("2019-10-01"), pd.Timestamp("2025-12-31"))
    75
    """
    return (end.year - start.year) * 12 + end.month - start.month + 1


def paper_macros(m: dict) -> None:
    """Paper reference values (from tolerances.py), so no number is typed in the report."""
    import tolerances as tol

    for panel in ("A", "B"):
        for comp in ("overnight", "intraday"):
            est, t = tol.TABLE1_PAPER[(panel, comp, "ls", "ff3")]
            m[macro_name("Paper", "TabOne", panel, comp, "est")] = fmt_pct(est)
            m[macro_name("Paper", "TabOne", panel, comp, "t")] = num(t)
    for strat in ("MOM", "IVOL", "CRSP"):
        for comp in ("overnight", "intraday"):
            est, t = tol.TABLE2_PAPER[strat][comp]
            m[macro_name("Paper", "TabTwo", strat, comp, "est")] = fmt_pct(est)
            m[macro_name("Paper", "TabTwo", strat, comp, "t")] = num(t)
    m["PaperFigOneFirst"] = fmt_pct(tol.FIG1_FIRST_BUCKET_PAPER)


def sentence_macros(m: dict) -> None:
    """Short generated sentences whose wording depends on the results."""
    if m.get("UpdHeld", NA) != NA:
        m["UpdateSentence"] = (
            f"{m['UpdHeld']} of {m['UpdTotal']} headline results keep the "
            f"paper's sign and remain significant at 5\\% in "
            f"{m['PostStart']}--{m['EndDate']}"
        )
    else:
        m["UpdateSentence"] = "The update has not been run yet"
    m["ExtOosSentence"] = oos_sentence(
        m.get("ExtOosPositiveRsq", NA), m.get("ExtOosBeatControls", NA), m.get("ExtN", NA)
    )


def oos_sentence(beat_mean: str, beat_controls: str, n: str) -> str:
    """Plain-language verdict on the frozen out-of-sample test.

    >>> oos_sentence("1", "2", "11")
    'The out-of-sample test is negative for most strategies: the frozen TugOfWar forecast beats the in-sample mean for 1 of 11 strategies and the controls-only forecast for 2 of 11'
    >>> oos_sentence("n/a", "n/a", "n/a")
    'The out-of-sample test has not been run yet'
    """
    if NA in (beat_mean, beat_controls, n):
        return "The out-of-sample test has not been run yet"
    k, total = int(beat_mean), int(n)
    if 2 * k < total:
        lead = "negative for most strategies"
    elif 2 * k == total:
        lead = "split evenly across strategies"
    else:
        lead = "positive for most strategies"
    return (
        f"The out-of-sample test is {lead}: the frozen TugOfWar forecast beats the "
        f"in-sample mean for {beat_mean} of {n} strategies and the controls-only "
        f"forecast for {beat_controls} of {n}"
    )


def main() -> None:
    """Collect macros and write stats.tex."""
    m = {
        "SampleStart": f"{config('START_DATE'):%B %Y}",
        "PaperEnd": f"{config('PAPER_END_DATE'):%B %Y}",
        "PostStart": f"{config('POST_START_DATE'):%B %Y}",
        "PublishedStart": f"{config('PUBLICATION_WINDOW_START_DATE'):%B %Y}",
        "EndDate": f"{config('END_DATE'):%B %Y}",
        "NWLags": str(config("NW_LAGS")),
        "MinPrice": f"\\${config('MIN_PRICE'):.0f}",
        "TaqDaysPerMonth": str(config("TAQ_DAYS_PER_MONTH")),
        "ZeroCommission": f"{config('ZERO_COMMISSION_DATE'):%B %Y}",
        "ZeroCommissionMonths": str(
            months_inclusive(
                pd.Timestamp(config("ZERO_COMMISSION_DATE")), pd.Timestamp(config("END_DATE"))
            )
        ),
        "TaqStart": f"{config('TAQ_START_DATE'):%B %Y}",
    }
    for fn in (
        paper_macros,
        table1_macros,
        figure2_macros,
        table2_macros,
        volume_macros,
        check_macros,
        extension_macros,
        sentence_macros,
    ):
        fn(m)
    lines = ["% Generated by src/generate_report_stats.py. Do not edit."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in sorted(m.items())]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "stats.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
