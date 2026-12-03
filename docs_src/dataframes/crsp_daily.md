## Description

CRSP CIZ daily records for NYSE/AMEX/Nasdaq common stocks: open, close, low, high, return, volume, shares, exchange, SIC, ticker. One file per calendar year.

**Stage:** raw  
**Built by:** `src/pull_crsp.py daily`  
**Built from:** `WRDS crsp.dsf_v2`

## Columns

permno, date, ret, prc, openprc, closeprc, low, high, vol, shrout (thousands), primaryexch, siccd, ticker

## Governance

Licensed vendor data: row-level data must not be redistributed or committed to Git.
