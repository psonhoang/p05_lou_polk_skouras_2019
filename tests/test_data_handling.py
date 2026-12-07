"""Tests for parsing, TAQ aggregation logic, settings and report helpers."""

import numpy as np
import pandas as pd
import pytest

import pull_taq
from generate_report_stats import NA, extension_result_macros, macro_name
from pull_fama_french import parse_french_csv, standardize_factor_names
from pull_taq import bucket_sql, sample_trading_days, table_and_columns
from volume_shares import average_shares, monthly_shares
from wrds_sources import TAQM_COLUMNS


def test_french_parser_reads_first_block_only():
    """Monthly block parsed in decimals; the annual block that follows is ignored."""
    text = (
        "This file was created...\n\n,Mkt-RF,SMB,HML,RF\n199301, 1.00, 2.00,-0.50, 0.25\n"
        "199302, 0.50,-1.00, 1.00, 0.25\n\n Annual Factors: January-December\n"
        ",Mkt-RF,SMB,HML,RF\n1993, 10.0, 1.0, 1.0, 3.0\n"
    )
    df = standardize_factor_names(parse_french_csv(text))
    assert list(df.columns) == ["mkt_rf", "smb", "hml", "rf"]
    assert len(df) == 2
    assert df.index[0] == pd.Timestamp("1993-01-31")
    assert df["hml"].iloc[0] == pytest.approx(-0.005)


def test_french_parser_daily_dates():
    """Daily files use YYYYMMDD dates."""
    df = parse_french_csv("x\n,Mom\n19930104, 0.10\n19930105,-0.20\n")
    assert df.index[1] == pd.Timestamp("1993-01-05")


def test_taq_sampling_is_deterministic_and_stable_to_extension():
    """Same seed -> same days; extending END_DATE never changes earlier draws."""
    cal = pd.Series(pd.bdate_range("1993-01-01", "1993-06-30"))
    a = sample_trading_days(cal, 2, 42, "1993-01-01", "1993-06-30")
    b = sample_trading_days(cal, 2, 42, "1993-01-01", "1993-03-31")
    assert a[: len(b)] == b
    assert len(a) == 12
    assert a == sample_trading_days(cal, 2, 42, "1993-01-01", "1993-06-30")


def test_taq_table_selection_by_date():
    """Monthly TAQ before Sep 2003, millisecond TAQ after."""
    assert table_and_columns(pd.Timestamp("1995-03-01"))[0] == "taq.ct_19950301"
    assert table_and_columns(pd.Timestamp("2015-01-02"))[0] == "taqm_2015.ctm_20150102"


def test_taq_bucket_sql_assigns_close_to_last_bucket():
    """The SQL caps the bucket index at 12 so 16:00 prints join the 15:30 window."""
    sql = bucket_sql("t", TAQM_COLUMNS, 300, 5000, 50000)
    assert "LEAST(FLOOR((EXTRACT(EPOCH FROM time_m) - 34200) / 1800), 12)" in sql
    assert "<= 57900" in sql  # 16:05:00 grace window
    assert "tr_corr = '00'" in sql
    # replicate the bucket rule in Python for a few clock times
    for hhmmss, bucket in (
        ("09:30:00", 0),
        ("09:59:59", 0),
        ("10:00:00", 1),
        ("15:59:59", 12),
        ("16:00:00", 12),
        ("16:04:00", 12),
    ):
        h, m, s = map(int, hhmmss.split(":"))
        secs = h * 3600 + m * 60 + s
        assert min(int(np.floor((secs - 34200) / 1800)), 12) == bucket


def test_volume_shares_sum_to_one_and_average_months_equally():
    """Monthly fractions sum to one; the average weights months, not dollars."""
    rows = []
    for day, scale in (("2000-01-03", 1.0), ("2000-02-01", 100.0)):
        for b in range(13):
            dv = (2.0 if b in (0, 12) else 1.0) * scale
            rows.append(
                {
                    "date": pd.Timestamp(day),
                    "bucket": b,
                    "size_class": "small",
                    "dollar_volume": dv,
                }
            )
    bk = pd.DataFrame(rows)
    ms = monthly_shares(bk)
    assert np.allclose(ms.sum(axis=1), 1.0)
    avg = average_shares(bk, "2000-01-01", "2000-12-31")
    assert avg.loc[0] == pytest.approx(2 / 15)


def test_macro_names_are_latex_safe():
    """Macro names contain letters only."""
    name = macro_name("FigTwo", "paper", "overnight->intraday", "sigshare")
    assert name.isalpha() and name == "FigTwoPaperOvernightIntradaySigshare"


def test_extension_caption_macros_count_the_right_rows():
    """Caption takeaways count wins, significant shifts and Sharpe ratios correctly."""
    oos = pd.DataFrame({"oos_r2_vs_controls": [0.01, -0.02, 0.0]})
    timing = pd.DataFrame(
        {"full": [0.01, 0.03], "controls": [0.02, 0.02 + 1e-9], "static": [-0.01, 0.01]}
    )
    rtow = pd.DataFrame({"t_tow_x_post": [2.5, -2.0, 1.0]})
    rshift = pd.DataFrame(
        {
            "regime": ["post_oct2019"] * 3 + ["retail_2020_21"],
            "component": ["overnight", "intraday", "close", "overnight"],
            "t_shift": [3.0, 0.5, 9.0, 9.0],
        }
    )
    m = extension_result_macros(oos, timing, rtow, rshift)
    assert m["ExtOosBeatControls"] == "1"  # a tie with the benchmark is not a win
    assert m["ExtTimingMonths"] == "2"
    assert m["ExtTimingSharpeFull"] == f"{np.sqrt(12) * 0.02 / np.std([0.01, 0.03], ddof=1):.2f}"
    assert m["ExtTimingSharpeStatic"] == "0.00"
    assert (m["ExtRegTowSig"], m["ExtRegTowN"]) == ("2", "3")
    # only post-Oct-2019 overnight and intraday legs count; the close leg is excluded
    assert (m["ExtShiftPostSig"], m["ExtShiftPostN"]) == ("1", "2")


