"""
Phase 7 (v5): finstar_train_ready_v5.parquet = v4 + targeted fixes from the 2026-10-16 audit. v1-v4 stay untouched (sha256 pinned).
Fixes (each asserted):
  1. MD&A contradicting Vietcap (Ma 10 / Ma 60 off >=100x = lost unit, or a coded line printed as 0 while Vietcap >= 1 tỷ = OCR
     placeholder) is dropped from prompt AND explanation; fact sheet stays.
  2. A revenue of exactly 0 (BVH, insurer) is treated as missing in the fact sheet.
  3. bctc_* metadata realigned to the filing that the prompt actually shows (available_at_eff join); rows without a BCTC line get NULL.
  4. Dirty/dead columns dropped: revenue, net_profit (old OCR), total_esg_score, esg_available_at, esg_publication_status.
  5. macro_tabular scaled (fit on train only, clip +-5); spec saved under "macro" in finstar_v5_tabular_scaler.json.
  6. bctc_age_days column added (prediction_at - bctc_available_at).
Scope: 2020-2026 output rows only (2018-2019 Vietcap rows stay as lag history upstream).
Outputs: BCTC_Done/finstar/finstar_train_ready_v5.parquet, finstar_v5_tabular_scaler.json,
         BCTC_Process/11_Feature_Engineering_FinSTAR/reports/phase7_package_v5_report.md
"""

