"""
Phase 5a: BCTC numeric feature candidates (filing level).
Cleans OCR unit errors (1000^k scale) and builds ratio / growth / quality / surprise features.
Every lagged value comes from an earlier period whose available_at <= the current filing's available_at.
Output: BCTC_Done/finstar/05a_bctc_numeric_filing.parquet (one row per filing_id).
"""

import os
import re
import sys

import numpy as np
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
DATASET = os.path.join(BASE_DIR, "BCTC_Done", "bctc_multimodal_dataset.parquet")
VERSIONS = os.path.join(BASE_DIR, "BCTC_Done", "bctc_multimodal_versions.parquet")
OUTPUT = os.path.join(BASE_DIR, "BCTC_Done", "finstar", "05a_bctc_numeric_filing.parquet")

TA = "total_assets_ty_vnd"
TA_RANGE = (3.0, 6.7)  # log10 tỷ VND: 1.000 tỷ .. 5 triệu tỷ covers all 48 large caps
# Plausible |x / total_assets| for one quarter (CFO is YTD so allows more). Each band spans at most
# 3 decades so exactly one 1000^k lands in it: a whole ticker with wrong units cannot mislead the choice.
RATIO_BANDS = {
    "equity_ty_vnd": (10 ** -2.5, 1.0),
    "revenue_ty_vnd": (10 ** -2.5, 10 ** 0.5),
    # Some filings report YTD profit instead of the quarter, so allow up to ~30% of assets.
    "ebt_ty_vnd": (10 ** -3.5, 10 ** -0.5),
    "npat_ty_vnd": (10 ** -3.5, 10 ** -0.5),
    "npat_parent_ty_vnd": (10 ** -3.5, 10 ** -0.5),
    "cfo_ty_vnd": (10 ** -3.5, 10 ** -0.5),
}
# Stock items must also sit within 10x of the ticker's typical ratio; flows are too volatile for that.
STRICT_RATIO = {"equity_ty_vnd"}
# A reported zero is real for flows (break-even, no cash flow) but OCR garbage for balances.
ZERO_OK = {"ebt_ty_vnd", "npat_ty_vnd", "npat_parent_ty_vnd", "cfo_ty_vnd"}
KS = np.arange(-3, 4)
TRAIN_END = pd.Timestamp("2024-12-31 23:59:59", tz="UTC")

FEATURES = [
    "log_total_assets", "log_equity",
    "roa_q", "roe_q", "roa_ttm", "roe_ttm", "net_margin", "ebt_margin", "tax_burden", "minority_share",
    "rev_yoy", "npat_yoy", "rev_qoq", "npat_ttm_yoy", "asset_yoy", "equity_yoy",
    "accruals", "cfo_to_ta", "cfo_to_npat",
    "debt_to_equity", "leverage", "d_leverage_yoy",
    "sue",
    "d_roe_yoy", "d_roa_yoy", "d_asset_turnover_yoy",
    "fscore_partial",
    "is_bank", "is_q4",
]


def _closest_k(log_x, ref, allowed):
    """Pick k in KS (allowed[k] True) whose log_x + 3k is closest to ref; NaN if none."""
    cand = log_x[:, None] + 3 * KS[None, :]
    dist = np.where(allowed, np.abs(cand - ref[:, None]), np.inf)
    best = dist.argmin(axis=1)
    k = KS[best].astype(float)
    k[~np.isfinite(dist.min(axis=1))] = np.nan
    return k, dist.min(axis=1)


def _train_median(values, df):
    """Per-ticker median from filings published by the train end, so val/test filings never steer cleaning.
    Tickers with no such filing fall back to their full history."""
    values = pd.Series(np.asarray(values, dtype=float))
    early = pd.to_datetime(df.available_at, utc=True).le(TRAIN_END).to_numpy()
    tick = df.ticker.to_numpy()
    ref = values.where(early).groupby(tick).transform("median")
    return ref.fillna(values.groupby(tick).transform("median")).to_numpy()


