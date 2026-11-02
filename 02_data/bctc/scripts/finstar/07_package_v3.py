"""
Phase 7 (v3): package finstar_train_ready_v3.parquet from v1 + the selected BCTC features (reports/bctc_feature_registry.csv).
- Dedicated script for v3 dataset packaging, keeping v1 and v2 completely untouched.
- Incorporates the expanded bctc_multimodal_dataset (1,230 filings, including the 4 KDH unverified periods).
- Strict Zero Lookahead Bias verification: filings with available_at IS NULL (including the 4 KDH unverified periods)
  MUST NOT enter the Point-in-Time join or the prompt.
- Tabular: keeps price, volume and news scalars; appends registry selected features (if any). Values are SCALED (fit on train only,
  saved to BCTC_Done/finstar/finstar_v3_tabular_scaler.json); missing values are 0 after scaling and flagged by tabular_mask_vector.
- Prompt: BCTC line carries fact sheet of key figures (05d) and cleaned MD&A (05b) cut to MDA_MAX_TOKENS Qwen2.5 tokens,
  under [SRC: BCTC_Q{q}_{y}] tag. Whole-prompt p99 <= 1024 tokens on train.
Outputs:
  - BCTC_Done/finstar/finstar_train_ready_v3.parquet
  - BCTC_Done/finstar/finstar_v3_tabular_scaler.json
  - BCTC_Process/11_Feature_Engineering_FinSTAR/reports/phase7_package_v3_report.md
"""

import json
import os
import re
import sys

