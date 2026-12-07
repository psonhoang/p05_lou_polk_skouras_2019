## Description
The 240 t-statistics behind Figure 2: four tests (overnight->overnight, overnight->intraday,
intraday->overnight, intraday->intraday) for lags 1-60 between ranking and holding month.
Each is the Newey-West(12) t-statistic of the 10-1 excess return.

## Data dictionary
- **lag**: months between the ranking month and the holding month
- **test**: `<sorting component>-><holding component>`
- **estimate**, **tstat**, **nobs**


### Horizon coverage

First and last holding month and observation count are recorded for each
curve and lag. The common-window t-statistic uses the intersection of months
with observations for every curve and lag in this window. It helps distinguish
a change in persistence from a change in the sample across horizons.
