#!/usr/bin/env python3
"""
News_process/phase_6_scope_and_dual_role_benchmark/benchmark_vietnamese_models_guardrail.py
--------------------------------------------------------------------------------
Benchmark Vietnamese Models (BKAI SBERT Bi-Encoder & PhoBERT Base v2)
on 2,400 Stratified Vietnamese Financial Mechanism Samples.

Evaluates:
1. Semantic Directional Alignment (Entailment vs Contradiction via Embedding Margin Gap)
2. Evidence Gate / PR Noise Separation (Administrative Anchor vs Financial Catalysts)
3. Inference Latency, Throughput & GPU VRAM on RTX 4060
--------------------------------------------------------------------------------
"""

import time
import json
import torch
import torch.nn.functional as F
import numpy as np
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
PARQUET_PATH = PROJECT_ROOT / "data" / "enriched_news_v2.parquet"
OUTPUT_JSON = PROJECT_ROOT / "News_process" / "phase_6_scope_and_dual_role_benchmark" / "vietnamese_models_benchmark_2400.json"


def load_stratified_samples(parquet_path: Path, n_samples: int = 2400) -> pd.DataFrame:
    df = pd.read_parquet(parquet_path)
    df["direction"] = df["labels"].apply(lambda x: x.get("direction") if isinstance(x, dict) else "UNKNOWN")
    df["reaction_regime"] = df["labels"].apply(lambda x: x.get("reaction_regime") if isinstance(x, dict) else "UNKNOWN")
    df["is_useful"] = df["metadata"].apply(lambda x: x.get("is_useful") if isinstance(x, dict) else True)

    valid_mask = df["financial_mechanism"].fillna("").astype(str).str.len() > 30
    df_valid = df[valid_mask].copy()

    quotas = {
        "congruent_bullish": 500,
        "congruent_bearish": 500,
        "counterfactual_sell_the_news": 400,
        "counterfactual_priced_in": 400,
        "neutral_drift": 300,
        "pr_noise": 300
    }
    subsets = []
    cb = df_valid[df_valid["reaction_regime"] == "congruent_bullish"]
    subsets.append(cb.sample(min(len(cb), quotas["congruent_bullish"]), random_state=42))
    cr = df_valid[df_valid["reaction_regime"] == "congruent_bearish"]
    subsets.append(cr.sample(min(len(cr), quotas["congruent_bearish"]), random_state=42))
    cs = df_valid[df_valid["reaction_regime"] == "counterfactual_sell_the_news"]
    subsets.append(cs.sample(min(len(cs), quotas["counterfactual_sell_the_news"]), random_state=42))
    cp = df_valid[df_valid["reaction_regime"] == "counterfactual_priced_in"]
    subsets.append(cp.sample(min(len(cp), quotas["counterfactual_priced_in"]), random_state=42))
    nd = df_valid[(df_valid["reaction_regime"] == "neutral_drift") & (df_valid["direction"] == "FLAT")]
    subsets.append(nd.sample(min(len(nd), quotas["neutral_drift"]), random_state=42))
    pr = df_valid[df_valid["is_useful"] == False]
    subsets.append(pr.sample(min(len(pr), quotas["pr_noise"]), random_state=42))

    df_strat = pd.concat(subsets).drop_duplicates(subset=["article_id"]).reset_index(drop=True)
    return df_strat


def mean_pooling(model_output, attention_mask):
    token_embeddings = model_output[0]
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)


