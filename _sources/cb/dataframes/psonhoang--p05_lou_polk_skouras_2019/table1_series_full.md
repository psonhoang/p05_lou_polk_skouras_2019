# Dataframe: `psonhoang/p05_lou_polk_skouras_2019:table1_series_full` - Table 1 portfolio return series


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T17:11:14+00:00" title="2026-12-07 17:11 UTC">2026-12-07</time></p>
```


Holding-month return legs for the two persistence sorts; these form the ON_REV and ID_REV portfolios.


## DataFrame Glimpse

```text
Rows: 396
Columns: 19
$ A_ret_1              <f64> 0.018723416724622546, 0.003872794412955587, 0.02186592413620961, -0.00991125294137194, 0.0558372247614008
$ A_ret_10             <f64> 0.02394152070688557, 0.00018592450310515282, 0.048363793160350575, -0.00963586927073384, 0.0423083457013572
$ A_ret_ls             <f64> 0.005218103982263023, -0.0036868699098504343, 0.026497869024140964, 0.0002753836706380977, -0.0135288790600436
$ A_ret_on_1           <f64> 0.02295267287945871, 0.021791277167402756, 0.00397890779731038, -0.0015489672557669084, 0.006272895747152383
$ A_ret_on_10          <f64> 0.01719073648143817, 0.03392520639359038, 0.025527991485918458, 0.0224676699315808, 0.018509261725085
$ A_ret_on_ls          <f64> -0.005761936398020542, 0.012133929226187626, 0.021549083688608077, 0.024016637187347714, 0.012236365977932612
$ A_ret_id_1           <f64> 0.00033804266404230946, -0.014761140819096087, 0.023704199849796534, -0.006238065545201524, 0.051365679060611735
$ A_ret_id_10          <f64> 0.00839437159422272, -0.030190239873614754, 0.02516895359139271, -0.02780975083790014, 0.025272206788996755
$ A_ret_id_ls          <f64> 0.00805632893018041, -0.015429099054518667, 0.001464753741596176, -0.021571685292698616, -0.02609347227161498
$ B_ret_1              <f64> 0.027115096666207168, -0.0381999768153987, 0.0405458067199843, -0.0816594303263695, 0.050248922745558554
$ B_ret_10             <f64> 0.029109565866399432, 0.00604425671790722, 0.02910674030986485, -0.021576342608425288, 0.02495997760071997
$ B_ret_ls             <f64> 0.0019944692001922643, 0.0442442335333059, -0.011439066410119447, 0.06008308771794422, -0.025288945144838582
$ B_ret_on_1           <f64> 0.04312308175625045, 0.0205679320340103, 0.04031740151617038, -0.00817327323902557, 0.0240511172151187
$ B_ret_on_10          <f64> -0.00858614017018554, 0.019172272888824775, -0.01371319915206336, -0.00364685507366257, -0.013868088960998462
$ B_ret_on_ls          <f64> -0.051709221926436, -0.0013956591451855273, -0.054030600668233744, 0.004526418165363, -0.03791920617611716
$ B_ret_id_1           <f64> -0.011164328257294317, -0.0577236844430053, 0.00477628148031434, -0.07325504562571813, 0.02757566583145728
$ B_ret_id_10          <f64> 0.040120601726518754, -0.009717736617771915, 0.04537015431353655, -0.016233671262366033, 0.04017673671807008
$ B_ret_id_ls          <f64> 0.05128492998381307, 0.0480059478252334, 0.0405938728332222, 0.0570213743633521, 0.0126010708866128
$ date        <datetime[ns]> 1993-01-31 00:00:00, 1993-02-28 00:00:00, 1993-03-31 00:00:00, 1993-04-30 00:00:00, 1993-05-31 00:00:00


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `psonhoang/p05_lou_polk_skouras_2019:table1_series_full`, of pipeline `psonhoang/p05_lou_polk_skouras_2019`     |
| Where                          | `./_output/results/table1_series_full.parquet`                                                                 |
| Content                        | `sha256:e8f5aacf18504b053e5d567da5ef6d29e5c76daeac6b0a1f18d68a6ec624b14c` · 80,818 bytes · 396 rows · 19 columns                                                               |
| Built by                       | `doit` in `psonhoang/p05_lou_polk_skouras_2019`                                 |
| Series                         | 19 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Table 1 portfolio return series                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table1_series_full](../psonhoang--p05_lou_polk_skouras_2019/table1_series_full.md)                                       |
| Sources                        | clean_crsp_monthly, french_ff3_monthly                                          |
| Providers                      | WRDS                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Portfolios                                             |
| How is data pulled?            | src/run_persistence.py                                                   |
| Dataframe Path                 | `./_output/results/table1_series_full.parquet`                                                        |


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

