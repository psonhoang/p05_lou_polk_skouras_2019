"""Replication targets and validation tolerances, FIXED BEFORE SEEING RESULTS.

Committed 2026-11-26, before any empirical run of this pipeline. Replication
tolerances follow context/pitch.md (Nov 11, 2026). Do NOT loosen any value
here after results are seen; if a value must change, add a dated note with
the reason in the README and keep the original next to it.

Paper reference values are transcribed from Lou, Polk and Skouras (2019),
Tables 1-2 and Section 3 text. They are TARGETS for tests, never outputs.
"""

from paper_values import FIG1_FIRST_BUCKET, FIG2_SIGNS, TABLE1_PAPER, TABLE2_PAPER  # noqa: F401

# --------------------------------------------------------------- Table 1 (p. 197)
# pitch.md: the four 10-1 spreads match sign with |t| > 2 and point estimates
# within 50% of the paper's (relative). Applied to every 10-1 model cell.
TABLE1_LS_REL_TOL = 0.50
TABLE1_MIN_ABS_T = 2.0

# --------------------------------------------------------------- Fig. 2 (p. 199)
FIG2_MIN_SIGN_SHARE = 0.90  # pitch.md: sign matches at >= 90% of lags

# --------------------------------------------------------------- Table 2 (p. 200)
# strategy -> {component: (estimate, t)}. CRSP row: excess returns; others: CAPM alphas.
# pitch.md: same side as the paper and within 2 of the paper's standard errors.
# "Same side" is required only where the paper's |t| >= 1.96; insignificant
# paper cells are tested on the SE band alone.
TABLE2_SE_BAND = 2.0

# --------------------------------------------------------------- Figs. 1 and 3 (pp. 195-196, 207)
FIG1_FIRST_BUCKET_PAPER = FIG1_FIRST_BUCKET  # text, p. 195
FIG1_FIRST_BUCKET_TOL = 0.02  # +/- 2 percentage points (pitch.md)
# Buckets are 0-indexed half-hours from 9:30, so range(4, 10) is 11:30-14:30.
# U-shape: the first and last buckets each exceed every one of these.
FIG1_MIDDAY_BUCKETS = range(4, 10)

# --------------------------------------------------------------- Data validation (pitch.md sec. 6)
VAL_IDENTITY_MAX_ERR = 1e-8  # (1+on)(1+id) = 1+ret at stock-month level
VAL_MONTHLY_RECON_TOL = 1e-4  # |compounded daily - CRSP monthly| per stock-month
VAL_MONTHLY_RECON_SHARE = 0.99  # share of stock-months within tolerance
VAL_MKT_CORR_MIN = 0.99  # our VW market vs French Mkt (close-to-close)
VAL_MKT_MAE_MAX = 0.0025  # mean absolute monthly difference
VAL_DECILE_CORR_MIN = 0.95  # our unfiltered ME / MOM 10-1 vs French deciles
VAL_OPEN_COVERAGE_MIN = 0.95  # share of stock-days (price >= $5) with a usable open, every year
VAL_FILTER_KEEP_RANGE = (
    0.25,
    0.75,
)  # share of stock-months kept by price + NYSE-quintile screens
VAL_FILTER_KEEP_ME_MIN = 0.90  # share of total market cap kept by the screens
VAL_TAQ_OPEN_MEDIAN_GAP = 0.005  # median |log(CRSP open / first eligible TAQ print)|
VAL_TAQ_VOLUME_RATIO_TOL = 0.05  # |TAQ shares / CRSP shares - 1| ...
VAL_TAQ_VOLUME_SHARE = 0.95  # ... on at least this share of NYSE stock-days

# Document the revised archive's interpretive caveat while retaining the baseline criteria.
KNOWN_DEVIATIONS = {
    "CRSP overnight": "The full monthly risk-free rate is subtracted from this leg.",
    "CRSP intraday": "The full monthly risk-free rate is subtracted from this leg.",
}
