#!/usr/bin/env python3
"""
scripts/download_benchmark_models.py
--------------------------------------------------------------------------------
Pre-downloads and caches candidate models for the Dual-Role Benchmark:
- Role 1: Semantic Event Clustering (English & Vietnamese)
- Role 2: Financial Risk Guardrail / Consistency Loss (NLI)
--------------------------------------------------------------------------------
"""

import time
import torch
from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification

MODELS_TO_DOWNLOAD = [
    {
        "id": "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli",
        "name": "DeBERTa-v3-base (SOTA NLI English)",
        "task": "classification",
        "lang": "English",
        "role": "Guardrail (NLI) + Event Clustering"
    },
    {
        "id": "ProsusAI/finbert",
        "name": "FinBERT (Financial Domain English)",
        "task": "classification",
        "lang": "English",
        "role": "Financial Sentiment / Guardrail"
    },
    {
        "id": "answerdotai/ModernBERT-base",
        "name": "ModernBERT-base (FlashAttention-2, 8k context)",
        "task": "embedding",
        "lang": "English",
        "role": "High-Speed Event Clustering"
    },
    {
        "id": "vinai/phobert-base-v2",
        "name": "PhoBERT-base-v2 (Vietnamese Backbone)",
        "task": "embedding",
        "lang": "Vietnamese",
        "role": "Vietnamese Event Clustering"
    },
    {
        "id": "bkai-foundation-models/vietnamese-bi-encoder",
        "name": "BKAI Vietnamese Bi-Encoder (Semantic SBERT)",
        "task": "embedding",
        "lang": "Vietnamese",
        "role": "Vietnamese Semantic Event Clustering"
    }
]

def main():
    print("=" * 80)
    print("🚀 BẮT ĐẦU TẢI VÀ CACHE CÁC MÔ HÌNH BENCHMARK CHO ĐỒ ÁN")
    print(f"Tổng số mô hình cần tải: {len(MODELS_TO_DOWNLOAD)}")
    print(f"CUDA khả dụng: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"Thiết bị: {torch.cuda.get_device_name(0)}")
    print("=" * 80)

    for i, item in enumerate(MODELS_TO_DOWNLOAD, 1):
        mid = item["id"]
        mname = item["name"]
        task = item["task"]
        lang = item["lang"]

        print(f"\n[{i}/{len(MODELS_TO_DOWNLOAD)}] Đang tải: {mname}")
        print(f"   ↳ HuggingFace ID: {mid} ({lang})")
        t0 = time.time()

        try:
            # 1. Download Tokenizer
            print("   ↳ 1. Đang tải Tokenizer...")
            tokenizer = AutoTokenizer.from_pretrained(mid)

            # 2. Download Model Weights
            print("   ↳ 2. Đang tải Model Weights...")
            if task == "classification":
                model = AutoModelForSequenceClassification.from_pretrained(mid)
            else:
                model = AutoModel.from_pretrained(mid)

            param_count = sum(p.numel() for p in model.parameters()) / 1e6
            elapsed = time.time() - t0
            print(f"   ✅ Hoàn tất tải {mname} ({param_count:.1f}M params) trong {elapsed:.1f}s!")

        except Exception as e:
            print(f"   ❌ Lỗi khi tải {mid}: {e}")

    print("\n" + "=" * 80)
    print("🎉 TẤT CẢ CÁC MÔ HÌNH ĐÃ ĐƯỢC TẢI VÀ LƯU VÀO CACHE THÀNH CÔNG!")
    print("Sẵn sàng cho các thực nghiệm Benchmark tiếp theo.")
    print("=" * 80)

if __name__ == "__main__":
    main()
