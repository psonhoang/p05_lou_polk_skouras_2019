"""Data validation: check the DATA against identities and independent sources.

Each check returns a row (check, value, threshold, passed, interpretation).
Tolerances come from ``tolerances.py`` and were fixed before results were
seen. Outputs:
  results/validation_checks.parquet  one row per check (also tested by
                                     tests/test_empirical.py)
  results/validation_by_year.parquet coverage and filter counts by year
  tables/validation_checks.tex, tables/validation_by_year.tex
  figures/validation_coverage.png    coverage / filter / reconciliation by year
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import tolerances as tol
from exhibit_common import (
    DATA_DIR,
    FIGURES_DIR,
    RESULTS_DIR,
    TABLES_DIR,
    WINDOWS,
    ensure_dirs,
    load_monthly_factors,
)
from latex_tables import generic_latex
from portfolios import (
    apply_microcap_filters,
    build_formation_panel,
    long_short,
    sort_and_form,
)
from return_decomposition import identity_error
from settings import METHOD_PARAMS


def row(
    check: str, value: float, threshold: str, passed: bool, note: str, binding: bool = True
) -> dict:
    """One validation result row.

    Diagnostic rows (``binding=False``) are reported but do not count toward
    the pass rate and are not asserted by the empirical tests.
    """
    return {
        "check": check,
        "value": float(value),
        "threshold": threshold,
        "passed": bool(passed),
        "binding": bool(binding),
        "interpretation": note,
    }


def check_identity(panel: pd.DataFrame) -> dict:
    """(1+on)(1+id) = 1+ret for every stock-month."""
    err = identity_error(panel["ret"], panel["ret_on"], panel["ret_id"]).max()
    return row(
        "Decomposition identity, max abs error",
        err,
        f"< {tol.VAL_IDENTITY_MAX_ERR:g}",
        err < tol.VAL_IDENTITY_MAX_ERR,
        "Components multiply back to the CRSP return; nothing is lost in the split.",
    )


def check_monthly_reconciliation(
    panel: pd.DataFrame, crsp_m: pd.DataFrame
) -> tuple[dict, pd.Series]:
    """Compounded daily returns vs CRSP's own monthly returns."""
    m = crsp_m.assign(month=crsp_m["date"].dt.to_period("M").dt.to_timestamp("M"))
    j = (
        panel[["permno", "month", "ret"]]
        .merge(m[["permno", "month", "mthret"]], on=["permno", "month"], how="inner")
        .dropna()
    )
    ok = (j["ret"] - j["mthret"]).abs() < tol.VAL_MONTHLY_RECON_TOL
    share = ok.mean()
    by_year = ok.groupby(j["month"].dt.year).mean()
    return row(
        "Daily compounding vs CRSP monthly return, share within 1bp",
        share,
        f">= {tol.VAL_MONTHLY_RECON_SHARE}",
        share >= tol.VAL_MONTHLY_RECON_SHARE,
        f"Compared {len(j):,} matched security-months with nonmissing returns.",
    ), by_year


def check_market(panel: pd.DataFrame, factors: pd.DataFrame, months: pd.Index) -> list[dict]:
    """Our VW CRSP market (close-to-close) vs Ken French's Mkt."""
    from portfolios import market_value_weighted

    ours = market_value_weighted(panel)["ret"].reindex(months)
    french = (factors["mkt_rf"] + factors["rf"]).reindex(months)
    d = pd.concat([ours, french], axis=1).dropna()
    corr = d.corr().iloc[0, 1]
    mae = (d.iloc[:, 0] - d.iloc[:, 1]).abs().mean()
    return [
        row(
            "VW market vs French Mkt, correlation",
            corr,
            f">= {tol.VAL_MKT_CORR_MIN}",
            corr >= tol.VAL_MKT_CORR_MIN,
            "Universe, weights and returns reproduce the standard market.",
        ),
        row(
            "VW market vs French Mkt, mean abs diff",
            mae,
            f"<= {tol.VAL_MKT_MAE_MAX}",
            mae <= tol.VAL_MKT_MAE_MAX,
            "Small level differences reflect universe/timing conventions.",
        ),
    ]


def _french_spread(df: pd.DataFrame, lo_names: list[str], hi_names: list[str]) -> pd.Series:
    """High-minus-low decile spread from a French decile file."""
    lo = next(c for c in lo_names if c in df.columns)
    hi = next(c for c in hi_names if c in df.columns)
    return df[hi] - df[lo]


