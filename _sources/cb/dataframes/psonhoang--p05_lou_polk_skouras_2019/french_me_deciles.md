# Dataframe: `psonhoang/p05_lou_polk_skouras_2019:french_me_deciles` - Size decile portfolios


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T14:40:22+00:00" title="2026-12-07 14:40 UTC">2026-12-07</time></p>
```


## Description

Value-weighted ME decile returns (validation benchmark).

**Stage:** raw  
**Built by:** `src/pull_fama_french.py`  
**Built from:** `Ken French Data Library`

## Columns

date, Lo 10 ... Hi 10

## Governance

None



## DataFrame Glimpse

```text
Rows: 1203
Columns: 20
$ <= 0            <f64> null, null, null, null, null
$ Lo 30           <f64> 0.0006, 0.0314, -0.0152, -0.0308, -0.0026
$ Med 40          <f64> 0.0155, 0.0275, -0.0065, -0.0328, 0.0373
$ Hi 30           <f64> 0.0343, 0.029, 0.008, -0.0286, 0.0283
$ Lo 20           <f64> 0.0029, 0.023, -0.0127, -0.0256, -0.0096
$ Qnt 2           <f64> 0.0047, 0.035, -0.0114, -0.0409, 0.0312
$ Qnt 3           <f64> 0.0176, 0.0373, 0.0008, -0.0273, 0.0349
$ Qnt 4           <f64> 0.0145, 0.0145, -0.0003, -0.0346, 0.0331
$ Hi 20           <f64> 0.0366, 0.0307, 0.008, -0.0279, 0.028
$ Lo 10           <f64> -0.0062, 0.0165, 0.0057, -0.0429, -0.0318
$ 2-Dec           <f64> 0.0057, 0.0251, -0.0183, -0.0201, -0.0026
$ 3-Dec           <f64> -0.0013, 0.0383, -0.0173, -0.0352, 0.0031
$ 4-Dec           <f64> 0.0085, 0.0329, -0.0077, -0.0445, 0.0491
$ 5-Dec           <f64> 0.0142, 0.0257, -0.0001, -0.0316, 0.0361
$ 6-Dec           <f64> 0.0201, 0.0457, 0.0015, -0.0242, 0.0341
$ 7-Dec           <f64> 0.0155, 0.0155, -0.0139, -0.0349, 0.0362
$ 8-Dec           <f64> 0.014, 0.0139, 0.0075, -0.0344, 0.0314
$ 9-Dec           <f64> 0.0316, 0.0083, -0.0085, -0.0375, 0.0417
$ Hi 10           <f64> 0.0381, 0.037, 0.0126, -0.0254, 0.0244
$ date   <datetime[ns]> 1926-07-31 00:00:00, 1926-08-31 00:00:00, 1926-09-30 00:00:00, 1926-10-31 00:00:00, 1926-11-30 00:00:00


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `psonhoang/p05_lou_polk_skouras_2019:french_me_deciles`, of pipeline `psonhoang/p05_lou_polk_skouras_2019`     |
| Where                          | `./_data/french_me_deciles.parquet`                                                                 |
| Content                        | `sha256:68733ac11f451aed95f56f2cad83c8382ce5a978367bc895df5c9b2b07142c24` · 147,885 bytes · 1,203 rows · 20 columns                                                               |
| Built by                       | `doit` in `psonhoang/p05_lou_polk_skouras_2019`                                 |
| Series                         | 8 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Size decile portfolios                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [french_me_deciles](../psonhoang--p05_lou_polk_skouras_2019/french_me_deciles.md)                                       |
| Providers                      | Kenneth R. French                                        |
| Provider Links                 | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html                                   |
| Tags                           | Raw, Benchmark                                             |
| How is data pulled?            | src/pull_fama_french.py                                                   |
| Data available up to (min)     | 2026-09-30 00:00:00                                                             |
| Data available up to (max)     | 2026-09-30 00:00:00                                                             |
| Dataframe Path                 | `./_data/french_me_deciles.parquet`                                                        |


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

