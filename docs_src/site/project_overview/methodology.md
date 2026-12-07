# Methodology

**Decomposition (paper p. 195-196).** Intraday $r^{id}_s = P^{close}_s/P^{open}_s - 1$;
overnight $r^{on}_s = (1+r_s)/(1+r^{id}_s) - 1$, so dividends, splits and other corporate events
are overnight. A day without a usable open gets $r^{id}_s = 0$, which holds the overnight
position to the next available open. Daily components compound to months.

**Open price.** The paper uses the TAQ 9:30-10:00 VWAP; we use CRSP's daily open (the
paper's footnote 8 robustness source) and measure the gap on sampled TAQ days.

**Portfolios.** Formation at the end of month t-1; exclude price < $5 and the bottom NYSE size
quintile; NYSE decile breakpoints; value weights; hold month t. Newey-West (12 lags) t-statistics.

**Figure 2.** Same sorts with the ranking month lagged 1-60 months; plotted statistic is the
10-1 excess-return t-statistic (it matches Table 1's excess column at lag 1).

**TugOfWar (Eq. 1).** EWMA (half-life 60 months) of the overnight and intraday legs; signed
difference forecasts next month's close-to-close strategy return.
