#!/usr/bin/env python3
"""
News_process/phase_4_jaccard_clustering/cluster_jaccard_engine.py
--------------------------------------------------------------------------------
Phase 4: Financial Event Clustering & Two-Stream Feature Engineering Engine.
Core Features:
  1. Financial Trading-Day Window:
     - Weekday: [15:00 T-1 -> 15:00 T] mapped to Session T.
     - Weekend: [15:00 Friday -> 09:00 Monday] collapsed into Monday ATO.
  2. Character 5-Gram Lexical Jaccard (Threshold: Title >= 0.70 OR (Title >= 0.50 AND Lead >= 0.60)).
  3. Stream 1 (Semantic Alpha): Elects 1 Master Representative article.
  4. Stream 2 (Media Attention Dynamics): Tabular features (cluster_size, log_cluster_size, etc.).
--------------------------------------------------------------------------------
"""

import math
import re
from typing import Dict, List, Set, Any
import pandas as pd

SOURCE_WEIGHTS: Dict[str, float] = {
    "tinnhanhchungkhoan": 1.2,
    "vietstock": 1.0,
    "cafef": 1.0,
    "unknown": 0.8
}

def get_5grams(text: str) -> Set[str]:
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
    """Collapses trading sessions: 15h T-1 to 15h T; Weekends collapse to Monday."""
    if pd.isna(dt):
        return pd.Timestamp("2000-01-01")
    weekday = dt.weekday()
    hour = dt.hour
    date = dt.normalize()

    if weekday in (0, 1, 2, 3):  # Mon-Thu
        return date + pd.Timedelta(days=1) if hour >= 15 else date
    elif weekday == 4:  # Fri
        return date + pd.Timedelta(days=3) if hour >= 15 else date
    elif weekday == 5:  # Sat
        return date + pd.Timedelta(days=2)
    else:  # Sun
        return date + pd.Timedelta(days=1)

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

if __name__ == "__main__":
    t1 = "ACB chi 1.000 tỷ đồng mua lại trái phiếu trước hạn"
    t2 = "ACB muốn chi tối đa 10,000 tỷ đồng mua lại trước hạn trái phiếu"
    sim = jaccard_similarity(get_5grams(t1), get_5grams(t2))
    print(f"Text 1: {t1}")
    print(f"Text 2: {t2}")
    print(f"Jaccard 5-gram Similarity: {sim:.4f} (Ngưỡng yêu cầu: >= 0.50 -> {'ĐẠT' if sim >= 0.5 else 'TRƯỢT - BỊ TÁCH CỤM'})")
