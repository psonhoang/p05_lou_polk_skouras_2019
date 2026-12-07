# Dataframe: `psonhoang/p05_lou_polk_skouras_2019:factor_library` - Overnight/intraday factor library


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T17:12:17+00:00" title="2026-12-07 17:12 UTC">2026-12-07</time></p>
```


## Description

Monthly long-short returns of every strategy, split into close-to-close, overnight
(close-to-open) and intraday (open-to-close) legs, from January 1993 through the
committed `END_DATE`. Strategies are value-weighted extreme deciles on NYSE breakpoints
(INDMOM: industry quintiles) after excluding stocks below $5 and in the bottom NYSE size
quintile, rebalanced monthly. `ON_REV` and `ID_REV` are the Table 1 hedge portfolios sorted
on last month's overnight and intraday return.

## Data dictionary

- **month**: holding month (month end)
- **strategy**: ME, BM, MOM, SUE, INDMOM, ROE, INV, BETA, IVOL, ISSUE, ACCRUALS, TURNOVER, STR, ON_REV, ID_REV
- **close**: close-to-close long-short return (decimal)
- **overnight**: overnight leg (value-weighted stock overnight returns, long minus short)
- **intraday**: intraday leg
- **interaction**: close - overnight - intraday (interaction residual from aggregation)

## Lineage

`pull_crsp.py` (CRSP CIZ daily) -> `clean_crsp.py` (decomposition) -> `build_characteristics.py`
(+ Compustat, I/B/E/S, French daily factors) -> `run_table2.py` -> `run_extension.py`.


Returns are monthly decimals. To compare sessions, select one strategy and
plot the two component columns on the same months. For compounding or
forecasting, use the close column as delivered. Both legs and the residual
refer to the same value-weighted long–short strategy.



## DataFrame Glimpse

```text
Rows: 5940
Columns: 6
$ month       <datetime[ns]> 1993-01-31 00:00:00, 1993-02-28 00:00:00, 1993-03-31 00:00:00, 1993-04-30 00:00:00, 1993-05-31 00:00:00
$ strategy             <str> 'ACCRUALS', 'ACCRUALS', 'ACCRUALS', 'ACCRUALS', 'ACCRUALS'
$ close                <f64> 0.031817519721772075, 0.00461247674057841, 0.016268366623149687, 0.01850255517254068, 0.003940291075166323
$ overnight            <f64> -0.02364476063694971, -0.02060429082739439, 0.020422751726049924, -0.01039864967133911, -0.00814153356195824
$ intraday             <f64> 0.0534043713211587, 0.019490408566625237, -0.0021960226136041455, 0.030664982329471614, 0.012259910959157495
$ interaction          <f64> 0.0020579090375630674, 0.00572635900134756, -0.0019583624892960914, -0.0017637774855918213, -0.00017808632203293422


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `psonhoang/p05_lou_polk_skouras_2019:factor_library`, of pipeline `psonhoang/p05_lou_polk_skouras_2019`     |
| Where                          | `./_output/results/factor_library.parquet`                                                                 |
| Content                        | `sha256:06b730f8bb8481e1fad566b82f377647634db89415f5fceba49f9a9a1a8b6977` · 237,486 bytes · 5,940 rows · 6 columns                                                               |
| Built by                       | `doit` in `psonhoang/p05_lou_polk_skouras_2019`                                 |
| Series                         | 5 columns documented                                             |



**Used by:** `psonhoang/p05_lou_polk_skouras_2019:chart/factor_monitor`, `psonhoang/p05_lou_polk_skouras_2019:chart/tugofwar_history`



## Dataframe Manifest

| Dataframe Name                 | Overnight/intraday factor library                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [factor_library](../psonhoang--p05_lou_polk_skouras_2019/factor_library.md)                                       |
| Sources                        | strategy_series, table1_series_full                                          |
| Providers                      | WRDS, Kenneth R. French                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html                                   |
| Tags                           | Equities, Factors, Overnight, Intraday                                             |
| How is data pulled?            | src/pull_crsp.py -> src/clean_crsp.py -> src/build_characteristics.py -> src/run_table2.py -> src/run_extension.py                                                   |
| Data available up to (min)     | 2025-12-31 00:00:00                                                             |
| Data available up to (max)     | 2025-12-31 00:00:00                                                             |
| Dataframe Path                 | `./_output/results/factor_library.parquet`                                                        |


**Linked Charts:**


- [psonhoang/p05_lou_polk_skouras_2019:chart/factor_monitor](../../charts/psonhoang--p05_lou_polk_skouras_2019.factor_monitor.md)

- [psonhoang/p05_lou_polk_skouras_2019:chart/tugofwar_history](../../charts/psonhoang--p05_lou_polk_skouras_2019.tugofwar_history.md)



## Pipeline Manifest

| Pipeline Name                   | Tug of War: Overnight vs Intraday Returns                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [psonhoang/p05_lou_polk_skouras_2019](../../../index.md)              |
| Maintainer                      | FINM 32800 Group p05               |
| Contributors                    | Group p05 (see README) |
| Repository                     | https://github.com/psonhoang/p05_lou_polk_skouras_2019                  |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [psonhoang/p05_lou_polk_skouras_2019:case_study_daily](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/case_study_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:case_study_summary](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/case_study_summary.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ccm_link](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/ccm_link.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_compustat_characteristics](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_compustat_characteristics.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_crsp_daily](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_crsp_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_crsp_monthly](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_crsp_monthly.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_ibes_sue](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_ibes_sue.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:compustat_funda](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/compustat_funda.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:crsp_daily](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:crsp_delist](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_delist.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:crsp_monthly](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_monthly.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:delisting_coverage](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/delisting_coverage.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:exchange_open_coverage](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/exchange_open_coverage.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:factor_library](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_library.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:factor_monitor](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_monitor.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:factor_timing](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_timing.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:figure2_full](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_full.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:figure2_series](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_series.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:figure2_tstats](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_tstats.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_ff3_daily](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_ff3_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_ff3_monthly](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_ff3_monthly.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_me_deciles](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_me_deciles.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_mom_deciles](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_mom_deciles.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_umd_daily](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_umd_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ibes_actuals](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_actuals.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ibes_consensus](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_consensus.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ibes_link](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_link.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:oos_forecasts](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/oos_forecasts.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:replication_misses](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/replication_misses.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:replication_scorecard](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/replication_scorecard.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:stock_characteristics](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/stock_characteristics.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:strategy_series](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/strategy_series.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table1_paper](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_paper.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table1_post](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_post.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table1_series_full](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_series_full.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table2_paper](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/table2_paper.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table2_post](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/table2_post.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:taq_buckets](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_buckets.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:taq_sample_manifest](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_sample_manifest.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:taq_symbols](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_symbols.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:trade_size_modern](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/trade_size_modern.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:update_verdicts](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/update_verdicts.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:validation_checks](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/validation_checks.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_coverage](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_coverage.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_regimes](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_regimes.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_shares_paper](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_shares_paper.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_shares_post](../../dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_shares_post.md)<br>  |


**Build Commands:**
```
doit
```

