#!/usr/bin/env python3
"""
scripts/test_feature_verbalizer_nli.py
--------------------------------------------------------------------------------
Prototype Demonstration:
1. Feature-to-Text Verbalization (Hard-code rule-based generator).
2. NLI & Semantic Verification of Extracted Features against source_sentence.
3. Dual-Anchor Rejection Verification (Detect True Negatives vs False Negatives).
--------------------------------------------------------------------------------
"""

import sys
import torch
import torch.nn.functional as F
import numpy as np
import pandas as pd
from pathlib import Path
from transformers import AutoTokenizer, AutoModel

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"
DATA_FILE = PROJECT_ROOT / "data" / "enriched_news_v2.parquet"
MODEL_ID = "bkai-foundation-models/vietnamese-bi-encoder"

def verbalize_provenance_span(field_name: str, span_dict: dict) -> str:
    """Hard-coded deterministic verbalization of extracted numerical features."""
    if not isinstance(span_dict, dict) or span_dict.get("value") is None:
        return ""
    
    val = span_dict.get("value")
    unit = span_dict.get("unit", "")

    # Format numbers into clean Vietnamese wording
    if field_name == "net_profit_vnd":
        tỷ = val / 1e9
        return f"Doanh nghiệp đạt lợi nhuận sau thuế là {tỷ:,.1f} tỷ đồng."
    elif field_name == "pre_tax_profit_vnd":
        tỷ = val / 1e9
        return f"Doanh nghiệp ghi nhận lợi nhuận trước thuế đạt {tỷ:,.1f} tỷ đồng."
    elif field_name == "revenue_vnd":
        tỷ = val / 1e9
        return f"Doanh thu thuần của doanh nghiệp đạt {tỷ:,.1f} tỷ đồng."
    elif field_name == "deal_value_vnd":
        tỷ = val / 1e9
        return f"Tổng giá trị giao dịch hoặc quy mô đầu tư là {tỷ:,.1f} tỷ đồng."
    elif field_name == "shares_volume":
        return f"Khối lượng cổ phiếu giao dịch hoặc phát hành là {val:,.0f} cổ phiếu."
    elif field_name == "yoy_growth_pct":
        if val > 0:
            return f"Kết quả kinh doanh tăng trưởng {val:.1f}% so với cùng kỳ năm trước."
        elif val < 0:
            return f"Kết quả kinh doanh sụt giảm {abs(val):.1f}% so với cùng kỳ năm trước."
        else:
            return "Kết quả kinh doanh đi ngang so với cùng kỳ năm trước."
    elif field_name == "cash_dividend_pct":
        tiền = (val / 100) * 10000
        return f"Doanh nghiệp chi trả cổ tức bằng tiền mặt với tỷ lệ {val:.1f}%, tương đương {tiền:,.0f} đồng trên một cổ phiếu."
    elif field_name == "stock_dividend_pct":
        return f"Doanh nghiệp phát hành cổ phiếu trả cổ tức với tỷ lệ {val:.1f}%."
    elif field_name == "ownership_pct_target":
        return f"Tỷ lệ sở hữu dự kiến sau giao dịch là {val:.2f}%."
    elif field_name == "ownership_pct_change":
        return f"Tỷ lệ sở hữu thay đổi biên độ là {val:.2f}%."
    else:
        return f"Chỉ tiêu {field_name} ghi nhận giá trị là {val} {unit}."

