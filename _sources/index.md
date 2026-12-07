# Tug of War: Overnight vs Intraday Returns


```{raw} html
<p class="cb-freshness">Code updated <time class="cb-relative-time" datetime="2026-12-07T15:26:13+00:00" title="2026-12-07 15:26 UTC">2026-12-07</time></p>
```


Last updated: {sub-ref}`today`



```{toctree}
:maxdepth: 1
:caption: Project Notes

project_overview
```



## Table of Contents

```{toctree}
:maxdepth: 1
:caption: Notebooks 📖
Tour of the data and results <cb/notebooks/psonhoang--p05_lou_polk_skouras_2019/01_tour_of_data_and_results>
```



```{toctree}
:maxdepth: 1
:caption: Pipeline Charts 📈
cb/charts.md
```

```{postlist}
:format: "{title}"
```


```{toctree}
:maxdepth: 1
:caption: Pipeline Dataframes 📊
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/case_study_daily.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/case_study_summary.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/ccm_link.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_compustat_characteristics.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_crsp_daily.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_crsp_monthly.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_ibes_sue.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/compustat_funda.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_daily.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_delist.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_monthly.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/delisting_coverage.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/exchange_open_coverage.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_library.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_monitor.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_timing.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_full.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_series.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_tstats.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_ff3_daily.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_ff3_monthly.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_me_deciles.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_mom_deciles.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_umd_daily.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_actuals.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_consensus.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_link.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/oos_forecasts.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/replication_misses.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/replication_scorecard.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/stock_characteristics.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/strategy_series.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_paper.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_post.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_series_full.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table2_paper.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table2_post.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_buckets.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_sample_manifest.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_symbols.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/trade_size_modern.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/update_verdicts.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/validation_checks.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_coverage.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_regimes.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_shares_paper.md
cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_shares_post.md
```









## Pipeline Specs
| Pipeline Name                   | Tug of War: Overnight vs Intraday Returns                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [psonhoang/p05_lou_polk_skouras_2019](./index.md)              |
| Maintainer                      | FINM 32800 Group p05               |
| Contributors                    | Group p05 (see README) |
| Repository                     | https://github.com/psonhoang/p05_lou_polk_skouras_2019                  |
| Date of Last Code Update        | 2026-12-07 15:26:13 UTC           |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [psonhoang/p05_lou_polk_skouras_2019:case_study_daily](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/case_study_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:case_study_summary](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/case_study_summary.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ccm_link](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/ccm_link.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_compustat_characteristics](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_compustat_characteristics.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_crsp_daily](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_crsp_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_crsp_monthly](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_crsp_monthly.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_ibes_sue](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_ibes_sue.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:compustat_funda](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/compustat_funda.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:crsp_daily](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:crsp_delist](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_delist.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:crsp_monthly](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_monthly.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:delisting_coverage](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/delisting_coverage.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:exchange_open_coverage](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/exchange_open_coverage.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:factor_library](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_library.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:factor_monitor](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_monitor.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:factor_timing](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_timing.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:figure2_full](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_full.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:figure2_series](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_series.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:figure2_tstats](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_tstats.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_ff3_daily](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_ff3_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_ff3_monthly](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_ff3_monthly.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_me_deciles](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_me_deciles.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_mom_deciles](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_mom_deciles.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_umd_daily](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/french_umd_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ibes_actuals](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_actuals.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ibes_consensus](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_consensus.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ibes_link](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_link.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:oos_forecasts](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/oos_forecasts.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:replication_misses](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/replication_misses.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:replication_scorecard](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/replication_scorecard.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:stock_characteristics](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/stock_characteristics.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:strategy_series](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/strategy_series.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table1_paper](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_paper.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table1_post](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_post.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table1_series_full](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_series_full.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table2_paper](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table2_paper.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table2_post](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/table2_post.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:taq_buckets](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_buckets.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:taq_sample_manifest](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_sample_manifest.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:taq_symbols](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_symbols.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:trade_size_modern](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/trade_size_modern.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:update_verdicts](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/update_verdicts.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:validation_checks](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/validation_checks.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_coverage](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_coverage.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_regimes](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_regimes.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_shares_paper](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_shares_paper.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_shares_post](cb/dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_shares_post.md)<br>  |


**Build Commands:**
```
doit
```