def clean_scale(df):
    """Fix values off by 1000^k (OCR unit errors); null values no k can fix. Returns (df, stats)."""
    df = df.copy()
    stats = {}
    # 0. LLM extraction hallucinates digit runs (e.g. 4.555.555.555.555 triệu). Five equal non-zero digits in a
    # row is ~0.1% likely for a real figure; zero runs are excluded because rounded figures are common.
    for col in [TA, *RATIO_BANDS]:
        run = []
        for v in df[col]:
            if pd.notna(v):
                run.append(bool(re.search(r"([1-9])\1{4,}", f"{abs(v):.2f}".replace(".", ""))))
            else:
                run.append(False)
        stats.setdefault("digit_run_nulled", {})[col] = int(sum(run))
        df[col] = df[col].mask(np.array(run))
    # 1. Total assets: shift into TA_RANGE, then snap to the ticker's typical size.
    lg = np.log10(df[TA].where(df[TA] > 0)).to_numpy()
    cand = lg[:, None] + 3 * KS[None, :]
    in_range = (cand >= TA_RANGE[0]) & (cand <= TA_RANGE[1])
    # Two k can fit TA_RANGE (it spans 3.7 decades); prefer the smallest correction.
    first_k = KS[np.where(in_range, np.abs(KS)[None, :], 99).argmin(axis=1)]
    ref = _train_median(pd.Series(lg + 3 * first_k).where(in_range.any(axis=1)), df)
    k, dist = _closest_k(lg, ref, in_range)
    k[dist > 0.5] = np.nan  # > ~3x from the ticker's typical size: OCR garbage, not a unit slip
    fixed = df[TA] * 1000.0 ** k
    stats[TA] = {"rescaled": int(np.sum(np.nan_to_num(k) != 0)), "nulled": int((df[TA].notna() & fixed.isna()).sum())}
    df[TA] = fixed

    # 2. Other items: ratio to cleaned TA must land in the column's band.
    for col, (lo, hi) in RATIO_BANDS.items():
        x = df[col]
        lx = np.log10((x.abs() / df[TA]).where(x != 0)).to_numpy()
        cand = lx[:, None] + 3 * KS[None, :]
        ok = (cand >= np.log10(lo)) & (cand <= np.log10(hi))
        in_band = pd.Series(np.where(ok[:, KS == 0].ravel(), lx, np.nan))
        ref = _train_median(in_band, df)
        ref = np.where(np.isnan(ref), in_band.median(), ref)
        k, dist = _closest_k(lx, ref, ok)
        if col in STRICT_RATIO:
            k[dist > 1.0] = np.nan
        k[(x == 0).to_numpy()] = 0 if col in ZERO_OK else np.nan
        new = x * 1000.0 ** k
        stats[col] = {"rescaled": int(np.sum(np.nan_to_num(k) != 0)), "nulled": int((x.notna() & new.isna()).sum())}
        df[col] = new
    df["liabilities_ty_vnd"] = df[TA] - df["equity_ty_vnd"]
    return df, stats


def lag(df, values, n):
    """Value of the same ticker n quarters earlier, only if it was published no later than this filing."""
    prev = pd.DataFrame({"ticker": df.ticker.values, "pidx": df.pidx.values + n,
                         "_v": np.asarray(values, dtype=float), "_avail": df.available_at.array})
    m = df[["ticker", "pidx", "available_at"]].merge(prev, on=["ticker", "pidx"], how="left")
    ok = m["_avail"].notna() & m.available_at.notna() & (m["_avail"] <= m.available_at)
    return m["_v"].where(ok).to_numpy()


