"""Trace extreme overnight/intraday stock-month returns back to their daily data.

When a monthly overnight or intraday return looks implausible, this script
finds the trading days that produced it and labels the likely cause:

* ``price_return_gap`` CRSP's return differs from the raw close-price change;
                     a distribution, adjustment or price discontinuity may explain it;
* ``ciz_delisting``    CRSP explicitly flags a delisting;
* ``open_missing``   no usable open, so the day's whole return is overnight;
* ``open_rejected``  CRSP reported an open outside the day's [low, high];
* ``big_gap``        a genuine overnight or intraday move above 20%.

Usage:
    python src/diagnose_decomposition.py                      # top extremes report
    python src/diagnose_decomposition.py --permno=14593 --month=2020-08

Output: _output/diagnostics/extreme_components.parquet and .md
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR")) / "diagnostics"
DATA_DIR = Path(config("DATA_DIR"))


def label_days(raw: pd.DataFrame, comp: pd.DataFrame) -> pd.DataFrame:
    """Join raw CRSP rows with cleaned components and label likely causes.

    >>> raw = pd.DataFrame({"permno": [1, 1], "date": pd.to_datetime(["2020-01-02", "2020-01-03"]),
    ...     "openprc": [10.0, 5.1], "closeprc": [10.0, 5.0], "low": [9.9, 4.9], "high": [10.1, 5.2]})
    >>> comp = pd.DataFrame({"permno": [1, 1], "date": raw["date"], "ret": [0.0, 0.0],
    ...     "ret_on": [0.0, -0.0196], "ret_id": [0.0, -0.0196], "open_missing": [False, False]})
    >>> label_days(raw, comp)["causes"].tolist()
    ['', 'price_return_gap']
    """
    d = raw.merge(comp, on=["permno", "date"], how="inner").sort_values(["permno", "date"])
    close = d["closeprc"].abs()
    raw_ret = close / d.groupby("permno")["closeprc"].shift(1).abs() - 1
    causes = pd.DataFrame(index=d.index)
    delist = d.get("is_delist", pd.Series(False, index=d.index)).fillna(False)
    causes["price_return_gap"] = raw_ret.notna() & ~delist & ((d["ret"] - raw_ret).abs() > 1e-4)
    causes["ciz_delisting"] = delist
    causes["open_missing"] = d["open_missing"].astype(bool)
    o, lo, hi = d["openprc"].abs(), d["low"].abs(), d["high"].abs()
    causes["open_rejected"] = o.notna() & lo.notna() & ((o < lo) | (o > hi))
    causes["big_gap"] = (d["ret_on"].abs() > 0.2) | (d["ret_id"].abs() > 0.2)
    d["causes"] = causes.apply(lambda r: ",".join(c for c in causes.columns if r[c]), axis=1)
    d["raw_close_ret"] = raw_ret
    return d


def trace(permno: int, month: str) -> pd.DataFrame:
    """Daily rows behind one stock-month, with cause labels."""
    from clean_crsp import load_components
    from pull_crsp import load_crsp_daily_year

    m = pd.Period(month, "M")
    cols = ["permno", "date", "openprc", "closeprc", "low", "high"]
    first = max(m - 1, pd.Period(config("PULL_START_DATE"), "M"))
    years = range(first.year, m.year + 1)
    comp_cols = ["permno", "date", "ret", "ret_on", "ret_id", "open_missing", "is_delist"]
    raw = pd.concat([load_crsp_daily_year(year, cols) for year in years], ignore_index=True)
    comp = pd.concat([load_components(year, comp_cols) for year in years], ignore_index=True)
    raw = raw[(raw["permno"] == permno) & raw["date"].dt.to_period("M").between(first, m)]
    comp = comp[(comp["permno"] == permno) & comp["date"].dt.to_period("M").between(first, m)]
    daily = label_days(raw, comp)
    return daily[daily["date"].dt.to_period("M").eq(m)]


def extremes_report(n: int = 25) -> pd.DataFrame:
    """Largest |overnight| and |intraday| stock-months among stocks priced >= $5."""
    from clean_crsp import load_monthly_panel

    p = load_monthly_panel()
    p = p[p["prc"] >= config("MIN_PRICE")]
    rows = []
    for col in ("ret_on", "ret_id"):
        top = p.reindex(p[col].abs().sort_values(ascending=False).index[:n])
        for _, r in top.iterrows():
            days = trace(int(r["permno"]), f"{r['month']:%Y-%m}")
            labels = sorted({c for s in days["causes"] for c in s.split(",") if c})
            rows.append(
                {
                    "component": col,
                    "permno": int(r["permno"]),
                    "month": r["month"],
                    "value": r[col],
                    "ret": r["ret"],
                    "n_days": len(days),
                    "causes": ",".join(labels) or "none flagged",
                }
            )
    return pd.DataFrame(rows)


def main(argv: list[str]) -> None:
    """CLI entry point."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    args = dict(a.lstrip("-").split("=", 1) for a in argv[1:] if "=" in a)
    if "permno" in args:
        out = trace(int(args["permno"]), args["month"])
        print(out.to_string())
        return
    rep = extremes_report()
    rep.to_parquet(OUTPUT_DIR / "extreme_components.parquet", index=False)
    summary = rep.groupby(["component", "causes"]).size().rename("stock_months").reset_index()
    md = [
        "# Extreme overnight/intraday stock-months and their daily causes",
        "",
        "```",
        summary.to_string(index=False),
        "```",
        "",
        "```",
        rep.to_string(index=False),
        "```",
    ]
    (OUTPUT_DIR / "extreme_components.md").write_text("\n".join(md))
    print("\n".join(md[:6]))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv)
