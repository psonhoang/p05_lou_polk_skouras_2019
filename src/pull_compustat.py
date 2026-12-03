"""Pull Compustat annual fundamentals and the CRSP-Compustat link from WRDS.

Standard screens: indfmt='INDL', datafmt='STD', popsrc='D', consol='C'.
Outputs ``_data/compustat_funda.parquet`` and ``_data/ccm_link.parquet``.
Fundamentals start three years before START_DATE so that lagged values
(asset growth, issuance, accruals) exist for the first formation months.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from settings import config
from wrds_sources import (
    CCM_LINK_TABLE,
    COMPUSTAT_FIELDS,
    COMPUSTAT_FUNDA_TABLE,
    get_wrds_connection,
)

DATA_DIR = Path(config("DATA_DIR"))


def pull_compustat() -> pd.DataFrame:
    """Pull annual fundamentals used by BM, ROE, INV, ISSUE and ACCRUALS."""
    start = pd.Timestamp(config("START_DATE")) - pd.DateOffset(years=4)
    end = pd.Timestamp(config("END_DATE"))
    db = get_wrds_connection()
    try:
        df = db.raw_sql(
            f"""
            SELECT {", ".join(COMPUSTAT_FIELDS)}
            FROM {COMPUSTAT_FUNDA_TABLE}
            WHERE indfmt = 'INDL' AND datafmt = 'STD' AND popsrc = 'D' AND consol = 'C'
              AND datadate BETWEEN '{start:%Y-%m-%d}' AND '{end:%Y-%m-%d}'
            """,
            date_cols=["datadate"],
        )
        link = db.raw_sql(
            f"""
            SELECT gvkey, lpermno AS permno, linkdt, linkenddt, linktype, linkprim
            FROM {CCM_LINK_TABLE}
            WHERE linktype IN ('LU', 'LC') AND linkprim IN ('P', 'C')
            """,
            date_cols=["linkdt", "linkenddt"],
        )
    finally:
        db.close()
    df.to_parquet(DATA_DIR / "compustat_funda.parquet", index=False)
    link.to_parquet(DATA_DIR / "ccm_link.parquet", index=False)
    return df


def load_compustat() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load cached fundamentals and link table."""
    return (
        pd.read_parquet(DATA_DIR / "compustat_funda.parquet"),
        pd.read_parquet(DATA_DIR / "ccm_link.parquet"),
    )


if __name__ == "__main__":
    pull_compustat()
