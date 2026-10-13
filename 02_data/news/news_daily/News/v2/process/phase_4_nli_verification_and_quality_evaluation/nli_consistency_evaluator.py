#!/usr/bin/env python3
"""
v2/phase_4_nli_verification_and_quality_evaluation/nli_consistency_evaluator.py
--------------------------------------------------------------------------------
Phase 4: Dual-Oracle NLI Verification & Data Quality Consensus Audit.

Triển khai khung kiểm định đồng thuận đa mô hình (Multi-Model Consensus Framework):
1. Oracle Tiếng Việt (BKAI SBERT Bi-Encoder - 768D trên GPU CUDA):
   - Đo kiểm độ tương đồng ngữ nghĩa đối chuẩn hai cực (Dual-Anchor):
     * Cực Thủ tục hành chính / PR (Procedural Anchor)
     * Cực Số liệu tài chính / Sự kiện trọng yếu (Financial Anchor)
2. Oracle Tiếng Anh (DeBERTa-v3 Cross-Encoder NLI trên GPU CUDA):
   - Đánh giá NLI trên bản tóm tắt tiếng Anh (sum_event_en) đối chuẩn hai giả thuyết:
     * Material Financial Hypothesis
     * Procedural / Noise Hypothesis
3. Phân Tích Đồng Thuận & Gắn Nhãn Kiểm Định Dữ Liệu (Consensus Hardening):
   - Xác nhận True Positives (TP) và True Negatives (TN).
   - Phát hiện các ca bất thường (Consensus Anomalies).
   - Xuất tệp tin chuẩn hóa: v2/data/news_v2_verified.parquet.
--------------------------------------------------------------------------------
"""

import sys
import os
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Tuple
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
V2_DATA_DIR = PROJECT_ROOT / "v2" / "data"
INPUT_PARQUET = V2_DATA_DIR / "news_v2_clustered.parquet"
FALLBACK_INPUT = V2_DATA_DIR / "enriched_news_v2_final.parquet"
OUTPUT_PARQUET = V2_DATA_DIR / "news_v2_verified.parquet"
REPORT_JSON = PROJECT_ROOT / "v2" / "phase_4_nli_verification_and_quality_evaluation" / "nli_evaluation_report.json"
NLI_VI_CACHE = V2_DATA_DIR / "nli_vi_scores.npy"

MODEL_BKAI = "bkai-foundation-models/vietnamese-bi-encoder"
MODEL_DEBERTA = "cross-encoder/nli-deberta-v3-small"

ANCHOR_PROCEDURAL_VI = "Thông báo mang tính thủ tục hành chính, thay đổi đăng ký kinh doanh, họp đại hội, tài liệu hình thức hoặc thông tin PR quảng bá thương hiệu thông thường."
ANCHOR_FINANCIAL_VI = "Doanh nghiệp công bố kết quả kinh doanh lợi nhuận doanh thu định lượng, chi trả cổ tức hoặc sự kiện tài chính trọng yếu tác động trực tiếp đến giá cổ phiếu."

HYPO_MATERIAL_EN = "This article reports material corporate financial results, earnings, revenue, dividends, or major business events directly impacting the stock price."
HYPO_PROCEDURAL_EN = "This article is routine procedural filing, administrative notice, compliance announcement, or general brand PR without financial impact."


def safe_str(val: Any) -> str:
    """Chuyển đổi an toàn giá trị sang chuỗi, xử lý triệt để pd.NA / np.nan."""
    if val is None or pd.isna(val):
        return ""
    s = str(val).strip()
    return "" if s in ("None", "nan", "<NA>") else s


