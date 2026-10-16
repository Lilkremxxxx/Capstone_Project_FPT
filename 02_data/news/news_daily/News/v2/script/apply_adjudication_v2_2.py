#!/usr/bin/env python3
"""
apply_adjudication_v2_2.py
--------------------------------------------------------------------------------
Hợp nhất kết quả phán quyết tài chính V1 vs V2 từ LLM adjudication vào News V2.2.
Chạy sau build_v2_2_hardening.py và apply_label_fixes_v2_2.py.
Cập nhật 3 file:
- full_canonical_news_v2_2.parquet
- train_ready_multimodal_news_v2_2.parquet
- context_news_v2_2.parquet
Cập nhật report:
- v2_2_hardening_report.json (key 'adjudication')
Tính chất: Idempotent.
--------------------------------------------------------------------------------
"""

import sys
import os
import glob
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

import pandas as pd
import numpy as np

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# Đường dẫn thư mục
SCRIPT_DIR = Path(__file__).resolve().parent
NEWS_V2_DIR = SCRIPT_DIR.parent
CAPSTONE_ROOT = NEWS_V2_DIR.parent.parent
DATA_V2_2_DIR = NEWS_V2_DIR / "data_v2_2"
ADJUDICATION_DIR = DATA_V2_2_DIR / "adjudication"

CANDIDATES_PATH = ADJUDICATION_DIR / "candidates.parquet"
OHLCV_PATH = CAPSTONE_ROOT / "Data_OHLC" / "ohlcv_daily.csv"
REPORT_PATH = DATA_V2_2_DIR / "v2_2_hardening_report.json"

CANONICAL_PATH = DATA_V2_2_DIR / "full_canonical_news_v2_2.parquet"
TRAIN_READY_PATH = DATA_V2_2_DIR / "train_ready_multimodal_news_v2_2.parquet"
CONTEXT_PATH = DATA_V2_2_DIR / "context_news_v2_2.parquet"

if str(NEWS_V2_DIR) not in sys.path:
    sys.path.insert(0, str(NEWS_V2_DIR))

# Import merge logic & OHLCV helper
from script.merge_adjudication_v2_2 import (
    merge_single_field,
    FIELDS,
    FIELD_BASE,
    FIELD_SHORT,
)
from script.build_v2_2_hardening import prepare_ohlcv_data


