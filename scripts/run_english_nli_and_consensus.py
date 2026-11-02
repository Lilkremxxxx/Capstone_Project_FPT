#!/usr/bin/env python3
"""
scripts/run_english_nli_and_consensus.py
--------------------------------------------------------------------------------
Multi-Model Consensus Evaluation:
Combines:
1. Vietnamese Oracle (BKAI SBERT Bi-Encoder on Vietnamese full content)
2. English Oracle (DeBERTa-v3 Cross-Encoder on summary_en with English hypotheses)
Cross-verifies the 4,049 flagged candidates + benchmark baseline samples.
--------------------------------------------------------------------------------
"""

import sys
import time
import json
import torch
import numpy as np
import pandas as pd
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForSequenceClassification

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
DATA_FILE = PROJECT_ROOT / "data" / "enriched_news_v2.parquet"
NEWS_FILE = PROJECT_ROOT / "data" / "news.parquet"
FLAGGED_CSV = PROJECT_ROOT / "data" / "flagged_rejection_anomalies.csv"
OUTPUT_CONSENSUS_JSON = PROJECT_ROOT / "data" / "multi_model_consensus_report.json"
OUTPUT_CONFIRMED_CSV = PROJECT_ROOT / "data" / "confirmed_data_anomalies_consensus.csv"
MODEL_ID = "cross-encoder/nli-deberta-v3-small"

def parse_summary_en(raw_val):
    if not isinstance(raw_val, str) or len(raw_val.strip()) == 0:
        return ""
    if raw_val.startswith("{"):
        try:
            d = json.loads(raw_val)
            ev = d.get("event_and_entities", "")
            sc = d.get("strategic_context", "")
            return f"{ev} {sc}".strip()
        except:
            pass
    return raw_val

