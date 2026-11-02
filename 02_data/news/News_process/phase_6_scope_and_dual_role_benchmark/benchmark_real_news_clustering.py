#!/usr/bin/env python3
"""
scripts/benchmark_real_news_clustering.py
--------------------------------------------------------------------------------
Benchmark trên Dữ liệu Tin tức Thực tế (Real-world News from 2020-2026):
1. Đo Throughput (tốc độ mã hóa vector - samples/sec) trên 500 bài báo thực tế
2. Đánh giá độ phân tách Cosine Similarity trên các cặp bài báo thực tế:
   - True Duplicate / Same Event (VD: Báo CafeF vs Vietstock cùng đưa tin trái phiếu ACB)
   - Different Events Same Day (Bản tin sáng vs Bản tin chiều)
   - Cross-Stock Unrelated (Tin ACB vs Tin HPG)
3. So sánh: Lexical Jaccard vs BKAI Vietnamese Bi-Encoder vs PhoBERT vs ModernBERT vs FinBERT
--------------------------------------------------------------------------------
"""

import time
import json
import torch
import torch.nn.functional as F
import numpy as np
import pandas as pd
from transformers import AutoTokenizer, AutoModel

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

def jaccard_char_5grams(text1: str, text2: str) -> float:
    def get_5g(s):
        s = " ".join(str(s).lower().split())
        return {s[i:i+5] for i in range(len(s)-4)} if len(s) >= 5 else {s}
    s1, s2 = get_5g(text1), get_5g(text2)
    return len(s1 & s2) / len(s1 | s2) if (s1 | s2) else 0.0

def load_real_pairs():
    # 3 cặp bài thực tế từ kho tin 2020-2026
    pairs = [
        {
            "desc": "Cặp 1 [CÙNG SỰ KIỆN]: ACB mua lại trước hạn 4 lô trái phiếu (Tin nhanh CK vs Vietstock)",
            "same_event": True,
            "text1_vi": "ACB chi 1.000 tỷ đồng mua lại trái phiếu trước hạn. Ngân hàng TMCP Á Châu công bố kế hoạch mua lại trước hạn 4 lô trái phiếu theo yêu cầu trái chủ.",
            "text2_vi": "ACB muốn chi tối đa 10,000 tỷ đồng mua lại trước hạn trái phiếu. HĐQT ACB phê duyệt phương án mua lại trước hạn theo yêu cầu trái chủ đối với 4 lô trái phiếu.",
            "text1_en": "ACB spent VND 1,000 billion to repurchase bonds ahead of maturity. Asia Commercial Bank announced a plan to repurchase 4 bond tranches at bondholders' request.",
            "text2_en": "ACB intends to spend up to VND 10,000 billion to buy back bonds before maturity. ACB's Board approved the early redemption plan for 4 bond tranches."
        },
        {
            "desc": "Cặp 2 [KHÁC SỰ KIỆN CÙNG NGÀY]: Giao dịch phiên sáng vs Phiên chiều cùng ngày 13/10/2022",
            "same_event": False,
            "text1_vi": "Phiên sáng 13/10/2022 ghi nhận VN-Index giằng co giảm nhẹ 0,47 điểm xuống 1.034,34 điểm, thanh khoản thấp và nhà đầu tư thận trọng.",
            "text2_vi": "Thị trường phiên chiều 13/10/2022 bật tăng mạnh 16,18 điểm lên 1.050,99 điểm nhờ lực cầu nhóm cổ phiếu vốn hóa lớn dù thanh khoản mất hút.",
            "text1_en": "Morning session on Oct 13, 2022 saw VN-Index fluctuate and drop slightly by 0.47 points to 1,034.34 with cautious low liquidity.",
            "text2_en": "Afternoon session on Oct 13, 2022 surged 16.18 points to 1,050.99 driven by large-cap stocks despite quiet market liquidity."
        },
        {
            "desc": "Cặp 3 [KHÁC SỰ KIỆN KHÁC MÃ]: ACB mua trái phiếu vs Hòa Phát (HPG) sản lượng thép",
            "same_event": False,
            "text1_vi": "ACB chi 1.000 tỷ đồng mua lại trái phiếu trước hạn. Ngân hàng TMCP Á Châu công bố kế hoạch mua lại trước hạn 4 lô trái phiếu theo yêu cầu trái chủ.",
            "text2_vi": "Tập đoàn Hòa Phát (HPG) đạt sản lượng thép thô 650.000 tấn trong tháng, xuất khẩu tôn mạ và thép cuộn cán nóng HRC tăng trưởng 25%.",
            "text1_en": "ACB spent VND 1,000 billion to repurchase bonds ahead of maturity. Asia Commercial Bank announced early redemption for 4 bond tranches.",
            "text2_en": "Hoa Phat Group (HPG) produced 650,000 tons of crude steel in the month, with coated steel and HRC exports surging 25%."
        }
    ]
    return pairs

