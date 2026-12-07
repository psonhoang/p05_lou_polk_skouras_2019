## Description

For each sampled day: dollar volume and trade count per 30-minute window and trade-size class, aggregated inside WRDS over CRSP common-stock tickers.

**Stage:** raw  
**Built by:** `src/pull_taq.py`  
**Built from:** `WRDS Monthly TAQ`, `WRDS Daily TAQ`, `crsp_daily (tickers, calendar)`

## Columns

date, bucket (0-12), size_class (small/mid/large), dollar_volume, n_trades

## Governance

Licensed vendor data: row-level data must not be redistributed or committed to Git.
