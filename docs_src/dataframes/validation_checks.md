## Description
Data-validation checks with tolerances committed in `src/tolerances.py` before results were
seen: the decomposition identity, CRSP daily-vs-monthly reconciliation, our value-weighted
market vs Ken French's, our size and momentum deciles vs Ken French's, open-price coverage,
screen retention, CRSP open vs the paper's TAQ VWAP open, and TAQ vs CRSP volume.

## Data dictionary
- **check**, **value**, **threshold**, **passed**, **interpretation**
