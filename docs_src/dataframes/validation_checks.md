## Description
Data-validation checks with tolerances committed in `src/tolerances.py` before results were
seen: the decomposition identity, CRSP daily-vs-monthly reconciliation, our value-weighted
market vs Ken French's, our size and momentum deciles vs Ken French's, open-price coverage,
screen retention, CRSP open vs the TAQ opening print (with the gap to the paper's VWAP open
as a diagnostic), and TAQ vs CRSP volume. Diagnostic rows have `binding` = False and do not
count toward the pass rate.

## Data dictionary
- **check**, **value**, **threshold**, **passed**, **binding**, **interpretation**
