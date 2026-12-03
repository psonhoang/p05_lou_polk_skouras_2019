## Description

All 13 sorting signals per stock-month, each measured with information available at month end.

**Stage:** derived  
**Built by:** `src/build_characteristics.py`  
**Built from:** `clean_crsp_monthly`, `clean_crsp_daily`, `clean_compustat_characteristics`, `clean_ibes_sue`, `french_ff3_daily`, `french_umd_daily`

## Columns

permno, month, me, bm, mom, sue, indmom, roe, inv, beta, ivol, issue, accruals, turnover, str (+ returns)

## Governance

Licensed vendor data: row-level data must not be redistributed or committed to Git.
