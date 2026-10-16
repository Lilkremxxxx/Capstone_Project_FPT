#!/usr/bin/env python3
"""
script/merge_adjudication_v2_2.py
--------------------------------------------------------------------------------
Hợp nhất kết quả phán quyết tài chính V1 vs V2 từ LLM adjudication JSONL.

Quy tắc xử lý per article + field:
1. is_plan == True -> final_value = 0.0, adj_source = 'none', mask = 0.
2. verdict in ('A', 'B', 'both'):
   - 'A': lấy giá trị gốc của bên A (key_A -> v1/v2).
   - 'B': lấy giá trị gốc của bên B (key_B -> v1/v2).
   - 'both': lấy giá trị của bên A/B (tương đương nhau), adj_source = 'both'.
   - Nếu giá trị == 0 -> mask = 0, adj_source = 'none'.
3. verdict == 'neither':
   - Chỉ dùng model value nếu parser xác minh được từ value_text hoặc evidence_quote
     trong vòng sai số 2%.
   - Nếu xác minh thành công -> final_value = model_value, adj_source = 'model', mask = 1.
   - Ngược lại -> final_value = 0.0, adj_source = 'none', mask = 0.
--------------------------------------------------------------------------------
"""

import sys
import os
import json
import re
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

import pandas as pd
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
V2_DIR = SCRIPT_DIR.parent
DATA_V2_2_DIR = V2_DIR / "data_v2_2"
ADJUDICATION_DIR = DATA_V2_2_DIR / "adjudication"

CANDIDATES_PATH = ADJUDICATION_DIR / "candidates.parquet"
DEFAULT_JSONL_PATH = ADJUDICATION_DIR / "pilot_20.jsonl"
DEFAULT_OUTPUT_PATH = ADJUDICATION_DIR / "pilot_20_merged.csv"

FIELDS = [
    "feat_revenue_vnd",
    "feat_net_profit_vnd",
    "feat_pre_tax_profit_vnd",
    "feat_yoy_growth_pct"
]

FIELD_BASE = {
    "feat_revenue_vnd": "revenue_vnd",
    "feat_net_profit_vnd": "net_profit_vnd",
    "feat_pre_tax_profit_vnd": "pre_tax_profit_vnd",
    "feat_yoy_growth_pct": "yoy_growth_pct"
}

FIELD_SHORT = {
    "feat_revenue_vnd": "revenue",
    "feat_net_profit_vnd": "net_profit",
    "feat_pre_tax_profit_vnd": "pre_tax_profit",
    "feat_yoy_growth_pct": "yoy_growth"
}


def parse_args():
    parser = argparse.ArgumentParser(description="Merge financial adjudication results.")
    parser.add_argument("--jsonl", type=Path, default=DEFAULT_JSONL_PATH, help="Path to adjudication results JSONL")
    parser.add_argument("--candidates", type=Path, default=CANDIDATES_PATH, help="Path to candidates.parquet")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT_PATH, help="Path to output CSV")
    return parser.parse_args()


