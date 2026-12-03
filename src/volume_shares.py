"""Intraday dollar-volume shares by half-hour window (Figures 1 and 3).

Paper (p. 195, Fig. 1 and Fig. 3 captions): each month, sum dollar volume in
each of 13 half-hour windows (9:30 window includes the open auction, 15:30
window includes 4 pm prints and the closing auction); divide by the month's
total over the 13 windows; average these monthly fractions over the sample.
Fig. 3 does the same separately for small (< $5,000) and large (> $50,000)
trades over 1993-2000.

Our inputs are WRDS-side aggregates on sampled days (see ``pull_taq.py``), so
each month's fractions come from that month's sampled days.
"""

from __future__ import annotations

import pandas as pd


def monthly_shares(buckets: pd.DataFrame, size_class: str | None = None) -> pd.DataFrame:
    """Month x 13-bucket matrix of dollar-volume fractions (rows sum to 1).

    ``buckets`` has columns date, bucket (0..12), size_class, dollar_volume.
    ``size_class`` None means all trades.
    """
    b = buckets if size_class is None else buckets[buckets["size_class"] == size_class]
    b = b.assign(month=pd.to_datetime(b["date"]).dt.to_period("M").dt.to_timestamp("M"))
    m = b.groupby(["month", "bucket"])["dollar_volume"].sum().unstack("bucket")
    m = m.reindex(columns=range(13)).fillna(0.0)
    return m.div(m.sum(axis=1), axis=0)


def average_shares(buckets: pd.DataFrame, start, end, size_class: str | None = None) -> pd.Series:
    """Time-series average of monthly fractions over [start, end]."""
    m = monthly_shares(buckets, size_class)
    m = m[(m.index >= pd.Timestamp(start)) & (m.index <= pd.Timestamp(end))]
    return m.mean(axis=0)