def benchmark_real_news():
    print("=" * 80)
    print("🚀 BENCHMARK MÔ HÌNH TRÊN DỮ LIỆU TIN TỨC THỰC TẾ (2020 - 2026)")
    print(f"Thiết bị: {DEVICE} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
    print("=" * 80)

    # 1. Đo Jaccard Baseline
    pairs = load_real_pairs()
    print("\n--- 1. BASELINE: JACCARD LEXICAL 5-GRAM (TIẾNG VIỆT) ---")
    for p in pairs:
        sim = jaccard_char_5grams(p["text1_vi"], p["text2_vi"])
        print(f"  * {p['desc']}")
        print(f"    -> Jaccard Similarity: {sim:.4f} | Kết luận: {'✅ Bắt được trùng lặp' if sim >= 0.50 else '❌ BỎ SÓT (Bị coi là bài riêng)' if p['same_event'] else '✅ Phân tách đúng'}")

    # 2. Đánh giá các mô hình Semantic
    models_to_test = [
        {"id": "bkai-foundation-models/vietnamese-bi-encoder", "lang": "vi", "name": "BKAI SBERT Bi-Encoder (VI)"},
        {"id": "vinai/phobert-base-v2", "lang": "vi", "name": "PhoBERT Base v2 (VI)"},
        {"id": "ProsusAI/finbert", "lang": "en", "name": "FinBERT Financial (EN)"},
        {"id": "answerdotai/ModernBERT-base", "lang": "en", "name": "ModernBERT Base (EN)"}
    ]

    # Load 500 mẫu tóm tắt thực tế để đo throughput
    print("\n--- 2. TẢI 500 MẪU TÓM TẮT THỰC TẾ TỪ DATASET ĐỂ ĐO TỐC ĐỘ (THROUGHPUT) ---")
    df = pd.read_parquet("data/news.parquet", columns=["publish_time", "summary_vi", "summary_en", "is_useful"])
    df['year'] = pd.to_datetime(df['publish_time'], errors='coerce').dt.year
    sample_df = df[(df['year'] >= 2020) & df['summary_vi'].notna() & (df['summary_vi'] != '')].head(500)
    texts_vi = sample_df['summary_vi'].tolist()
    texts_en = sample_df['summary_en'].tolist()
    print(f"Đã nạp {len(sample_df)} mẫu tóm tắt thực tế.")

    clustering_summary = []

    for m_info in models_to_test:
        m_id = m_info["id"]
        lang = m_info["lang"]
        m_name = m_info["name"]
        print(f"\n" + "-" * 70)
        print(f"🔍 ĐÁNH GIÁ MÔ HÌNH: {m_name} [{m_id}]")
        print("-" * 70)

        t0 = time.time()
        tokenizer = AutoTokenizer.from_pretrained(m_id)
        model = AutoModel.from_pretrained(m_id).to(DEVICE)
        model.eval()
        load_time = time.time() - t0

        # Đo độ phân tách trên các cặp bài
        sim_scores = {}
        for idx, p in enumerate(pairs):
            t1 = p["text1_vi"] if lang == "vi" else p["text1_en"]
            t2 = p["text2_vi"] if lang == "vi" else p["text2_en"]

            i1 = tokenizer(t1, return_tensors="pt", truncation=True, max_length=256).to(DEVICE)
            i2 = tokenizer(t2, return_tensors="pt", truncation=True, max_length=256).to(DEVICE)

            with torch.no_grad():
                o1 = model(**i1)
                o2 = model(**i2)
                e1 = o1.last_hidden_state.mean(dim=1)
                e2 = o2.last_hidden_state.mean(dim=1)
                sim = F.cosine_similarity(e1, e2).item()
                sim_scores[f"Pair_{idx+1}"] = sim

            tag = "CÙNG SỰ KIỆN" if p["same_event"] else "KHÁC SỰ KIỆN"
            print(f"  * [{tag}] Pair {idx+1}: Cosine Sim = {sim:.4f}")

        margin_same_vs_diff_day = sim_scores["Pair_1"] - sim_scores["Pair_2"]
        margin_same_vs_diff_ticker = sim_scores["Pair_1"] - sim_scores["Pair_3"]
        print(f"  ⚡ Margin Gap (Cùng SK vs Khác SK cùng ngày): +{margin_same_vs_diff_day:.4f}")
        print(f"  ⚡ Margin Gap (Cùng SK vs Khác mã):         +{margin_same_vs_diff_ticker:.4f}")

        # Đo throughput trên batch 64
        test_texts = texts_vi if lang == "vi" else texts_en
        batch_size = 64
        t_start_bench = time.perf_counter()
        total_encoded = 0

        with torch.no_grad():
            for i in range(0, len(test_texts), batch_size):
                b = test_texts[i:i+batch_size]
                inputs = tokenizer(b, return_tensors="pt", padding=True, truncation=True, max_length=256).to(DEVICE)
                _ = model(**inputs).last_hidden_state.mean(dim=1)
                total_encoded += len(b)

        elapsed = time.perf_counter() - t_start_bench
        throughput = total_encoded / elapsed
        time_for_60k = 61680 / throughput

        print(f"  ⏱️ Throughput trên RTX 4060: {throughput:.1f} bài/giây (Thời gian mã hóa 500 bài: {elapsed:.2f}s)")
        print(f"  ⏱️ Dự tính thời gian mã hóa toàn bộ 61,680 bài (2020-2026): {time_for_60k:.1f} giây (~{time_for_60k/60:.2f} phút)")

        clustering_summary.append({
            "model": m_name,
            "lang": lang.upper(),
            "pair1_same": sim_scores["Pair_1"],
            "pair2_diff_day": sim_scores["Pair_2"],
            "pair3_diff_ticker": sim_scores["Pair_3"],
            "margin_day": margin_same_vs_diff_day,
            "throughput_fps": throughput,
            "est_time_60k_s": time_for_60k
        })

    print("\n" + "=" * 80)
    print("📊 BẢNG TỔNG HỢP SO SÁNH BENCHMARK")
    print("=" * 80)
    summary_df = pd.DataFrame(clustering_summary)
    print(summary_df.to_string(index=False))

if __name__ == "__main__":
    benchmark_real_news()
