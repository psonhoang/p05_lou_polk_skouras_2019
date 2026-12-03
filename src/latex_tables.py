"""Render exhibit results as LaTeX table bodies (booktabs), no hardcoded numbers.

Each function takes a long-format results DataFrame produced by the pipeline
and returns a LaTeX ``tabular`` string. Captions live in the report so that
they can reference generated statistics.
"""

from __future__ import annotations

import pandas as pd

from exhibit_common import bold_if_significant, fmt_pct, fmt_t

MODEL_LABELS = {"excess": "Excess", "capm": "CAPM", "ff3": "3-Factor"}
_LATEX_SPECIAL = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    ">": r"\textgreater{}",
    "<": r"\textless{}",
}


def latex_escape(text: str) -> str:
    r"""Escape LaTeX special characters in free text.

    >>> latex_escape("price >= $5 & 10_1")
    'price \\textgreater{}= \\$5 \\& 10\\_1'
    """
    return "".join(_LATEX_SPECIAL.get(ch, ch) for ch in str(text))


def table1_latex(res: pd.DataFrame, n: int = 10) -> str:
    """Two-panel Table 1 layout: rows = deciles 1, n, n-1; cols = comp x model."""
    lines = [
        r"\begin{tabular}{l" + "r" * 6 + "}",
        r"\toprule",
        r" & \multicolumn{3}{c}{Overnight} & \multicolumn{3}{c}{Intraday} \\",
        r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
        "Decile & "
        + " & ".join(MODEL_LABELS[m] for m in ("excess", "capm", "ff3")) * 1
        + " & "
        + " & ".join(MODEL_LABELS[m] for m in ("excess", "capm", "ff3"))
        + r" \\",
    ]
    for panel, title in (
        ("A", "Panel A: sorted on one-month overnight returns"),
        ("B", "Panel B: sorted on one-month intraday returns"),
    ):
        lines += [r"\midrule", rf"\multicolumn{{7}}{{l}}{{\textit{{{title}}}}} \\"]
        for leg, label in (("1", "1"), (str(n), str(n)), ("ls", f"{n}--1")):
            est, ts = [], []
            for comp in ("overnight", "intraday"):
                for model in ("excess", "capm", "ff3"):
                    r = res[
                        (res.panel == panel)
                        & (res.component == comp)
                        & (res.leg == leg)
                        & (res.model == model)
                    ]
                    e, t = (
                        (r["estimate"].iloc[0], r["tstat"].iloc[0])
                        if len(r)
                        else (float("nan"),) * 2
                    )
                    est.append(bold_if_significant(fmt_pct(e), t))
                    ts.append(fmt_t(t))
            lines.append(f"{label} & " + " & ".join(est) + r" \\")
            lines.append(" & " + " & ".join(ts) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines)


def table2_latex(res: pd.DataFrame, order: list[str]) -> str:
    """Table 2 layout in two blocks of strategies, overnight and intraday columns."""
    half = (len(order) + 1) // 2
    left, right = order[:half], order[half:]
    lines = [
        r"\begin{tabular}{lrrlrr}",
        r"\toprule",
        r" & Overnight & Intraday & & Overnight & Intraday \\",
        r"\midrule",
    ]

    def cells(name):
        if name is None:
            return ["", "", ""], ["", "", ""]
        r = res[res.strategy == name]
        out_e, out_t = [latex_escape(name)], [""]
        for comp in ("overnight", "intraday"):
            rr = r[r.component == comp]
            e, t = (rr["estimate"].iloc[0], rr["tstat"].iloc[0]) if len(rr) else (float("nan"),) * 2
            out_e.append(bold_if_significant(fmt_pct(e), t))
            out_t.append(fmt_t(t))
        return out_e, out_t

    for i in range(half):
        le, lt = cells(left[i])
        re_, rt = cells(right[i] if i < len(right) else None)
        lines.append(" & ".join(le + re_) + r" \\")
        lines.append(" & ".join(lt + rt) + r" \\[2pt]")
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines)


def generic_latex(df: pd.DataFrame, float_fmt: str = "{:.3f}") -> str:
    """Plain booktabs tabular from a small DataFrame (validation, extension)."""
    cols = list(df.columns)
    lines = [
        r"\begin{tabular}{" + "l" * 1 + "r" * (len(cols) - 1) + "}",
        r"\toprule",
        " & ".join(latex_escape(c) for c in cols) + r" \\",
        r"\midrule",
    ]
    for _, row in df.iterrows():
        vals = []
        for v in row:
            if isinstance(v, float):
                vals.append("--" if pd.isna(v) else float_fmt.format(v))
            else:
                vals.append(latex_escape(v))
        lines.append(" & ".join(vals) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines)
