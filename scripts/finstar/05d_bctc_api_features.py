"""
Phase 5d: BCTC numeric features from the Vietcap IQ statements (BCTC_Done/vietcap_statements_quarterly.parquet,
fetched by BCTC_Crawler/scripts/fetch_vietcap_statements.py). Replaces 05a as the model's numeric source: provider
values are quarterly (cash flow included) and free of OCR unit slips; 05a is kept only to clean OCR for reconciliation.

Two feature sets, NaN outside their group (banks and non-banks never share a slot):
  c_*  non-financial and securities/insurance issuers   b_*  banks (TT49 statements)
Point in time: a provider quarter counts from the end of its latest section publicDate (Q2/Q4 publicDate is the
reviewed/audited report, later than the quarterly filing). A filing's effective available_at is
max(publication available_at, provider date); lags only use quarters published by then.
Outputs:
  data/05d_bctc_api_filing.parquet           one row per filing_id with available_at_eff and the features
  data/05d_bctc_api_facts.parquet            raw figures for the explanation fact sheet (not model inputs)
  reports/bctc_ocr_vs_api_reconciliation.csv / .md
"""

import importlib.util
import os
import sys

import numpy as np
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
API = os.path.join(ROOT_DIR, "BCTC_Crawler", "BCTC_Done", "vietcap_statements_quarterly.parquet")
OUTPUT = os.path.join(BASE_DIR, "BCTC_Done", "finstar", "05d_bctc_api_filing.parquet")
FACTS = os.path.join(BASE_DIR, "BCTC_Done", "finstar", "05d_bctc_api_facts.parquet")
RECON_CSV = os.path.join(BASE_DIR, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports", "bctc_ocr_vs_api_reconciliation.csv")
RECON_MD = os.path.join(BASE_DIR, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports", "bctc_ocr_vs_api_reconciliation.md")
RECON_TOL = 0.02

_spec = importlib.util.spec_from_file_location("bctc_numeric", os.path.join(BASE_DIR, "scripts", "finstar", "05a_bctc_numeric_features.py"))
ocr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ocr)
lag, _div, _growth, _material = ocr.lag, ocr._div, ocr._growth, ocr._material

CORP_FEATURES = ["c_sue", "c_npat_yoy", "c_rev_yoy", "c_d_gross_margin_yoy", "c_d_roe_yoy", "c_accruals",
                 "c_asset_yoy", "c_net_debt_to_equity", "c_inv_minus_sales_growth", "c_fscore"]
BANK_FEATURES = ["b_sue", "b_npat_yoy", "b_ppop_yoy", "b_credit_growth_yoy", "b_d_nim_yoy", "b_npl_ratio",
                 "b_d_npl_yoy", "b_credit_cost_ttm", "b_llr_coverage", "b_casa", "b_cost_to_income", "b_d_roe_yoy"]
FEATURES = CORP_FEATURES + BANK_FEATURES
SECTION_DATES = ["balance_sheet_public_date", "income_statement_public_date", "cash_flow_public_date", "note_public_date"]
# OCR column (tỷ VND, cleaned by 05a) -> provider field (VND). Revenue is compared for non-banks only.
RECON_FIELDS = {"total_assets_ty_vnd": "bsa53", "equity_ty_vnd": "bsa78", "revenue_ty_vnd": "isa3",
                "npat_ty_vnd": "isa20", "npat_parent_ty_vnd": "isa22", "cfo_ty_vnd": "cfa18"}


def provider_available_at(api):
    """End of the latest section publicDate, Vietnam time, in UTC; usable from the next session on."""
    day = api[SECTION_DATES].apply(pd.to_datetime).max(axis=1)
    return (day + pd.Timedelta(hours=23, minutes=59)).dt.tz_localize("Asia/Ho_Chi_Minh").dt.tz_convert("UTC")


def sue(df, x):
    """Seasonal change / std of the previous 8 seasonal changes (>= 4 known), clipped to +-10."""
    seasonal = x - lag(df, x, 4)
    hist = np.column_stack([lag(df, seasonal, k) for k in range(1, 9)])
    enough = np.sum(~np.isnan(hist), axis=1) >= 4
    with np.errstate(invalid="ignore"):
        sd = np.where(enough, np.nanstd(np.where(enough[:, None], hist, 0.0), axis=1, ddof=1), np.nan)
    return np.clip(_div(seasonal, sd, True), -10, 10)


def build_features(api, banks):
    """api: provider rows with ticker, year, quarter ('Qn'), available_at and raw VND fields. One row per period."""
    df = api.copy()
    df["q"] = df.quarter.str[1].astype(int)
    df["pidx"] = df.year.astype(int) * 4 + df.q - 1
    if df.duplicated(["ticker", "pidx"]).any():
        raise ValueError("Duplicate (ticker, period) rows.")
    df = df.sort_values(["ticker", "pidx"]).reset_index(drop=True)
    col = lambda c: (df[c] if c in df else pd.Series(np.nan, index=df.index)).to_numpy(dtype=float)  # noqa: E731
    L = lambda x, n: lag(df, x, n)  # noqa: E731

    def ttm(x):
        return x + L(x, 1) + L(x, 2) + L(x, 3)

    def avg4(x):
        return (x + L(x, 4)) / 2

    is_bank = df.ticker.isin(banks).to_numpy()
    ta, eq, npat, parent = col("bsa53"), col("bsa78"), col("isa20"), col("isa22")
    roe_ttm = _div(ttm(npat), avg4(eq), True)
    f = pd.DataFrame(index=df.index)

    # Non-banks. Securities firms use the same isa*/bsa* codes; insurers have no isa3 so revenue features stay NaN.
    rev, gp, cfo = col("isa3"), col("isa5"), col("cfa18")
    rev_yoy = _growth(rev, L(rev, 4), ta)
    gm_ttm = _div(ttm(gp), _material(ttm(rev), ta), True)
    roa_ttm = _div(ttm(npat), avg4(ta), True)
    cfo_ttm = ttm(cfo)
    debt = np.nan_to_num(col("bsa56")) + np.nan_to_num(col("bsa71"))  # missing borrowings = none reported
    lt_lev = _div(np.nan_to_num(col("bsa71")), ta, True)
    current = _div(col("bsa1"), col("bsa55"), True)
    turnover = _div(ttm(rev), avg4(ta), True)
    inv = _material(col("bsa15"), 0.01 * ta)  # inventory under 1% of assets: growth is noise
    f["c_sue"] = sue(df, parent)
    f["c_npat_yoy"] = _growth(parent, L(parent, 4), ta)
    f["c_rev_yoy"] = rev_yoy
    f["c_d_gross_margin_yoy"] = gm_ttm - L(gm_ttm, 4)
    f["c_d_roe_yoy"] = roe_ttm - L(roe_ttm, 4)
    f["c_accruals"] = _div(ttm(npat) - cfo_ttm, avg4(ta), True)  # Sloan: earnings not backed by cash
    f["c_asset_yoy"] = _growth(ta, L(ta, 4), ta)
    f["c_net_debt_to_equity"] = _div(debt - col("bsa2"), eq, True)
    f["c_inv_minus_sales_growth"] = _growth(inv, L(inv, 4), ta) - rev_yoy
    # Piotroski signals available from these statements (8 of 9; no share count), share passed, needs >= 6 known.
    d = lambda x: x - L(x, 4)  # noqa: E731
    sig = {"roa_pos": (roa_ttm, roa_ttm > 0), "cfo_pos": (cfo_ttm, cfo_ttm > 0),
           "d_roa_pos": (d(roa_ttm), d(roa_ttm) > 0), "cfo_gt_npat": (cfo_ttm - ttm(npat), cfo_ttm > ttm(npat)),
           "d_lev_neg": (d(lt_lev), d(lt_lev) < 0), "d_current_pos": (d(current), d(current) > 0),
           "d_gm_pos": (d(gm_ttm), d(gm_ttm) > 0), "d_turn_pos": (d(turnover), d(turnover) > 0)}
    known = pd.DataFrame({k: ~np.isnan(v) for k, (v, _) in sig.items()})
    passed = pd.DataFrame({k: p for k, (_, p) in sig.items()}).astype(float).where(known)
    f["c_fscore"] = passed.mean(axis=1).where(known.sum(axis=1) >= 6)

    # Banks. Expense fields are negative in the provider data.
    loans, deposits = col("bsb104"), col("bsb113")
    npl = col("nob42") + col("nob43") + col("nob44")  # nhóm 3-5
    npl_ratio = _div(npl, npl + col("nob40") + col("nob41"), True)
    nim_ttm = _div(ttm(col("isb27")), avg4(ta), True)  # proxy: no interest-earning asset split
    ppop = col("isb40")
    f["b_sue"] = sue(df, parent)
    f["b_npat_yoy"] = _growth(parent, L(parent, 4), ta)
    f["b_ppop_yoy"] = _growth(ppop, L(ppop, 4), ta)
    f["b_credit_growth_yoy"] = _growth(loans, L(loans, 4), ta)
    f["b_d_nim_yoy"] = d(nim_ttm)
    f["b_npl_ratio"] = npl_ratio
    f["b_d_npl_yoy"] = d(npl_ratio)
    f["b_credit_cost_ttm"] = _div(-ttm(col("isb41")), avg4(loans), True)
    f["b_llr_coverage"] = _div(-col("bsb105"), _material(npl, 1e-4 * loans), True)
    f["b_casa"] = _div(col("nob66"), deposits, True)
    f["b_cost_to_income"] = _div(-ttm(col("isb39")), _material(ttm(col("isb38")), ta), True)
    f["b_d_roe_yoy"] = d(roe_ttm)

    f = f.replace([np.inf, -np.inf], np.nan)
    f.loc[is_bank, CORP_FEATURES] = np.nan
    f.loc[~is_bank, BANK_FEATURES] = np.nan
    facts = pd.DataFrame({
        "is_bank": is_bank, "revenue": np.where(is_bank, col("isb38"), rev), "npat_parent": parent,
        "revenue_yoy": np.where(is_bank, _growth(col("isb38"), L(col("isb38"), 4), ta), rev_yoy),
        "npat_parent_yoy": f.c_npat_yoy.fillna(f.b_npat_yoy), "cfo_q": cfo, "gross_margin_ttm": gm_ttm,
        "credit_growth_yoy": f.b_credit_growth_yoy, "npl_ratio": f.b_npl_ratio, "casa": f.b_casa,
    })
    keys = df[["ticker", "year", "quarter", "available_at"]]
    return pd.concat([keys, f[FEATURES]], axis=1), pd.concat([keys, facts], axis=1)


def reconcile(ocr_clean, api):
    """Compare cleaned OCR (tỷ VND) with provider values per filing; CFO compared year-to-date (OCR reports YTD)."""
    a = api.copy()
    a["q"] = a.quarter.str[1].astype(int)
    a = a.sort_values(["ticker", "year", "q"])
    a["cfa18_ytd"] = a.groupby(["ticker", "year"]).cfa18.cumsum()
    m = ocr_clean.merge(a, on=["ticker", "year", "quarter"], how="left", suffixes=("", "_api"))
    rows = []
    for ocr_col, field in RECON_FIELDS.items():
        api_val = m["cfa18_ytd" if field == "cfa18" else field] / 1e9
        use = m.sector.ne("BANKING") if field == "isa3" else pd.Series(True, index=m.index)
        both = use & m[ocr_col].notna() & api_val.notna() & (api_val != 0)
        rel = (m[ocr_col] - api_val).abs() / api_val.abs()
        rows.append(pd.DataFrame({"filing_id": m.filing_id[both], "field": ocr_col, "ocr_ty_vnd": m[ocr_col][both],
                                  "api_ty_vnd": api_val[both], "rel_diff": rel[both]}))
    detail = pd.concat(rows, ignore_index=True)
    detail["match"] = detail.rel_diff <= RECON_TOL
    return detail, int(m[SECTION_DATES[0]].isna().sum())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    api = pd.read_parquet(API)
    api["available_at"] = provider_available_at(api)
    raw = pd.read_parquet(ocr.DATASET)
    banks = sorted(raw.loc[raw.sector == "BANKING", "ticker"].unique())
    feats, facts = build_features(api, banks)

    ds_filings = raw[["filing_id", "ticker", "year", "quarter", "available_at"]].copy()
    out = ds_filings.merge(feats.rename(columns={"available_at": "api_available_at"}), on=["ticker", "year", "quarter"],
                         how="left", validate="one_to_one")
    pub = pd.to_datetime(out.available_at, utc=True)
    out["available_at_eff"] = pub.where(pub.isna() | ~(out.api_available_at > pub), out.api_available_at)
    out.drop(columns=["available_at"]).to_parquet(OUTPUT, index=False)
    facts.merge(ds_filings[["filing_id", "ticker", "year", "quarter"]], on=["ticker", "year", "quarter"]).drop(
        columns="available_at").to_parquet(FACTS, index=False)

    versions = pd.read_parquet(ocr.VERSIONS, columns=["filing_id", "available_at"])
    raw = raw.drop(columns=["available_at"]).merge(versions, on="filing_id", how="left")
    clean, _ = ocr.clean_scale(raw)
    detail, no_api = reconcile(clean, api)
    detail.sort_values("rel_diff", ascending=False).to_csv(RECON_CSV, index=False, encoding="utf-8")
    summary = detail.groupby("field").agg(n=("match", "size"), match_rate=("match", "mean"),
                                          median_rel_diff=("rel_diff", "median"))
    delayed = out.available_at_eff.gt(pub) & pub.notna()
    report = f"""# Đối chứng số BCTC: OCR (đã làm sạch bởi 05a) vs Vietcap IQ

Sinh bởi `scripts/05d_bctc_api_features.py`. Khớp = lệch tương đối ≤ {RECON_TOL:.0%}. CFO so theo lũy kế năm.
Feature số cho model lấy từ **API**; OCR chỉ để đối chứng. Filing OCR không có dòng API: {no_api}.

{summary.to_markdown(floatfmt=".3f")}

Chi tiết từng filing (lệch lớn nhất trước): `reports/bctc_ocr_vs_api_reconciliation.csv`.

## Point-in-time
Filing có `available_at_eff` muộn hơn ngày công bố vì ngày API muộn hơn (thường Q2 soát xét, Q4 kiểm toán):
{int(delayed.sum())} / {int(pub.notna().sum())}.

## Coverage feature (filing có ngày công bố)
{(out.loc[pub.notna(), FEATURES].notna().mean() * 100).round(1).to_frame("coverage_pct").to_markdown()}
"""
    with open(RECON_MD, "w", encoding="utf-8") as fh:
        fh.write(report)
    print(report)


if __name__ == "__main__":
    main()
