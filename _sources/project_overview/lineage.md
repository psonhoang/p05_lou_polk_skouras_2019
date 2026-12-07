# How each exhibit is built

| Output | Immediate inputs | Verification |
|---|---|---|
| Overnight and intraday stock-month returns | CRSP CIZ stock days and delisting events | Return identity, monthly reconciliation, open coverage by exchange |
| Table 1 and Figure 2 | Stock-month returns, formation-month weights and cutoffs, Ken French factors | Paper-cell scorecard, lag-one agreement, horizon sample counts |
| Table 2 and factor library | Stock-month legs, dated CRSP and accounting characteristics, Ken French factors | Benchmark spreads and paper-cell scorecard |
| Figure 1 and regime profiles | TAQ half-hour trade aggregates, CRSP ticker universe, sample manifest | Date coverage and TAQ-to-CRSP reconciliation |
| Figure 3 | Trade sizes in the paper's 1993–2000 window | Original-window coverage check |
| Forecast and timing portfolio | Monthly factor returns and coefficients frozen at training end | Evaluation against the historical mean and controls-only model on paired months |
| Factor monitor | Factor library and market factor | Complete trailing sixty-month window and as-of date |

Firm-level and trade-level vendor data stay in the local data directory.
The site describes their provenance and registers derivative summaries.

The volume profiles use two dates per month. The symbol-level open and volume
reconciliation uses the first selected date in each quarter.
