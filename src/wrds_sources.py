"""Single source of truth for WRDS table and column names, plus the connection.

Every WRDS identifier used by the pipeline lives here so that the schema
report produced by ``inspect_wrds_schemas.py`` can be checked against it in
one place. Names marked VERIFY were written from documentation and must be
confirmed on WRDS before the first large pull (run ``doit inspect_wrds``).

CRSP: the pipeline reads the CIZ ("v2") format. CRSP stopped updating the
legacy SIZ files (crsp.dsf/msf) after the 2024 annual release, so an update
through END_DATE requires CIZ. Under CIZ prices are always positive and
delisting returns are folded into the return series (VERIFY with the
reconciliation in ``validation.py``).
"""

from __future__ import annotations

from settings import config

# ---------------------------------------------------------------- CRSP (CIZ)
CRSP_DAILY_TABLE = "crsp.dsf_v2"  # VERIFY
CRSP_MONTHLY_TABLE = "crsp.msf_v2"  # VERIFY
CRSP_DELIST_TABLE = "crsp.stkdelists"  # VERIFY

CRSP_DAILY_COLUMNS = {  # our name -> CIZ column
    "permno": "permno",
    "date": "dlycaldt",
    "ret": "dlyret",
    "prc": "dlyprc",
    "openprc": "dlyopen",
    "closeprc": "dlyclose",
    "low": "dlylow",
    "high": "dlyhigh",
    "vol": "dlyvol",
    "is_delist": "dlydelflg",
    "shrout": "shrout",  # thousands of shares
    "primaryexch": "primaryexch",
    "siccd": "siccd",  # VERIFY (else take SIC from stksecurityinfohist)
    "ticker": "ticker",  # VERIFY, used only to link TAQ symbols
}
CRSP_MONTHLY_COLUMNS = {"permno": "permno", "date": "mthcaldt", "mthret": "mthret"}
CRSP_DELIST_COLUMNS = {"permno": "permno", "date": "delistingdt", "dlret": "delret"}

# Common-stock screen equivalent to legacy shrcd in (10, 11) and exchcd in (1, 2, 3)
CRSP_COMMON_STOCK_FILTER = """
    sharetype = 'NS'
    AND securitytype = 'EQTY'
    AND securitysubtype = 'COM'
    AND usincflg = 'Y'
    AND issuertype IN ('ACOR', 'CORP')
    AND primaryexch IN ('N', 'A', 'Q')
    AND conditionaltype IN ('RW', 'NW')
    AND tradingstatusflg = 'A'
"""  # VERIFY flag names/values against the schema report

# CIZ daily returns already include delisting returns (VERIFY). If the
# reconciliation in validation.py shows otherwise, set this to False so that
# clean_crsp.py folds crsp.stkdelists returns into the overnight component.
CIZ_DAILY_INCLUDES_DELISTING = True

# ---------------------------------------------------------------- Compustat
COMPUSTAT_FUNDA_TABLE = "comp.funda"
CCM_LINK_TABLE = "crsp.ccmxpf_lnkhist"
COMPUSTAT_FIELDS = [
    "gvkey",
    "datadate",
    "fyear",
    "at",
    "ceq",
    "seq",
    "lt",
    "txditc",
    "pstkrv",
    "pstkl",
    "pstk",
    "ib",
    "csho",
    "ajex",
    "sale",
    "rect",
    "ppegt",
    "act",
    "che",
    "lct",
    "dlc",
    "txp",
    "dp",
    "sich",
]

# ---------------------------------------------------------------- I/B/E/S (VERIFY all)
IBES_SUMMARY_TABLE = "ibes.statsumu_epsus"  # unadjusted consensus
IBES_ACTUALS_TABLE = "ibes.actu_epsus"
IBES_LINK_TABLE = "wrdsapps_link_crsp_ibes.ibcrsphist"

# ---------------------------------------------------------------- TAQ (VERIFY all)
# Daily Millisecond TAQ: one table per day, e.g. taqm_2015.ctm_20150102.
TAQM_FIRST_DATE = "2003-09-10"
TAQM_TABLE = "taqm_{year}.ctm_{ymd}"
TAQM_COLUMNS = {
    "time": "time_m",
    "sym": "sym_root",
    "suffix": "sym_suffix",
    "price": "price",
    "size": "size",
    "corr": "tr_corr",
    "corr_ok": "'00'",
}
# Monthly TAQ (1993-2014): one table per day, e.g. taq.ct_19930104.
TAQ_MONTHLY_TABLE = "taq.ct_{ymd}"
TAQ_MONTHLY_COLUMNS = {
    "time": "time",
    "sym": "symbol",
    "suffix": None,
    "price": "price",
    "size": "size",
    "corr": "corr",
    "corr_ok": "0",
}

# Candidate tables printed by the schema report
SCHEMA_CHECKS = [
    CRSP_DAILY_TABLE,
    CRSP_MONTHLY_TABLE,
    CRSP_DELIST_TABLE,
    COMPUSTAT_FUNDA_TABLE,
    CCM_LINK_TABLE,
    IBES_SUMMARY_TABLE,
    IBES_ACTUALS_TABLE,
    IBES_LINK_TABLE,
    "crsp.stksecurityinfohist",
    "ff.factors_daily",
]


def get_wrds_connection(connect_args: dict | None = None):
    """Open a WRDS connection using WRDS_USERNAME from .env.

    The password is never read by this project: the ``wrds`` package uses the
    user's ~/.pgpass (created on first interactive login). ``connect_args``
    adds libpq options (for example TCP keepalives) to the package defaults.
    """
    import wrds

    if connect_args is None:
        return wrds.Connection(wrds_username=config("WRDS_USERNAME"))
    from wrds.sql import WRDS_CONNECT_ARGS

    return wrds.Connection(
        wrds_username=config("WRDS_USERNAME"),
        wrds_connect_args={**WRDS_CONNECT_ARGS, **connect_args},
    )


def select_list(columns: dict[str, str]) -> str:
    """Render 'src AS ours' pairs for a SQL SELECT clause.

    >>> select_list({"date": "dlycaldt", "ret": "dlyret"})
    'dlycaldt AS date, dlyret AS ret'
    """
    return ", ".join(f"{src} AS {ours}" for ours, src in columns.items())
