#!/usr/bin/env python3
"""
scripts/deduplicate_news.py
--------------------------------------------------------------------------------
Cross-Source Near-Deduplication Engine for Financial News (OpenJev Standard).

Implements Character 5-Gram Jaccard Similarity within ticker/temporal windows
to identify and eliminate cross-posted press releases, duplicate wire news,
and near-identical articles between Cafef and Vietstock.

Methodology:
- Ticker-partitioned temporal sliding window (+/- 5 days)
- Character 5-gram Jaccard Similarity (threshold >= 0.75)
- Preserves master records (prioritizing already summarized / richer content)
- Automatically marks redundant articles as completed (category: TRUNG_LAP_SO_LIEU)
  so LLMs never waste quota or distort SFT training distributions.
--------------------------------------------------------------------------------
"""

import os
import re
import sys
import time
from datetime import datetime, timedelta
from typing import Set, Dict, List, Tuple, Any, Optional
from collections import defaultdict

import pandas as pd

PARQUET_FILE = "data/news.parquet"
DEFAULT_THRESHOLD = 0.75
MAX_DAY_DIFF = 5.0

def get_5grams(text: str) -> Set[str]:
    """Tạo tập hợp các character 5-grams từ văn bản đã chuẩn hóa."""
    clean = re.sub(r"[^\w\s]", " ", str(text).lower())
    clean = re.sub(r"\s+", " ", clean).strip()
    if len(clean) < 5:
        return {clean}
    return {clean[i:i+5] for i in range(len(clean) - 4)}

def jaccard_similarity(set_a: Set[str], set_b: Set[str]) -> float:
    """Tính độ tương đồng Jaccard giữa hai tập hợp n-grams."""
    union = len(set_a | set_b)
    if union == 0:
        return 0.0
    return len(set_a & set_b) / union

def parse_date(date_str: Any) -> Optional[datetime]:
    if not date_str or pd.isna(date_str):
        return None
    s = str(date_str).strip()
    for fmt in [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d",
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y",
    ]:
        try:
            return datetime.strptime(s[:19], fmt)
        except Exception:
            pass
    return None