Replication, update and extension of **Lou, Polk and Skouras (2019), "A Tug of War:
Overnight versus Intraday Expected Returns," *Journal of Financial Economics* 134(1),
192-213** ([doi](https://doi.org/10.1016/j.jfineco.2019.03.011)), built as a reproducible
PyDoit pipeline on the ChartBook cookiecutter template.

| Exhibit | What it shows | Windows |
|---|---|---|
| Decomposition | Daily and monthly overnight/intraday returns for every CRSP common stock | 1991-2025 |
| Table 1 | Overnight/intraday persistence and reversal (deciles, excess/CAPM/FF3, NW-12) | paper, full, post |
| Figure 2 | 4 tests x 60 lags = 240 t-statistics | paper, full, post |
| Table 2 | Overnight/intraday CAPM alphas of CRSP + 13 strategies | paper, full, post |
| Volume | Figure 1 half-hour dollar-volume profile, plus a modern small vs large trade comparison | October 2003 onward (Figure 1); October 2019 onward (trade size) |
| Validation | Identities and reconciliations with independent sources, one table and one figure | full |
| Extension | Factor library, out-of-sample TugOfWar test, regime tests, monitor | full |

Windows: **paper** = 1993-01..2013-12, **full** = 1993-01..2025-12, **post** = 2014-01..2025-12.

## Quick start

Use Python 3.12, a WRDS account with CRSP, Compustat, I/B/E/S and TAQ access, and a LaTeX
engine (`latexmk` or Tectonic).

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then set WRDS_USERNAME
python -c "import wrds; wrds.Connection()"   # first login only: saves ~/.pgpass
doit                               # run the whole pipeline
```

With Tectonic instead of `latexmk`, set `P5_LATEX_ENGINE=tectonic` in the
shell before running `doit`. The pipeline records the dates and fingerprints
of the public factor inputs in `_data/french_manifest.json`. File sizes
and run time depend on subscription coverage and network throughput.

`doit list` shows every task; `doit <task>` runs one with its prerequisites. The first full
run pulls about 35 years of CRSP daily data (by year, cached) and 534 sampled TAQ days at the default date settings
aggregated inside WRDS. Expect several hours on a laptop. Later runs only redo what changed.

The TAQ step reconnects and retries a day when the WRDS connection drops. If WRDS
stays unreachable it stops and lists the missing days in `_data/taq_pull_errors.csv`;
run `doit` again and it resumes from the days already downloaded.

**Run `doit inspect_wrds` first** and read `_output/wrds_schema_report.md`. Every WRDS
table and column name lives in `src/wrds_sources.py`. Names marked `VERIFY` were written from
documentation and must be confirmed against the report before the large pulls.

## Pipeline

```
inspect_wrds ─┐
pull_crsp ────┼─> clean_crsp ─┬─> table1:{paper,full,post} ─┐
pull_compustat ─> clean_compustat ─┐                         ├─> extension ─┐
pull_ibes ─────────> clean_ibes ───┼─> build_characteristics ─> table2:{…} ┘   │
pull_fama_french ──────────────────┘    figure2:{paper,full,post}             ├─> report_stats ─> compile_latex_docs
pull_taq (needs CRSP tickers/calendar) ─> taq_figures:{…}                      │                 run_notebooks ─> build_chartbook_site
                                        validation ─────────────────────────────┤
                                        replication_checks ─────────────────────┘
run_pytest (unit tests)        empirical_tests (replication + validation on real data)
```

Every task declares `file_dep` and `targets`. Tasks that depend on committed settings also
declare `uptodate=[config_changed(...)]`. **If you change `END_DATE`**, `pull_crsp`,
`pull_compustat`, `pull_ibes` and `pull_taq` rerun (the `END_DATE` year of CRSP is always
re-pulled). Every downstream task then reruns because its input files changed.

| Layer | Files |
|---|---|
| Configuration | `src/settings.py` (committed dates and parameters), `src/wrds_sources.py`, `src/tolerances.py` |
| Extraction (`pull_`) | `pull_crsp.py`, `pull_compustat.py`, `pull_ibes.py`, `pull_taq.py`, `pull_fama_french.py`, `inspect_wrds_schemas.py` |
| Cleaning (tidy data only) | `clean_crsp.py`, `clean_compustat.py`, `clean_ibes.py`, `build_characteristics.py`, `return_decomposition.py` |
| Analysis library | `portfolios.py`, `econometrics.py`, `persistence.py`, `strategies.py`, `volume_shares.py`, `tugofwar.py` |
| Exhibits | `run_persistence.py`, `run_table2.py`, `run_taq_figures.py`, `run_extension.py` |
| Validation | `validation.py`, `replication_checks.py` |
| Report and site | `generate_report_stats.py`, `latex_tables.py`, `plots.py`, `reports/report.tex`, `src/01_tour_of_data_and_results.ipynb.py`, `chartbook.toml`, `docs_src/` |

## Configuration and reproducibility

* `START_DATE`, `PAPER_END_DATE`, `POST_START_DATE`, `END_DATE` and every methodology parameter
  are **committed constants** in `src/settings.py`. `config()` refuses to read them from
  `.env` or the command line (there is a test for this), so the same commit produces the same output.
* `.env` holds only `WRDS_USERNAME` and optional `DATA_DIR` / `OUTPUT_DIR`. The WRDS password
  lives in `~/.pgpass` (created by the `wrds` package) and is never read by this code.
* Large data are stored as Parquet. CRSP daily is pulled and cleaned one year at a time.
* `_data/` and `_output/` are git-ignored. **No licensed data are committed.**

## Methodology (paper references)

**Decomposition** (Sec. 3, pp. 195-196). Intraday `r_id = P_close / P_open - 1` and overnight
`r_on = (1 + r) / (1 + r_id) - 1`, where `r` is CRSP's return. Dividends, splits and other
corporate events therefore land in the overnight leg (footnote 9), and `(1+r_on)(1+r_id) = 1+r`
holds exactly for every stock-day and stock-month. If the open is missing, the overnight position
is held to the next available open (p. 196). We implement this as `r_id = 0, r_on = r` on that
day. Daily components compound to calendar months.

**Universe.** CRSP common stocks on NYSE/AMEX/Nasdaq. Under CIZ this means `sharetype='NS'`,
`securitytype='EQTY'`, `securitysubtype='COM'`, `usincflg='Y'`, `issuertype in (ACOR, CORP)`, the
legacy equivalent of share codes 10/11 and exchange codes 1-3.

**Portfolios** (p. 196; Table 1 caption). Formation at the end of month t-1. Exclude price < $5
and the bottom NYSE size quintile at formation. Breakpoints are NYSE percentiles. Portfolios are
value-weighted with formation market caps and held for month t. t-statistics are Newey-West
(Bartlett) with 12 lags and no small-sample correction.

**Figure 2.** The ranking month is lagged k = 1..60. Filters and weights still come from t-1.
The plotted statistic is the 10-1 *excess-return* t-statistic: at k = 1 the paper's four
plotted values equal Table 1's excess-return t-statistics (16.57, -9.34, -8.44, 6.72).

**Table 2 signals** (pp. 199-203): ME (prior-month cap, long small); BM (Fama-French BE /
December ME, June timing); MOM (t-11..t-1); SUE ((actual - median consensus) / price, last 3
months); INDMOM (Moskowitz-Grinblatt 20 industries, 12-month VW return, quintiles of
industries); ROE (IB / lagged BE); INV (asset growth); BETA (12-month daily, market plus 3
lags, coefficients summed); IVOL (12-month daily Carhart residual s.d.); ISSUE (log change in
split-adjusted shares); ACCRUALS (modified-Jones discretionary accruals by SIC2-year);
TURNOVER (12-month mean daily volume / shares); STR (month-t return, long losers). Accounting
data become usable at the end of June after the fiscal year (no look-ahead).

## Differences from the paper and assumptions

1. **Open price (largest difference).** The paper uses the TAQ 9:30-10:00 VWAP with at
   least 1,000 shares traded (p. 195). We use **CRSP's daily open**, which the paper cites as a
   robustness source in footnote 8. We measure the gap to the paper's VWAP on sampled TAQ days
   (validation table). The paper notes that a quote-midpoint open cuts the Table 1 overnight
   alpha from 3.47% to 1.88% (p. 197), so expect magnitude differences. This is why the Table 1
   tolerance is "sign, |t| > 2, within 50%".
2. **TAQ coverage and sampling.** The authorized Daily TAQ sample begins in
   October 2003, the first complete month. We compare the Figure 1 profile over
   October 2003–December 2013, and update it through December 2025. Figure 3's
   1993–2000 window requires legacy Monthly TAQ. The report includes a separate
   modern trade-size comparison starting in October 2019 for scope discussion. The coverage and replication
   scorecards explicitly record this gap. With a licensed legacy source, set
   the committed `TAQ_START_DATE` to January 1993 and verify the legacy schema.
   We use two deterministic trading days per month for the volume profiles and
   the first sampled trading day of each quarter for symbol-level validation.
   Both are aggregated remotely.
   The data are restricted to CRSP common-stock tickers. Sale conditions are
   a remaining sensitivity check.
3. **Risk-free convention** for decile-level "excess" component returns: the full monthly rf
   is subtracted from each component (literal reading of the Table 1 caption). 10-1 spreads are
   unaffected. The paper's CRSP row (0.55% + 0.38%) suggests it may not subtract rf there. This
   is flagged, and the setting is `RF_COMPONENT_CONVENTION`.
4. **Table 5 controls** (extension). Volatility is the EWMA of squared monthly strategy returns
   (the paper uses daily strategy returns). Characteristic-spread and short-interest controls
   are omitted.
5. **CRSP CIZ and delistings.** The return pull keeps CIZ delisting rows,
   including events with inactive trade flags. A marked exit has no intraday
   leg or next-month formation weight. The daily CIZ return is used once.
   The portfolio universe is formed before joining the next month's outcomes,
   so missing holding returns cannot change the formation breakpoints.
6. **Accounting definitions** follow the cited source papers where the paper is silent (ROE,
   issuance horizon, accruals model, SUE scaling). See `clean_compustat.py` and `clean_ibes.py`.
7. **Time-series momentum** (paper Table 3, TRTH futures) is out of scope, as are Tables 4, 6 and 7.

## Tests

| Command | What runs | Where |
|---|---|---|
| `pytest` | unit tests + doctests on **synthetic** data (`tests/synthetic.py`) | CI and locally |
| `pytest -m wrds` | live WRDS smoke tests (column names, filters) | locally only |
| `pytest -m data` | replication and validation tests on real outputs | `doit empirical_tests` |

The audit retained the original comparison tolerances in `src/tolerances.py`.
Empirical discrepancies are recorded in `_output/pytest_empirical.xml` and in
the report. They do not stop the build.

## Extension

**Agreed with the instructor at the consultation on November 13, 2026.** The proposal is
`context/pitch.md` (November 11, 2026). "Changes from the pitch" below lists every
departure from it.

**What we built: a tug-of-war factor library and monitor.** Ken French publishes
close-to-close factors only, and the paper's evidence stops in 2013. The extension
publishes each factor's overnight and intraday legs, tests the paper's TugOfWar signal on
data it never saw, and checks whether zero commissions changed which leg earns the premium.

1. **Factor library.** Monthly close-to-close, overnight and intraday long-short returns
   (and their cross term) for every Table 2 strategy with at least 60 months of data, plus
   the two Table 1 hedge portfolios (`ON_REV`, `ID_REV`), 1993 to `END_DATE`. Output:
   `_output/factor_library.csv`, registered in ChartBook as `factor_library`. It updates
   when `END_DATE` changes and `doit` reruns. These are aggregated portfolio returns, with
   no firm-level data.
2. **Out-of-sample TugOfWar test.** Fit Eq. (1) / Table 5 on 1993-2013, freeze the
   coefficients, and forecast 2014-2025 while the EWMAs keep updating. Report the OOS R²
   against the in-sample mean and a controls-only prediction, with Clark–West inference
   against the controls-only model. The gross timing portfolio compares both models with
   a static allocation on paired months.
3. **Regime tests.** Shifts in overnight/intraday CAPM alphas and in the TugOfWar slope
   after the October 2019 zero-commission change and during 2020–21, alongside half-hour
   volume profiles by regime. These are descriptive comparisons.
4. **Monitor.** A ChartBook page and report table with each factor's latest TugOfWar
   reading and whether it is currently overnight- or intraday-driven, using paired
   60-month CAPM alphas, shown next to the paper's classification.

**Changes from the pitch.**

* **Volume profiles by regime start in October 2003**, when our Daily TAQ access begins,
  not 1993. They use `TAQ_DAYS_PER_MONTH` sampled days per month.
* **OOS benchmarks and timing rule.** The pitch names "OOS R²" and "the return of a
  strategy-timing portfolio" without defining them. We use the 1993–2013 mean and a
  controls-only model as benchmarks, and time each factor by the sign of its forecast
  relative to the 1993–2013 mean.
* **Additions not in the pitch:** the Table 1 hedge portfolios in the library, a
  `tugofwar-monitor` command-line tool, a public-data fallback, and a January–February
  2021 retail case study (all below).

**Who would use it.** Factor PMs and execution traders who rebalance at the open or the
close, to see which leg each factor earns today. Quant researchers who want an anomaly's
overnight/intraday split with the paper's filters and Newey-West t-statistics applied.
Academics studying clienteles or retail flow, who can use the factor legs the way they use
Ken French's library.

**How it is tested.** Synthetic-data tests in CI cover the TugOfWar sign convention, an
OOS R² that is positive when a real signal is planted, the regime interaction (no false
change detected), the monitor snapshot, the factor library's month alignment, the
command-line tool, and the generated report statistics
(`tests/test_exhibits_synthetic.py`, `tests/test_paper_values_and_checks.py`,
`tests/test_data_handling.py`). Per the pitch, the extension's pass criterion is that the
OOS test runs end to end and its result is reported whatever its sign.

**Where it stops being reliable.**

* The post-October 2019 window is about six years, so regime tests have little power.
* Coefficients are frozen at their 1993–2013 values by design. If the relation drifts,
  forecasts and timing weights drift with it.
* Timing returns are gross of trading costs.
* The monitor is only as current as the last `doit` run.

### Use the factor toolkit

Install the local package with `python -m pip install .` in a Python
environment with pip. Run `tugofwar-monitor _output/factor_library.csv` for
a snapshot or add `--history MOM` for the historical signal. With a two-column
`month,mkt_rf` CSV supplied as `--factors`, the CLI classifies the driver using
CAPM alpha. Otherwise the driver uses paired raw returns.

Run `python src/public_fallback.py _output/factor_library.csv` to rebuild the
extension without a WRDS login. It uses the supplied factor CSV and the public
Ken French market series as a control. This control differs from the
WRDS-based extension. Results go to `_output/public_fallback`. Distribution
of the factor CSV requires the applicable approval.

The retail case study illustrates how overnight and intraday returns compounded
during January–February 2021. The site includes the market-level chart and an
episode summary. Individual security-day outputs and diagnostic traces stay
in the local research workspace.

## Data sources and subscriptions

| Source | Tables / files | Needed for |
|---|---|---|
| CRSP (CIZ) | `crsp.dsf_v2`, `crsp.msf_v2`, `crsp.stkdelists` | everything |
| CRSP-Compustat link | `crsp.ccmxpf_lnkhist` | BM, ROE, INV, ISSUE, ACCRUALS |
| Compustat | `comp.funda` | same |
| I/B/E/S | unadjusted summary, actuals, CRSP link | SUE |
| TAQ | Monthly TAQ `taq.ct_*` (1993 to Sep 2003); Daily TAQ `taqm_YYYY.ctm_*` | Figs. 1 and 3, open/volume validation |
| Ken French library | FF3 monthly/daily, momentum daily, size, book-to-market, and momentum deciles | factors, beta/IVOL, validation |

## Repository hygiene

The source bundle excludes WRDS extracts, credentials, generated site files,
and the journal PDF. Before integrating into the group repository, verify
the tracked files and history against the final project rubric. The original
handoff reported a tracked journal PDF in upstream history; this local
source bundle does not include that history.


## Formatting

```bash
ruff format . && ruff check --fix .
```
Rules are in `ruff.toml`. CI runs `ruff check` and `ruff format --check`.

## Directory structure

* `assets/`: hand-made files that cannot be regenerated.
* `data_manual/`: small version-controlled inputs (Moskowitz-Grinblatt industry map).
* `_data/`, `_output/`: generated; safe to delete; git-ignored.
* `context/`: course materials and the group pitch.
* `tests/`: pytest suite; `tests/synthetic.py` holds **synthetic fixtures only**.