def test_extension_caption_sharpe_is_na_for_undefined_values():
    """A constant return, a single observation, and an infinite return give no Sharpe."""
    timing = pd.DataFrame(
        {"full": [0.01, 0.01, 0.01], "controls": [0.01, np.nan, np.nan], "static": [np.inf, 0, 1]}
    )
    macros = extension_result_macros(None, timing, None, None)
    assert [macros[f"ExtTimingSharpe{label}"] for label in ("Full", "Controls", "Static")] == [
        NA,
        NA,
        NA,
    ]


def test_extension_caption_macros_are_na_before_the_extension_runs():
    """Missing results print n/a instead of failing the report build."""
    m = extension_result_macros(None, None, None, None)
    assert set(m.values()) == {NA}


def test_analysis_dates_cannot_be_overridden_by_environment(monkeypatch):
    """START/END dates are committed constants, immune to .env or env vars."""
    import settings

    monkeypatch.setenv("END_DATE", "2099-01-01")
    assert settings.config("END_DATE") == settings.ANALYSIS_DATES["END_DATE"]
    assert settings.config("START_DATE").year == 1993


class _FakeWrds:
    """Stands in for a WRDS connection: ``fail`` picks an error to raise per query,
    and ``empty_days`` are days whose TAQ query returns no rows."""

    def __init__(self, fail=None, empty_days=()):
        self.fail = fail or (lambda query: None)
        self.empty_days = set(empty_days)
        self.closed = False

    def raw_sql(self, query, params=None):
        error = self.fail(query)
        if error is not None:
            raise error
        if "DISTINCT ticker" in query:
            self.day = params["day"]
            return pd.DataFrame({"ticker": ["AAA"]})
        if self.day in self.empty_days:
            return pd.DataFrame()
        return pd.DataFrame(
            {"bucket": [0], "size_class": ["small"], "dollar_volume": [1.0], "n_trades": [1]}
        )

    def close(self):
        self.closed = True


def _dropped_connection():
    from sqlalchemy import exc as sa_exc

    return sa_exc.OperationalError("SELECT", {}, Exception("server closed the connection"))


def test_taq_pull_reconnects_after_a_dropped_connection(tmp_path):
    """A dropped connection is replaced and the same day succeeds on retry."""
    day = pd.Timestamp("2020-01-02")
    first = _FakeWrds(lambda q: None if "DISTINCT" in q else _dropped_connection())
    second = _FakeWrds()
    connections, waits = iter([first, second]), []
    errors = pull_taq.pull_one_batch(
        [day], set(), tmp_path, False, connect=lambda: next(connections), wait=waits.append
    )
    assert errors == []
    assert (tmp_path / "buckets_20200102.parquet").is_file()
    assert first.closed and second.closed
    assert waits == [pull_taq.RETRY_WAIT_SECONDS]


def test_taq_pull_stops_cleanly_when_wrds_stays_down(tmp_path):
    """After MAX_ATTEMPTS failed logins the batch reports every remaining day."""
    days = [pd.Timestamp("2020-01-02"), pd.Timestamp("2020-01-03")]
    waits = []

    def refuse():
        raise EOFError  # what wrds raises when login fails and it cannot prompt

    errors = pull_taq.pull_one_batch(
        days, set(), tmp_path, False, connect=refuse, wait=waits.append
    )
    assert [e["date"] for e in errors] == days
    assert "not attempted" in errors[1]["error"]
    assert len(waits) == pull_taq.MAX_ATTEMPTS - 1


def test_taq_pull_does_not_retry_data_errors(tmp_path):
    """An empty result is recorded once, and the next day reuses the same connection."""
    days = [pd.Timestamp("2020-01-02"), pd.Timestamp("2020-01-03")]
    db = _FakeWrds(empty_days={days[0].date()})
    connects, waits = [], []
    errors = pull_taq.pull_one_batch(
        days, set(), tmp_path, False, connect=lambda: connects.append(1) or db, wait=waits.append
    )
    assert [e["date"] for e in errors] == [days[0]]
    assert "No matching trades" in errors[0]["error"]
    assert (tmp_path / "buckets_20200103.parquet").is_file()
    assert len(connects) == 1 and waits == []


def test_taq_query_timeout_does_not_stop_later_dates(tmp_path):
    from sqlalchemy import exc as sa_exc

    class QueryCanceled(Exception):
        pgcode = "57014"

    days = [pd.Timestamp("2020-01-02"), pd.Timestamp("2020-01-03")]
    waits = []

    def fail(query):
        if "ctm_20200102" in query:
            return sa_exc.OperationalError("SELECT", {}, QueryCanceled("statement timeout"))
        return None

    errors = pull_taq.pull_one_batch(
        days, set(), tmp_path, False, connect=lambda: _FakeWrds(fail=fail), wait=waits.append
    )
    assert [error["date"] for error in errors] == [days[0]]
    assert "statement timeout" in errors[0]["error"]
    assert len(waits) == pull_taq.MAX_ATTEMPTS - 1
    assert (tmp_path / "buckets_20200103.parquet").is_file()