def check_deciles(chars: pd.DataFrame, months: pd.Index) -> list[dict]:
    """Compare unfiltered size, value, and momentum spreads with French deciles."""
    from pull_fama_french import load_french

    out = []
    specs = [
        ("me", "me_deciles", ["Lo 10"], ["Hi 10"], "Size"),
        ("bm", "bm_deciles", ["Lo 10"], ["Hi 10"], "Book-to-market"),
        (
            "mom",
            "mom_deciles",
            ["Lo PRIOR", "Lo 10"],
            ["Hi PRIOR", "Hi 10"],
            "Momentum",
        ),
    ]
    for sig, fname, lo, hi, label in specs:
        rets, _ = sort_and_form(chars, sig, apply_filters=False)
        ours = long_short(rets, 10, 1)["ret"].reindex(months)
        theirs = _french_spread(load_french(fname), lo, hi).reindex(months)
        corr = pd.concat([ours, theirs], axis=1).dropna().corr().iloc[0, 1]
        passed = corr >= tol.VAL_DECILE_CORR_MIN
        out.append(
            row(
                f"{label} 10-1 vs French deciles, correlation",
                corr,
                f">= {tol.VAL_DECILE_CORR_MIN}",
                passed,
                "Agreement supports the portfolio construction."
                if passed
                else "The spread falls short of the independent benchmark. Check universe and signal conventions.",
            )
        )
    return out


def coverage_by_year(log: pd.DataFrame) -> pd.DataFrame:
    """Share of stock-days (price >= $5) with a usable open, by year."""
    y = log.copy()
    y["open_coverage"] = 1 - y["open_missing_price_ge5"] / y["stock_days_price_ge5"]
    y["open_rejected_share"] = y["open_rejected_range"] / y["stock_days"]
    return y[["year", "stock_days", "open_coverage", "open_rejected_share"]]


def filter_counts_by_year(panel: pd.DataFrame) -> pd.DataFrame:
    """Stock-months and market cap kept by the price and NYSE-quintile screens."""
    p = build_formation_panel(panel, [], signal_lag=1).dropna(subset=["prc_f", "me_f"])
    kept = apply_microcap_filters(
        p, METHOD_PARAMS["MIN_PRICE"], METHOD_PARAMS["NYSE_SIZE_CUTOFF_PCT"]
    )
    price_ok = p[p["prc_f"] >= METHOD_PARAMS["MIN_PRICE"]]
    yr = p["month"].dt.year
    out = pd.DataFrame(
        {
            "stock_months": p.groupby(yr).size(),
            "after_price": price_ok.groupby(price_ok["month"].dt.year).size(),
            "after_both": kept.groupby(kept["month"].dt.year).size(),
            "me_total": p.groupby(yr)["me_f"].sum(),
            "me_kept": kept.groupby(kept["month"].dt.year)["me_f"].sum(),
        }
    )
    out["keep_share"] = out["after_both"] / out["stock_months"]
    out["me_keep_share"] = out["me_kept"] / out["me_total"]
    return out.drop(columns=["me_total", "me_kept"]).rename_axis("year").reset_index()


def valid_open_pairs(joined: pd.DataFrame) -> pd.Series:
    """Rows with positive, finite prices from both datasets."""
    crsp_open = joined["openprc"]
    taq_open = joined.get("first_price", pd.Series(np.nan, index=joined.index))
    return crsp_open.gt(0) & taq_open.gt(0) & np.isfinite(crsp_open) & np.isfinite(taq_open)


def open_gaps(j: pd.DataFrame) -> tuple[float, float]:
    """Median |log gap| of the CRSP open vs the TAQ opening print and vs the VWAP open.

    The first eligible regular-session print is the binding benchmark (pitch.md,
    spec V1). The 9:30-10:00 VWAP gap uses the paper's minimum of 1,000 shares
    in the first half hour and is a diagnostic
    of how far our open is from the paper's. A frame without ``first_price``
    (TAQ cached before the opening-print query existed) gives NaN.

    >>> j = pd.DataFrame({"openprc": [10.0, 20.0], "first_price": [10.0, 20.2],
    ...                   "vwap_first30": [10.5, 20.0], "shares_first30": [5000, 500]})
    >>> [round(x, 4) for x in open_gaps(j)]
    [0.005, 0.0488]
    """
    has_open = j["openprc"] > 0
    if "first_price" in j:
        first = j.loc[valid_open_pairs(j)]
        first_gap = np.log(first["openprc"] / first["first_price"]).abs().median()
    else:
        first_gap = np.nan
    vwap = j[has_open & (j["vwap_first30"] > 0) & (j["shares_first30"] >= 1000)]
    vwap_gap = np.log(vwap["openprc"] / vwap["vwap_first30"]).abs().median()
    return float(first_gap), float(vwap_gap)


