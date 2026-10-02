#!/usr/bin/env python3
"""
scripts/cluster_events.py
--------------------------------------------------------------------------------
Financial Event Clustering & Two-Stream Feature Engineering Engine.

Implements:
1. Trading-Day Dynamic Window:
   - Weekdays: Bucket [15:00 T-1 -> 15:00 T] mapped to Session T.
   - Weekends / Non-trading: [15:00 Friday -> 09:00 Monday] collapsed into Monday ATO.
2. Hybrid Similarity Clustering:
   - Character 5-Gram Title Jaccard >= 0.70 OR
   - (Title Jaccard >= 0.50 AND Lead Content Jaccard >= 0.60).
3. Stream 1 (Semantic Alpha):
   - Selects 1 Master Representative article (is_representative=True).
4. Stream 2 (Media Attention Dynamics):
   - Tabular features: cluster_size, source_diversity, time_span_h, is_pre_market, lead_source.
--------------------------------------------------------------------------------
"""

from __future__ import annotations
import argparse
import math
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Set, Tuple, Any

import numpy as np
import pandas as pd


# Source authority weights
SOURCE_WEIGHTS: Dict[str, float] = {
    "tinnhanhchungkhoan": 1.2,
    "vietstock": 1.0,
    "cafef_search": 1.0,
    "cafef": 1.0,
    "unknown": 0.8
}


def get_5grams(text: str) -> Set[str]:
    """Extract character 5-grams after lowercasing and collapsing whitespace."""
    if not text:
        return set()
    s = re.sub(r"\s+", " ", str(text).lower().strip())
    if len(s) < 5:
        return {s} if s else set()
    return {s[i : i + 5] for i in range(len(s) - 4)}


def jaccard_similarity(set_a: Set[str], set_b: Set[str]) -> float:
    if not set_a or not set_b:
        return 0.0
    intersection = len(set_a.intersection(set_b))
    union = len(set_a.union(set_b))
    return intersection / union if union > 0 else 0.0


def assign_trading_session(dt: pd.Timestamp) -> pd.Timestamp:
    """
    Map an article timestamp to its target trading session:
    - Monday to Friday:
      - 00:00 -> 15:00: belongs to Session T (today)
      - 15:00 -> 23:59: belongs to Session T+1 (next trading day)
    - Friday after 15:00, Saturday, Sunday, Monday before 09:00:
      - All mapped to Monday's session (collapsed weekend window).
    """
    if pd.isna(dt):
        return pd.Timestamp("2000-01-01")

    weekday = dt.weekday()  # Monday is 0, Sunday is 6
    hour = dt.hour
    date = dt.normalize()

    if weekday in (0, 1, 2, 3):  # Mon, Tue, Wed, Thu
        if hour >= 15:
            # Impacts next business day
            target = date + pd.Timedelta(days=1)
        else:
            target = date
    elif weekday == 4:  # Friday
        if hour >= 15:
            # Impacts Monday
            target = date + pd.Timedelta(days=3)
        else:
            target = date
    elif weekday == 5:  # Saturday -> impacts Monday
        target = date + pd.Timedelta(days=2)
    else:  # Sunday -> impacts Monday
        target = date + pd.Timedelta(days=1)

    return target


class UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, i: int) -> int:
        if self.parent[i] == i:
            return i
        self.parent[i] = self.find(self.parent[i])
        return self.parent[i]

    def union(self, i: int, j: int):
        root_i = self.find(i)
        root_j = self.find(j)
        if root_i != root_j:
            self.parent[root_i] = root_j


def cluster_session_articles(
    df_group: pd.DataFrame,
    title_thresh: float = 0.70,
    lead_title_thresh: float = 0.50,
    lead_thresh: float = 0.60
) -> List[List[int]]:
    """
    Cluster articles within the same (ticker, trading_session) bucket using Union-Find.
    Returns a list of clusters, where each cluster is a list of df indices.
    """
    n = len(df_group)
    if n == 1:
        return [[df_group.index[0]]]

    titles = df_group["title"].tolist()
    contents = df_group["content"].fillna("").astype(str).tolist()
    indices = df_group.index.tolist()

    # Precompute title 5-grams and lead 300-char 5-grams
    title_grams = [get_5grams(t) for t in titles]
    lead_grams = [get_5grams(c[:300]) for c in contents]

    uf = UnionFind(n)

    for i in range(n):
        for j in range(i + 1, n):
            j_title = jaccard_similarity(title_grams[i], title_grams[j])
            if j_title >= title_thresh:
                uf.union(i, j)
            elif j_title >= lead_title_thresh:
                j_lead = jaccard_similarity(lead_grams[i], lead_grams[j])
                if j_lead >= lead_thresh:
                    uf.union(i, j)

    # Group indices by cluster root
    clusters_map: Dict[int, List[int]] = {}
    for i in range(n):
        root = uf.find(i)
        if root not in clusters_map:
            clusters_map[root] = []
        clusters_map[root].append(indices[i])

    return list(clusters_map.values())


def score_representative(row: pd.Series, t_min: float) -> float:
    """
    Score article quality to pick master representative:
    Score = w_src * ln(len(content) + 1) - lambda * (t - t_min) / 86400
    """
    src = str(row.get("source", "unknown")).lower()
    w_src = SOURCE_WEIGHTS.get(src, 0.9)
    content_len = len(str(row.get("content", "")))
    
    # Penalty for publication delay within cluster (favor breaking news)
    dt_val = row.get("dt")
    pub_ts = dt_val.timestamp() if pd.notna(dt_val) else t_min
    delay_days = (pub_ts - t_min) / 86400.0
    delay_penalty = 0.15 * delay_days

    return w_src * math.log(content_len + 1) - delay_penalty