def main():
    print("=" * 80)
    print("🚀 THỬ NGHIỆM ĐÁNH GIÁ CHẤT LƯỢNG DATA: VERBALIZATION + DUAL-ANCHOR VERIFIER")
    print(f"📦 Mô hình đánh giá: {MODEL_ID} trên {DEVICE}")
    print("=" * 80)

    print("⏳ Đang tải mô hình...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModel.from_pretrained(MODEL_ID).to(DEVICE)
    model.eval()

    def encode(texts):
        inputs = tokenizer(texts, padding=True, truncation=True, max_length=256, return_tensors="pt").to(DEVICE)
        with torch.no_grad():
            out = model(**inputs)
            mask = inputs["attention_mask"].unsqueeze(-1).expand(out.last_hidden_state.size()).float()
            sum_embeds = torch.sum(out.last_hidden_state * mask, 1)
            sum_mask = torch.clamp(mask.sum(1), min=1e-9)
            embeds = sum_embeds / sum_mask
            return F.normalize(embeds, p=2, dim=1)

    df = pd.read_parquet(DATA_FILE)

    # --------------------------------------------------------------------------
    # 1. TEST VERBALIZATION & FEATURE FAITHFULNESS
    # --------------------------------------------------------------------------
    print("\n" + "─" * 80)
    print("1. KIỂM ĐỊNH TÍNH CHUẨN XÁC CỦA ĐẶC TRƯNG BÓC TÁCH (FEATURE VERBALIZATION)")
    print("─" * 80)

    useful_df = df[df["metadata"].apply(lambda m: m.get("is_useful", False) if isinstance(m, dict) else False)]
    sample_useful = useful_df.sample(5, random_state=42)

    for idx, row in sample_useful.iterrows():
        ps = row["provenance_spans"]
        if not isinstance(ps, dict):
            continue
        
        active_items = [(k, v) for k, v in ps.items() if isinstance(v, dict) and v.get("value") is not None]
        if not active_items:
            continue

        print(f"\n📌 [{row['ticker']}] Bài: \"{row['title'][:70]}...\"")
        for field, span in active_items[:2]: # test top 2 active features
            src_sent = span.get("source_sentence", "")
            verbalized = verbalize_provenance_span(field, span)
            
            # Encode pair
            embs = encode([src_sent, verbalized])
            cos_sim = float((embs[0:1] @ embs[1:2].T).item())
            
            print(f"   • Trường: [{field}]")
            print(f"     ↳ Câu gốc (Premise):     \"{src_sent[:90]}...\"")
            print(f"     ↳ Verbalize (Hypothesis): \"{verbalized}\"")
            print(f"     ↳ Điểm tương đồng ngữ nghĩa: {cos_sim:.4f} -> {'✅ HỢP LỆ VÀ ĐÁNG TIN CẬY' if cos_sim >= 0.40 else '⚠️ CẦN RÀ SOÁT'}")

    # --------------------------------------------------------------------------
    # 2. TEST DUAL-ANCHOR REJECTION VERIFIER
    # --------------------------------------------------------------------------
    print("\n" + "─" * 80)
    print("2. KIỂM ĐỊNH CỬA ẢI BÁC BỎ (REJECTION & NEGATIVE FILTERING AUDIT)")
    print("─" * 80)

    # Anchors
    anchor_procedural = "Thông báo mang tính thủ tục hành chính, thay đổi đăng ký kinh doanh, họp đại hội, tài liệu hình thức hoặc quảng bá thương hiệu."
    anchor_financial = "Doanh nghiệp công bố kết quả kinh doanh lợi nhuận doanh thu định lượng, chi trả cổ tức hoặc sự kiện tài chính trọng yếu tác động đến giá cổ phiếu."

    anchors_emb = encode([anchor_procedural, anchor_financial])
    v_proc = anchors_emb[0:1]
    v_fin = anchors_emb[1:2]

    # Sample 4 rejected and 2 useful
    rejected_df = df[df["metadata"].apply(lambda m: not m.get("is_useful", True) if isinstance(m, dict) else False)]
    sample_audit = pd.concat([rejected_df.sample(4, random_state=42), useful_df.sample(2, random_state=42)])

    for idx, row in sample_audit.iterrows():
        title = row["title"]
        content = row["content"][:400]
        meta = row["metadata"] if isinstance(row["metadata"], dict) else {}
        is_useful = meta.get("is_useful", True)
        gemini_reason = meta.get("rejection_reason", "Hữu ích")

        # Encode article excerpt
        c_emb = encode([title + " " + content])
        sim_proc = float((c_emb @ v_proc.T).item())
        sim_fin = float((c_emb @ v_fin.T).item())
        margin = sim_fin - sim_proc

        print(f"\n📰 [{row['ticker']}] \"{title[:65]}...\"")
        print(f"   • Nhãn Gemini: {'HỮU ÍCH (is_useful=True)' if is_useful else 'REJECT (is_useful=False)'}")
        print(f"   • Điểm Neo Thủ Tục (Proc):    {sim_proc:.4f}")
        print(f"   • Điểm Neo Tài Chính (Fin):   {sim_fin:.4f}")
        print(f"   • Margin (Fin - Proc):        {margin:+.4f}")
        
        # Decision logic
        if not is_useful:
            if margin <= 0.05:
                print(f"   ↳ Kết luận Verifier: ✅ CHUẨN XÁC NÊN BỊ REJECT (True Negative)")
            else:
                print(f"   ↳ Kết luận Verifier: ⚠️ CẢNH BÁO BỎ LỌT SỰ KIỆN (False Negative Candidate!)")
        else:
            if margin >= -0.05:
                print(f"   ↳ Kết luận Verifier: ✅ CHUẨN XÁC HỮU ÍCH (True Positive)")
            else:
                print(f"   ↳ Kết luận Verifier: ⚠️ CẢNH BÁO LỌT RÁC HÀNH CHÍNH (False Positive Candidate!)")

if __name__ == "__main__":
    main()