def check_taq(panel_years: list[int]) -> list[dict]:
    """CRSP open vs TAQ opening print (and VWAP); TAQ vs CRSP share volume."""
    from pull_crsp import load_crsp_daily_year
    from pull_taq import load_taq_symbols

    taq = load_taq_symbols()
    days = pd.to_datetime(taq["date"]).dt.normalize().unique()
    columns = ["permno", "date", "ticker", "openprc", "vol", "primaryexch"]
    frames = []
    for year in panel_years:
        if (pd.DatetimeIndex(days).year == year).any():
            raw = load_crsp_daily_year(year, columns)
            frames.append(raw[raw["date"].isin(days)])
    crsp = pd.concat(frames, ignore_index=True)
    crsp = crsp.dropna(subset=["ticker"]).drop_duplicates(["date", "ticker", "permno"])
    j = crsp.merge(taq, left_on=["date", "ticker"], right_on=["date", "symbol"], how="inner")
    keys = ["date", "ticker"]
    eligible = len(crsp.drop_duplicates(keys))
    matched = len(j.drop_duplicates(keys))
    paired = len(j.loc[valid_open_pairs(j), keys].drop_duplicates())
    first_gap, vwap_gap = open_gaps(j)
    nyse = j[(j["primaryexch"] == "N") & (j["vol"] > 0)]
    ratio_ok = (nyse["shares_total"] / nyse["vol"] - 1).abs() <= tol.VAL_TAQ_VOLUME_RATIO_TOL
    share = ratio_ok.mean()
    return [
        row(
            "TAQ-to-CRSP symbol-date match coverage",
            matched / eligible if eligible else np.nan,
            "coverage diagnostic",
            bool(matched),
            f"{matched:,} of {eligible:,} CRSP ticker-days matched.",
            binding=False,
        ),
        row(
            "Matched ticker-days with a usable opening-price pair",
            paired,
            f"of {matched:,} matched ticker-days",
            bool(paired),
            "Both CRSP and TAQ must have positive, finite opens.",
            binding=False,
        ),
        row(
            "CRSP open vs TAQ opening print, median abs log gap",
            first_gap,
            f"<= {tol.VAL_TAQ_OPEN_MEDIAN_GAP}",
            first_gap <= tol.VAL_TAQ_OPEN_MEDIAN_GAP,
            "Compares CRSP opens with the first eligible TAQ print on usable pairs."
            if paired
            else "No usable pairs. Check TAQ coverage and refresh outdated symbol caches.",
        ),
        row(
            "CRSP open vs TAQ 9:30-10:00 VWAP, median abs log gap",
            vwap_gap,
            "diagnostic (paper's open definition)",
            True,
            "Size of the difference between our open and the paper's; drives replication gaps.",
            binding=False,
        ),
        row(
            "TAQ vs CRSP daily share volume (NYSE), share within 5%",
            share,
            f">= {tol.VAL_TAQ_VOLUME_SHARE}",
            share >= tol.VAL_TAQ_VOLUME_SHARE,
            "This comparison tests stock-day volume agreement. Sale conditions and odd-lot coverage may differ.",
        ),
    ]


