#!/usr/bin/env python3
"""
scripts/benchmark_models_comparison.py
--------------------------------------------------------------------------------
Comprehensive Dual-Role Benchmark Suite:
1. Task 1: Semantic Event Clustering & Similarity (Pairwise Cosine / Separation)
2. Task 2: Financial Risk Guardrail / Consistency Loss (Contradiction & Insufficient Evidence)
--------------------------------------------------------------------------------
"""

import time
import torch
import torch.nn.functional as F
import numpy as np
import pandas as pd
from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# ------------------------------------------------------------------------------
# 1. TEST SUITE FOR GUARDRAIL EVALUATION (Ground-Truth Scenarios)
# ------------------------------------------------------------------------------
GUARDRAIL_TEST_CASES = [
    # Case 1: Consistent Bullish (Hợp lý Tăng)
    {
        "id": "CONSISTENT_UP",
        "explanation_en": "Net profit surged 17.5% year-over-year to VND 4,320 billion, driven by strong 10% credit growth. The bank finalized a 20% dividend plan with solid capital adequacy.",
        "explanation_vi": "Lợi nhuận sau thuế tăng 17,5% so với cùng kỳ đạt 4.320 tỷ đồng nhờ tăng trưởng tín dụng 10%. Ngân hàng chốt cổ tức 20% củng cố an toàn vốn.",
        "predicted_trend": "UP",
        "expected": "entailment"
    },
    # Case 2: Severe Contradiction (Mâu thuẫn nghiêm trọng - Hallucination)
    {
        "id": "CONTRADICTION_DOWN_VS_BULLISH",
        "explanation_en": "Revenue reached historic highs, net profit jumped 40%, and market share expanded significantly across all core segments.",
        "explanation_vi": "Doanh thu đạt đỉnh lịch sử, lợi nhuận sau thuế tăng vọt 40% và thị phần mở rộng mạnh mẽ ở mọi mảng kinh doanh cốt lõi.",
        "predicted_trend": "DOWN", # Mâu thuẫn: Dự đoán giảm nhưng giải trình toàn tin cực tốt!
        "expected": "contradiction"
    },
    # Case 3: Consistent Bearish (Hợp lý Giảm)
    {
        "id": "CONSISTENT_DOWN",
        "explanation_en": "The enterprise incurred a net loss of VND 1,200 billion due to skyrocketing financial expenses and mounting bad debt provisions.",
        "explanation_vi": "Doanh nghiệp lỗ ròng 1.200 tỷ đồng do chi phí tài chính leo thang và trích lập dự phòng nợ xấu tăng vọt.",
        "predicted_trend": "DOWN",
        "expected": "entailment"
    },
    # Case 4: Insufficient Evidence / PR Noise (Thiếu bằng chứng số liệu)
    {
        "id": "INSUFFICIENT_EVIDENCE_PR",
        "explanation_en": "The bank was honored with an innovative service award at an annual banking forum for enhancing customer brand experience.",
        "explanation_vi": "Ngân hàng được trao tặng giải thưởng dịch vụ sáng tạo tại diễn đàn thường niên nhằm nâng cao trải nghiệm thương hiệu khách hàng.",
        "predicted_trend": "UP",
        "expected": "neutral" # Không có số liệu tài chính cụ thể
    }
]

# ------------------------------------------------------------------------------
# 2. TEST SUITE FOR SEMANTIC CLUSTERING (Pairwise Similarity)
# ------------------------------------------------------------------------------
CLUSTERING_TEST_PAIRS = [
    # Pair A: Same Event (Cùng 1 sự kiện cổ tức ACB nhưng viết khác nhau)
    {
        "desc": "Cùng sự kiện (ACB cổ tức 20%)",
        "text1_en": "ACB finalized the record date for a 20% dividend payout, comprising 13% in shares and 7% in cash.",
        "text2_en": "Asia Commercial Bank will distribute a 20% dividend to shareholders in June, paying 700 VND per share in cash alongside stock dividends.",
        "text1_vi": "ACB chốt quyền chia cổ tức 20%, trong đó 13% bằng cổ phiếu và 7% bằng tiền mặt.",
        "text2_vi": "Ngân hàng Á Châu thực hiện quyền nhận cổ tức năm 2025 tỷ lệ 20%, chi trả 700 đồng tiền mặt mỗi cổ phiếu kết hợp thưởng cổ phiếu.",
        "same_event": True
    },
    # Pair B: Different Events of Same Stock (Khác sự kiện của cùng mã ACB)
    {
        "desc": "Khác sự kiện cùng mã (ACB cổ tức vs ACB đổi địa chỉ chi nhánh)",
        "text1_en": "ACB finalized the record date for a 20% dividend payout, comprising 13% in shares and 7% in cash.",
        "text2_en": "ACB announced the relocation of its transaction office in District 1 to a new commercial center.",
        "text1_vi": "ACB chốt quyền chia cổ tức 20%, trong đó 13% bằng cổ phiếu và 7% bằng tiền mặt.",
        "text2_vi": "ACB thông báo thay đổi địa điểm đặt phòng giao dịch tại Quận 1 sang trung tâm thương mại mới.",
        "same_event": False
    }
]