def extract_numbers_and_units(text: str, is_pct: bool = False) -> List[float]:
    """Trích xuất và parse số lượng kèm đơn vị từ chuỗi văn bản tiếng Việt."""
    if not text:
        return []

    cands = []
    text_lower = text.lower()

    pattern = re.compile(
        r'(giảm|tăng|đạt|hơn|xấp xỉ|khoảng|-)?\s*(\d+(?:[.,]\d+)*)\s*(nghìn\s*t[ỷỉ]|ngàn\s*t[ỷỉ]|t[ỷỉ]|triệu|%|phần\s*trăm)?',
        re.IGNORECASE
    )

    for m in pattern.finditer(text):
        prefix, num_str, unit = m.groups()
        if not num_str:
            continue
        unit = (unit or "").lower().strip()

        if "nghìn t" in unit or "ngàn t" in unit:
            mult = 1e12
        elif "tỷ" in unit or "tỉ" in unit:
            mult = 1e9
        elif "triệu" in unit:
            mult = 1e6
        elif "%" in unit or "phần trăm" in unit:
            mult = 1.0
        else:
            mult = 1.0 if is_pct else None

        vals_to_try = []
        if "." in num_str and "," in num_str:
            last_dot = num_str.rfind(".")
            last_comma = num_str.rfind(",")
            if last_dot > last_comma:
                s = num_str.replace(",", "")
            else:
                s = num_str.replace(".", "").replace(",", ".")
            try:
                vals_to_try.append(float(s))
            except Exception:
                pass
        elif "," in num_str:
            try:
                vals_to_try.append(float(num_str.replace(",", ".")))
            except Exception:
                pass
            try:
                vals_to_try.append(float(num_str.replace(",", "")))
            except Exception:
                pass
        elif "." in num_str:
            parts = num_str.split(".")
            if len(parts) == 2 and len(parts[1]) == 3:
                try:
                    vals_to_try.append(float(parts[0] + parts[1]))
                except Exception:
                    pass
            try:
                vals_to_try.append(float(num_str))
            except Exception:
                pass
        else:
            try:
                vals_to_try.append(float(num_str))
            except Exception:
                pass

        is_neg = False
        if prefix and ("giảm" in prefix.lower() or "-" in prefix):
            is_neg = True

        for v in vals_to_try:
            sign = -1.0 if is_neg else 1.0
            if mult is not None:
                cands.append(sign * v * mult)
            else:
                if "tỷ" in text_lower or "tỉ" in text_lower:
                    cands.append(sign * v * 1e9)
                elif "triệu" in text_lower:
                    cands.append(sign * v * 1e6)
                cands.append(sign * v)

    return cands


def verify_model_value(model_val: Optional[float], value_text: Optional[str], evidence_quote: Optional[str], is_pct: bool = False) -> Tuple[bool, float]:
    """Kiểm tra giá trị model có thể tái lập từ văn bản trong vòng sai số 2%."""
    if model_val is None or pd.isna(model_val) or model_val == 0.0:
        return False, 0.0

    # Ưu tiên parse từ value_text (chuỗi nguyên văn chính xác)
    cands = []
    if value_text:
        cands.extend(extract_numbers_and_units(value_text, is_pct=is_pct))

    # Nếu không ra hoặc chưa có value_text, parse từ evidence_quote
    if evidence_quote:
        cands.extend(extract_numbers_and_units(evidence_quote, is_pct=is_pct))

    for c in cands:
        denom = max(abs(model_val), 1e-9)
        if abs(c - model_val) / denom <= 0.02:
            return True, float(model_val)

    return False, 0.0


def merge_single_field(
    col: str,
    field_adj: Dict[str, Any],
    val_a: Any,
    val_b: Any,
    key_a: str,
    key_b: str
) -> Tuple[float, str, str, int]:
    """
    Xử lý phán quyết 1 trường cho 1 bài báo.
    Returns: (final_val, verdict, source, mask)
    """
    is_pct = (col == "feat_yoy_growth_pct")
    verdict = str(field_adj.get("verdict", "")).strip().lower()
    is_plan = bool(field_adj.get("is_plan", False))
    correct_val = field_adj.get("correct_value")
    val_text = field_adj.get("value_text")
    evidence = field_adj.get("evidence_quote")

    # Quy tắc: is_plan == True -> 0
    if is_plan:
        return 0.0, verdict, "none", 0

    val_a_f = float(val_a) if (val_a is not None and not pd.isna(val_a)) else 0.0
    val_b_f = float(val_b) if (val_b is not None and not pd.isna(val_b)) else 0.0

    if verdict == "a":
        src = key_a
        final_val = val_a_f
        mask = 1 if final_val != 0.0 else 0
        final_src = src if mask == 1 else "none"
        return final_val, "A", final_src, mask

    elif verdict == "b":
        src = key_b
        final_val = val_b_f
        mask = 1 if final_val != 0.0 else 0
        final_src = src if mask == 1 else "none"
        return final_val, "B", final_src, mask

    elif verdict == "both":
        final_val = val_a_f if val_a_f != 0.0 else val_b_f
        mask = 1 if final_val != 0.0 else 0
        final_src = "both" if mask == 1 else "none"
        return final_val, "both", final_src, mask

    elif verdict == "neither":
        ok, verified_val = verify_model_value(correct_val, val_text, evidence, is_pct=is_pct)
        if ok and verified_val != 0.0:
            return verified_val, "neither", "model", 1
        else:
            return 0.0, "neither", "none", 0

    else:
        # Trường hợp không nhận diện được verdict
        return 0.0, "none", "none", 0


