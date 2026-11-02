#!/usr/bin/env python3
"""
scripts/run_full_offline_enrichment.py
--------------------------------------------------------------------------------
Batch Offline Enrichment Engine for 39,500+ Processed News Articles.

Upgrades existing `data/format_b_results.jsonl` into Frozen Canonical Schema v2:
1. Strips boilerplate and sidebar content (Anti-Semantic Contamination).
2. Locates source sentences for numerical features & audits accounting definitions.
3. Multi-label catalyst taxonomy with confidence weights.
4. Grounded evidence vs Financial mechanism separation.
5. Causal timing (effective session, T0 date).
6. Technical context: T0 OHLCV, 1d/5d/20d returns, RSI, Volume ratio, Volatility 20d, Beta 60d.
7. Labels: Excess Return 5d, Abnormal Return 5d (CAPM), Risk-Adjusted Return, Direction,
   and Auxiliary Reaction Regime (diagnostic target).

Zero LLM API cost. Vectorized execution across ~40k articles in ~1-2 minutes.
--------------------------------------------------------------------------------
"""

import sys
import json
import time
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from scripts.offline_enrichment_pipeline import (
    MarketContextEngine,
    enrich_single_article
)


def main():
    input_file = Path("data/format_b_results.jsonl")
    output_jsonl = Path("data/enriched_news_v2.jsonl")

    if not input_file.exists():
        print(f"❌ Input file not found: {input_file}")
        return

    print("=" * 80)
    print("🚀 BẮT ĐẦU NÂNG CẤP DỮ LIỆU OFFLINE ENRICHMENT TOÀN DIỆN (SCHEMA V2)")
    print(f"📁 Tệp nguồn: {input_file}")
    print(f"📁 Tệp đích:   {output_jsonl}")
    print("=" * 80)

    print("📊 Đang khởi tạo MarketContextEngine (Prices, Macro, VN-Index)...")
    t_start = time.time()
    market_engine = MarketContextEngine()
    print(f"✅ MarketContextEngine sẵn sàng trong {time.time() - t_start:.2f}s!")

    print("📰 Đang nạp cơ sở dữ liệu gốc (data/news.parquet) để đối soát nội dung và mốc thời gian...")
    import pandas as pd
    df_news = pd.read_parquet("data/news.parquet")
    print(f"✅ Đã nạp {len(df_news):,} bài báo gốc từ news.parquet!")

    total_processed = 0
    total_stripped_chars = 0
    total_provenance_spans = 0
    accounting_corrections = 0
    regime_counts = {}
    direction_counts = {}

    t_proc_start = time.time()

    with open(input_file, "r", encoding="utf-8") as fin, \
         open(output_jsonl, "w", encoding="utf-8") as fout:

        for line in fin:
            line_s = line.strip()
            if not line_s:
                continue

            try:
                raw_article = json.loads(line_s)
            except Exception:
                continue

            # Merge raw content, publish_time and url from df_news
            idx = raw_article.get("index")
            if idx is not None and idx in df_news.index:
                row = df_news.loc[idx]
                raw_article["content"] = str(row["content"]) if pd.notna(row["content"]) else ""
                raw_article["publish_time"] = str(row["publish_time"]) if pd.notna(row["publish_time"]) else ""
                raw_article["url"] = str(row["url"]) if pd.notna(row["url"]) else ""
                raw_article["source"] = str(row["source"]) if pd.notna(row["source"]) else ""

            enriched = enrich_single_article(raw_article, market_engine)
            news_obj = enriched["news"]

            # Statistics tracking
            meta = news_obj.get("metadata", {})
            raw_len = meta.get("raw_content_length", 0)
            clean_len = meta.get("cleaned_content_length", 0)
            total_stripped_chars += max(0, raw_len - clean_len)

            prov = news_obj.get("provenance_spans", {})
            total_provenance_spans += len(prov)
            for _, span_info in prov.items():
                if span_info.get("field") != span_info.get("original_field"):
                    accounting_corrections += 1

            lbls = news_obj.get("labels", {})
            dir_val = lbls.get("direction", "UNKNOWN")
            regime_val = lbls.get("reaction_regime", "neutral_drift")

            direction_counts[dir_val] = direction_counts.get(dir_val, 0) + 1
            regime_counts[regime_val] = regime_counts.get(regime_val, 0) + 1

            # Write out line
            fout.write(json.dumps(news_obj, ensure_ascii=False) + "\n")
            total_processed += 1

            if total_processed % 5000 == 0:
                elapsed = time.time() - t_proc_start
                speed = total_processed / (elapsed + 1e-6)
                print(f"⚡ Đã nâng cấp {total_processed:,} bài báo | Tốc độ: {speed:.1f} bài/s | Thời gian: {elapsed:.1f}s")

    t_total = time.time() - t_proc_start
    print("=" * 80)
    print(f"🎉 HOÀN THÀNH OFFLINE ENRICHMENT TRÊN TOÀN BỘ DỮ LIỆU!")
    print(f"• Tổng số bài báo đã nâng cấp: {total_processed:,}")
    print(f"• Tổng thời gian: {t_total:.1f} giây (Tốc độ trung bình: {total_processed / t_total:.1f} bài/s)")
    print(f"• Tổng ký tự rác/sidebar đã loại bỏ: {total_stripped_chars:,} ký tự")
    print(f"• Tổng số liệu trích xuất có Source Sentence: {total_provenance_spans:,}")
    print(f"• Số trường hợp sửa phân loại kế toán (EBT vs EAT): {accounting_corrections:,}")
    print("\n📊 Phân bố Nhãn Direction (Dựa trên Excess Return 5d):")
    for d, c in sorted(direction_counts.items()):
        print(f"  - {d:10s}: {c:6,} ({c/total_processed*100:.1f}%)")
    print("\n🔍 Phân bố Auxiliary Reaction Regimes (Chẩn đoán phản thực tế):")
    for r, c in sorted(regime_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  - {r:32s}: {c:6,} ({c/total_processed*100:.1f}%)")
    print(f"\n💾 Tệp kết quả JSONL: {output_jsonl} (Kích thước: {output_jsonl.stat().st_size / 1e6:.1f} MB)")
    print("=" * 80)


if __name__ == "__main__":
    main()