def main():
    print("=" * 80)
    print("🚀 [PHASE 4] KHỞI ĐỘNG KIỂM ĐỊNH ĐỒNG THUẬN ĐA MÔ HÌNH NLI & THẨM ĐỊNH CHẤT LƯỢNG")
    print(f"📦 Mô hình Tiếng Việt: {MODEL_BKAI}")
    print(f"📦 Mô hình Tiếng Anh:  {MODEL_DEBERTA}")
    print("=" * 80)

    in_file = INPUT_PARQUET if INPUT_PARQUET.exists() else FALLBACK_INPUT
    if not in_file.exists():
        print(f"❌ Không tìm thấy dữ liệu đầu vào tại {INPUT_PARQUET} hoặc {FALLBACK_INPUT}!")
        sys.exit(1)

    df = pd.read_parquet(in_file)
    n_total = len(df)
    print(f"📊 Đã nạp thành công {n_total:,} bài báo từ: {in_file.name}")

    import torch
    import torch.nn.functional as F
    from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    print(f"⚡ Thiết bị tăng tốc phần cứng: {device} (PyTorch {torch.__version__})\n")

    # -------------------------------------------------------------------------
    # 1. ORACLE TIẾNG VIỆT: BKAI BI-ENCODER
    # -------------------------------------------------------------------------
    print("─" * 80)
    if NLI_VI_CACHE.exists():
        print(f"⚡ Đã tìm thấy điểm số Oracle Tiếng Việt trong cache: {NLI_VI_CACHE.name}. Nạp tức thì...")
        cached_scores = np.load(NLI_VI_CACHE)
        sim_fin_list = cached_scores[:, 0].tolist()
        sim_proc_list = cached_scores[:, 1].tolist()
        print(f"✅ Đã nạp xong {len(sim_fin_list):,} bản ghi từ cache!")
    else:
        print("🇻🇳 [1/3] Đang nạp và chạy Oracle Tiếng Việt (BKAI Bi-Encoder)...")
        t0_bkai = time.time()
        tok_vi = AutoTokenizer.from_pretrained(MODEL_BKAI)
        mod_vi = AutoModel.from_pretrained(MODEL_BKAI).to(device)
        mod_vi.eval()

        def encode_vi_batch(texts: List[str], max_len: int = 192) -> torch.Tensor:
            inputs = tok_vi(texts, padding=True, truncation=True, max_length=max_len, return_tensors="pt").to(device)
            with torch.no_grad():
                out = mod_vi(**inputs)
                token_embs = out.last_hidden_state
                mask = inputs["attention_mask"].unsqueeze(-1).expand(token_embs.size()).float()
                sum_embs = torch.sum(token_embs * mask, 1)
                sum_mask = torch.clamp(mask.sum(1), min=1e-9)
                emb = sum_embs / sum_mask
                return F.normalize(emb, p=2, dim=1)

        # Encode 2 Anchors
        anchor_embs = encode_vi_batch([ANCHOR_PROCEDURAL_VI, ANCHOR_FINANCIAL_VI])
        v_proc = anchor_embs[0:1] # [1, 768]
        v_fin = anchor_embs[1:2]  # [1, 768]

        # Batch encode full articles
        batch_size = 128
        vi_texts = []
        for _, r in df.iterrows():
            title = safe_str(r.get("title"))
            ev_vi = safe_str(r.get("sum_event_vi"))
            vi_texts.append(f"{title}. {ev_vi}" if ev_vi else title)

        sim_proc_list = []
        sim_fin_list = []

        for i in range(0, n_total, batch_size):
            chunk = vi_texts[i : i + batch_size]
            chunk_emb = encode_vi_batch(chunk, max_len=192)
            s_proc = torch.mm(chunk_emb, v_proc.T).squeeze(-1).cpu().numpy()
            s_fin = torch.mm(chunk_emb, v_fin.T).squeeze(-1).cpu().numpy()
            sim_proc_list.extend(s_proc.tolist())
            sim_fin_list.extend(s_fin.tolist())

        np.save(NLI_VI_CACHE, np.column_stack([sim_fin_list, sim_proc_list]))
        print(f"✅ Hoàn tất Oracle Tiếng Việt trong {time.time() - t0_bkai:.2f}s ({n_total/(time.time()-t0_bkai):.1f} bài/s) & đã lưu cache {NLI_VI_CACHE.name}!")

        del mod_vi
        torch.cuda.empty_cache()

    df["nli_sim_financial_vi"] = np.round(sim_fin_list, 4)
    df["nli_sim_procedural_vi"] = np.round(sim_proc_list, 4)
    df["nli_margin_vi"] = np.round(df["nli_sim_financial_vi"] - df["nli_sim_procedural_vi"], 4)

    # -------------------------------------------------------------------------
    # 2. ORACLE TIẾNG ANH: DEBERTA-V3 CROSS-ENCODER
    # -------------------------------------------------------------------------
    print("─" * 80)
    print("🇬🇧 [2/3] Đang nạp và chạy Oracle Tiếng Anh (DeBERTa-v3 NLI Cross-Encoder)...")
    t0_deb = time.time()
    tok_en = AutoTokenizer.from_pretrained(MODEL_DEBERTA)
    mod_en = AutoModelForSequenceClassification.from_pretrained(MODEL_DEBERTA).to(device)
    mod_en.eval()

    id2label = mod_en.config.id2label
    entail_idx = [k for k, v in id2label.items() if "entail" in v.lower()][0]

    en_premises = []
    for _, r in df.iterrows():
        ev_en = safe_str(r.get("sum_event_en"))
        title = safe_str(r.get("title"))
        en_premises.append(ev_en if len(ev_en) > 15 else title)

    probs_mat_en = []
    probs_proc_en = []
    batch_size = 128

    for i in range(0, n_total, batch_size):
        chunk = en_premises[i : i + batch_size]

        # Financial hypothesis
        pairs_mat = [(p, HYPO_MATERIAL_EN) for p in chunk]
        inp_mat = tok_en(pairs_mat, padding=True, truncation=True, max_length=192, return_tensors="pt").to(device)
        with torch.no_grad():
            p_mat = mod_en(**inp_mat).logits.softmax(dim=-1)[:, entail_idx].cpu().numpy()
            probs_mat_en.extend(p_mat.tolist())

        # Procedural hypothesis
        pairs_proc = [(p, HYPO_PROCEDURAL_EN) for p in chunk]
        inp_proc = tok_en(pairs_proc, padding=True, truncation=True, max_length=192, return_tensors="pt").to(device)
        with torch.no_grad():
            p_proc = mod_en(**inp_proc).logits.softmax(dim=-1)[:, entail_idx].cpu().numpy()
            probs_proc_en.extend(p_proc.tolist())

    df["nli_p_entail_material_en"] = np.round(probs_mat_en, 4)
    df["nli_p_entail_procedural_en"] = np.round(probs_proc_en, 4)
    df["nli_margin_en"] = np.round(df["nli_p_entail_material_en"] - df["nli_p_entail_procedural_en"], 4)
    print(f"✅ Hoàn tất Oracle Tiếng Anh trong {time.time() - t0_deb:.2f}s ({n_total/(time.time()-t0_deb):.1f} bài/s)!")

    del mod_en
    torch.cuda.empty_cache()

    # -------------------------------------------------------------------------
    # 3. ĐỒNG THUẬN ĐA MÔ HÌNH & GẮN NHÃN CHẤT LƯỢNG (CONSENSUS EVALUATION)
    # -------------------------------------------------------------------------
    print("─" * 80)
    print("⚖️ [3/3] Tính toán chỉ số đồng thuận đa mô hình (Multi-Model Consensus)...")
    
    df["nli_consensus_score"] = np.round(0.5 * df["nli_margin_vi"] + 0.5 * df["nli_margin_en"], 4)

    useful_mask = df["is_useful"].fillna(False).astype(bool) == True
    rejected_mask = ~useful_mask

    tp_confirmed = useful_mask & (df["nli_consensus_score"] >= -0.05)
    fp_suspected = useful_mask & (df["nli_consensus_score"] < -0.05)

    tn_confirmed = rejected_mask & (df["nli_consensus_score"] <= 0.15)
    fn_suspected = rejected_mask & (df["nli_consensus_score"] > 0.15)

    df["is_quality_approved"] = tp_confirmed | tn_confirmed
    df["data_quality_flag"] = "APPROVED_STABLE"
    df.loc[fp_suspected, "data_quality_flag"] = "SUSPECTED_FALSE_POSITIVE"
    df.loc[fn_suspected, "data_quality_flag"] = "SUSPECTED_FALSE_NEGATIVE"

    # Lưu tập dữ liệu đã qua kiểm định NLI
    df.to_parquet(OUTPUT_PARQUET, index=False)
    print(f"💾 Đã lưu dữ liệu kiểm định NLI hoàn tất: {OUTPUT_PARQUET}")

    report_data = {
        "timestamp": datetime.now().isoformat(),
        "total_evaluated_articles": int(n_total),
        "useful_articles_count": int(useful_mask.sum()),
        "useful_articles_pct": round(float(useful_mask.sum() / n_total * 100), 2),
        "rejected_articles_count": int(rejected_mask.sum()),
        "rejected_articles_pct": round(float(rejected_mask.sum() / n_total * 100), 2),
        "consensus_metrics": {
            "true_positive_confirmed_count": int(tp_confirmed.sum()),
            "true_positive_rate": round(float(tp_confirmed.sum() / useful_mask.sum() * 100), 2) if useful_mask.sum() > 0 else 0,
            "true_negative_confirmed_count": int(tn_confirmed.sum()),
            "true_negative_rate": round(float(tn_confirmed.sum() / rejected_mask.sum() * 100), 2) if rejected_mask.sum() > 0 else 0,
            "suspected_false_positive_count": int(fp_suspected.sum()),
            "suspected_false_negative_count": int(fn_suspected.sum()),
            "overall_consensus_approval_rate": round(float(df['is_quality_approved'].sum() / n_total * 100), 2)
        },
        "score_distributions": {
            "mean_financial_sim_vi": round(float(df["nli_sim_financial_vi"].mean()), 4),
            "mean_procedural_sim_vi": round(float(df["nli_sim_procedural_vi"].mean()), 4),
            "mean_entail_material_en": round(float(df["nli_p_entail_material_en"].mean()), 4),
            "mean_entail_procedural_en": round(float(df["nli_p_entail_procedural_en"].mean()), 4),
            "mean_consensus_score": round(float(df["nli_consensus_score"].mean()), 4)
        }
    }

    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 80)
    print(f"📊 BÁO CÁO ĐỒNG THUẬN NLI TOÀN DIỆN ({REPORT_JSON.name}):")
    print(f"   - Tỷ lệ phê chuẩn đồng thuận tổng thể: {report_data['consensus_metrics']['overall_consensus_approval_rate']}%")
    print(f"   - True Positives (Bài Useful chuẩn):   {report_data['consensus_metrics']['true_positive_confirmed_count']:,} ({report_data['consensus_metrics']['true_positive_rate']}%)")
    print(f"   - True Negatives (Bài Reject chuẩn):   {report_data['consensus_metrics']['true_negative_confirmed_count']:,} ({report_data['consensus_metrics']['true_negative_rate']}%)")
    print(f"   - Nghi ngờ False Positive (Cần soi):    {report_data['consensus_metrics']['suspected_false_positive_count']:,}")
    print(f"   - Nghi ngờ False Negative (Cần soi):    {report_data['consensus_metrics']['suspected_false_negative_count']:,}")
    print("=" * 80)


if __name__ == "__main__":
    main()
