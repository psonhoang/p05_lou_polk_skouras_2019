# Data Sources

| Source | Tables | Used for |
|---|---|---|
| CRSP (CIZ) via WRDS | `crsp.dsf_v2`, `crsp.msf_v2`, `crsp.stkdelists` | daily open/close/returns, shares, exchange, SIC, ticker; monthly returns for validation |
| CRSP-Compustat link | `crsp.ccmxpf_lnkhist` | permno-gvkey mapping |
| Compustat via WRDS | `comp.funda` | BM, ROE, INV, ISSUE, ACCRUALS |
| I/B/E/S via WRDS | consensus, actuals, CRSP link | SUE |
| TAQ via WRDS | Monthly TAQ `taq.ct_*` (to Sep 2003), Daily TAQ `taqm_YYYY.ctm_*` | Figs. 1 and 3, open-price and volume validation |
| Ken French data library | FF3 monthly/daily, momentum daily, ME and momentum deciles | risk adjustment, beta/IVOL, validation |

Licensed WRDS data never enter Git: `_data/` and `_output/` are ignored. Only aggregated
portfolio-level results are published on this site.