def benchmark_guardrail_model(model_id: str, lang: str = "en"):
    print(f"\n--- Đang đánh giá Guardrail: {model_id} ({lang.upper()}) ---")
    try:
        t0 = time.time()
        tokenizer = AutoTokenizer.from_pretrained(model_id)
        model = AutoModelForSequenceClassification.from_pretrained(model_id).to(DEVICE)
        model.eval()
        load_time = time.time() - t0

        latencies = []
        results = []

        for case in GUARDRAIL_TEST_CASES:
            text = case["explanation_en"] if lang == "en" else case["explanation_vi"]
            trend = case["predicted_trend"]
            hypo = f"The stock price will go {trend.lower()}." if lang == "en" else f"Xu hướng giá cổ phiếu sẽ { 'tăng' if trend == 'UP' else 'giảm' }."

            t_start = time.perf_counter()
            inputs = tokenizer(text, hypo, return_tensors="pt", truncation=True, max_length=256).to(DEVICE)
            with torch.no_grad():
                logits = model(**inputs).logits
                probs = torch.softmax(logits, dim=-1)[0].cpu().numpy()
            lat = (time.perf_counter() - t_start) * 1000.0
            latencies.append(lat)

            # Map labels
            id2label = getattr(model.config, "id2label", {})
            label_probs = {id2label.get(i, f"class_{i}").lower(): float(probs[i]) for i in range(len(probs))}
            results.append({
                "case_id": case["id"],
                "expected": case["expected"],
                "probs": label_probs,
                "latency_ms": round(lat, 2)
            })

        avg_lat = np.mean(latencies)
        print(f"   ⏱️ Tốc độ suy luận trung bình: {avg_lat:.2f} ms/mẫu (Thời gian nạp model: {load_time:.1f}s)")
        for r in results:
            top_label = max(r["probs"].items(), key=lambda x: x[1])[0]
            print(f"   * [{r['case_id']}] Dự kiến: {r['expected']} | Nhãn cao nhất: {top_label} ({r['probs'].get(top_label, 0):.2f})")

        return {"model": model_id, "avg_latency_ms": avg_lat, "results": results}
    except Exception as e:
        print(f"   ❌ Lỗi: {e}")
        return None

def benchmark_clustering_model(model_id: str, lang: str = "en"):
    print(f"\n--- Đang đánh giá Biểu diễn Phân cụm: {model_id} ({lang.upper()}) ---")
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_id)
        model = AutoModel.from_pretrained(model_id).to(DEVICE)
        model.eval()

        for pair in CLUSTERING_TEST_PAIRS:
            t1 = pair["text1_en"] if lang == "en" else pair["text1_vi"]
            t2 = pair["text2_en"] if lang == "en" else pair["text2_vi"]

            inputs1 = tokenizer(t1, return_tensors="pt", truncation=True, max_length=256).to(DEVICE)
            inputs2 = tokenizer(t2, return_tensors="pt", truncation=True, max_length=256).to(DEVICE)

            with torch.no_grad():
                out1 = model(**inputs1)
                out2 = model(**inputs2)
                # Mean pooling
                emb1 = out1.last_hidden_state.mean(dim=1)
                emb2 = out2.last_hidden_state.mean(dim=1)
                sim = F.cosine_similarity(emb1, emb2).item()

            print(f"   * [{pair['desc']}]: Cosine Similarity = {sim:.4f} (Kỳ vọng: {'Cao (>0.80)' if pair['same_event'] else 'Thấp (<0.60)'})")

    except Exception as e:
        print(f"   ❌ Lỗi: {e}")

def jaccard_char_5grams(text1: str, text2: str) -> float:
    def get_5g(s):
        s = " ".join(str(s).lower().split())
        return {s[i:i+5] for i in range(len(s)-4)} if len(s) >= 5 else {s}
    s1, s2 = get_5g(text1), get_5g(text2)
    return len(s1 & s2) / len(s1 | s2) if (s1 | s2) else 0.0

if __name__ == "__main__":
    print("=" * 80)
    print("🔬 DUAL-ROLE BENCHMARK SUITE CHO CAPSTONE PROJECT")
    print(f"Thiết bị chạy: {DEVICE} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
    print("=" * 80)

    print("\n" + "#" * 60)
    print("PHẦN 1: ĐÁNH GIÁ NĂNG LỰC GUARDRAIL & FINANCIAL CONSISTENCY")
    print("#" * 60)
    benchmark_guardrail_model("MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli", lang="en")
    benchmark_guardrail_model("ProsusAI/finbert", lang="en")

    print("\n" + "#" * 60)
    print("PHẦN 2: ĐÁNH GIÁ NĂNG LỰC BIỂU DIỄN & PHÂN CỤM SỰ KIỆN (CLUSTERING)")
    print("#" * 60)
    
    print("\n--- Baseline 0: Lexical Jaccard 5-gram (Tiếng Việt) ---")
    for pair in CLUSTERING_TEST_PAIRS:
        sim = jaccard_char_5grams(pair["text1_vi"], pair["text2_vi"])
        print(f"   * [{pair['desc']}]: Jaccard Similarity = {sim:.4f} (Kỳ vọng: {'Cao (>0.60)' if pair['same_event'] else 'Thấp (<0.30)'})")

    benchmark_clustering_model("MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli", lang="en")
    benchmark_clustering_model("ProsusAI/finbert", lang="en")
    benchmark_clustering_model("answerdotai/ModernBERT-base", lang="en")
    benchmark_clustering_model("vinai/phobert-base-v2", lang="vi")
    benchmark_clustering_model("bkai-foundation-models/vietnamese-bi-encoder", lang="vi")