def run_deduplication(threshold: float = DEFAULT_THRESHOLD, dry_run: bool = False):
    print("=" * 70)
    print("🔍 KHỞI ĐỘNG PIPELINE LỌC TRÙNG LẶP GẦN (JACCARD 5-GRAM DEDUPLICATION)")
    print(f"   Target File: {PARQUET_FILE}")
    print(f"   Ngưỡng Jaccard: >= {threshold:.2f} | Cửa sổ thời gian: +/- {MAX_DAY_DIFF:.0f} ngày")
    print("=" * 70)

    if not os.path.exists(PARQUET_FILE):
        print(f"❌ Không tìm thấy file {PARQUET_FILE}!")
        return

    df = pd.read_parquet(PARQUET_FILE)
    total_records = len(df)
    print(f"📊 Tổng số bản ghi trong bảng: {total_records:,}")

    # Chuẩn hóa cột ngày tháng
    df["parsed_date"] = df["publish_time"].apply(parse_date)

    # Gom nhóm theo ticker
    tickers = df["ticker"].dropna().unique()
    print(f"🏢 Tổng số mã ticker cần quét: {len(tickers):,}")

    duplicates_to_mark: Dict[int, Dict[str, Any]] = {}
    stats_exact = 0
    stats_ge_90 = 0
    stats_ge_80 = 0
    stats_ge_75 = 0

    t0 = time.time()
    total_pairs_compared = 0

    for ticker in tickers:
        sub_df = df[df["ticker"] == ticker].copy()
        if len(sub_df) < 2:
            continue

        # Sắp xếp theo ngày (nếu có)
        sub_df.sort_values(by=["parsed_date", "title"], inplace=True)
        indices = sub_df.index.tolist()

        # Tiền xử lý 5-grams tiêu đề
        grams_dict = {
            idx: get_5grams(sub_df.loc[idx, "title"])
            for idx in indices
        }

        # Quét theo sliding window
        for i in range(len(indices)):
            idx_a = indices[i]
            if idx_a in duplicates_to_mark:
                continue

            grams_a = grams_dict[idx_a]
            date_a = sub_df.loc[idx_a, "parsed_date"]

            for j in range(i + 1, len(indices)):
                idx_b = indices[j]
                if idx_b in duplicates_to_mark:
                    continue

                date_b = sub_df.loc[idx_b, "parsed_date"]
                if date_a and date_b:
                    diff_days = abs((date_b - date_a).total_seconds()) / 86400.0
                    if diff_days > MAX_DAY_DIFF:
                        # Vượt quá cửa sổ thời gian 5 ngày
                        if date_b > date_a:
                            break
                        continue

                total_pairs_compared += 1
                grams_b = grams_dict[idx_b]
                sim = jaccard_similarity(grams_a, grams_b)

                if sim >= threshold:
                    # Ghi nhận thống kê phân phối
                    if sim == 1.0:
                        stats_exact += 1
                    elif sim >= 0.90:
                        stats_ge_90 += 1
                    elif sim >= 0.80:
                        stats_ge_80 += 1
                    else:
                        stats_ge_75 += 1

                    # Quyết định bài nào là Master, bài nào là Duplicate
                    row_a = sub_df.loc[idx_a]
                    row_b = sub_df.loc[idx_b]

                    # Ưu tiên bài đã hoàn thành
                    a_completed = row_a["status"] == "completed" and bool(row_a["summary_vi"])
                    b_completed = row_b["status"] == "completed" and bool(row_b["summary_vi"])

                    if b_completed and not a_completed:
                        master_idx, dup_idx = idx_b, idx_a
                    else:
                        master_idx, dup_idx = idx_a, idx_b

                    master_row = sub_df.loc[master_idx]
                    duplicates_to_mark[dup_idx] = {
                        "is_useful": False,
                        "category": "TRUNG_LAP_SO_LIEU",
                        "rejection_reason": f"Trùng lặp Jaccard {sim:.2f} với tin #{master_idx}",
                        "status": "completed",
                        "model_used": "jaccard-5gram-dedup",
                        "updated_at": datetime.now().isoformat(),
                        "sim": sim,
                        "master_title": master_row["title"],
                        "dup_title": sub_df.loc[dup_idx, "title"]
                    }

                    if dup_idx == idx_a:
                        break  # idx_a đã bị đánh dấu là duplicate, chuyển sang i tiếp theo

    elapsed = time.time() - t0
    total_dups = len(duplicates_to_mark)

    print("\n" + "=" * 70)
    print(f"📊 BÁO CÁO KIỂM TOÁN TRÙNG LẶP (AUDIT RECEIPT - {elapsed:.2f}s)")
    print(f"   - Tổng cặp so sánh kiểm tra: {total_pairs_compared:,} cặp")
    print(f"   - Tổng số bài trùng lặp phát hiện: {total_dups:,} bài (~{total_dups/total_records*100:.1f}% dataset)")
    print("   - Phân bố ngưỡng tương đồng:")
    print(f"     + Trùng khớp tuyệt đối (Jaccard = 1.00): {stats_exact:,} bài")
    print(f"     + Trùng lặp rất cao (0.90 <= Jaccard < 1.0): {stats_ge_90:,} bài")
    print(f"     + Trùng lặp cao (0.80 <= Jaccard < 0.90): {stats_ge_80:,} bài")
    print(f"     + Trùng lặp gần (0.75 <= Jaccard < 0.80): {stats_ge_75:,} bài")
    print("=" * 70)

    # Hiển thị vài ví dụ minh họa
    print("\n🔍 Vài ví dụ trùng lặp tiêu biểu đã bắt được:")
    sample_dups = list(duplicates_to_mark.values())[:5]
    for k, d in enumerate(sample_dups):
        print(f"   [{k+1}] Độ tương đồng Jaccard: {d['sim']:.2f}")
        print(f"       Gốc:   {d['master_title']}")
        print(f"       Trùng: {d['dup_title']}\n")

    if dry_run:
        print("💡 Chế độ Dry-Run: Không ghi thay đổi xuống file.")
        return

    # Cập nhật trực tiếp vào file parquet
    if total_dups > 0:
        print(f"💾 Đang cập nhật {total_dups:,} nhãn trùng lặp vào {PARQUET_FILE}...")
        for dup_idx, info in duplicates_to_mark.items():
            # Chỉ cập nhật nếu bài này chưa được tóm tắt hữu ích trước đó
            if df.loc[dup_idx, "is_useful"] is not True:
                df.loc[dup_idx, "is_useful"] = False
                df.loc[dup_idx, "category"] = info["category"]
                df.loc[dup_idx, "rejection_reason"] = info["rejection_reason"]
                df.loc[dup_idx, "status"] = "completed"
                df.loc[dup_idx, "model_used"] = info["model_used"]
                df.loc[dup_idx, "updated_at"] = info["updated_at"]

        # Xóa cột tạm
        df.drop(columns=["parsed_date"], inplace=True)
        df.to_parquet(PARQUET_FILE, index=False)
        print(f"✅ ĐÃ CẬP NHẬT THÀNH CÔNG VÀO {PARQUET_FILE}!")

        # In lại thống kê tổng quan mới
        print("\n📈 TRẠNG THÁI MỚI CỦA BẢNG NEWS.PARQUET:")
        print(df["status"].value_counts())
        print("\nPhân loại hoàn thành:")
        print(df[df["status"] == "completed"]["category"].value_counts().head(10))

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD, help="Ngưỡng Jaccard (mặc định: 0.75)")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ chạy thử kiểm toán, không ghi đĩa")
    args = parser.parse_args()

    run_deduplication(threshold=args.threshold, dry_run=args.dry_run)