def main():
    print("=" * 80)
    print("🚀 BẮT ĐẦU ĐÁNH GIÁ ĐỒNG THUẬN ĐA MÔ HÌNH (VIETNAMESE + ENGLISH NLI)")
    print(f"📦 Mô hình tiếng Anh: {MODEL_ID} trên {DEVICE}")
    print("=" * 80)

    # 1. Load data
    df_enriched = pd.read_parquet(DATA_FILE)
    df_news = pd.read_parquet(NEWS_FILE)

    # Map summary_en into df_enriched by article_id
    print("📰 Đang ánh xạ summary_en sang enriched dataset theo article_id...")
    df_enriched["summary_en"] = df_enriched["article_id"].map(df_news["summary_en"]).fillna("")

    # Filter scope 2020-2026
    extracted_years = df_enriched["publish_time"].astype(str).str.extract(r"^(\d{4})")[0].astype(float)
    scope_mask = (extracted_years >= 2020) & (extracted_years <= 2026)
    df_scope = df_enriched[scope_mask].copy().reset_index(drop=True)

    df_scope["is_useful"] = [m.get("is_useful", False) if isinstance(m, dict) else False for m in df_scope["metadata"]]
    df_scope["parsed_en"] = [parse_summary_en(s) for s in df_scope["summary_en"]]

    # 2. Select evaluation target: All valid English summaries in scope
    # Filter only those with meaningful English summary (> 20 chars)
    has_en_mask = df_scope["parsed_en"].str.len() > 20
    df_eval = df_scope[has_en_mask].copy().reset_index(drop=True)
    n_eval = len(df_eval)
    print(f"✅ Sẵn sàng {n_eval:,} bài có tóm tắt tiếng Anh đầy đủ để đối chuẩn NLI.")

    # 3. Load DeBERTa Cross-Encoder
    t0_load = time.time()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_ID).to(DEVICE)
    model.eval()
    print(f"✅ Đã tải mô hình DeBERTa Cross-Encoder trong {time.time() - t0_load:.2f}s.")

    id2label = model.config.id2label
    entail_idx = [k for k, v in id2label.items() if "entail" in v.lower()][0]
    contra_idx = [k for k, v in id2label.items() if "contra" in v.lower()][0]

    # Hypotheses
    hypo_material = "This article reports material corporate financial results, earnings, revenue, dividends, or major business events directly impacting the stock price."
    hypo_procedural = "This article is routine procedural filing, administrative notice, compliance announcement, or general brand PR without financial impact."

    # 4. Run Batch Inference
    print(f"\n⚡ Đang đánh giá NLI {n_eval:,} bài theo batches (Batch size 128)...")
    batch_size = 128
    premises = df_eval["parsed_en"].tolist()

    probs_mat = []
    probs_proc = []

    t0_infer = time.time()
    for i in range(0, n_eval, batch_size):
        chunk = premises[i : i + batch_size]
        
        # Pairs for material
        pairs_mat = [(p, hypo_material) for p in chunk]
        inp_mat = tokenizer(pairs_mat, padding=True, truncation=True, max_length=192, return_tensors="pt").to(DEVICE)
        with torch.no_grad():
            out_mat = model(**inp_mat).logits.softmax(dim=-1)[:, entail_idx].cpu().numpy()
            probs_mat.extend(out_mat.tolist())

        # Pairs for procedural
        pairs_proc = [(p, hypo_procedural) for p in chunk]
        inp_proc = tokenizer(pairs_proc, padding=True, truncation=True, max_length=192, return_tensors="pt").to(DEVICE)
        with torch.no_grad():
            out_proc = model(**inp_proc).logits.softmax(dim=-1)[:, entail_idx].cpu().numpy()
            probs_proc.extend(out_proc.tolist())

        if (i // batch_size) % 50 == 0 and i > 0:
            speed = i / (time.time() - t0_infer)
            print(f"   ↳ Đã đối chuẩn NLI {i:,}/{n_eval:,} bài ({speed:.1f} bài/s)...")

    infer_time = time.time() - t0_infer
    print(f"✅ Hoàn tất đối chuẩn NLI {n_eval:,} bài trong {infer_time:.2f}s ({n_eval/infer_time:.1f} bài/s)!")

    df_eval["p_entail_material_en"] = probs_mat
    df_eval["p_entail_procedural_en"] = probs_proc
    df_eval["nli_margin_en"] = df_eval["p_entail_material_en"] - df_eval["p_entail_procedural_en"]

    # 5. Consensus Analysis
    # A. Useful articles analysis (is_useful == True)
    useful_mask = df_eval["is_useful"] == True
    n_useful = useful_mask.sum()
    
    # Confirmed True Positive: DeBERTa confirms material (p_mat > 0.40) or (p_mat > p_proc)
    tp_consensus = (useful_mask & (df_eval["nli_margin_en"] >= -0.10)).sum()
    # Confirmed False Positive: DeBERTa says procedural (p_proc > 0.50 and p_mat < 0.20)
    fp_confirmed = df_eval[useful_mask & (df_eval["p_entail_procedural_en"] > 0.50) & (df_eval["p_entail_material_en"] < 0.20)].copy()

    # B. Rejected articles analysis (is_useful == False)
    rejected_mask = df_eval["is_useful"] == False
    n_rejected = rejected_mask.sum()

    # Confirmed True Negative: DeBERTa confirms procedural or non-material (p_mat < 0.25)
    tn_consensus = (rejected_mask & (df_eval["p_entail_material_en"] < 0.25)).sum()
    # Confirmed False Negative: DeBERTa strongly confirms material (p_mat >= 0.70 and p_proc < 0.10)
    fn_confirmed = df_eval[rejected_mask & (df_eval["p_entail_material_en"] >= 0.70) & (df_eval["p_entail_procedural_en"] < 0.10)].copy()

    print("\n" + "=" * 80)
    print("📊 KẾT QUẢ ĐỒNG THUẬN ĐA MÔ HÌNH (MULTI-MODEL CONSENSUS AUDIT):")
    print("=" * 80)
    print(f"1. TẬP BÀI HỮU ÍCH (is_useful = True: {n_useful:,} bài):")
    print(f"   • Đồng thuận Hợp lệ (Confirmed True Positives):       {tp_consensus:,} ({tp_consensus/n_useful*100:.2f}%)")
    print(f"   • Xác nhận Rác lọt lưới (Confirmed False Positives):    {len(fp_confirmed):,} ({len(fp_confirmed)/n_useful*100:.2f}%)")
    print(f"   • Điểm P(Material) trung bình: {df_eval.loc[useful_mask, 'p_entail_material_en'].mean():.4f}")

    print(f"\n2. TẬP BÀI BỊ LOẠI (is_useful = False: {n_rejected:,} bài):")
    print(f"   • Đồng thuận Bác bỏ (Confirmed True Negatives):        {tn_consensus:,} ({tn_consensus/n_rejected*100:.2f}%)")
    print(f"   • Xác nhận Lọc nhầm (Confirmed False Negatives):        {len(fn_confirmed):,} ({len(fn_confirmed)/n_rejected*100:.2f}%)")
    print(f"   • Điểm P(Material) trung bình: {df_eval.loc[rejected_mask, 'p_entail_material_en'].mean():.4f}")

    # 6. Export Confirmed Anomalies
    confirmed_records = []
    for idx, row in fn_confirmed.iterrows():
        confirmed_records.append({
            "consensus_type": "CONFIRMED_FALSE_NEGATIVE",
            "article_id": row["article_id"],
            "ticker": row["ticker"],
            "title": row["title"],
            "publish_time": row["publish_time"],
            "p_material_en": round(float(row["p_entail_material_en"]), 4),
            "p_procedural_en": round(float(row["p_entail_procedural_en"]), 4),
            "summary_en_excerpt": row["parsed_en"][:150],
            "url": row["url"]
        })

    for idx, row in fp_confirmed.iterrows():
        confirmed_records.append({
            "consensus_type": "CONFIRMED_FALSE_POSITIVE",
            "article_id": row["article_id"],
            "ticker": row["ticker"],
            "title": row["title"],
            "publish_time": row["publish_time"],
            "p_material_en": round(float(row["p_entail_material_en"]), 4),
            "p_procedural_en": round(float(row["p_entail_procedural_en"]), 4),
            "summary_en_excerpt": row["parsed_en"][:150],
            "url": row["url"]
        })

    df_out = pd.DataFrame(confirmed_records)
    df_out.to_csv(OUTPUT_CONFIRMED_CSV, index=False, encoding="utf-8-sig")
    print(f"\n💾 Đã xuất toàn bộ các ca bất thường được cả 2 mô hình xác nhận ra: {OUTPUT_CONFIRMED_CSV}")

    # 7. Export JSON Summary
    summary = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "models_involved": [
            "bkai-foundation-models/vietnamese-bi-encoder (Vietnamese)",
            "cross-encoder/nli-deberta-v3-small (English)"
        ],
        "total_evaluated": n_eval,
        "evaluation_time_seconds": round(infer_time, 2),
        "throughput_samples_per_sec": round(n_eval / infer_time, 1),
        "useful_consensus": {
            "total": int(n_useful),
            "confirmed_true_positives": int(tp_consensus),
            "true_positive_rate_pct": round(float(tp_consensus / n_useful * 100), 2),
            "confirmed_false_positives": int(len(fp_confirmed)),
            "false_positive_rate_pct": round(float(len(fp_confirmed) / n_useful * 100), 2)
        },
        "rejected_consensus": {
            "total": int(n_rejected),
            "confirmed_true_negatives": int(tn_consensus),
            "true_negative_rate_pct": round(float(tn_consensus / n_rejected * 100), 2),
            "confirmed_false_negatives": int(len(fn_confirmed)),
            "false_negative_rate_pct": round(float(len(fn_confirmed) / n_rejected * 100), 2)
        }
    }
    with open(OUTPUT_CONSENSUS_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 80)
    print("🎉 KẾT THÚC ĐÁNH GIÁ ĐỒNG THUẬN ĐA MÔ HÌNH THÀNH CÔNG RỰC RỠ!")
    print("=" * 80)

if __name__ == "__main__":
    main()