def process_merge(jsonl_path: Path, candidates_path: Path, out_path: Path) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    print(f"📖 Đọc candidates: {candidates_path}")
    candidates_df = pd.read_parquet(candidates_path)
    id_to_meta = {int(r["article_id"]): r for _, r in candidates_df.iterrows()}

    records = []
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    records.append(json.loads(line.strip()))
                except Exception:
                    pass

    print(f"📄 Đã nạp {len(records)} bản ghi adjudication từ {jsonl_path.name}")

    rows = []
    field_counts = {col: {"v1": 0, "v2": 0, "both": 0, "model": 0, "none": 0} for col in FIELDS}
    total_source_counts = {"v1": 0, "v2": 0, "both": 0, "model": 0, "none": 0}

    for rec in records:
        art_id = int(rec["article_id"])
        meta = id_to_meta.get(art_id, {})
        ticker = meta.get("ticker", rec.get("ticker", ""))
        key_a = meta.get("key_A", rec.get("key_A", "v1"))
        key_b = meta.get("key_B", rec.get("key_B", "v2"))
        adj_dict = rec.get("adjudication", {})

        row_data = {
            "article_id": art_id,
            "ticker": ticker
        }

        for col in FIELDS:
            base = FIELD_BASE[col]
            short = FIELD_SHORT[col]
            field_adj = adj_dict.get(col, {})
            val_a = meta.get(f"{col}_A")
            val_b = meta.get(f"{col}_B")

            final_val, verdict_str, source_str, mask = merge_single_field(
                col, field_adj, val_a, val_b, key_a, key_b
            )

            # Columns to add to train-ready/canonical
            row_data[f"feat_{base}_adj"] = final_val
            row_data[f"adj_verdict_{base}"] = verdict_str
            row_data[f"adj_source_{base}"] = source_str
            row_data[f"mask_{base}_adj"] = mask
            row_data[f"mask_{short}_adj"] = mask

            field_counts[col][source_str] += 1
            total_source_counts[source_str] += 1

        rows.append(row_data)

    out_df = pd.DataFrame(rows)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"✅ Đã lưu kết quả merge vào: {out_path} ({len(out_df)} bài)")

    stats = {
        "num_articles": len(out_df),
        "total_fields": len(out_df) * len(FIELDS),
        "total_source_counts": total_source_counts,
        "field_counts": field_counts
    }
    return out_df, stats


def main():
    args = parse_args()
    df, stats = process_merge(args.jsonl, args.candidates, args.out)

    print("\n" + "=" * 60)
    print("📊 THỐNG KÊ KẾT QUẢ MERGE ADJUDICATION:")
    print(f"- Tổng số bài: {stats['num_articles']}")
    print(f"- Tổng số field: {stats['total_fields']}")
    print("- Phân bổ nguồn (adj_source) toàn bộ:")
    for k, v in stats["total_source_counts"].items():
        pct = (v / stats['total_fields']) * 100 if stats['total_fields'] > 0 else 0
        print(f"  + {k:5s}: {v:3d} ({pct:5.1f}%)")

    print("\n- Phân bổ theo từng trường:")
    for col in FIELDS:
        base = FIELD_BASE[col]
        print(f"  [{base}]:")
        for src, cnt in stats["field_counts"][col].items():
            if cnt > 0:
                print(f"    - {src:5s}: {cnt}")
    print("=" * 60)


if __name__ == "__main__":
    main()
