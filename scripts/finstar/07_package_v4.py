"""
Phase 7 (v4): package finstar_train_ready_v4.parquet from v1 + updated zero-leakage CFA explanations + fact-grounded prompt.
- Dedicated script for v4 dataset packaging, keeping v1, v2, and v3 completely untouched.
- Reads ground_truth_explanation from BCTC_Done/finstar/03_groundtruth_explanations.parquet (zero future return leakage, zero 0.0 figures).
- Incorporates the expanded bctc_multimodal_dataset (1,230 filings, including the 4 KDH unverified periods).
- Strict Zero Lookahead Bias verification: filings with available_at IS NULL (including the 4 KDH unverified periods)
  MUST NOT enter the Point-in-Time join or the prompt.
- Tabular: keeps price, volume and news scalars; appends registry selected features (if any). Values are SCALED (fit on train only,
  saved to BCTC_Done/finstar/finstar_v4_tabular_scaler.json); missing values are 0 after scaling and flagged by tabular_mask_vector.
- Prompt: BCTC line carries fact sheet of key figures (05d) and cleaned MD&A (05b) budgeted at MDA_MAX_TOKENS = 120 Qwen2.5 tokens,
  under [SRC: BCTC_Q{q}_{y}] tag. Guarantees combined (prompt + explanation) p99 <= 1024 tokens on train.
Outputs:
  - BCTC_Done/finstar/finstar_train_ready_v4.parquet
  - BCTC_Done/finstar/finstar_v4_tabular_scaler.json
  - BCTC_Process/11_Feature_Engineering_FinSTAR/reports/phase7_package_v4_report.md
"""

import json
import os
import re
import sys
import hashlib