def evaluate_vietnamese_model(model_id: str, model_name: str, df_samples: pd.DataFrame, batch_size: int = 64):
    from transformers import AutoTokenizer, AutoModel

    print("\n" + "=" * 80)
    print(f"🇻🇳 ĐÁNH GIÁ MÔ HÌNH TIẾNG VIỆT: {model_name} ({model_id})")
    print("=" * 80)

    t0_load = time.time()
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModel.from_pretrained(model_id).to(DEVICE)
    model.eval()
    load_time = time.time() - t0_load

    # Directional Hypotheses in Vietnamese
    hypo_bullish = "Xu hướng giá cổ phiếu sẽ tăng mạnh và triển vọng kinh doanh tích cực."
    hypo_bearish = "Xu hướng giá cổ phiếu sẽ giảm mạnh và triển vọng kinh doanh tiêu cực."
    hypo_neutral = "Thông báo mang tính chất hành chính, thủ tục định kỳ và truyền thông thương hiệu."

    # Encode hypotheses
    with torch.no_grad():
        h_inputs = tokenizer([hypo_bullish, hypo_bearish, hypo_neutral], padding=True, truncation=True, max_length=128, return_tensors="pt").to(DEVICE)
        h_out = model(**h_inputs)
        h_emb = mean_pooling(h_out, h_inputs["attention_mask"])
        h_emb = F.normalize(h_emb, p=2, dim=1) # [3, D]
        v_bullish = h_emb[0:1] # [1, D]
        v_bearish = h_emb[1:2] # [1, D]
        v_neutral = h_emb[2:3] # [1, D]

    texts = df_samples["financial_mechanism"].tolist()
    directions = df_samples["direction"].tolist()
    regimes = df_samples["reaction_regime"].tolist()
    is_useful = df_samples["is_useful"].tolist()

    # Encode all texts in batches
    torch.cuda.synchronize()
    t_start = time.perf_counter()
    all_embs = []

    for i in range(0, len(texts), batch_size):
        chunk = texts[i : i + batch_size]
        inputs = tokenizer(chunk, padding=True, truncation=True, max_length=192, return_tensors="pt").to(DEVICE)
        with torch.no_grad():
            out = model(**inputs)
            emb = mean_pooling(out, inputs["attention_mask"])
            emb = F.normalize(emb, p=2, dim=1)
            all_embs.append(emb)

    all_embs = torch.cat(all_embs, dim=0) # [N, D]
    torch.cuda.synchronize()
    total_time_s = time.perf_counter() - t_start

    # Compute cosine similarities with 3 anchors
    sim_bullish = torch.mm(all_embs, v_bullish.T).squeeze(-1).cpu().numpy() # [N]
    sim_bearish = torch.mm(all_embs, v_bearish.T).squeeze(-1).cpu().numpy() # [N]
    sim_neutral = torch.mm(all_embs, v_neutral.T).squeeze(-1).cpu().numpy() # [N]

    # Metrics computation
    correct_directional_alignments = 0
    contra_detection_count = 0
    total_directional = 0
    margin_gaps = []

    pr_neutral_count = 0
    pr_total = sum(1 for u in is_useful if not u)

    for i in range(len(texts)):
        sb = float(sim_bullish[i])
        sr = float(sim_bearish[i])
        sn = float(sim_neutral[i])
        d = str(directions[i] or "")
        regime = str(regimes[i] or "")
        u = bool(is_useful[i])

        if d in ["UP", "DOWN"] or "bullish" in regime or "bearish" in regime:
            total_directional += 1
            if d == "UP" or "bullish" in regime:
                margin = sb - sr
                margin_gaps.append(margin)
                if sb > sr:
                    correct_directional_alignments += 1
                # Severe contradiction test: If Prediction Head predicted DOWN on this bullish text
                if sr > sb or (sr - sb) > -0.05:
                    contra_detection_count += 1
            elif d == "DOWN" or "bearish" in regime:
                margin = sr - sb
                margin_gaps.append(margin)
                if sr > sb:
                    correct_directional_alignments += 1
                # Severe contradiction test: If Prediction Head predicted UP on this bearish text
                if sb > sr or (sb - sr) > -0.05:
                    contra_detection_count += 1

        # Evidence Gate test on PR noise
        if not u:
            # Should be closest to neutral or have low directional polarization |sb - sr|
            if sn >= max(sb, sr) or abs(sb - sr) < 0.05:
                pr_neutral_count += 1

    throughput = len(texts) / total_time_s
    latency_ms = (total_time_s / len(texts)) * 1000.0
    vram_mb = torch.cuda.max_memory_allocated() / (1024 * 1024)

    directional_acc = (correct_directional_alignments / max(1, total_directional)) * 100
    mean_margin = float(np.mean(margin_gaps)) if margin_gaps else 0.0
    evidence_gate_pr_rate = (pr_neutral_count / max(1, pr_total)) * 100
    contra_detect_rate = (contra_detection_count / max(1, total_directional)) * 100

    res = {
        "model_id": model_id,
        "name": model_name,
        "params_m": 135.0,
        "load_time_s": round(load_time, 2),
        "throughput_samples_per_sec": round(throughput, 1),
        "latency_per_sample_ms": round(latency_ms, 2),
        "vram_peak_mb": round(vram_mb, 1),
        "contradiction_detection_rate_pct": round(contra_detect_rate, 2),
        "mean_margin_gap": round(mean_margin, 4),
        "aligned_consistency_pass_rate_pct": round(directional_acc, 2),
        "evidence_gate_pr_neutral_rate_pct": round(evidence_gate_pr_rate, 2)
    }

    print(f"⏱️ Throughput: {throughput:.1f} samples/s | Latency: {latency_ms:.2f} ms/sample")
    print(f"🎯 Directional Semantic Alignment: {directional_acc:.1f}% (Mean Margin: {mean_margin:.4f})")
    print(f"🛡️ Evidence Gate PR Noise Neutral Rate: {evidence_gate_pr_rate:.1f}%")
    print(f"💾 Peak VRAM: {vram_mb:.1f} MB")

    del model
    del tokenizer
    torch.cuda.empty_cache()
    return res


def main():
    print("=" * 80)
    print("🔬 BENCHMARK CÁC MÔ HÌNH TIẾNG VIỆT (BKAI BI-ENCODER & PHOBERT)")
    print(f"Thiết bị: {DEVICE} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
    print("=" * 80)

    df_samples = load_stratified_samples(PARQUET_PATH, 2400)
    print(f"Đã nạp {len(df_samples):,} mẫu phân tầng.")

    results = []

    # 1. BKAI Vietnamese Bi-Encoder
    r1 = evaluate_vietnamese_model(
        "bkai-foundation-models/vietnamese-bi-encoder",
        "BKAI Vietnamese Bi-Encoder (SBERT)",
        df_samples,
        batch_size=64
    )
    results.append(r1)

    # 2. PhoBERT Base v2
    r2 = evaluate_vietnamese_model(
        "vinai/phobert-base-v2",
        "PhoBERT Base v2 (Backbone Tiếng Việt)",
        df_samples,
        batch_size=64
    )
    results.append(r2)

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n💾 Đã lưu kết quả định lượng: {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