import importlib.util
import json
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.abspath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(BASE_DIR, "BCTC_Done", "finstar")
DONE = os.path.join(BASE_DIR, "BCTC_Done")
REPORT = os.path.join(BASE_DIR, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports", "phase7_package_v5_report.md")
V5 = os.path.join(DATA, "finstar_train_ready_v5.parquet")
SCALER = os.path.join(DATA, "finstar_v5_tabular_scaler.json")
V4_SCALER = os.path.join(DATA, "finstar_v4_tabular_scaler.json")

V4_HASH_EXPECTED = "d4a062892d071c9790eb696c4fbc594d8b8bff036c40a4ab4c44461289e6959d"
MACRO_NAMES = ["brent_oil", "brent_ret5", "brent_ret20", "dxy", "dxy_ret5", "us10y", "us10y_diff5", "usdvnd",
               "vcb_ret5", "mkt_ret5", "mkt_vol20", "macro_stress_index"]
DROP_COLS = ["revenue", "net_profit", "total_esg_score", "esg_available_at", "esg_publication_status"]
META = {  # v5 column <- dataset column
    "bctc_version_id": "version_id", "bctc_published_at": "published_at", "bctc_available_at": "available_at_eff",
    "bctc_published_precision": "published_precision", "bctc_publication_status": "publication_status",
    "bctc_pdf_sha256": "pdf_sha256", "bctc_payload_sha256": "payload_sha256"}
CLIP, UNIT_BUG_LG, MACRO_CLIP_FALLBACK = 5.0, 2.0, 0.05
TAG = re.compile(r"BCTC Q(\d)/(\d{4}) \[SRC: BCTC_Q\d_\d{4}\]")
MDA_BULLET = re.compile(r"^- Giải trình từ Ban Giám đốc \(MD&A\):[^\n]*\n", re.M)
OLD_UNIT_PAT = re.compile(r"VND \(\s*-?0[.,]\d+ tỷ VND\)")
ZERO_PAT = re.compile(r"\b0 VND \(\s*0\.00 tỷ VND\)")


def load_v4_module():
    spec = importlib.util.spec_from_file_location("pkg_v4", os.path.join(HERE, "07_package_v4.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


VIETCAP_COLS = ["isa1", "isa3", "isa4", "isa5", "isa20", "isa22", "bsa53", "bsa78", "cfa18"]
LOG_CODES = ("10", "60")  # Ma 10 / Ma 60 are also checked for a lost unit; every code below is checked for a fake zero


def ma_lines(text):
    """Structured MD&A amounts in tỷ: {'01': x, ..., 'CFO': x}. Zero amounts are kept (they are the OCR placeholder)."""
    out = {m.group(1): float(m.group(2).replace(",", "")) / 1e9
           for m in re.finditer(r"\(Mã (\d+)\):\s*(?:Đạt\s*)?(-?[\d,]+)\s*VND", text or "")}
    cfo = re.search(r"CFO Dòng 20 LCTT\):\s*(?:Đạt\s*)?(-?[\d,]+)\s*VND", text or "")
    if cfo:
        out["CFO"] = float(cfo.group(1).replace(",", "")) / 1e9
    return out


def unit_bug_filings(text_df, vietcap):
    """Filings whose MD&A contradicts Vietcap in head-2 input: Ma 10 / Ma 60 >=100x off (unit lost) or any structured line
    printed as 0 while Vietcap shows >= 1 tỷ (OCR placeholder). Returns {filing_id: set of reasons}."""
    api = vietcap.assign(fid=vietcap.ticker + "_" + vietcap.quarter + "_" + vietcap.year.astype(str)).set_index("fid")
    refs = {"01": "isa1", "10": "isa3", "11": "isa4", "20": "isa5", "60": "isa20", "270": "bsa53", "400": "bsa78", "CFO": "cfa18"}
    bad = {}
    for r in text_df.itertuples(index=False):
        if r.filing_id not in api.index:
            continue
        a, lines = api.loc[r.filing_id], ma_lines(r.mda_clean)
        refv = {k: a[c] / 1e9 for k, c in refs.items()}
        refv["61"] = (a.isa20 - a.isa22) / 1e9  # minority interest
        for code, x in lines.items():
            ref = refv.get(code, np.nan)
            if not np.isfinite(ref):
                continue
            if x == 0 and abs(ref) >= 1:
                bad.setdefault(r.filing_id, set()).add("zero")
            elif code in LOG_CODES and x and ref and abs(np.log10(abs(x) / abs(ref))) >= UNIT_BUG_LG:
                bad.setdefault(r.filing_id, set()).add("unit")
    return bad


def fit_macro(frame, train):
    """Robust z (median/IQR) per dim; dims where >5% of train would clip fall back to mean/std z."""
    spec = {}
    for c in frame.columns:
        x = frame.loc[train, c].to_numpy(dtype=float)
        q1, med, q3 = np.percentile(x, [25, 50, 75])
        center, scale, kind = float(med), float(q3 - q1), "robust"
        if scale == 0 or np.mean(np.abs((x - center) / scale) > CLIP) > MACRO_CLIP_FALLBACK:
            center, scale, kind = float(x.mean()), float(x.std()) or 1.0, "z"
        spec[c] = {"kind": kind, "center": center, "scale": scale}
    return spec


def pillar_numbers_missing(df):
    """Rows whose explanation BCTC fact bullets carry a number absent from the prompt's BCTC line."""
    bad = 0
    for p, e in zip(df.text_prompt_prefix, df.ground_truth_explanation):
        line = next((l for l in p.split("\n") if l.startswith("BCTC Q")), None)
        bullets = [l for l in e.split("\n") if l.startswith(("- Kết quả kinh doanh kỳ", "- Chỉ tiêu vận hành"))]
        if line is None:
            continue
        for b in bullets:
            for n in re.findall(r"-?\d[\d.,]*\d|\d", re.sub(r"Q\d/\d{4}", "", b)):
                if n not in line:
                    bad += 1
                    break
    return bad


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    from transformers import AutoTokenizer
    v4m = load_v4_module()

    # 0. Pinned inputs
    for name in ("V1", "V2", "V3", "V4"):
        h = v4m.compute_sha256(getattr(v4m, name))
        want = {"V1": v4m.V1_HASH_EXPECTED, "V2": v4m.V2_HASH_EXPECTED, "V3": v4m.V3_HASH_EXPECTED, "V4": V4_HASH_EXPECTED}[name]
        assert h == want, f"{name} sha256 changed: {h}"
    v4 = pd.read_parquet(v4m.V4)
    obs = pd.read_parquet(v4m.OBS, columns=["sample_id", "bctc_filing_id"]).rename(columns={"bctc_filing_id": "pit_filing_id"})
    df = v4.merge(obs, on="sample_id", how="left", validate="one_to_one")
    assert len(df) == len(v4) and df.sample_id.is_unique
    tok = AutoTokenizer.from_pretrained(v4m.TOKENIZER)
    text = pd.read_parquet(v4m.TEXT, columns=["filing_id", "ticker", "year", "quarter", "mda_clean"])
    facts_raw = pd.read_parquet(v4m.FACTS).set_index("filing_id").drop(columns=["ticker", "year", "quarter"]).to_dict("index")
    vietcap = pd.read_parquet(os.path.join(DONE, "vietcap_statements_quarterly.parquet"),
                              columns=["ticker", "year", "quarter", *VIETCAP_COLS])
    ds = pd.read_parquet(os.path.join(DONE, "bctc_multimodal_dataset.parquet"),
                         columns=["filing_id", *META.values()]).set_index("filing_id")

    # 1. Faithful rebuild of v4 prompts with the unchanged v4 functions
    lines4 = {r.filing_id: v4m.bctc_line(r.mda_clean, r.year, r.quarter, tok, v4m.fact_text(facts_raw.get(r.filing_id)))
              for r in text.itertuples(index=False)}
    rebuilt = [v4m.rebuild_prompt(p, lines4.get(f)) for p, f in zip(df.text_prompt_prefix, df.pit_filing_id)]
    assert rebuilt == df.text_prompt_prefix.tolist(), "rebuild is not byte-identical to v4 prompts"
    print("Faithful rebuild of v4 prompts: byte-identical.")

    # 2. Fixes in the prompt line
    reasons = unit_bug_filings(text, vietcap)
    bug = set(reasons)
    n_unit, n_zero = sum("unit" in s for s in reasons.values()), sum("zero" in s for s in reasons.values())
    zero_rev = {f for f, r in facts_raw.items() if r.get("revenue") == 0}
    print(f"MD&A contradicting Vietcap: {len(bug)} filings (lost unit {n_unit}, fake zero {n_zero}, both {n_unit + n_zero - len(bug)}); "
          f"filings with revenue == 0: {len(zero_rev)} ({sorted({f.split('_')[0] for f in zero_rev})})")
    facts5 = {f: v4m.fact_text({**r, "revenue": np.nan} if f in zero_rev else r) for f, r in facts_raw.items()}
    lines5 = {r.filing_id: v4m.bctc_line(None if r.filing_id in bug else r.mda_clean, r.year, r.quarter, tok, facts5.get(r.filing_id))
              for r in text.itertuples(index=False)}
    assert all(lines5.get(f) for f in bug), "a unit-bug filing would lose its whole BCTC line"
    pit = df.pit_filing_id
    df["text_prompt_prefix"] = [v4m.rebuild_prompt(p, lines5.get(f)) for p, f in zip(df.text_prompt_prefix, pit)]
    in_bug = pit.isin(bug)
    df["ground_truth_explanation"] = [MDA_BULLET.sub("", e) if b else e for e, b in zip(df.ground_truth_explanation, in_bug)]

    # 3. bctc_* metadata follows the filing shown in the prompt
    tag = df.text_prompt_prefix.str.extract(TAG)
    tag_fid = (df.ticker + "_Q" + tag[0] + "_" + tag[1]).where(tag[0].notna())
    assert (tag_fid.fillna("") == pit.where(df.text_prompt_prefix.str.contains(TAG)).fillna("")).all()
    old_fid = df.bctc_filing_id.copy()
    df["bctc_filing_id"] = tag_fid
    for new, src in META.items():
        df[new] = tag_fid.map(ds[src])
    df["bctc_published_at"] = pd.to_datetime(df.bctc_published_at, utc=True)
    df["bctc_available_at"] = pd.to_datetime(df.bctc_available_at, utc=True)
    has = df.bctc_filing_id.notna()
    assert (df.bctc_available_at[has] <= df.prediction_at[has]).all(), "PIT violation (available_at_eff > prediction_at)"
    assert df.bctc_available_at[~has].isna().all()
    df["bctc_age_days"] = (df.prediction_at - df.bctc_available_at).dt.days.astype("Int64")

    # 4. Drop dirty/dead columns; 5. scale macro
    assert v4.esg_publication_status.nunique() == 1 and v4.total_esg_score.isna().all() and v4.esg_available_at.isna().all()
    macro = pd.DataFrame(np.vstack(df.macro_tabular.to_numpy()), columns=MACRO_NAMES, index=df.index)
    is_train = df.split.eq("train").to_numpy()
    mspec = fit_macro(macro, is_train)
    mvals, _, _ = v4m.apply_scaler(macro, mspec)
    clip_by_split = {s: {c: int((np.abs((macro.loc[df.split == s, c] - mspec[c]["center"]) / mspec[c]["scale"]) > CLIP).sum())
                         for c in MACRO_NAMES} for s in ("train", "val", "test")}
    df["macro_tabular"] = list(mvals[MACRO_NAMES].to_numpy(dtype=np.float64))
    tab = json.load(open(V4_SCALER, encoding="utf-8"))
    with open(SCALER, "w", encoding="utf-8") as fh:
        json.dump({**tab, "macro": {"columns": MACRO_NAMES, "clip": CLIP, "fit_split": "train", "spec": mspec}},
                  fh, ensure_ascii=False, indent=2)

    out = df[[c for c in v4.columns if c not in DROP_COLS] + ["bctc_age_days"]]

    # 6. Gates
    p, e = out.text_prompt_prefix, out.ground_truth_explanation
    for col in ("text_prompt_prefix", "ground_truth_explanation"):
        assert out[col].str.contains(r"Doanh thu thuần 0 tỷ|đạt 0 tỷ|\bnan\b|\bNone\b").sum() == 0, f"zero/nan fact left in {col}"
    flagged_rows = in_bug.to_numpy()
    assert not p[flagged_rows].str.contains("MD&A:").any() and not e[flagged_rows].str.contains("Giải trình từ Ban Giám đốc").any()
    assert not p[flagged_rows].str.contains(OLD_UNIT_PAT).any() and not e[flagged_rows].str.contains(OLD_UNIT_PAT).any()
    unflagged_unit_hits = int(p[~flagged_rows].str.contains(OLD_UNIT_PAT).sum())  # tiny non-zero amounts, reported only
    leftover_zero = int(p.str.contains(ZERO_PAT).sum() + e.str.contains(ZERO_PAT).sum())
    assert leftover_zero == 0, f"{leftover_zero} zero-amount MD&A lines left in prompt/explanation"
    # explanation and prompt must cite the same BCTC period; rows without a BCTC line carry no BCTC claim at all
    src_p = p.str.extract(TAG).pipe(lambda t: "BCTC_Q" + t[0] + "_" + t[1])
    src_e = e.str.findall(r"\[SRC: (BCTC_Q\d_\d{4})\]")
    assert all((pd.isna(s) and not x) or [s] == sorted(set(x)) for s, x in zip(src_p, src_e)), "prompt/explanation SRC differ"
    no_line = ~p.str.contains(TAG)
    assert not e[no_line].str.contains(r"\[SRC: BCTC_|^- Kết quả kinh doanh kỳ|^- Chỉ tiêu vận hành", flags=re.M).any(), "BCTC claim without BCTC line"
    # the saved macro spec, loaded from the JSON as inference will, reproduces v5 macro_tabular
    saved = json.load(open(SCALER, encoding="utf-8"))["macro"]["spec"]
    again, _, _ = v4m.apply_scaler(macro, saved)
    assert np.allclose(again[MACRO_NAMES].to_numpy(), np.vstack(out.macro_tabular.to_numpy()), atol=1e-9), "macro scaler JSON differs"
    for c in ("sample_id", "ticker", "date", "split", "label_direction", "excess_return_5d", "forward_return_5d", "close",
              "news_7d_count", "prediction_at"):
        assert out[c].equals(v4[c]), f"{c} changed"
    for c in ("tabular_feature_vector", "tabular_mask_vector"):
        assert all(np.array_equal(a, b) for a, b in zip(out[c], v4[c])), f"{c} changed"
    assert all(np.array_equal(np.stack(a), np.stack(b)) for a, b in zip(out.ohlcv_window, v4.ohlcv_window)), "ohlcv_window changed"
    changed_p, changed_e = (out.text_prompt_prefix != v4.text_prompt_prefix), (out.ground_truth_explanation != v4.ground_truth_explanation)
    zero_rows = pit.isin(zero_rev).to_numpy()
    assert changed_p.to_numpy().tolist() == (flagged_rows | zero_rows).tolist(), "prompt diff != flagged | revenue==0 rows"
    assert changed_e.to_numpy().tolist() == flagged_rows.tolist(), "explanation diff != flagged rows"
    same = old_fid.notna() & old_fid.eq(out.bctc_filing_id)
    for new in ("bctc_version_id", "bctc_pdf_sha256", "bctc_payload_sha256", "bctc_published_precision", "bctc_publication_status"):
        assert out.loc[same, new].equals(v4.loc[same, new]), f"{new} differs on unchanged filings"
    assert out.date.min() >= pd.Timestamp("2020-01-01") and out.date.max() <= pd.Timestamp("2026-12-31"), "outside 2020-2026"
    pm_v4, pm_v5 = pillar_numbers_missing(v4), pillar_numbers_missing(out)
    assert pm_v5 <= pm_v4, f"explanation numbers missing from prompt: v4={pm_v4} v5={pm_v5}"

    full = [a + "\n\n" + b for a, b in zip(p, e)]
    n_comb = pd.Series([len(i) for i in tok(full)["input_ids"]], index=out.index)
    n_prompt = pd.Series([len(i) for i in tok(p.tolist())["input_ids"]], index=out.index)
    p99, mx = float(n_comb[is_train].quantile(0.99)), int(n_comb.max())
    assert p99 <= v4m.COMBINED_P99_LIMIT, f"combined p99 {p99}"
    z = np.vstack(out.macro_tabular.to_numpy())
    assert np.isfinite(z).all()
    print(f"macro train mean {np.round(z[is_train].mean(0), 2).tolist()} std {np.round(z[is_train].std(0), 2).tolist()}")

    out.to_parquet(V5, index=False)
    for name in ("V1", "V2", "V3", "V4"):
        want = {"V1": v4m.V1_HASH_EXPECTED, "V2": v4m.V2_HASH_EXPECTED, "V3": v4m.V3_HASH_EXPECTED, "V4": V4_HASH_EXPECTED}[name]
        assert v4m.compute_sha256(getattr(v4m, name)) == want
    v5_hash = v4m.compute_sha256(V5)
    print(f"Wrote {V5}: {out.shape}\nV5 SHA-256: {v5_hash}")

    macro_rows = "\n".join(f"| `{c}` | {mspec[c]['kind']} | {clip_by_split['train'][c]} | {clip_by_split['val'][c]} | {clip_by_split['test'][c]} |"
                           for c in MACRO_NAMES)
    stale = int((out.bctc_age_days > 200).sum())
    dropped = ", ".join(f"`{c}`" for c in DROP_COLS)
    report = f"""# Đóng gói finstar_train_ready_v5

Sinh bởi `scripts/finstar/07_package_v5.py` từ v4 (sha256 `{V4_HASH_EXPECTED[:12]}…` được ghim; v1–v4 giữ nguyên 100%). {len(out):,} dòng × {out.shape[1]} cột, {out.date.min():%Y-%m-%d} → {out.date.max():%Y-%m-%d}.

## 1. Thay đổi so với v4
| # | Lỗi (audit 2026-10-16) | Cách sửa | Số lượng |
|---|---|---|---|
| 1 | MD&A mâu thuẫn Vietcap: ghi sai đơn vị (Mã 10 / Mã 60 lệch ≥100×: {n_unit} kỳ) hoặc ghi 0 ở dòng Mã 01/10/11/20/60/61/270/400/CFO khi Vietcap ≥ 1 tỷ (số 0 giả do OCR thiếu: {n_zero} kỳ) | Bỏ MD&A khỏi **prompt và giải thích**, giữ fact sheet | {len(bug)} kỳ BCTC → {int(flagged_rows.sum()):,} dòng đổi |
| 2 | BVH: "Doanh thu thuần 0 tỷ" | Doanh thu đúng bằng 0 coi như thiếu | {int((zero_rows & ~flagged_rows).sum()):,} dòng chỉ đổi do lỗi này; tổng prompt đổi {int(changed_p.sum()):,} |
| 3 | `bctc_*` theo ngày PDF, lệch tag prompt | Gán lại theo kỳ trong prompt, `bctc_available_at` = `available_at_eff`; dòng không có BCTC trong prompt → NULL | {int((old_fid.fillna('') != out.bctc_filing_id.fillna('')).sum()):,} dòng đổi `bctc_filing_id` |
| 4 | Cột bẩn/chết | Bỏ {dropped} | 5 cột |
| 5 | `macro_tabular` chưa scale | Robust z (hoặc z nếu >5% train bị clip), fit train, clip ±{CLIP:g} | 12 chiều, spec ở khóa `macro` của `finstar_v5_tabular_scaler.json` |
| 6 | Không ghi tuổi BCTC | Cột `bctc_age_days` (prompt không đổi) | {stale:,} dòng > 200 ngày |

Cách phát hiện MD&A mâu thuẫn: regex cũ `VND (0.0x tỷ VND)` vừa gắn cờ nhầm các số nhỏ khác 0 (lợi ích cổ đông thiểu số…) vừa bỏ sót số 0 giả. v5 đối chiếu từng dòng có mã (Mã NN, CFO) trong MD&A với Vietcap của đúng kỳ và đánh dấu kỳ vi phạm (mã: {', '.join(sorted({f.split('_')[0] for f in bug}))}). Kiểm tra sau khi sửa: còn {leftover_zero} dòng `0 VND (0.00 tỷ VND)` trong prompt/giải thích; còn {unflagged_unit_hits:,} dòng prompt chứa số nhỏ **khác 0** (mẫu `0.0x tỷ VND`) ở các kỳ mà mọi dòng có mã đều khớp Vietcap.

## 2. Kiểm tra (đều assert trong script)
- Dựng lại prompt v4 bằng hàm gốc → trùng từng byte trước khi áp bản sửa.
- Chỉ đổi đúng các dòng dự kiến: prompt = dòng MD&A lỗi ∪ dòng doanh thu 0; giải thích = dòng MD&A lỗi.
- Giữ nguyên so với v4: `sample_id`, `ticker`, `date`, `split`, nhãn, `excess/forward_return_5d`, `close`, `prediction_at`, `tabular_*`, `ohlcv_window`.
- `bctc_available_at ≤ prediction_at`: 0 vi phạm. Tag prompt = `bctc_filing_id` trên mọi dòng có tag.
- Số trong bullet BCTC của giải thích không có trong prompt: v4 {pm_v4}, v5 {pm_v5}.
- Giải thích và prompt trích cùng một kỳ BCTC (`[SRC: BCTC_…]`); dòng không có BCTC trong prompt thì giải thích không có tag hay bullet BCTC.
- Scaler macro nạp lại từ JSON tái tạo đúng `macro_tabular` (sai số < 1e-9).
- Token (prompt + giải thích) train p99 = {p99:.0f} (đạt chuẩn ≤ 1024), nhưng lớn nhất {mx} và có {int((n_comb > 1024).sum())} dòng > 1024 (v4 cũng vậy; v5 chỉ rút ngắn) → trainer phải cắt (`truncation`). Prompt riêng p99 train {float(n_prompt[is_train].quantile(0.99)):.0f}.
- Phạm vi 2020–2026 (lịch sử Vietcap 2018–2019 chỉ làm lag ở bước trước, không có dòng nào trong v5).

## 3. Số giá trị macro bị clip (|z| > {CLIP:g})
| Chiều | Kiểu | train | val | test |
|---|---|---:|---:|---:|
{macro_rows}

## 4. SHA-256
`v5`: `{v5_hash}`
"""
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write(report)
    print(f"Saved report to {REPORT}\nPHASE 7 (v5) PACKAGING COMPLETE.")


if __name__ == "__main__":
    main()