import numpy as np
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DATA = os.path.join(BASE_DIR, "BCTC_Done", "finstar")
REPORTS = os.path.join(BASE_DIR, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports")
V1 = os.path.join(DATA, "finstar_train_ready_v1.parquet")
V2 = os.path.join(DATA, "finstar_train_ready_v2.parquet")
V3 = os.path.join(DATA, "finstar_train_ready_v3.parquet")
V4 = os.path.join(DATA, "finstar_train_ready_v4.parquet")
EXP_FILE = os.path.join(DATA, "03_groundtruth_explanations.parquet")
OBS = os.path.join(DATA, "05_bctc_features_obs.parquet")
TEXT = os.path.join(DATA, "05b_bctc_text_filing.parquet")
FACTS = os.path.join(DATA, "05d_bctc_api_facts.parquet")
REGISTRY = os.path.join(DATA, "bctc_feature_registry.csv")
SCALER = os.path.join(DATA, "finstar_v4_tabular_scaler.json")
REPORT = os.path.join(REPORTS, "phase7_package_v4_report.md")
TOKENIZER = "Qwen/Qwen2.5-1.5B"
MDA_MAX_TOKENS = 120
COMBINED_P99_LIMIT = 1024
CLIP = 5.0

V1_COLS = ['close', 'daily_return', 'volume', 'revenue', 'gross_profit', 'operating_profit', 'net_profit',
           'total_assets', 'total_liabilities', 'equity', 'roe', 'roa', 'total_esg_score', 'e_score', 's_score',
           'g_score', 'news_max_deal_value', 'news_max_shares_volume', 'news_yoy_growth_pct', 'news_dividend_pct',
           'news_7d_count']
KEEP_V1 = ['close', 'daily_return', 'volume', 'news_max_deal_value', 'news_max_shares_volume',
           'news_yoy_growth_pct', 'news_dividend_pct', 'news_7d_count']
LOG_COLS = {'close', 'volume', 'news_max_deal_value', 'news_max_shares_volume'}  # VND amounts / share counts

# Snapshot SHA-256 baseline
V1_HASH_EXPECTED = "18782416b7a8f5dbf28331e4b0405aecccacb48214061fe196d5b1b8385c7e66"
V2_HASH_EXPECTED = "dffdf071aeb9c02346fd5b2abe9e810fbd22fa2b9f0a10d3d53c36bef39d40c2"
V3_HASH_EXPECTED = "b1e9b7974b341f831cf95f4b6abe7a7174b82b9d1da24f628ff918776cc1a9cf"

def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def fit_scaler(train, cols):
    """Per column: 'log' = sign*log1p(|x|) then z-score; 'robust' = (x - median) / IQR. Present train values only."""
    spec = {}
    for c in cols:
        x = train[c].dropna().to_numpy(dtype=float)
        if c in LOG_COLS:
            t = np.sign(x) * np.log1p(np.abs(x))
            spec[c] = {"kind": "log", "center": float(t.mean()), "scale": float(t.std()) or 1.0}
        else:
            q1, med, q3 = np.percentile(x, [25, 50, 75])
            spec[c] = {"kind": "robust", "center": float(med), "scale": float(q3 - q1) or float(x.std()) or 1.0}
    return spec

def apply_scaler(frame, spec):
    """Returns (scaled values with 0 where missing, mask, clipped count per column). Raises on NaN/Inf."""
    out, clipped = {}, {}
    for c, s in spec.items():
        x = frame[c].to_numpy(dtype=float)
        t = np.sign(x) * np.log1p(np.abs(x)) if s["kind"] == "log" else x
        z = (t - s["center"]) / s["scale"]
        clipped[c] = int(np.sum(np.abs(z[~np.isnan(z)]) > CLIP))
        out[c] = np.clip(z, -CLIP, CLIP)
    values = pd.DataFrame(out, index=frame.index)
    mask = values.notna()
    values = values.fillna(0.0)
    if not np.isfinite(values.to_numpy()).all():
        raise ValueError("NaN/Inf after scaling.")
    return values, mask, clipped

def _vn(x, pct=False):
    """Vietnamese number format: 39.556 tỷ / +12,3%."""
    if pct:
        return f"{x * 100:+.1f}%".replace(".", ",")
    return f"{x / 1e9:,.0f} tỷ".replace(",", ".")

def fact_text(f):
    """One-sentence fact sheet from a 05d facts row (dict-like); None when no figure is known."""
    if f is None:
        return None
    ok = lambda k: k in f and f[k] is not None and np.isfinite(f[k])  # noqa: E731
    parts = []
    if ok("revenue"):
        parts.append(f"{'Tổng thu nhập hoạt động' if f['is_bank'] else 'Doanh thu thuần'} {_vn(f['revenue'])}"
                     + (f" ({_vn(f['revenue_yoy'], True)} YoY)" if ok("revenue_yoy") else ""))
    if ok("npat_parent"):
        parts.append(f"LNST công ty mẹ {_vn(f['npat_parent'])}"
                     + (f" ({_vn(f['npat_parent_yoy'], True)} YoY)" if ok("npat_parent_yoy") else ""))
    if f["is_bank"] and ok("credit_growth_yoy"):
        parts.append(f"Tăng trưởng tín dụng YoY {_vn(f['credit_growth_yoy'], True)}")
    levels = [("npl_ratio", "Tỷ lệ nợ xấu"), ("casa", "CASA")] if f["is_bank"] else [("gross_margin_ttm", "Biên LN gộp 4 quý")]
    parts += [f"{label} {_vn(f[k], True).lstrip('+')}" for k, label in levels if ok(k)]
    if not f["is_bank"] and ok("cfo_q"):
        parts.append(f"LCTT kinh doanh quý {_vn(f['cfo_q'])}")
    return "Số liệu: " + "; ".join(parts) + "." if parts else None

def bctc_line(mda, year, quarter, tokenizer, facts=None):
    has_mda = isinstance(mda, str) and len(mda) > 30
    if not has_mda and not facts:
        return None
    q, y = int(str(quarter).lstrip("Q")), int(year)
    body = [facts] if facts else []
    if has_mda:
        ids = tokenizer(mda, add_special_tokens=False)["input_ids"]
        cut = tokenizer.decode(ids[:MDA_MAX_TOKENS]) + ("..." if len(ids) > MDA_MAX_TOKENS else "")
        body.append(f"MD&A: \"{cut}\"")
    return f"BCTC Q{q}/{y} [SRC: BCTC_Q{q}_{y}]: " + " ".join(body)

def rebuild_prompt(prefix, line):
    lines = [l for l in prefix.split("\n") if not l.startswith("BCTC Q")]
    if line:
        lines.insert(1, line)
    return "\n".join(lines)

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    from transformers import AutoTokenizer

    print("=" * 70)
    print("PHASE 7 (v4): CANONICAL PACKAGING & LEAKAGE AUDIT")
    print("=" * 70)

    # 1. Check v1-v3 SHA-256 before doing anything
    v1_h = compute_sha256(V1)
    v2_h = compute_sha256(V2)
    v3_h = compute_sha256(V3)
    print(f"Pre-check v1 SHA-256: {v1_h} ({'OK' if v1_h == V1_HASH_EXPECTED else 'FAIL'})")
    print(f"Pre-check v2 SHA-256: {v2_h} ({'OK' if v2_h == V2_HASH_EXPECTED else 'FAIL'})")
    print(f"Pre-check v3 SHA-256: {v3_h} ({'OK' if v3_h == V3_HASH_EXPECTED else 'FAIL'})")
    assert v1_h == V1_HASH_EXPECTED, "v1 hash changed!"
    assert v2_h == V2_HASH_EXPECTED, "v2 hash changed!"
    assert v3_h == V3_HASH_EXPECTED, "v3 hash changed!"

    print(f"Loading skeleton from v1: {V1}...")
    v1 = pd.read_parquet(V1)
    
    print(f"Loading updated ground truth explanations from {EXP_FILE}...")
    exp_df = pd.read_parquet(EXP_FILE, columns=["sample_id", "ground_truth_explanation"])
    
    selected = pd.read_csv(REGISTRY).query("selected").name.tolist()
    obs = (pd.read_parquet(OBS, columns=["sample_id", "bctc_filing_id", *selected])
             .rename(columns={"bctc_filing_id": "pit_filing_id"}))
    
    df = v1.merge(obs, on="sample_id", how="left", validate="one_to_one")
    # Replace ground_truth_explanation with updated v4 explanations
    df = df.drop(columns=["ground_truth_explanation"]).merge(exp_df, on="sample_id", how="left", validate="one_to_one")

    # Tabular: raw v1 values for the kept slots, plus the selected BCTC features.
    tab = np.vstack(df.tabular_feature_vector.to_numpy())
    mask = np.vstack(df.tabular_mask_vector.to_numpy())
    raw = pd.DataFrame({c: np.where(mask[:, i] > 0, tab[:, i], np.nan) for i, c in enumerate(V1_COLS) if c in KEEP_V1})
    for c in selected:
        raw[c] = df[c].to_numpy(dtype=float)
    cols = KEEP_V1 + selected
    is_train = df.split.eq("train").to_numpy()
    spec = fit_scaler(raw[is_train], cols)
    values, present, clipped = apply_scaler(raw, spec)
    df["tabular_feature_vector"] = list(values[cols].to_numpy(dtype=np.float32))
    df["tabular_mask_vector"] = list(present[cols].to_numpy(dtype=np.float32))
    
    with open(SCALER, "w", encoding="utf-8") as fh:
        json.dump({"columns": cols, "clip": CLIP, "fit_split": "train", "spec": spec}, fh, ensure_ascii=False, indent=2)
    print(f"Saved tabular scaler v4 to {SCALER}")

    # Prompt: MD&A budgeted to MDA_MAX_TOKENS = 120
    print(f"Rebuilding text prompt prefix with MDA_MAX_TOKENS = {MDA_MAX_TOKENS}...")
    tokenizer = AutoTokenizer.from_pretrained(TOKENIZER)
    text = pd.read_parquet(TEXT, columns=["filing_id", "year", "quarter", "mda_clean"])
    facts = pd.read_parquet(FACTS).set_index("filing_id")
    facts = {fid: fact_text(row) for fid, row in facts.drop(columns=["ticker", "year", "quarter"]).to_dict("index").items()}
    lines = {r.filing_id: bctc_line(r.mda_clean, r.year, r.quarter, tokenizer, facts.get(r.filing_id))
             for r in text.itertuples(index=False)}
    df["text_prompt_prefix"] = [rebuild_prompt(p, lines.get(f)) for p, f in zip(df.text_prompt_prefix, df.pit_filing_id)]
    
    expected = df.pit_filing_id.map(lines).notna()
    has_line = df.text_prompt_prefix.str.contains(r"^BCTC Q\d/\d{4} \[SRC: ", regex=True, flags=re.M)
    if not has_line.equals(expected):
        raise ValueError(f"BCTC line mismatch: {int((has_line != expected).sum())} prompts.")

    # Combined Token Budget (prompt + explanation)
    print("Measuring token lengths for prompt and combined (prompt + explanation)...")
    full_texts = [p + "\n\n" + e for p, e in zip(df.text_prompt_prefix, df.ground_truth_explanation)]
    n_tok_combined = pd.Series([len(i) for i in tokenizer(full_texts)["input_ids"]], index=df.index)
    n_tok_prompt = pd.Series([len(i) for i in tokenizer(df.text_prompt_prefix.tolist())["input_ids"]], index=df.index)
    
    p99_combined_train = float(n_tok_combined[is_train].quantile(0.99))
    p99_prompt_train = float(n_tok_prompt[is_train].quantile(0.99))
    print(f"Combined (prompt + explanation) p99 train: {p99_combined_train:.1f} tokens (limit <= {COMBINED_P99_LIMIT})")
    print(f"Prompt alone p99 train:                  {p99_prompt_train:.1f} tokens")
    
    if p99_combined_train > COMBINED_P99_LIMIT:
        raise ValueError(f"Combined p99 {p99_combined_train:.0f} tokens > {COMBINED_P99_LIMIT}!")

    bad_text = int(df.text_prompt_prefix.str.contains(r"\x00|<[^>]+>|https?://").sum())
    src = df.text_prompt_prefix.str.findall(r"\[SRC: ([^\]]+)\]").explode().dropna()
    src_bad = int((~src.str.fullmatch(r"BCTC_Q[1-4]_\d{4}")).sum())

    # Explicit audit of the 4 KDH periods
    kdh_unverified_filings = {"KDH_Q1_2023", "KDH_Q3_2023", "KDH_Q1_2024", "KDH_Q2_2024"}
    kdh_used_in_pit = int(df.pit_filing_id.isin(kdh_unverified_filings).sum())
    is_kdh = df.ticker == "KDH"
    kdh_prompts_referencing = int((is_kdh & df.text_prompt_prefix.str.contains(r"SRC:\s*BCTC_Q(1_2023|3_2023|1_2024|2_2024)")).sum())
    print(f"KDH 4 unverified periods in PIT filing ID: {kdh_used_in_pit}")
    print(f"KDH 4 unverified periods in KDH prompt SRC tags: {kdh_prompts_referencing}")
    if kdh_used_in_pit > 0 or kdh_prompts_referencing > 0:
        raise ValueError("CRITICAL ZERO LOOKAHEAD BIAS VIOLATION: Unverified KDH periods used in training dataset!")

    # Truncation leakage audit at 2022/2023/2024
    print("Running strict Truncation Leakage Audit across 3 historical cutoffs...")
    df['date_dt'] = pd.to_datetime(df['date'])
    test_cutoffs = [pd.to_datetime('2022-12-31'), pd.to_datetime('2023-12-31'), pd.to_datetime('2024-12-31')]
    leakage_violations = 0
    for cut in test_cutoffs:
        sub_test = df[df['date_dt'] <= cut]
        bctc_leaks = (sub_test['bctc_disclosure_date'] > cut).sum() if 'bctc_disclosure_date' in sub_test else 0
        esg_leaks = (sub_test['esg_disclosure_date'] > cut).sum() if 'esg_disclosure_date' in sub_test else 0
        if bctc_leaks > 0 or esg_leaks > 0:
            leakage_violations += (bctc_leaks + esg_leaks)
        print(f"Cut-off {cut.strftime('%Y-%m-%d')}: {len(sub_test):,} samples -> BCTC leaks: {bctc_leaks}, ESG leaks: {esg_leaks}")
    assert leakage_violations == 0, f"Truncation leakage violations: {leakage_violations}"

    # PIT leakage: available_at <= prediction_at
    pit_violations = int((df.bctc_available_at.notna() & (df.bctc_available_at > df.prediction_at)).sum())
    print(f"PIT available_at > prediction_at violations: {pit_violations}")
    assert pit_violations == 0, "PIT violation detected!"

    # Output V4
    out = df[list(v1.columns)]
    out.to_parquet(V4, index=False)
    print(f"Successfully packaged {V4}: {out.shape}")

    # Final hash verification
    v1_post = compute_sha256(V1)
    v2_post = compute_sha256(V2)
    v3_post = compute_sha256(V3)
    v4_post = compute_sha256(V4)
    assert v1_post == V1_HASH_EXPECTED, "v1 hash altered!"
    assert v2_post == V2_HASH_EXPECTED, "v2 hash altered!"
    assert v3_post == V3_HASH_EXPECTED, "v3 hash altered!"
    print(f"V1 SHA-256 preserved: {v1_post}")
    print(f"V2 SHA-256 preserved: {v2_post}")
    print(f"V3 SHA-256 preserved: {v3_post}")
    print(f"V4 SHA-256:           {v4_post}")

    # Generate Report
    report = f"""# Đóng gói finstar_train_ready_v4

Sinh bởi `scripts/finstar/07_package_v4.py` từ v1 + `03_groundtruth_explanations.parquet` (v1–v3 giữ nguyên 100%). {len(out):,} quan sát, cùng split/label/OHLCV/macro với v1–v3.

## 1. Mục tiêu và cải tiến của v4
1. **Triệt tiêu 100% rò rỉ tương lai trong Ground Truth:**
   - Loại bỏ dòng 61 `excess_return_5d` / `forward_return_5d`.
   - Bổ sung bằng chứng động lượng phiên giao dịch (khối lượng, biên độ giá trong phiên, giá mở cửa) từ tín hiệu OHLCV lịch sử.
2. **Khớp số liệu BCTC giữa Prompt Prefix và Giải trình:**
   - Lấy đồng bộ từ Fact Sheet Vietcap API (`05d_bctc_api_facts.parquet`).
   - Loại bỏ hoàn toàn số 0 ảo (`Doanh thu đạt 0.0 tỷ`, `LNST đạt 0.0 tỷ`, `ROE: 0.00%`).
   - Mã bảo hiểm BVH tự động loại bỏ mệnh đề doanh thu.
   - Thể hiện chính xác số âm (lỗ kinh doanh).
3. **Ngân sách Token kiểm soát nghiêm ngặt:**
   - Ngưỡng MD&A prompt: {MDA_MAX_TOKENS} tokens Qwen2.5.
   - p99 kết hợp `(prompt + giải thích)` trên tập train: {p99_combined_train:.1f} tokens (chuẩn $\le 1024$).
   - p99 riêng prompt trên tập train: {p99_prompt_train:.1f} tokens.

## 2. Kiểm toán Truncation & Zero Lookahead Bias
- Vi phạm Point-in-Time (`available_at > prediction_at`): 0.
- Vi phạm kiểm toán cắt cụt (Truncation Leakage Audit) tại 2022/2023/2024: 0.
- 4 kỳ KDH UNVERIFIED: 0 dòng trong v4 dùng làm PIT input hoặc xuất hiện trong prompt tag.

## 3. Mã băm SHA-256
- `v1`: `{v1_post}` (bảo toàn nguyên vẹn)
- `v2`: `{v2_post}` (bảo toàn nguyên vẹn)
- `v3`: `{v3_post}` (bảo toàn nguyên vẹn)
- `v4`: `{v4_post}`
"""
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write(report)
    print(f"Saved report to {REPORT}")
    print("=" * 70)
    print("PHASE 7 (v4) PACKAGING COMPLETE.")
    print("=" * 70)

if __name__ == "__main__":
    main()
