## Description
Table 1 of Lou, Polk and Skouras (2019) re-estimated on 1993-2013 with our pipeline.
One row per (panel, component, leg, model).

## Data dictionary
- **panel**: A = sorted on last month's overnight return; B = intraday
- **component**: holding-month return measured: overnight or intraday
- **leg**: decile `1`, decile `10`, or `ls` (10 minus 1)
- **model**: `excess`, `capm`, `ff3`
- **estimate**: mean or alpha (decimal per month); **tstat**: Newey-West, 12 lags; **nobs**: months
