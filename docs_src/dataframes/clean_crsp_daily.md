## Description

Daily overnight and intraday returns for every stock-day; prices normalized, implausible opens rejected, missing-open rule applied.

**Stage:** clean  
**Built by:** `src/clean_crsp.py`  
**Built from:** `crsp_daily`

## Columns

permno, date, ret, ret_on, ret_id, open_missing, prc, shrout, vol, primaryexch, siccd

## Governance

Licensed vendor data: row-level data must not be redistributed or committed to Git.