def _div(a, b, positive_b=False):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    bad = (b <= 0) if positive_b else (b == 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(bad | np.isnan(b), np.nan, a / b)


def _material(x, scale):
    # Denominators below 0.1% of total assets make ratios explode meaninglessly.
    x = np.asarray(x, dtype=float)
    return np.where(np.abs(x) >= 1e-3 * np.asarray(scale, dtype=float), x, np.nan)


def _growth(x, x0, scale):
    x0 = _material(x0, scale)
    return _div(np.asarray(x) - x0, np.abs(x0))


def build_features(df):
    """df: cleaned filings with ticker, year, quarter ('Q1'..'Q4'), sector, available_at and *_ty_vnd columns."""
    df = df.copy()
    df["q"] = df.quarter.astype(str).str.extract(r"(\d)")[0].astype(int)
    df["pidx"] = df.year.astype(int) * 4 + df.q - 1
    if df.duplicated(["ticker", "pidx"]).any():
        raise ValueError("Duplicate (ticker, period) filings.")
    df["available_at"] = pd.to_datetime(df.available_at, utc=True)
    df = df.sort_values(["ticker", "pidx"]).reset_index(drop=True)
    ta, eq = df.total_assets_ty_vnd.to_numpy(), df.equity_ty_vnd.to_numpy()
    rev, npat, ebt = df.revenue_ty_vnd.to_numpy(), df.npat_ty_vnd.to_numpy(), df.ebt_ty_vnd.to_numpy()
    liab = df.liabilities_ty_vnd.to_numpy()

    # CFO is reported year-to-date: quarter value = YTD_q - YTD_{q-1}, Q1 as is.
    ytd = df.cfo_ty_vnd.to_numpy()
    cfo = np.where(df.q == 1, ytd, ytd - lag(df, ytd, 1))

    def ttm(x):
        return x + lag(df, x, 1) + lag(df, x, 2) + lag(df, x, 3)

    npat_ttm, rev_ttm, cfo_ttm = ttm(npat), ttm(rev), ttm(cfo)
    ta4, eq4 = lag(df, ta, 4), lag(df, eq, 4)
    avg_ta, avg_eq = (ta + ta4) / 2, (eq + eq4) / 2

    f = pd.DataFrame(index=df.index)
    f["log_total_assets"] = np.log(np.where(ta > 0, ta, np.nan))
    f["log_equity"] = np.log(np.where(eq > 0, eq, np.nan))
    f["roa_q"] = _div(npat, ta, True)
    f["roe_q"] = _div(npat, eq, True)
    f["roa_ttm"] = _div(npat_ttm, avg_ta, True)
    f["roe_ttm"] = _div(npat_ttm, avg_eq, True)
    f["net_margin"] = _div(npat, _material(rev, ta), True)
    f["ebt_margin"] = _div(ebt, _material(rev, ta), True)
    f["tax_burden"] = _div(npat, _material(ebt, ta), True)
    f["minority_share"] = 1 - _div(df.npat_parent_ty_vnd, _material(npat, ta), True)

    f["rev_yoy"] = _growth(rev, lag(df, rev, 4), ta)
    f["npat_yoy"] = _growth(npat, lag(df, npat, 4), ta)
    f["rev_qoq"] = _growth(rev, lag(df, rev, 1), ta)
    f["npat_ttm_yoy"] = _growth(npat_ttm, lag(df, npat_ttm, 4), ta)
    f["asset_yoy"] = _growth(ta, ta4, ta)
    f["equity_yoy"] = _growth(eq, eq4, ta)

    f["accruals"] = _div(npat_ttm - cfo_ttm, avg_ta, True)
    f["cfo_to_ta"] = _div(cfo_ttm, avg_ta, True)
    f["cfo_to_npat"] = _div(cfo_ttm, _material(npat_ttm, avg_ta), True)

    f["debt_to_equity"] = _div(liab, eq, True)
    f["leverage"] = _div(ta, eq, True)
    f["d_leverage_yoy"] = f.leverage - lag(df, f.leverage, 4)

    # Standardised unexpected earnings: seasonal change / std of the previous 8 seasonal changes (>= 4).
    seasonal = npat - lag(df, npat, 4)
    hist = np.column_stack([lag(df, seasonal, k) for k in range(1, 9)])
    enough = np.sum(~np.isnan(hist), axis=1) >= 4
    with np.errstate(invalid="ignore"):
        sd = np.where(enough, np.nanstd(np.where(enough[:, None], hist, 0.0), axis=1, ddof=1), np.nan)
    f["sue"] = np.clip(_div(seasonal, sd, True), -10, 10)  # tiny history std otherwise explodes

    f["d_roe_yoy"] = f.roe_ttm - lag(df, f.roe_ttm, 4)
    f["d_roa_yoy"] = f.roa_ttm - lag(df, f.roa_ttm, 4)
    turnover = _div(rev_ttm, avg_ta, True)
    f["d_asset_turnover_yoy"] = turnover - lag(df, turnover, 4)

    # Piotroski signals computable from these fields (6 of 9); share of passed signals, needs >= 4 known.
    signals = pd.DataFrame({
        "roa_pos": f.roa_ttm > 0, "cfo_pos": cfo_ttm > 0, "d_roa_pos": f.d_roa_yoy > 0,
        "cfo_gt_npat": cfo_ttm > npat_ttm, "d_lev_neg": f.d_leverage_yoy < 0, "d_turn_pos": f.d_asset_turnover_yoy > 0,
    }).astype(float)
    known = pd.DataFrame({
        "roa_pos": f.roa_ttm, "cfo_pos": cfo_ttm, "d_roa_pos": f.d_roa_yoy, "cfo_gt_npat": cfo_ttm - npat_ttm,
        "d_lev_neg": f.d_leverage_yoy, "d_turn_pos": f.d_asset_turnover_yoy,
    }).notna()
    f["fscore_partial"] = signals.where(known).mean(axis=1).where(known.sum(axis=1) >= 4)

    f["is_bank"] = (df.sector == "BANKING").astype(float)
    f["is_q4"] = (df.q == 4).astype(float)
    f = f.replace([np.inf, -np.inf], np.nan)

    keys = df[["filing_id", "ticker", "year", "quarter", "period_end_date", "sector"]]
    return pd.concat([keys, f[FEATURES]], axis=1)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    raw = pd.read_parquet(DATASET)
    # available_at lives on the version rows; filings without a version keep NaT and never feed a lag.
    versions = pd.read_parquet(VERSIONS, columns=["filing_id", "available_at"])
    raw = raw.drop(columns=["available_at"]).merge(versions, on="filing_id", how="left", validate="one_to_one")
    clean, stats = clean_scale(raw)
    feats = build_features(clean)
    feats.to_parquet(OUTPUT, index=False)
    print(f"Wrote {OUTPUT}: {feats.shape}")
    print("Unit cleaning (rescaled / nulled):")
    print("Digit-run hallucinations nulled:", stats.pop("digit_run_nulled"))
    for col, s in stats.items():
        print(f"  {col}: {s['rescaled']} / {s['nulled']}")
    print("Coverage %:")
    print((feats[FEATURES].notna().mean() * 100).round(1).to_string())


if __name__ == "__main__":
    main()
