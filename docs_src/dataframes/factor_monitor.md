## Reading the monitor

Each row gives an as-of date, the current TugOfWar signal, and the overnight
and intraday CAPM alphas over the latest complete sixty-month window.
`driver` names the leg with the higher alpha and is unavailable when the
window is incomplete. Returns and alphas are monthly decimals. `nobs` is the
count of paired months and `tugofwar_z` standardizes the signal against its
available history.
