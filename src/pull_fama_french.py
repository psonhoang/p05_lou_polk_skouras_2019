"""Pull Fama-French factors and benchmark portfolios from Ken French's library.

Public data, no credentials. Files (CSV inside zip archives):
  * F-F_Research_Data_Factors        monthly mkt_rf, smb, hml, rf
  * F-F_Research_Data_Factors_daily  daily mkt_rf, smb, hml, rf
  * F-F_Momentum_Factor_daily        daily umd (for the Carhart 4-factor IVOL)
  * Portfolios_Formed_on_ME          monthly VW size deciles (validation)
  * 10_Portfolios_Prior_12_2         monthly VW momentum deciles (validation)

All returns are converted from percent to decimals. Each output is a parquet
file in DATA_DIR indexed by date (monthly dates are month ends).
"""

from __future__ import annotations

import io
import json
import re
import zipfile
from hashlib import sha256
from pathlib import Path

import pandas as pd

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
BASE_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = {
    "ff3_monthly": "F-F_Research_Data_Factors_CSV.zip",
    "ff3_daily": "F-F_Research_Data_Factors_daily_CSV.zip",
    "umd_daily": "F-F_Momentum_Factor_daily_CSV.zip",
    "me_deciles": "Portfolios_Formed_on_ME_CSV.zip",
    "bm_deciles": "Portfolios_Formed_on_BE-ME_CSV.zip",
    "mom_deciles": "10_Portfolios_Prior_12_2_CSV.zip",
}


def parse_french_csv(text: str) -> pd.DataFrame:
    """Parse the FIRST data block of a Ken French CSV file.

    The first block is monthly (YYYYMM) or daily (YYYYMMDD) value-weighted
    returns. Annual blocks and equal-weighted blocks that follow are ignored.
    Returns decimals, indexed by Timestamp (month end for monthly data).

    >>> parse_french_csv("junk\\n,Mkt-RF,RF\\n199301,1.00,0.25\\n199302,-2.00,0.25\\n\\n Annual\\n").round(4).values.tolist()
    [[0.01, 0.0025], [-0.02, 0.0025]]
    """
    lines = text.splitlines()
    header_idx = None
    for i, line in enumerate(lines):
        nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if line.startswith(",") and re.match(r"^\d{6,8}\s*,", nxt):
            header_idx = i
            break
    if header_idx is None:
        raise ValueError("no data block found")
    header = [h.strip() for h in lines[header_idx].split(",")]
    rows = []
    for line in lines[header_idx + 1 :]:
        if not re.match(r"^\s*\d{6,8}\s*,", line):
            break
        rows.append([x.strip() for x in line.split(",")])
    df = pd.DataFrame(rows, columns=["date"] + header[1:])
    if len(df["date"].iloc[0]) == 6:
        idx = pd.to_datetime(df["date"], format="%Y%m") + pd.offsets.MonthEnd(0)
    else:
        idx = pd.to_datetime(df["date"], format="%Y%m%d")
    out = df.drop(columns="date").apply(pd.to_numeric, errors="coerce") / 100.0
    out.index = pd.DatetimeIndex(idx, name="date")
    return out.replace([-99.99 / 100, -999 / 100], float("nan"))


def standardize_factor_names(df: pd.DataFrame) -> pd.DataFrame:
    """Rename French columns to snake_case (mkt_rf, smb, hml, rf, umd)."""
    ren = {"Mkt-RF": "mkt_rf", "SMB": "smb", "HML": "hml", "RF": "rf", "Mom": "umd"}
    df = df.rename(columns={c: ren.get(c, c) for c in df.columns})
    if "umd" not in df.columns and len(df.columns) == 1 and "mom" in df.columns[0].lower():
        df.columns = ["umd"]
    return df


def download(name: str) -> str:
    """Download one zip from Ken French's site and return the CSV text."""
    import requests

    resp = requests.get(BASE_URL + FILES[name], timeout=120)
    resp.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        member = zf.namelist()[0]
        return zf.read(member).decode("latin-1")


def pull_all() -> None:
    """Download every file and save tidy parquet copies."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    sources = {}
    for name, filename in FILES.items():
        text = download(name)
        df = standardize_factor_names(parse_french_csv(text))
        sources[name] = {
            "url": BASE_URL + filename,
            "sha256_csv": sha256(text.encode("latin-1")).hexdigest(),
            "start": str(df.index.min().date()),
            "end": str(df.index.max().date()),
        }
        df.to_parquet(DATA_DIR / f"french_{name}.parquet")
        print(name, df.index.min().date(), df.index.max().date(), list(df.columns)[:6])
    (DATA_DIR / "french_manifest.json").write_text(
        json.dumps(sources, indent=2) + "\n", encoding="utf-8"
    )


def load_french(name: str) -> pd.DataFrame:
    """Load a cached Ken French dataset by short name (see FILES)."""
    return pd.read_parquet(DATA_DIR / f"french_{name}.parquet")


if __name__ == "__main__":
    pull_all()
