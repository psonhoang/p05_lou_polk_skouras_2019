"""Live WRDS smoke tests (marker ``wrds``). Never run in CI.

Run locally with ``pytest -m wrds`` after setting WRDS_USERNAME in .env.
They pull a handful of rows to confirm the table and column names in
``src/wrds_sources.py`` before the large pulls.
"""

import pytest

pytestmark = pytest.mark.wrds


@pytest.fixture(scope="module")
def db():
    """Open one WRDS connection for the module."""
    pytest.importorskip("wrds")
    from wrds_sources import get_wrds_connection

    conn = get_wrds_connection()
    yield conn
    conn.close()


def test_crsp_daily_columns_and_filter(db):
    """The CIZ daily query with our common-stock filter returns our columns."""
    from wrds_sources import (
        CRSP_COMMON_STOCK_FILTER,
        CRSP_DAILY_COLUMNS,
        CRSP_DAILY_TABLE,
        select_list,
    )

    df = db.raw_sql(f"""SELECT {select_list(CRSP_DAILY_COLUMNS)} FROM {CRSP_DAILY_TABLE}
                        WHERE dlycaldt = '2013-01-02' AND {CRSP_COMMON_STOCK_FILTER} LIMIT 50""")
    assert set(CRSP_DAILY_COLUMNS) <= set(df.columns)
    assert len(df) == 50
    assert (df["openprc"].dropna() > 0).all()


def test_ken_french_download():
    """Ken French's monthly factor file downloads and parses (network only)."""
    from pull_fama_french import download, parse_french_csv

    df = parse_french_csv(download("ff3_monthly"))
    assert df.index.min().year <= 1927


def test_taq_open_query(db):
    """Execute the production symbol query for two active symbols on one day."""
    import pandas as pd

    from pull_taq import symbol_sql, table_and_columns
    from settings import config

    table, columns = table_and_columns(pd.Timestamp("2025-01-02"))
    result = db.raw_sql(
        symbol_sql(table, columns, config("TAQ_CLOSE_GRACE_SECONDS")),
        params={"syms": ["AAPL", "MSFT"]},
    ).set_index("symbol")
    assert set(result.index) == {"AAPL", "MSFT"}
    assert result.index.is_unique
    assert result[["first_price", "vwap_first30", "shares_first30"]].gt(0).all().all()
    assert result["shares_total"].ge(result["shares_first30"]).all()