def main() -> None:
    """Run all checks; write tables and the coverage figure."""
    from clean_crsp import load_monthly_panel
    from plots import plot_lines
    from pull_crsp import daily_years, load_crsp_monthly

    ensure_dirs()
    panel = load_monthly_panel()
    factors = load_monthly_factors()
    start, end = WINDOWS["full"]
    months = factors.index[
        (factors.index >= pd.Timestamp(start)) & (factors.index <= pd.Timestamp(end))
    ]
    rows = [check_identity(panel)]
    r, recon_by_year = check_monthly_reconciliation(panel, load_crsp_monthly())
    rows.append(r)
    rows += check_market(panel, factors, months)
    chars = pd.read_parquet(DATA_DIR / "characteristics.parquet")
    rows += check_deciles(chars, months)

    exchange = pd.read_parquet(DATA_DIR / "crsp_exchange_coverage.parquet")
    exchange["open_coverage"] = 1 - exchange["missing_open"] / exchange["stock_days"]
    exchange.to_parquet(RESULTS_DIR / "exchange_open_coverage.parquet", index=False)
    plot_lines(
        exchange.pivot(index="year", columns="primaryexch", values="open_coverage"),
        FIGURES_DIR / "validation_open_by_exchange.png",
        "Usable opening prices by listing exchange",
        "Fraction of eligible stock-days",
        (tol.VAL_OPEN_COVERAGE_MIN,),
    )
    log = pd.read_parquet(DATA_DIR / "crsp_clean_log.parquet")
    log[["year", "delisting_rows", "delisting_returns_present"]].to_parquet(
        RESULTS_DIR / "delisting_coverage.parquet", index=False
    )
    cov = coverage_by_year(log)
    first_open_year = cov.loc[cov["open_coverage"].gt(0), "year"].min()
    rows.append(
        row(
            "First year with a usable CRSP open",
            first_open_year,
            "coverage diagnostic",
            pd.notna(first_open_year),
            "Based on the price-screened CIZ pull, including the pre-analysis years.",
            binding=False,
        )
    )
    cov = cov[cov["year"] >= start.year]
    worst = cov["open_coverage"].min()
    rows.append(
        row(
            "Usable-open coverage (price >= $5), worst year",
            worst,
            f">= {tol.VAL_OPEN_COVERAGE_MIN}",
            worst >= tol.VAL_OPEN_COVERAGE_MIN,
            "Opening prices meet the coverage target in every year."
            if worst >= tol.VAL_OPEN_COVERAGE_MIN
            else "At least one year misses the coverage target. Check the exchange breakdown.",
        )
    )
    filt = filter_counts_by_year(panel)
    filt = filt[(filt["year"] >= start.year) & (filt["year"] <= end.year)]
    lo, hi = tol.VAL_FILTER_KEEP_RANGE
    ok_keep = filt["keep_share"].between(lo, hi).all()
    rows.append(
        row(
            "Screens keep share of stock-months, every year in range",
            filt["keep_share"].min(),
            f"in [{lo}, {hi}]",
            ok_keep,
            "Price and NYSE-quintile screens remove the expected microcap tail.",
        )
    )
    me_min = filt["me_keep_share"].min()
    rows.append(
        row(
            "Screens keep share of market cap, worst year",
            me_min,
            f">= {tol.VAL_FILTER_KEEP_ME_MIN}",
            me_min >= tol.VAL_FILTER_KEEP_ME_MIN,
            "Screens drop many names but little value: VW results are not driven by them.",
        )
    )
    if (DATA_DIR / "taq_daily_agg").exists():
        try:
            rows += check_taq([y for y in daily_years() if y >= start.year])
        except (ValueError, FileNotFoundError) as exc:
            rows.append(row("TAQ validation", np.nan, "data present", False, f"not run: {exc}"))

    checks = pd.DataFrame(rows)
    checks.to_parquet(RESULTS_DIR / "validation_checks.parquet", index=False)
    by_year = cov.merge(filt, on="year", how="outer").merge(
        recon_by_year.rename("monthly_recon_share").rename_axis("year").reset_index(),
        on="year",
        how="left",
    )
    by_year.to_parquet(RESULTS_DIR / "validation_by_year.parquet", index=False)

    show = checks.assign(passed=checks["passed"].map({True: "yes", False: "NO"}))
    show.loc[~checks["binding"], "passed"] = "diagnostic"
    (TABLES_DIR / "validation_checks.tex").write_text(
        generic_latex(show[["check", "value", "threshold", "passed"]], "{:.4f}")
    )
    (TABLES_DIR / "validation_by_year.tex").write_text(
        generic_latex(
            by_year[
                [
                    "year",
                    "open_coverage",
                    "keep_share",
                    "me_keep_share",
                    "monthly_recon_share",
                ]
            ].assign(year=lambda d: d["year"].astype(int).astype(str)),
            "{:.3f}",
        )
    )
    plot_lines(
        by_year.set_index("year")[
            ["open_coverage", "keep_share", "me_keep_share", "monthly_recon_share"]
        ],
        FIGURES_DIR / "validation_coverage.png",
        "Data coverage, screen retention and monthly reconciliation by year",
        "share",
        (tol.VAL_OPEN_COVERAGE_MIN, lo, hi),
    )


if __name__ == "__main__":
    main()