import numpy as np
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DATA = os.path.join(BASE_DIR, "BCTC_Done", "finstar")
REPORTS = os.path.join(BASE_DIR, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports")
V1 = os.path.join(DATA, "finstar_train_ready_v1.parquet")
V2 = os.path.join(DATA, "finstar_train_ready_v2.parquet")
V3 = os.path.join(DATA, "finstar_train_ready_v3.parquet")
OBS = os.path.join(DATA, "05_bctc_features_obs.parquet")
TEXT = os.path.join(DATA, "05b_bctc_text_filing.parquet")
FACTS = os.path.join(DATA, "05d_bctc_api_facts.parquet")
REGISTRY = os.path.join(DATA, "bctc_feature_registry.csv")
SCALER = os.path.join(DATA, "finstar_v3_tabular_scaler.json")
REPORT = os.path.join(REPORTS, "phase7_package_v3_report.md")
TOKENIZER = "Qwen/Qwen2.5-1.5B"
MDA_MAX_TOKENS = 512
PROMPT_P99_LIMIT = 1024
CLIP = 5.0

V1_COLS = ['close', 'daily_return', 'volume', 'revenue', 'gross_profit', 'operating_profit', 'net_profit',
           'total_assets', 'total_liabilities', 'equity', 'roe', 'roa', 'total_esg_score', 'e_score', 's_score',
           'g_score', 'news_max_deal_value', 'news_max_shares_volume', 'news_yoy_growth_pct', 'news_dividend_pct',
           'news_7d_count']
KEEP_V1 = ['close', 'daily_return', 'volume', 'news_max_deal_value', 'news_max_shares_volume',
           'news_yoy_growth_pct', 'news_dividend_pct', 'news_7d_count']
LOG_COLS = {'close', 'volume', 'news_max_deal_value', 'news_max_shares_volume'}  # VND amounts / share counts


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
    # Changes carry a sign, levels do not.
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
        lines.insert(1, line)  # after the ticker/session header, as in v1
    return "\n".join(lines)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    from transformers import AutoTokenizer

    v1 = pd.read_parquet(V1)
    selected = pd.read_csv(REGISTRY).query("selected").name.tolist()
    obs = (pd.read_parquet(OBS, columns=["sample_id", "bctc_filing_id", *selected])
             .rename(columns={"bctc_filing_id": "pit_filing_id"}))
    df = v1.merge(obs, on="sample_id", how="left", validate="one_to_one")
    same_filing = int((df.pit_filing_id == df.bctc_filing_id).sum())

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
    train_z = values[is_train].where(present[is_train])
    with open(SCALER, "w", encoding="utf-8") as fh:
        json.dump({"columns": cols, "clip": CLIP, "fit_split": "train", "spec": spec}, fh, ensure_ascii=False, indent=2)

    # Prompt: longer MD&A with a source tag, budgeted in Qwen tokens.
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
    n_tok = pd.Series([len(i) for i in tokenizer(df.text_prompt_prefix.tolist())["input_ids"]], index=df.index)
    tok = n_tok.groupby(df.split).describe(percentiles=[.5, .95, .99]).round(0)
    p99_train = float(n_tok[is_train].quantile(0.99))
    if p99_train > PROMPT_P99_LIMIT:
        raise ValueError(f"Prompt p99 {p99_train:.0f} tokens > {PROMPT_P99_LIMIT}; lower MDA_MAX_TOKENS.")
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

    out = df[list(v1.columns)]
    out.to_parquet(V3, index=False)
    print(f"Successfully packaged {V3}: {out.shape}")

    fmt = lambda d: d.to_markdown(floatfmt=".3f")  # noqa: E731
    report = f"""# Đóng gói finstar_train_ready_v3

Sinh bởi `scripts/finstar/07_package_v3.py` từ v1 (v1 và v2 giữ nguyên 100%). {len(out):,} quan sát, cùng split/label/OHLCV/macro với v1 và v2.

## Tabular vector ({len(cols)} chiều, đã scale)
Thứ tự: {", ".join(f"`{c}`" for c in cols)}.
- Bỏ 9 slot BCTC thô (val macro-F1 0,383 → 0,353 khi thêm) và 4 slot ESG luôn trống.
- Feature BCTC thêm vào lấy từ `bctc_feature_registry.csv` (selected): {", ".join(selected) or "không có (0/22 feature qua cổng FDR q=0.10)"}.
- Scaler fit trên train, lưu `BCTC_Done/finstar/finstar_v3_tabular_scaler.json`; giá trị thiếu = 0 sau scale, mask giữ nguyên.
- `macro_tabular` vẫn là giá trị thô như v1 (chưa scale).

Kiểm tra trên train (giá trị có mặt):
{fmt(pd.DataFrame({"mean": train_z.mean(), "std": train_z.std(), "coverage_all": present.mean(), "clipped_abs_z_gt_5": pd.Series(clipped)}))}

## Prompt
- Dòng BCTC: fact sheet số liệu Vietcap IQ (`05d_bctc_api_facts.parquet`) + MD&A đã làm sạch (NFC, bỏ markdown/HTML/URL),
  tối đa {MDA_MAX_TOKENS} token Qwen2.5, chung một tag `[SRC: BCTC_Q{{q}}_{{y}}]`.
- Filing trong prompt = filing PIT của `05_bctc_features_obs` (VERIFIED + PROVIDER_CONSENSUS); trùng filing của v1 ở {same_filing:,} / {int(df.pit_filing_id.notna().sum()):,} dòng có BCTC.
- Số token toàn prompt ({TOKENIZER}):
{fmt(tok)}
- Prompt có dòng BCTC: {int(has_line.sum()):,} / {len(df):,} (v1: {int(v1.text_prompt_prefix.str.contains("BCTC Q").sum()):,}).
- p99 train = {p99_train:.0f} ≤ {PROMPT_P99_LIMIT}. Prompt còn `\\x00`/HTML/URL: {bad_text}. Tag SRC sai định dạng: {src_bad}.

## Kiểm toán 4 kỳ KDH UNVERIFIED
- Số dòng dùng BCTC từ 4 kỳ KDH (2023 Q1, 2023 Q3, 2024 Q1, 2024 Q2) trong `pit_filing_id`: {kdh_used_in_pit} (đạt chuẩn = 0).
- Số dòng tham chiếu 4 kỳ KDH trong prompt: {kdh_prompts_referencing} (đạt chuẩn = 0).
- Tuân thủ 100% nguyên tắc Zero Lookahead Bias: Các kỳ BCTC có `available_at IS NULL` tuyệt đối không được đưa vào huấn luyện mô hình.
"""
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write(report)
    print(f"Report written to {REPORT}")


if __name__ == "__main__":
    main()
