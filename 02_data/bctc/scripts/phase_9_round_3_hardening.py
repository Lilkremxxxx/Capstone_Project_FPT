#!/usr/bin/env python3
"""
scripts/phase_9_round_3_hardening.py
--------------------------------------------------------------------------------
Phase 9 - Vòng 3 (Chốt Chặn Tối Thượng):
1. Thiết lập ngưỡng sàn độ dài nghiêm ngặt: len >= 600 ký tự (loại bỏ hoàn toàn tin vắn, sapo cụt, chú thích ảnh).
2. Thanh lọc các bài tường thuật dòng tiền khớp lệnh cuối ngày:
   - "Theo dấu dòng tiền cá mập..."
   - "Giao dịch khối ngoại ngày DD/MM..."
   - "Giao dịch tự doanh ngày DD/MM..."
   - "Khối ngoại/Tự doanh mua/bán ròng phiên..."

Đồng bộ hóa:
- data/train_ready_useful_news_v2.parquet
- data/enriched_news_v2.parquet
- data/archive/audit_phase_9_round_3_purged.csv
--------------------------------------------------------------------------------
"""

import sys
import json
import re
import logging
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def main():
    logging.info("Bắt đầu thực thi Phase 9 Vòng 3 (Chốt chặn tối thượng)...")
    train_path = PROJECT_ROOT / "data" / "train_ready_useful_news_v2.parquet"
    en_path = PROJECT_ROOT / "data" / "enriched_news_v2.parquet"

    df_train = pd.read_parquet(train_path)
    df_en = pd.read_parquet(en_path)
    logging.info(f"Loaded train_ready: {len(df_train)} rows; master enriched: {len(df_en)} rows.")

    df_train["len"] = df_train["content"].str.len()

    # Rule 1: Length < 600
    mask_short = (df_train["len"] < 600)

    # Rule 2: Daily trading flow digests (ex-post flow recaps)
    flow_patterns = [
        r'theo dấu dòng tiền',
        r'giao dịch khối ngoại ngày \d+',
        r'giao dịch tự doanh ngày \d+',
        r'khối ngoại (?:mua|bán) ròng phiên',
        r'tự doanh (?:mua|bán) ròng phiên',
        r'phiên \d+/\d+: khối ngoại',
        r'phiên \d+/\d+: tự doanh',
        r'giao dịch khối ngoại:\s*tháng \d+',
    ]
    flow_regex = re.compile('|'.join(flow_patterns), re.IGNORECASE)
    mask_flow = df_train["title"].str.contains(flow_regex, na=False)

    total_purge = mask_short | mask_flow

    purged_df = df_train[total_purge].copy()
    clean_df = df_train[~total_purge].copy()

    logging.info(f"Tổng số bài thanh lọc Vòng 3: {len(purged_df)}")
    logging.info(f"  - Tin vắn ngắn < 600 ký tự: {mask_short.sum()}")
    logging.info(f"  - Tường thuật dòng tiền khối ngoại/tự doanh: {mask_flow.sum()}")
    logging.info(f"Quy mô train_ready siêu sạch cuối cùng: {len(clean_df)}")

    # Assign rejection reason
    reasons = []
    for _, r in purged_df.iterrows():
        if r["len"] < 600:
            reasons.append("Bài viết tin vắn ngắn (< 600 ký tự) không đủ độ sâu phân tích tài chính toàn diện.")
        elif re.search(flow_regex, str(r["title"])):
            reasons.append("Bản tin tường thuật dòng tiền giao dịch khối ngoại / tự doanh cuối phiên, trùng lặp thông tin với nhánh OHLCV.")
        else:
            reasons.append("Bản tin thị trường ngoài phạm vi tiêu điểm doanh nghiệp.")

    purged_df["round_3_rejection_reason"] = reasons

    # Drop temporary calculation columns
    if "len" in clean_df.columns:
        clean_df = clean_df.drop(columns=["len"])

    # Save clean train_ready
    logging.info(f"Ghi file train_ready_useful_news_v2.parquet ({len(clean_df)} dòng)...")
    clean_df.to_parquet(train_path, index=False)

    # Update enriched_news_v2
    logging.info("Đồng bộ hóa nhãn loại trừ sang enriched_news_v2.parquet...")
    purged_id_map = dict(zip(purged_df["article_id"], purged_df["round_3_rejection_reason"]))

    for idx, r in df_en.iterrows():
        aid = r["article_id"]
        if aid in purged_id_map:
            df_en.at[idx, "is_useful"] = False
            df_en.at[idx, "rejection_reason"] = purged_id_map[aid]

            cat_val = df_en.at[idx, "catalysts"]
            cat_dict = {}
            if isinstance(cat_val, str):
                try:
                    cat_dict = json.loads(cat_val)
                except Exception:
                    pass
            elif isinstance(cat_val, dict):
                cat_dict = cat_val.copy()

            cat_dict["primary"] = "other.general"
            cat_dict["secondary"] = []
            cat_dict["confidence"] = {"other.general": 0.95}
            df_en.at[idx, "catalysts"] = json.dumps(cat_dict, ensure_ascii=False) if isinstance(cat_val, str) else cat_dict

    df_en.to_parquet(en_path, index=False)
    logging.info("Đã đồng bộ enriched_news_v2.parquet thành công.")

    # Save audit CSV
    audit_csv = PROJECT_ROOT / "data" / "archive" / "audit_phase_9_round_3_purged.csv"
    purged_df[["article_id", "ticker", "date", "title", "url", "len", "round_3_rejection_reason"]].to_csv(audit_csv, index=False)
    logging.info(f"Đã lưu audit log tại {audit_csv}")
    print("HOÀN THÀNH XUẤT SẮC VÒNG 3!")

if __name__ == "__main__":
    main()
