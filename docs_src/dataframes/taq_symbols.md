## Description

For each sampled day and symbol: the first regular print at or after 9:30, the paper's 9:30-10:00 VWAP open, first-half-hour shares and total shares.

**Stage:** raw  
**Built by:** `src/pull_taq.py`  
**Built from:** `WRDS Monthly TAQ`, `WRDS Daily TAQ`, `crsp_daily (tickers, calendar)`

## Columns

date, symbol, first_price, vwap_first30, shares_first30, shares_total

## Governance

Licensed vendor data: row-level data must not be redistributed or committed to Git.
