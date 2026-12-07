---
date: "2026-12-07 08:37:38"
tags: "taq_buckets"
category: "Replication, Taq"
---

# Chart: Figure 1: dollar volume by half hour (historical overlap)
Half-hour volume shares on available historical dates. The coverage table lists the dates.


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-07T14:37:38+00:00" title="2026-12-07 14:37 UTC">2026-12-07</time> · Data updated <time class="cb-relative-time" datetime="2026-12-07T14:37:38+00:00" title="2026-12-07 14:37 UTC">2026-12-07</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/psonhoang--p05_lou_polk_skouras_2019/figure1_paper.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: taq_buckets</p>
```
[Full Screen Chart](../download_chart/psonhoang--p05_lou_polk_skouras_2019/figure1_paper.html)




**Description:** dollar volume by half-hour window (Fig. 1) and by trade size (Fig. 3).

**What it shows:** the U-shape of trading through the day and the paper's evidence that small
(retail) trades cluster at the open and large (institutional) trades at the close.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `psonhoang/p05_lou_polk_skouras_2019:chart/figure1_paper`, of pipeline `psonhoang/p05_lou_polk_skouras_2019`     |
| Where                          | `./_output/figures/figure1_paper.html`                                                                 |
| Content                        | `sha256:ee57fd36154fef68a384d04449cd2aa3f4295a9bdec3fb0cc56fca8012091b08` · 7,983 bytes                                                               |
| Built by                       | `doit` in `psonhoang/p05_lou_polk_skouras_2019`                                 |


**Made from:**

- `psonhoang/p05_lou_polk_skouras_2019:volume_shares_paper`: now at `sha256:357859d47964…`





## Chart Specs

| Chart Name             | Figure 1: dollar volume by half hour (historical overlap)                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure1_paper                                               |
| Tags                   | Replication, Taq                                      |
| HTML Chart             | [HTML](../download_chart/psonhoang--p05_lou_polk_skouras_2019/figure1_paper.html)    |


## Dataframe Manifest

| Dataframe Name                 | TAQ dollar-volume shares by half hour (historical overlap)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [volume_shares_paper](../dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_shares_paper.md)                                       |
| Sources                        | taq_buckets                                          |
| Providers                      | WRDS                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Replication, Taq                                             |
| How is data pulled?            | src/pull_taq.py -> src/run_taq_figures.py --window=paper                                                   |
| Dataframe Path                 | `./_output/results/volume_shares_paper.parquet`                                                        |


**Linked Charts:**


- [psonhoang/p05_lou_polk_skouras_2019:chart/figure1_paper](../charts/psonhoang--p05_lou_polk_skouras_2019.figure1_paper.md)



## Pipeline Manifest

| Pipeline Name                   | Tug of War: Overnight vs Intraday Returns                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [psonhoang/p05_lou_polk_skouras_2019](../../index.md)              |
| Maintainer                      | FINM 32800 Group p05               |
| Contributors                    | Group p05 (see README) |
| Repository                     | https://github.com/psonhoang/p05_lou_polk_skouras_2019                  |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [psonhoang/p05_lou_polk_skouras_2019:case_study_daily](../dataframes/psonhoang--p05_lou_polk_skouras_2019/case_study_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:case_study_summary](../dataframes/psonhoang--p05_lou_polk_skouras_2019/case_study_summary.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ccm_link](../dataframes/psonhoang--p05_lou_polk_skouras_2019/ccm_link.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_compustat_characteristics](../dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_compustat_characteristics.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_crsp_daily](../dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_crsp_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_crsp_monthly](../dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_crsp_monthly.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:clean_ibes_sue](../dataframes/psonhoang--p05_lou_polk_skouras_2019/clean_ibes_sue.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:compustat_funda](../dataframes/psonhoang--p05_lou_polk_skouras_2019/compustat_funda.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:crsp_daily](../dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:crsp_delist](../dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_delist.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:crsp_monthly](../dataframes/psonhoang--p05_lou_polk_skouras_2019/crsp_monthly.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:delisting_coverage](../dataframes/psonhoang--p05_lou_polk_skouras_2019/delisting_coverage.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:exchange_open_coverage](../dataframes/psonhoang--p05_lou_polk_skouras_2019/exchange_open_coverage.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:factor_library](../dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_library.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:factor_monitor](../dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_monitor.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:factor_timing](../dataframes/psonhoang--p05_lou_polk_skouras_2019/factor_timing.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:figure2_full](../dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_full.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:figure2_series](../dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_series.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:figure2_tstats](../dataframes/psonhoang--p05_lou_polk_skouras_2019/figure2_tstats.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_ff3_daily](../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_ff3_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_ff3_monthly](../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_ff3_monthly.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_me_deciles](../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_me_deciles.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_mom_deciles](../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_mom_deciles.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:french_umd_daily](../dataframes/psonhoang--p05_lou_polk_skouras_2019/french_umd_daily.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ibes_actuals](../dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_actuals.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ibes_consensus](../dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_consensus.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:ibes_link](../dataframes/psonhoang--p05_lou_polk_skouras_2019/ibes_link.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:oos_forecasts](../dataframes/psonhoang--p05_lou_polk_skouras_2019/oos_forecasts.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:replication_misses](../dataframes/psonhoang--p05_lou_polk_skouras_2019/replication_misses.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:replication_scorecard](../dataframes/psonhoang--p05_lou_polk_skouras_2019/replication_scorecard.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:stock_characteristics](../dataframes/psonhoang--p05_lou_polk_skouras_2019/stock_characteristics.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:strategy_series](../dataframes/psonhoang--p05_lou_polk_skouras_2019/strategy_series.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table1_paper](../dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_paper.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table1_post](../dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_post.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table1_series_full](../dataframes/psonhoang--p05_lou_polk_skouras_2019/table1_series_full.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table2_paper](../dataframes/psonhoang--p05_lou_polk_skouras_2019/table2_paper.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:table2_post](../dataframes/psonhoang--p05_lou_polk_skouras_2019/table2_post.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:taq_buckets](../dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_buckets.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:taq_sample_manifest](../dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_sample_manifest.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:taq_symbols](../dataframes/psonhoang--p05_lou_polk_skouras_2019/taq_symbols.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:trade_size_modern](../dataframes/psonhoang--p05_lou_polk_skouras_2019/trade_size_modern.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:update_verdicts](../dataframes/psonhoang--p05_lou_polk_skouras_2019/update_verdicts.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:validation_checks](../dataframes/psonhoang--p05_lou_polk_skouras_2019/validation_checks.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_coverage](../dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_coverage.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_regimes](../dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_regimes.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_shares_paper](../dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_shares_paper.md)<br>  [psonhoang/p05_lou_polk_skouras_2019:volume_shares_post](../dataframes/psonhoang--p05_lou_polk_skouras_2019/volume_shares_post.md)<br>  |


**Build Commands:**
```
doit
```
