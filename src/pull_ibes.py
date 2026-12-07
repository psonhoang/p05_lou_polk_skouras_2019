"""Pull I/B/E/S quarterly EPS consensus, actuals and the CRSP link (for SUE).

SUE (Table 2) = (actual EPS - consensus forecast) / price. Table names are in
``wrds_sources.py`` and are marked VERIFY: confirm them in the schema report
before the first pull. The consensus is the median estimate for the fiscal
quarter being announced (fpi = '6'), taken from the last statistical period
before the announcement date (done in ``clean_ibes.py``).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from settings import config
from wrds_sources import (
    IBES_ACTUALS_TABLE,
    IBES_LINK_TABLE,
    IBES_SUMMARY_TABLE,
    get_wrds_connection,
)

DATA_DIR = Path(config("DATA_DIR"))


def pull_ibes() -> None:
    """Pull consensus, actuals and link; save three parquet files."""
    start = pd.Timestamp(config("START_DATE")) - pd.DateOffset(years=1)
    end = pd.Timestamp(config("END_DATE"))
    db = get_wrds_connection()
    try:
        cons = db.raw_sql(
            f"""
            SELECT ticker, statpers, fpedats, medest, numest
            FROM {IBES_SUMMARY_TABLE}
            WHERE fpi = '6' AND measure = 'EPS'
              AND statpers BETWEEN '{start:%Y-%m-%d}' AND '{end:%Y-%m-%d}'
            """,
            date_cols=["statpers", "fpedats"],
        )
        act = db.raw_sql(
            f"""
            SELECT ticker, pends, anndats, value AS actual
            FROM {IBES_ACTUALS_TABLE}
            WHERE pdicity = 'QTR' AND measure = 'EPS'
              AND anndats BETWEEN '{start:%Y-%m-%d}' AND '{end:%Y-%m-%d}'
            """,
            date_cols=["pends", "anndats"],
        )
        link = db.raw_sql(
            f"SELECT ticker, permno, sdate, edate, score FROM {IBES_LINK_TABLE}",
            date_cols=["sdate", "edate"],
        )
    finally:
        db.close()
    cons.to_parquet(DATA_DIR / "ibes_consensus.parquet", index=False)
    act.to_parquet(DATA_DIR / "ibes_actuals.parquet", index=False)
    link.to_parquet(DATA_DIR / "ibes_link.parquet", index=False)


if __name__ == "__main__":
    pull_ibes()
