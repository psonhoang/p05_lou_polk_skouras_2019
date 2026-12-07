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
