"""Run the extension WITHOUT WRDS credentials, from public inputs only.

Readers without a WRDS subscription can reproduce the extension (TugOfWar
in-sample fit, frozen-coefficient out-of-sample test, regime tests, monitor)
from two public inputs:

1. the project's published factor library (portfolio-level monthly returns,
   ``data_manual/factor_library_public.csv``), committed only once the
   instructor confirms that releasing these aggregates is allowed; and
2. Fama-French factors downloaded from Ken French's website.

The CRSP value-weighted market used as a control is replaced by the French
market return (Mkt-RF + RF), which tracks it closely (see the validation
table). Outputs go to ``_output/public_fallback/`` and never overwrite the
main pipeline's outputs.

Usage: python src/public_fallback.py [path/to/factor_library.csv]
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from settings import config

MANUAL_DIR = Path(config("MANUAL_DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
DEFAULT_LIBRARY = MANUAL_DIR / "factor_library_public.csv"


def series_from_library(lib: pd.DataFrame, market: pd.Series) -> dict[str, pd.DataFrame]:
    """Rebuild the extension's {strategy: ret/ret_on/ret_id} inputs from the library CSV.

    >>> lib = pd.DataFrame({"month": ["2000-01-31"], "strategy": ["MOM"], "close": [0.02],
    ...                     "overnight": [0.03], "intraday": [-0.01]})
    >>> out = series_from_library(lib, pd.Series([0.01], index=pd.to_datetime(["2000-01-31"])))
    >>> sorted(out), out["MOM"].columns.tolist()
    (['CRSP', 'MOM'], ['ret', 'ret_on', 'ret_id'])
    """
    lib = lib.assign(month=pd.to_datetime(lib["month"]))
    out = {
        name: g.set_index("month")
        .rename(columns={"close": "ret", "overnight": "ret_on", "intraday": "ret_id"})[
            ["ret", "ret_on", "ret_id"]
        ]
        .sort_index()
        for name, g in lib.groupby("strategy")
    }
    # market control: French market return; components unknown publicly, so NaN
    out["CRSP"] = pd.DataFrame({"ret": market, "ret_on": float("nan"), "ret_id": float("nan")})
    return out


def main(path: Path = DEFAULT_LIBRARY) -> None:
    """Download public factors if needed and run the extension on the library."""
    if not path.exists():
        raise SystemExit(
            f"{path} not found. It is published after the instructor approves releasing "
            "portfolio-level aggregates; until then this fallback has no input."
        )
    from exhibit_common import load_monthly_factors

    try:
        factors = load_monthly_factors()
    except FileNotFoundError:
        from pull_fama_french import pull_all

        pull_all()
        factors = load_monthly_factors()
    market = factors["mkt_rf"] + factors["rf"]
    series = series_from_library(pd.read_csv(path), market)

    from run_extension import main as run_extension

    run_extension(series=series, out_dir=OUTPUT_DIR / "public_fallback")
    print(f"extension outputs written to {OUTPUT_DIR / 'public_fallback'}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_LIBRARY)