def process_clustering(
    input_path: str,
    output_path: Optional[str] = None,
    ticker_filter: Optional[str] = None,
    dry_run: bool = False
):
    print("=" * 70)
    print(f"BẮT ĐẦU PHÂN CỤM SỰ KIỆN HAI LUỒNG (EVENT CLUSTERING)")
    print(f"Nguồn dữ liệu: {input_path}")
    print("=" * 70)

    df = pd.read_parquet(input_path)
    print(f"Tổng số bài báo nạp: {len(df):,}")

    if ticker_filter:
        df = df[df["ticker"].str.upper() == ticker_filter.upper()].copy()
        print(f"Lọc theo mã {ticker_filter.upper()}: {len(df):,} bài")

    df["dt"] = pd.to_datetime(df["publish_time"], errors="coerce")
    df["trading_session"] = df["dt"].apply(assign_trading_session)

    # Initialize clustering columns
    df["cluster_id"] = ""
    df["is_representative"] = False
    df["cluster_size"] = 1
    df["log_cluster_size"] = 0.0
    df["media_burst_flag"] = False
    df["cluster_source_diversity"] = 1
    df["cluster_time_span_h"] = 0.0
    df["is_pre_market"] = False
    df["lead_source"] = df["source"]
    df["source_tier_score"] = df["source"].map(lambda s: SOURCE_WEIGHTS.get(str(s).lower(), 1.0))

    # Mark pre-market articles (15:00 to 09:00 next day)
    hour = df["dt"].dt.hour
    df["is_pre_market"] = (hour >= 15) | (hour < 9)

    clusters_total = 0
    multi_item_clusters = 0

    grouped = df.groupby(["ticker", "trading_session"])
    total_groups = len(grouped)
    print(f"Tổng số nhóm (Mã x Phiên giao dịch): {total_groups:,}")

    cluster_counter = 0

    for (tck, session), grp in grouped:
        clusters = cluster_session_articles(grp)
        for cl in clusters:
            cluster_counter += 1
            cid = f"{tck}_{session.strftime('%Y%m%d')}_C{cluster_counter:04d}"
            c_size = len(cl)
            clusters_total += 1
            if c_size > 1:
                multi_item_clusters += 1

            sub_df = df.loc[cl]
            timestamps = sub_df["dt"].dropna()
            t_min = timestamps.min().timestamp() if not timestamps.empty else 0
            t_max = timestamps.max().timestamp() if not timestamps.empty else 0
            time_span_h = (t_max - t_min) / 3600.0 if t_max > t_min else 0.0

            unique_sources = sub_df["source"].nunique()
            earliest_row = sub_df.sort_values(by="dt").iloc[0]
            lead_source = earliest_row["source"]

            # Select master representative
            scores = sub_df.apply(lambda r: score_representative(r, t_min), axis=1)
            best_idx = scores.idxmax()

            # Assign values
            df.loc[cl, "cluster_id"] = cid
            df.loc[cl, "cluster_size"] = c_size
            df.loc[cl, "log_cluster_size"] = round(math.log(1.0 + c_size), 4)
            df.loc[cl, "media_burst_flag"] = (c_size >= 3)
            df.loc[cl, "cluster_source_diversity"] = unique_sources
            df.loc[cl, "cluster_time_span_h"] = round(time_span_h, 2)
            df.loc[cl, "lead_source"] = lead_source
            df.loc[best_idx, "is_representative"] = True

    print("\n" + "=" * 70)
    print("📊 THỐNG KÊ KẾT QUẢ PHÂN CỤM SỰ KIỆN:")
    print(f"Tổng số bài báo: {len(df):,}")
    print(f"Tổng số Cụm Sự Kiện: {clusters_total:,}")
    print(f"Số cụm có tin trùng/đa nguồn (Size >= 2): {multi_item_clusters:,}")
    print(f"Số bài đại diện Luồng 1 (Semantic Stream): {df['is_representative'].sum():,}")
    print(f"Số bài trùng/vệ tinh (Media Dynamics): {(~df['is_representative']).sum():,}")
    print("=" * 70)

    # Show top clusters by size
    top_clusters = df.groupby("cluster_id").size().sort_values(ascending=False).head(5)
    print("\n🔥 TOP 5 CỤM TIN CÓ ĐỘ PHỦ TRUYỀN THÔNG LỚN NHẤT:")
    for cid, sz in top_clusters.items():
        sample_titles = df[df["cluster_id"] == cid]["title"].tolist()
        sources = df[df["cluster_id"] == cid]["source"].unique().tolist()
        print(f"\n[Cụm {cid} - {sz} bài] Nguồn: {sources}")
        for st in sample_titles[:3]:
            print(f"  - {st}")

    if not dry_run and output_path:
        df.drop(columns=["dt", "trading_session"], inplace=True)
        df.to_parquet(output_path, index=False)
        print(f"\n✅ Đã lưu kết quả tích hợp vào: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Financial Event Clustering")
    parser.add_argument("--input", type=str, default="data/news.parquet", help="Input parquet path")
    parser.add_argument("--output", type=str, default=None, help="Output parquet path")
    parser.add_argument("--ticker", type=str, default=None, help="Filter single ticker for testing")
    parser.add_argument("--dry-run", action="store_true", help="Print stats without saving")
    args = parser.parse_args()

    process_clustering(
        input_path=args.input,
        output_path=args.output,
        ticker_filter=args.ticker,
        dry_run=args.dry_run
    )