def load_adjudication_results(
    adjudication_dir: Path
) -> Tuple[Dict[int, Dict[str, Any]], int, int]:
    """
    Nạp toàn bộ kết quả từ results_shard_*.jsonl và results_sweep_*.jsonl (loại trừ pilot_*).
    De-duplicate theo article_id, đếm số trùng và xung đột.
    """
    files = sorted(glob.glob(str(adjudication_dir / "results_shard_*.jsonl"))) + \
            sorted(glob.glob(str(adjudication_dir / "results_sweep_*.jsonl")))

    logging.info(f"Tìm thấy {len(files)} file kết quả adjudication (shard + sweep).")
    all_records = []
    for fpath in files:
        with open(fpath, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        all_records.append(json.loads(line.strip()))
                    except Exception as e:
                        logging.warning(f"Lỗi đọc JSON line trong {Path(fpath).name}: {e}")

    logging.info(f"Tổng số bản ghi đọc được: {len(all_records):,}")

    records_by_id: Dict[int, Dict[str, Any]] = {}
    dup_count = 0
    conflict_count = 0

    for rec in all_records:
        aid = int(rec["article_id"])
        if aid in records_by_id:
            dup_count += 1
            if rec.get("adjudication") != records_by_id[aid].get("adjudication"):
                conflict_count += 1
        else:
            records_by_id[aid] = rec

    logging.info(f"Số bản ghi unique: {len(records_by_id):,}, Duplicate: {dup_count}, Conflicts: {conflict_count}")
    return records_by_id, dup_count, conflict_count


def merge_candidate_records(
    records_by_id: Dict[int, Dict[str, Any]],
    candidates_path: Path
) -> Tuple[pd.DataFrame, List[int]]:
    """
    Gộp phán quyết cho các bài ứng viên dựa trên candidates.parquet.
    """
    logging.info(f"Đọc candidates từ {candidates_path}...")
    candidates_df = pd.read_parquet(candidates_path)
    cand_ids = set(candidates_df["article_id"].astype(int))
    missing_ids = sorted(list(cand_ids - set(records_by_id.keys())))

    id_to_meta = {int(r["article_id"]): r for _, r in candidates_df.iterrows()}

    rows = []
    for aid, rec in records_by_id.items():
        if aid not in id_to_meta:
            continue
        meta = id_to_meta[aid]
        ticker = meta.get("ticker", rec.get("ticker", ""))
        key_a = meta.get("key_A", rec.get("key_A", "v1"))
        key_b = meta.get("key_B", rec.get("key_B", "v2"))
        pub_time = meta.get("publish_time", rec.get("publish_time", ""))
        adj_dict = rec.get("adjudication", {})

        row_data = {
            "article_id": aid,
            "ticker": ticker,
            "publish_time": pub_time,
        }

        for col in FIELDS:
            base = FIELD_BASE[col]
            short = FIELD_SHORT[col]
            field_adj = adj_dict.get(col, {})
            val_a = meta.get(f"{col}_A")
            val_b = meta.get(f"{col}_B")

            final_val, verdict, src, mask = merge_single_field(
                col, field_adj, val_a, val_b, key_a, key_b
            )

            row_data[f"feat_{base}_adj"] = final_val
            row_data[f"mask_{short}_adj"] = mask
            row_data[f"adj_source_{short}"] = src

        rows.append(row_data)

    cand_res_df = pd.DataFrame(rows)
    logging.info(f"Đã xử lý merge cho {len(cand_res_df):,} bài ứng viên.")
    return cand_res_df, missing_ids


def apply_f4_rules_adj(
    adj_df: pd.DataFrame,
    ohlc_clean: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """
    Tái áp dụng F4 rules (a) và (b) trên các cột _adj:
    (a) feat_revenue_vnd_adj < 0 hoặc > 10 * market_cap (với mask_revenue_adj == 1)
    (b) |feat_net_profit_vnd_adj| > 1 * market_cap (với mask_net_profit_adj == 1)
    (b) |feat_pre_tax_profit_vnd_adj| > 1 * market_cap (với mask_pre_tax_profit_adj == 1)
    Vi phạm -> _adj = 0.0, mask = 0, ghi nhận flag vào adj_sanity_flags.
    """
    logging.info("Tái áp dụng F4 rules (a) & (b) trên các cột _adj...")
    df_work = adj_df.copy()
    df_work["_orig_order"] = np.arange(len(df_work))
    df_work["_ticker_str"] = df_work["ticker"].astype(str)
    df_work["_pub_dt"] = pd.to_datetime(df_work["publish_time"].astype(str).str[:10])
    df_sorted = df_work.sort_values("_pub_dt").reset_index(drop=True)

    merged = pd.merge_asof(
        df_sorted,
        ohlc_clean[["stock_id", "ohlc_dt", "market_cap_filled", "shares_out_filled"]],
        left_on="_pub_dt",
        right_on="ohlc_dt",
        left_by="_ticker_str",
        right_by="stock_id",
        direction="backward",
    )
    merged["market_cap_filled"] = merged.groupby("_ticker_str")["market_cap_filled"].bfill().ffill()
    aligned = merged.sort_values("_orig_order").reset_index(drop=True)

    v_a = ((aligned["feat_revenue_vnd_adj"] < 0) | (aligned["feat_revenue_vnd_adj"] > 10.0 * aligned["market_cap_filled"])) & (aligned["mask_revenue_adj"] == 1)
    v_b_npat = (aligned["feat_net_profit_vnd_adj"].abs() > 1.0 * aligned["market_cap_filled"]) & (aligned["mask_net_profit_adj"] == 1)
    v_b_ebt = (aligned["feat_pre_tax_profit_vnd_adj"].abs() > 1.0 * aligned["market_cap_filled"]) & (aligned["mask_pre_tax_profit_adj"] == 1)

    df_res = adj_df.copy()
    df_res.loc[v_a, "feat_revenue_vnd_adj"] = 0.0
    df_res.loc[v_a, "mask_revenue_adj"] = 0

    df_res.loc[v_b_npat, "feat_net_profit_vnd_adj"] = 0.0
    df_res.loc[v_b_npat, "mask_net_profit_adj"] = 0

    df_res.loc[v_b_ebt, "feat_pre_tax_profit_vnd_adj"] = 0.0
    df_res.loc[v_b_ebt, "mask_pre_tax_profit_adj"] = 0

    flags_list = [[] for _ in range(len(df_res))]
    for idx in np.where(v_a)[0]:
        flags_list[idx].append("rule_a_revenue")
    for idx in np.where(v_b_npat)[0]:
        flags_list[idx].append("rule_b_net_profit")
    for idx in np.where(v_b_ebt)[0]:
        flags_list[idx].append("rule_b_pre_tax_profit")

    df_res["adj_sanity_flags"] = pd.Series([",".join(f) for f in flags_list], index=df_res.index, dtype="string")

    f4_counts = {
        "rule_a_revenue": int(v_a.sum()),
        "rule_b_net_profit": int(v_b_npat.sum()),
        "rule_b_pre_tax_profit": int(v_b_ebt.sum()),
        "total_articles_flagged": int((v_a | v_b_npat | v_b_ebt).sum())
    }
    logging.info(f"Kết quả F4 trên _adj: {f4_counts}")
    return df_res, f4_counts


def apply_to_dataset(
    df: pd.DataFrame,
    adj_cand_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Thêm/cập nhật 13 cột _adj vào dataframe:
    - Bài trong candidates: nhận giá trị từ adj_cand_df.
    - Bài không trong candidates: nhận giá trị hiện tại của V2.2, source='not_adjudicated', sanity_flags="".
    Bảo toàn nguyên vẹn 100% cột gốc.
    """
    df_out = df.copy()
    cand_ids = set(adj_cand_df["article_id"].astype(int))
    is_cand = df_out["article_id"].isin(cand_ids)

    # Khởi tạo mặc định cho toàn bộ các dòng
    for col in FIELDS:
        base = FIELD_BASE[col]
        short = FIELD_SHORT[col]
        orig_feat = f"feat_{base}"
        orig_mask = f"mask_{short}"

        df_out[f"feat_{base}_adj"] = df_out[orig_feat].astype("float64")
        df_out[f"mask_{short}_adj"] = df_out[orig_mask].astype("int64")
        df_out[f"adj_source_{short}"] = pd.Series("not_adjudicated", index=df_out.index, dtype="string")

    df_out["adj_sanity_flags"] = pd.Series("", index=df_out.index, dtype="string")

    # Gán giá trị phán quyết cho các dòng thuộc candidates
    if is_cand.sum() > 0:
        adj_indexed = adj_cand_df.set_index("article_id")
        cand_indices = df_out.index[is_cand]
        matched = adj_indexed.loc[df_out.loc[cand_indices, "article_id"]]

        for col in FIELDS:
            base = FIELD_BASE[col]
            short = FIELD_SHORT[col]
            df_out.loc[cand_indices, f"feat_{base}_adj"] = matched[f"feat_{base}_adj"].values
            df_out.loc[cand_indices, f"mask_{short}_adj"] = matched[f"mask_{short}_adj"].values
            df_out.loc[cand_indices, f"adj_source_{short}"] = matched[f"adj_source_{short}"].astype("string").values

        df_out.loc[cand_indices, "adj_sanity_flags"] = matched["adj_sanity_flags"].astype("string").values

    return df_out


def compute_adjudication_stats(
    canon_orig: pd.DataFrame,
    canon_updated: pd.DataFrame,
    adj_cand_df: pd.DataFrame,
    missing_ids: List[int],
    dup_count: int,
    conflict_count: int,
    f4_counts: Dict[str, int]
) -> Dict[str, Any]:
    """
    Tính toán đầy đủ số liệu thống kê theo yêu cầu của Task F9.
    """
    cand_ids = set(adj_cand_df["article_id"].astype(int))

    # Phân bổ nguồn per field trên candidates
    source_dist_candidates = {}
    for col in FIELDS:
        short = FIELD_SHORT[col]
        source_dist_candidates[short] = adj_cand_df[f"adj_source_{short}"].value_counts().to_dict()

    # Phân bổ nguồn per field trên toàn canonical dataset
    source_dist_canonical = {}
    for col in FIELDS:
        short = FIELD_SHORT[col]
        source_dist_canonical[short] = canon_updated[f"adj_source_{short}"].value_counts().to_dict()

    # So sánh giá trị trên candidates giữa V2.2 và _adj
    cand_mask = canon_orig["article_id"].isin(cand_ids)
    sub_orig = canon_orig.loc[cand_mask].set_index("article_id")
    sub_upd = canon_updated.loc[cand_mask].set_index("article_id")

    field_pairs = [
        ("feat_revenue_vnd", "feat_revenue_vnd_adj", "mask_revenue", "mask_revenue_adj", "revenue"),
        ("feat_net_profit_vnd", "feat_net_profit_vnd_adj", "mask_net_profit", "mask_net_profit_adj", "net_profit"),
        ("feat_pre_tax_profit_vnd", "feat_pre_tax_profit_vnd_adj", "mask_pre_tax_profit", "mask_pre_tax_profit_adj", "pre_tax_profit"),
        ("feat_yoy_growth_pct", "feat_yoy_growth_pct_adj", "mask_yoy_growth", "mask_yoy_growth_adj", "yoy_growth"),
    ]

    any_changed = pd.Series(False, index=sub_orig.index)
    has_nonzero_to_zero = pd.Series(False, index=sub_orig.index)
    has_zero_to_nonzero = pd.Series(False, index=sub_orig.index)

    field_level_stats = {}
    total_nonzero_to_zero_fields = 0
    total_zero_to_nonzero_fields = 0

    for f_v2, f_adj, m_v2, m_adj, name in field_pairs:
        diff = (sub_orig[f_v2] != sub_upd[f_adj]) | (sub_orig[m_v2] != sub_upd[m_adj])
        nz_to_z = (sub_orig[f_v2] != 0) & (sub_upd[f_adj] == 0)
        z_to_nz = (sub_orig[f_v2] == 0) & (sub_upd[f_adj] != 0)

        any_changed |= diff
        has_nonzero_to_zero |= nz_to_z
        has_zero_to_nonzero |= z_to_nz

        cnt_nz_to_z = int(nz_to_z.sum())
        cnt_z_to_nz = int(z_to_nz.sum())
        total_nonzero_to_zero_fields += cnt_nz_to_z
        total_zero_to_nonzero_fields += cnt_z_to_nz

        field_level_stats[name] = {
            "changed_count": int(diff.sum()),
            "nonzero_to_zero": cnt_nz_to_z,
            "zero_to_nonzero": cnt_z_to_nz
        }

    stats = {
        "timestamp": pd.Timestamp.now().isoformat(),
        "candidates_count": 5073,
        "candidates_covered": len(adj_cand_df),
        "missing_article_ids": missing_ids,
        "duplicates_count": dup_count,
        "conflicts_count": conflict_count,
        "distribution_adj_source_candidates": source_dist_candidates,
        "distribution_adj_source_canonical": source_dist_canonical,
        "f4_plausibility_adj": f4_counts,
        "changes_vs_v2_2": {
            "total_articles_changed": int(any_changed.sum()),
            "articles_with_nonzero_to_zero": int(has_nonzero_to_zero.sum()),
            "articles_with_zero_to_nonzero": int(has_zero_to_nonzero.sum()),
            "total_nonzero_to_zero_fields": total_nonzero_to_zero_fields,
            "total_zero_to_nonzero_fields": total_zero_to_nonzero_fields,
            "field_level": field_level_stats
        },
        "note": "feat_*_adj are INPUT columns, not label-only."
    }
    return stats


def main():
    logging.info("Bắt đầu thực thi apply_adjudication_v2_2.py...")

    # 1. Đọc và gộp kết quả adjudication
    records_by_id, dup_count, conflict_count = load_adjudication_results(ADJUDICATION_DIR)
    cand_adj_df, missing_ids = merge_candidate_records(records_by_id, CANDIDATES_PATH)

    # 2. Re-apply F4 plausibility rules (a),(b)
    logging.info(f"Nạp OHLCV từ {OHLCV_PATH}...")
    df_ohlc = pd.read_csv(OHLCV_PATH)
    ohlc_clean = prepare_ohlcv_data(df_ohlc)
    cand_adj_df, f4_counts = apply_f4_rules_adj(cand_adj_df, ohlc_clean)

    # 3. Nạp 3 dataset hiện tại
    logging.info(f"Nạp {CANONICAL_PATH}...")
    df_canon = pd.read_parquet(CANONICAL_PATH)
    logging.info(f"Nạp {TRAIN_READY_PATH}...")
    df_train = pd.read_parquet(TRAIN_READY_PATH)
    logging.info(f"Nạp {CONTEXT_PATH}...")
    df_context = pd.read_parquet(CONTEXT_PATH)

    # 4. Áp dụng các cột _adj vào 3 dataset
    logging.info("Gán các cột _adj vào canonical...")
    canon_updated = apply_to_dataset(df_canon, cand_adj_df)
    logging.info("Gán các cột _adj vào train-ready...")
    train_updated = apply_to_dataset(df_train, cand_adj_df)
    logging.info("Gán các cột _adj vào context...")
    context_updated = apply_to_dataset(df_context, cand_adj_df)

    # 5. Lưu 3 dataset parquet
    logging.info("Ghi lại 3 file parquet...")
    canon_updated.to_parquet(CANONICAL_PATH, index=False)
    train_updated.to_parquet(TRAIN_READY_PATH, index=False)
    context_updated.to_parquet(CONTEXT_PATH, index=False)
    logging.info("✅ Đã ghi thành công 3 file parquet.")

    # 6. Tính toán thống kê và cập nhật v2_2_hardening_report.json
    stats = compute_adjudication_stats(
        canon_orig=df_canon,
        canon_updated=canon_updated,
        adj_cand_df=cand_adj_df,
        missing_ids=missing_ids,
        dup_count=dup_count,
        conflict_count=conflict_count,
        f4_counts=f4_counts
    )

    logging.info(f"Cập nhật report JSON tại {REPORT_PATH}...")
    report_data = {}
    if REPORT_PATH.exists():
        with open(REPORT_PATH, "r", encoding="utf-8") as f:
            report_data = json.load(f)

    report_data["adjudication"] = stats

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2, ensure_ascii=False)
    logging.info("✅ Đã cập nhật key 'adjudication' vào report JSON.")

    # In báo cáo tóm tắt
    print("\n" + "=" * 60)
    print("📊 BÁO CÁO THỐNG KÊ ADJUDICATION NEWS V2.2:")
    print(f"- Candidates covered: {stats['candidates_covered']} / {stats['candidates_count']}")
    print(f"- Missing candidate IDs: {len(stats['missing_article_ids'])}")
    print(f"- Duplicates count: {stats['duplicates_count']}, Conflicts: {stats['conflicts_count']}")
    print(f"- F4 Plausibility violations on _adj: {stats['f4_plausibility_adj']}")
    print(f"- Total articles whose value changed vs V2.2: {stats['changes_vs_v2_2']['total_articles_changed']}")
    print(f"- Articles with at least one non-zero -> 0: {stats['changes_vs_v2_2']['articles_with_nonzero_to_zero']}")
    print(f"- Articles with at least one 0 -> non-zero: {stats['changes_vs_v2_2']['articles_with_zero_to_nonzero']}")
    print(f"- Field-level non-zero -> 0: {stats['changes_vs_v2_2']['total_nonzero_to_zero_fields']}")
    print(f"- Field-level 0 -> non-zero: {stats['changes_vs_v2_2']['total_zero_to_nonzero_fields']}")
    print("- Distribution of adj_source on candidates:")
    for fld, dist in stats["distribution_adj_source_candidates"].items():
        print(f"  [{fld}]: {dist}")
    print("=" * 60)


if __name__ == "__main__":
    main()
