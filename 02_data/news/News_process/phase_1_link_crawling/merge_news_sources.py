#!/usr/bin/env python3
"""
scripts/merge_news_sources.py
--------------------------------------------------------------------------------
Seamless Merger for Master News Lake (data/news.parquet).

Appends data/news_tinnhanhchungkhoan.parquet into data/news.parquet:
1. Aligns schemas across CafeF, Vietstock, and Tin Nhanh Chứng Khoán.
2. Removes duplicate URLs.
3. Sorts chronologically per ticker.
4. Preserves single source of truth at data/news.parquet.
--------------------------------------------------------------------------------
"""

import sys
import pandas as pd
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MASTER_FILE = DATA_DIR / "news.parquet"
TNCK_FILE = DATA_DIR / "news_tinnhanhchungkhoan.parquet"


def merge_datasets():
    if not MASTER_FILE.exists():
        print(f"❌ Không tìm thấy master file {MASTER_FILE}")
        return
    if not TNCK_FILE.exists():
        print(f"❌ Không tìm thấy TNCK file {TNCK_FILE}")
        return

    print("=" * 70)
    print("BẮT ĐẦU GỘP NGUỒN TIN NHANH CHỨNG KHOÁN VÀO MASTER TABLE")
    print("=" * 70)

    df_master = pd.read_parquet(MASTER_FILE)
    df_tnck = pd.read_parquet(TNCK_FILE)

    print(f"Master (CafeF + Vietstock) hiện tại: {len(df_master):,} dòng")
    print(f"Tin Nhanh Chứng Khoán mới:           {len(df_tnck):,} dòng")

    # Align columns
    for col in df_master.columns:
        if col not in df_tnck.columns:
            if col == "status":
                df_tnck[col] = "pending"
            elif col == "is_useful":
                df_tnck[col] = True
            elif col == "updated_at":
                df_tnck[col] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            else:
                df_tnck[col] = None

    # Keep master schema
    df_tnck = df_tnck[df_master.columns].copy()

    # Concatenate
    df_all = pd.concat([df_master, df_tnck], ignore_index=True)
    before_dedup = len(df_all)
    df_all.drop_duplicates(subset=["url"], keep="first", inplace=True)
    dedup_removed = before_dedup - len(df_all)

    # Sort
    df_all.sort_values(by=["ticker", "publish_time"], ascending=[True, False], inplace=True)
    df_all.reset_index(drop=True, inplace=True)

    # Save
    df_all.to_parquet(MASTER_FILE, index=False)
    print(f"\n✅ ĐÃ GỘP THÀNH CÔNG VÀO {MASTER_FILE}!")
    print(f"Tổng số bài báo sau gộp: {len(df_all):,}")
    print(f"Số link trùng đã loại bỏ: {dedup_removed:,}")
    print("\nPhân bổ theo nguồn:")
    print(df_all["source"].value_counts().to_string())
    print("=" * 70)


if __name__ == "__main__":
    merge_datasets()
