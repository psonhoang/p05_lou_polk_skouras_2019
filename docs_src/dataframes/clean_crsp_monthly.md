## Description

Calendar-month compounded ret, ret_on, ret_id with end-of-month price, market cap, NYSE flag, SIC and turnover.

**Stage:** clean  
**Built by:** `src/clean_crsp.py`  
**Built from:** `clean_crsp_daily`, `crsp_delist`

## Columns

permno, month, ret, ret_on, ret_id, n_days, n_open_missing, prc, shrout, me ($mn), is_nyse, primaryexch, siccd, turnover

## Governance

Licensed vendor data: row-level data must not be redistributed or committed to Git.
