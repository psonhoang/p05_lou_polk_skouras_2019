"""Build the monthly stock-characteristic panel used for Table 2 sorts (tidy only).

Every characteristic in row (permno, month t) uses only information available
at the END of month t; portfolio code later shifts it by one month, so a
stock's month-t characteristic sorts its month t+1 return.

Characteristics (Table 2 caption, pp. 199-203):
  me        market cap at end of t                         (ME, long small)
  bm        BE(fiscal year y-1) / ME(December y-1), FF timing   (BM, long high)
  mom       cumulative return t-11..t-1 (skip t)            (MOM, long high)
  sue       latest SUE announced in (t-3m, t]               (SUE, long high)
  indmom    12-month VW return of the stock's MG industry   (INDMOM, long high)
  roe       IB / lagged BE                                   (ROE, long high)
  inv       asset growth                                     (INV, long low)
  beta      Dimson beta, daily, 12 months, 3 lags summed    (BETA, long low)
  ivol      daily Carhart-4 residual s.d., 12 months         (IVOL, long low)
  issue     log change in split-adjusted shares, prior year (ISSUE, long low)
  accruals  modified-Jones discretionary accruals            (ACCRUALS, long low)
  turnover  mean daily turnover over months t-11..t          (TURNOVER, long low)
  str       return in month t                                (STR, long low)
Output: ``_data/characteristics.parquet``.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from settings import config

DATA_DIR = Path(config("DATA_DIR"))
MANUAL_DIR = Path(config("MANUAL_DATA_DIR"))


# ----------------------------------------------------------------- rolling regressions
def rolling_ols_month_ends(
    dates: np.ndarray,
    y: np.ndarray,
    X: np.ndarray,
    month_ends: np.ndarray,
    window_months: int = 12,
    min_obs: int = 120,
) -> tuple[np.ndarray, np.ndarray]:
    """OLS of y on [1, X] over trailing calendar windows ending at month ends.

    Window for month end m is (m - window_months months, m]. Uses cumulative
    sums of cross-products, so the cost is linear in the number of days.
    Rows with any NaN are excluded. Returns (coefficients incl. constant,
    residual standard deviation) with NaN where fewer than ``min_obs`` days.
    """
    n, k = X.shape[0], X.shape[1] + 1
    Z = np.column_stack([np.ones(n), X])
    valid = ~(np.isnan(y) | np.isnan(Z).any(axis=1))
    Zv = np.where(valid[:, None], Z, 0.0)
    yv = np.where(valid, y, 0.0)
    zz = np.einsum("ti,tj->tij", Zv, Zv).reshape(n, k * k)
    zy = Zv * yv[:, None]

    def cs(a: np.ndarray) -> np.ndarray:
        """Cumulative sum with a leading zero row (window sums by differencing)."""
        return np.concatenate([np.zeros((1,) + a.shape[1:]), np.cumsum(a, axis=0)], axis=0)

    C_zz, C_zy, C_yy, C_n = cs(zz), cs(zy), cs(yv**2), cs(valid.astype(float))
    ends = np.searchsorted(dates, month_ends, side="right")
    starts_t = (pd.DatetimeIndex(month_ends) - pd.DateOffset(months=window_months)).to_numpy()
    starts = np.searchsorted(dates, starts_t, side="right")
    nobs = C_n[ends] - C_n[starts]
    XtX = (C_zz[ends] - C_zz[starts]).reshape(-1, k, k)
    Xty = C_zy[ends] - C_zy[starts]
    yty = C_yy[ends] - C_yy[starts]
    coefs = np.full((len(month_ends), k), np.nan)
    sd = np.full(len(month_ends), np.nan)
    ok = nobs >= min_obs
    if ok.any():
        try:
            b = np.linalg.solve(XtX[ok], Xty[ok][..., None])[..., 0]
        except np.linalg.LinAlgError:
            b = np.stack(
                [
                    np.linalg.lstsq(A, v, rcond=None)[0]
                    for A, v in zip(XtX[ok], Xty[ok], strict=False)
                ]
            )
        ssr = yty[ok] - np.einsum("mi,mi->m", b, Xty[ok])
        coefs[ok] = b
        sd[ok] = np.sqrt(np.maximum(ssr, 0.0) / (nobs[ok] - k))
    return coefs, sd


def daily_factor_frame() -> pd.DataFrame:
    """Daily mkt_rf (with 3 lags), smb, hml, umd, rf from Ken French files."""
    from pull_fama_french import load_french

    f = load_french("ff3_daily").join(load_french("umd_daily"), how="left")
    f = f.sort_index()
    for lag in range(1, config("BETA_DIMSON_LAGS") + 1):
        f[f"mkt_rf_l{lag}"] = f["mkt_rf"].shift(lag)
    return f


def beta_ivol_for_year(comp: pd.DataFrame, factors: pd.DataFrame, year: int) -> pd.DataFrame:
    """Beta and ivol at each month end of ``year`` for every stock.

    ``comp`` must contain daily permno, date, ret for years year-1 and year.
    """
    d = comp.merge(factors, left_on="date", right_index=True, how="inner")
    d["ex"] = d["ret"] - d["rf"]
    d = d.sort_values(["permno", "date"])
    lags = [f"mkt_rf_l{i}" for i in range(1, config("BETA_DIMSON_LAGS") + 1)]
    month_ends = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="ME").to_numpy()
    min_obs = config("MIN_DAILY_OBS_12M")
    rows = []
    for permno, g in d.groupby("permno", sort=False):
        dates = g["date"].to_numpy()
        y = g["ex"].to_numpy(float)
        cb, _ = rolling_ols_month_ends(
            dates, y, g[["mkt_rf"] + lags].to_numpy(float), month_ends, min_obs=min_obs
        )
        _, sd = rolling_ols_month_ends(
            dates,
            y,
            g[["mkt_rf", "smb", "hml", "umd"]].to_numpy(float),
            month_ends,
            min_obs=min_obs,
        )
        rows.append(
            pd.DataFrame(
                {
                    "permno": permno,
                    "month": month_ends,
                    "beta": cb[:, 1:].sum(axis=1),
                    "ivol": sd,
                }
            )
        )
    out = pd.concat(rows, ignore_index=True)
    return out


# ----------------------------------------------------------------- monthly-panel signals
def rolling_compound(
    panel: pd.DataFrame, col: str, start_lag: int, end_lag: int, min_obs: int
) -> pd.Series:
    """Compound ``col`` over months t-start_lag..t-end_lag on an exact calendar."""
    p = panel[["permno", "month", col]].copy()
    p["mi"] = p["month"].dt.year * 12 + p["month"].dt.month
    base = p.set_index(["permno", "mi"])[col]
    logs, counts = 0.0, 0
    for lag in range(end_lag, start_lag + 1):
        v = base.reindex(pd.MultiIndex.from_arrays([p["permno"], p["mi"] - lag])).to_numpy()
        logs = logs + np.where(np.isnan(v), 0.0, np.log1p(v))
        counts = counts + (~np.isnan(v)).astype(int)
    out = np.expm1(logs)
    return pd.Series(np.where(counts >= min_obs, out, np.nan), index=panel.index)


def rolling_mean_months(panel: pd.DataFrame, col: str, n: int, min_obs: int) -> pd.Series:
    """Mean of ``col`` over months t-n+1..t on an exact calendar."""
    p = panel[["permno", "month", col]].copy()
    p["mi"] = p["month"].dt.year * 12 + p["month"].dt.month
    base = p.set_index(["permno", "mi"])[col]
    vals = np.column_stack(
        [
            base.reindex(pd.MultiIndex.from_arrays([p["permno"], p["mi"] - lag])).to_numpy()
            for lag in range(n)
        ]
    )
    cnt = (~np.isnan(vals)).sum(axis=1)
    with np.errstate(invalid="ignore"):
        mean = np.nanmean(np.where(cnt[:, None] > 0, vals, 0.0), axis=1)
    return pd.Series(np.where(cnt >= min_obs, mean, np.nan), index=panel.index)


def mg_industry(sic: pd.Series) -> pd.Series:
    """Moskowitz-Grinblatt (1999) 20-industry code from 4-digit SIC.

    Mapping in data_manual/mg20_industries.csv (sic2 ranges).
    """
    m = pd.read_csv(MANUAL_DIR / "mg20_industries.csv")
    sic2 = (pd.to_numeric(sic, errors="coerce") // 100).astype("Int64")
    out = pd.Series(pd.NA, index=sic.index, dtype="Int64")
    for _, r in m.iterrows():
        out[(sic2 >= r["sic2_lo"]) & (sic2 <= r["sic2_hi"])] = r["industry"]
    out = out.fillna(int(m["industry"].max()) + 1)  # "Other"
    return out


def industry_momentum(panel: pd.DataFrame) -> pd.Series:
    """12-month (t-11..t) VW industry return, assigned to each stock-month.

    Industry returns are value-weighted with previous-month market caps.
    """
    p = panel[["permno", "month", "ret", "me", "siccd"]].copy()
    p["ind"] = mg_industry(p["siccd"]).astype(int)
    p["mi"] = p["month"].dt.year * 12 + p["month"].dt.month
    p["w"] = (
        p.set_index(["permno", "mi"])["me"]
        .reindex(pd.MultiIndex.from_arrays([p["permno"], p["mi"] - 1]))
        .to_numpy()
    )
    q = p.dropna(subset=["ret", "w"])
    num = (q["ret"] * q["w"]).groupby([q["ind"], q["month"]]).sum()
    den = q["w"].groupby([q["ind"], q["month"]]).sum()
    ind = (num / den).rename("r").reset_index().rename(columns={"ind": "permno"})
    ind["indmom"] = rolling_compound(ind, "r", 11, 0, 10)
    look = ind.set_index(["permno", "month"])["indmom"]
    return pd.Series(
        look.reindex(pd.MultiIndex.from_arrays([p["ind"], p["month"]])).to_numpy(),
        index=panel.index,
    )


def attach_compustat(panel: pd.DataFrame, comp: pd.DataFrame) -> pd.DataFrame:
    """As-of merge of annual characteristics by availability date; add bm."""
    comp = comp.dropna(subset=["permno"]).astype({"permno": "int64"}).sort_values("available_from")
    left = panel[["permno", "month"]].astype({"permno": "int64"}).reset_index().sort_values("month")
    merged = pd.merge_asof(
        left,
        comp,
        left_on="month",
        right_on="available_from",
        by="permno",
        direction="backward",
    )
    stale = merged["month"] > merged["available_from"] + pd.DateOffset(months=12)
    cols = ["be", "roe", "inv", "issue", "accruals"]
    merged.loc[stale, cols] = np.nan
    merged["dec_month"] = pd.to_datetime(
        merged["datadate"].dt.year.astype("Int64").astype(str) + "-12-31",
        errors="coerce",
    )
    me = (
        panel[["permno", "month", "me"]]
        .astype({"permno": "int64"})
        .rename(columns={"month": "dec_month", "me": "me_dec"})
    )
    merged = merged.merge(me, on=["permno", "dec_month"], how="left")
    merged["bm"] = merged["be"] / merged["me_dec"]
    return merged.set_index("index").reindex(panel.index)[["roe", "inv", "issue", "accruals", "bm"]]


def attach_sue(panel: pd.DataFrame, sue: pd.DataFrame) -> pd.Series:
    """Most recent SUE announced in the three months up to month end t."""
    left = panel[["permno", "month"]].astype({"permno": "int64"}).reset_index().sort_values("month")
    s = sue.dropna(subset=["permno"]).astype({"permno": "int64"}).sort_values("anndats")
    merged = pd.merge_asof(
        left,
        s,
        left_on="month",
        right_on="anndats",
        by="permno",
        direction="backward",
        tolerance=pd.Timedelta(days=92),
    )
    return merged.set_index("index").reindex(panel.index)["sue"]


def main() -> None:
    """Assemble and save the characteristics panel."""
    from clean_crsp import load_components, load_monthly_panel
    from pull_crsp import daily_years

    panel = load_monthly_panel()
    out = panel[["permno", "month", "me", "ret", "ret_on", "ret_id", "prc", "is_nyse"]].copy()
    out["str"] = panel["ret"]
    out["mom"] = rolling_compound(panel, "ret", 11, 1, 8)
    out["turnover"] = rolling_mean_months(panel, "turnover", 12, 6)
    out["indmom"] = industry_momentum(panel)

    factors = daily_factor_frame()
    years = daily_years()
    bi = []
    for year in years[1:]:
        comp = pd.concat([load_components(y, ["permno", "date", "ret"]) for y in (year - 1, year)])
        bi.append(beta_ivol_for_year(comp, factors, year))
        print("beta/ivol", year)
    bi = pd.concat(bi, ignore_index=True)
    out = out.merge(bi, on=["permno", "month"], how="left")

    comp_path = DATA_DIR / "compustat_characteristics.parquet"
    if comp_path.exists():
        out[["roe", "inv", "issue", "accruals", "bm"]] = attach_compustat(
            out, pd.read_parquet(comp_path)
        ).to_numpy()
    sue_path = DATA_DIR / "sue.parquet"
    out["sue"] = attach_sue(out, pd.read_parquet(sue_path)) if sue_path.exists() else np.nan
    out.to_parquet(DATA_DIR / "characteristics.parquet", index=False)


if __name__ == "__main__":
    main()
