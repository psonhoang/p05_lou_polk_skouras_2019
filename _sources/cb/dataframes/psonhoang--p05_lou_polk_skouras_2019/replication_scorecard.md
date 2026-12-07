# Dataframe: `psonhoang/p05_lou_polk_skouras_2019:replication_scorecard` - Paper benchmark scorecard


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T14:38:06+00:00" title="2026-12-07 14:38 UTC">2026-12-07</time></p>
```


Each cell records an exhibit, a criterion, a paper target, our estimate, and whether the criterion is binding. Missing coverage appears as a named finding.


## DataFrame Glimpse

```text
Rows: 72
Columns: 10
$ exhibit          <str> 'Table 1', 'Table 1', 'Table 1', 'Table 1', 'Table 1'
$ item             <str> 'A overnight 1 excess', 'A overnight 1 capm', 'A overnight 1 ff3', 'A overnight 10 excess', 'A overnight 10 capm'
$ ours             <f64> -0.00634619866651001, -0.008497519558777375, -0.00847813272711268, 0.024302216741354726, 0.021976217428693483
$ ours_t           <f64> -2.650939624679276, -4.65262662422555, -4.51903046205671, 5.45898287015917, 5.38355355370896
$ paper            <f64> -0.0151, -0.017, -0.0173, 0.0196, 0.0173
$ paper_t          <f64> -7.76, -9.88, -9.77, 8.17, 8.6
$ criterion        <str> 'sign (informational)', 'sign (informational)', 'sign (informational)', 'sign (informational)', 'sign (informational)'
$ passed          <bool> True, True, True, True, True
$ binding         <bool> False, False, False, False, False
$ diagnostic_note  <str> '', '', '', '', ''


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `psonhoang/p05_lou_polk_skouras_2019:replication_scorecard`, of pipeline `psonhoang/p05_lou_polk_skouras_2019`     |
| Where                          | `./_output/results/replication_checks.parquet`                                                                 |
| Content                        | `sha256:6c953d02b4aa0e1851fae8d0ce667d72586ea6486daa2d7bd96e1d419c46a60a` · 9,269 bytes · 72 rows · 10 columns                                                               |
| Built by                       | `doit` in `psonhoang/p05_lou_polk_skouras_2019`                                 |
| Series                         | 10 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Paper benchmark scorecard                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [replication_scorecard](../psonhoang--p05_lou_polk_skouras_2019/replication_scorecard.md)                                       |
| Sources                        | table1_paper, figure2_tstats, table2_paper, volume_shares_paper, volume_coverage                                          |
| Providers                      | WRDS, Lou, Polk and Skouras (2019)                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://doi.org/10.1016/j.jfineco.2019.03.011                                   |
| Tags                           | Replication                                             |
| How is data pulled?            | src/replication_checks.py                                                   |
| Dataframe Path                 | `./_output/results/replication_checks.parquet`                                                        |


**Linked Charts:**

- None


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

