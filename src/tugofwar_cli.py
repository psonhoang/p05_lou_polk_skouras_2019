"""``tugofwar-monitor``: command-line monitor for overnight/intraday factor returns.

Installed by ``pip install .`` (see pyproject.toml, package ``tugofwar-kit``).
Reads a factor library CSV (columns month, strategy, close, overnight,
intraday) such as the one this project publishes, and prints, for each
factor, its latest TugOfWar reading (Lou, Polk and Skouras 2019, Eq. 1), its
z-score against history, and whether the overnight or the intraday leg has
been driving it over the trailing window.

Who it is for: a factor PM or execution trader deciding whether to trade a
factor's rebalance at the open or the close, and a researcher screening a
new anomaly for where in the day its premium is earned.

Usage:
    tugofwar-monitor factor_library.csv [--window=60] [--half-life=60]
    tugofwar-monitor factor_library.csv --history=MOM

This module depends only on pandas/numpy/scipy (no project settings, no WRDS).
"""

from __future__ import annotations

import argparse

import pandas as pd

from tugofwar import PAPER_OVERNIGHT_SIGN, monitor_snapshot, tugofwar

OVERNIGHT_FACTORS = PAPER_OVERNIGHT_SIGN | {"SUE", "INDMOM", "ON_REV"}


def load_library(path: str) -> dict[str, pd.DataFrame]:
    """Read a factor library CSV into {strategy: DataFrame(ret, ret_on, ret_id)}."""
    lib = pd.read_csv(path, parse_dates=["month"])
    need = {"month", "strategy", "close", "overnight", "intraday"}
    missing = need - set(lib.columns)
    if missing:
        raise ValueError(f"factor library is missing columns: {sorted(missing)}")
    lib = lib.rename(columns={"close": "ret", "overnight": "ret_on", "intraday": "ret_id"})
    return {
        k: g.set_index("month")[["ret", "ret_on", "ret_id"]].sort_index()
        for k, g in lib.groupby("strategy")
    }


def build_parser() -> argparse.ArgumentParser:
    """Command-line arguments."""
    p = argparse.ArgumentParser(prog="tugofwar-monitor", description=__doc__.split("\n\n")[1])
    p.add_argument("library", help="factor library CSV")
    p.add_argument("--window", type=int, default=60, help="trailing months for the driver test")
    p.add_argument("--half-life", type=float, default=60.0, help="EWMA half-life in months")
    p.add_argument("--factors", help="optional month and mkt_rf CSV for CAPM alpha drivers")
    p.add_argument("--history", metavar="STRATEGY", help="print the TugOfWar history of one factor")
    return p


def main(argv: list[str] | None = None) -> int:
    """Entry point for the ``tugofwar-monitor`` console script."""
    args = build_parser().parse_args(argv)
    series = load_library(args.library)
    if args.history:
        s = series[args.history]
        tow = tugofwar(s, args.history in OVERNIGHT_FACTORS, args.half_life)
        print(tow.rename("tugofwar").to_frame().to_string())
        return 0
    factors = (
        pd.read_csv(args.factors, parse_dates=["month"]).set_index("month")
        if args.factors
        else None
    )
    snap = monitor_snapshot(
        series, args.half_life, OVERNIGHT_FACTORS, window=args.window, factors=factors
    )
    snap["as_of"] = pd.to_datetime(snap["as_of"]).dt.strftime("%Y-%m")
    with pd.option_context("display.float_format", "{:.4f}".format, "display.width", 120):
        print(snap.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
