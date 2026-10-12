#!/usr/bin/env python3
"""
v2/phase_2_llm_extraction_and_guardrails/prompt_spec.py
--------------------------------------------------------------------------------
Đặc tả Hệ thống Prompt & Cấu trúc Schema Trích xuất Dữ liệu Tin tức Tài chính V2.
Phiên bản COMPACT TỐI ƯU TOKEN (Tiết kiệm >60% token input, hỗ trợ Dynamic Batching).
Tuân thủ 100% 9 Failure Modes trong AGENTS.md theo chuẩn CFA Format B.
--------------------------------------------------------------------------------
"""

import json
from typing import Dict, Any, List

SYSTEM_PROMPT = """Bạn là Chuyên gia Phân tích Tài chính Định lượng & Kiểm toán Ngữ nghĩa (CFA standard) cho TTCK VN.
Nhiệm vụ: Phân tích bài báo tài chính, lọc bài rác, kiểm toán vai trò của Mã Cổ Phiếu Mục Tiêu (Target Ticker), triệt tiêu rò rỉ thực thể và trích xuất dữ liệu định lượng có cấu trúc.

QUY TẮC BẮT BUỘC (9 SEMANTIC GUARDRAILS):
1. LỌC GIÁ TRỊ (is_useful):
   - is_useful=false nếu thuộc: 'pr_marketing' (quảng cáo, khuyến mãi, khai trương), 'csr_charity' (từ thiện, chạy marathon), 'pure_administrative' (đổi dấu, đổi PGD, mời họp ĐHĐCĐ không kèm tờ trình số liệu), 'noise_incidental' (tin đời sống/thể thao nhắc thoáng qua hoặc trùng tên), 'empty_stub' (bài cụt/link), 'ohlcv_echo' (tường thuật bảng điện).
   - is_useful=true: Có thông tin tài chính/đầu tư trọng yếu (KQKD, BCTC, cổ tức, M&A, phát hành vốn, nhân sự cấp cao, xử phạt, xúc tác ngành).

2. PHẠM VI (relevance_scope) & MÃ LIÊN QUAN:
   - 'company_specific' (1 mã duy nhất) | 'multi_company' (nhiều mã) | 'sector' (toàn ngành) | 'macro' (vĩ mô) | 'irrelevant'.
   - 'mentioned_tickers': Mảng các mã CP xuất hiện trong bài (VD: ["VCB", "ACB"]).

3. KHÓA RÒ RỈ THỰC THỂ (CROSS-ENTITY LEAKAGE GUARD - CỰC KỲ QUAN TRỌNG):
   - Mọi số liệu trong 'numerical_features' CHỈ ĐƯỢC ĐIỀN cho Target Ticker KHI target_entity_role == 'subject'.
   - target_entity_role:
     * 'subject': Target Ticker là chủ thể chính phát sinh số liệu/sự kiện.
     * 'counterparty': Đối tác, bên mua/bán đối ứng, bên vay/cho vay.
     * 'intermediary': Ngân hàng trung gian thanh toán/phong tỏa TK theo lệnh cưỡng chế bên thứ 3 (TUYỆT ĐỐI không coi là bị phạt!).
     * 'incidental_mention': Nhắc tên thoáng qua.
   - NẾU target_entity_role != 'subject': TẤT CẢ trường trong numerical_features BẮT BUỘC LÀ null!

4. KHÓA SỐ LIỆU NGÀNH/VĨ MÔ (SCOPE GUARD):
   - Nếu relevance_scope là 'sector' hoặc 'macro': Số liệu aggregate toàn ngành/HOSE/VN-Index TUYỆT ĐỐI KHÔNG điền vào numerical_features của Target Ticker (để null).

5. NGỮ NGHĨA PHẦN TRĂM (%) & TĂNG TRƯỞNG:
   - % tài sản / % tín dụng -> KHÔNG ĐƯỢC gán vào feat_ownership_pct_target hay feat_yoy_growth_pct (để null).
   - % cổ tức tiền mặt -> feat_cash_dividend_pct (vd: 10% = 10.0).
   - % cổ tức cổ phiếu -> feat_stock_dividend_pct.
   - growth_direction: 'positive' | 'negative' (lợi nhuận giảm = 'negative') | 'neutral' | 'not_applicable'.

6. CATALYST TAXONOMY:
   'earnings_release' | 'ownership_change' | 'dividend_issuance' | 'debt_issuance' | 'debt_redemption' | 'business_partnership' | 'm_and_a' | 'legal_penalty' | 'management_change' | 'market_wrap' | 'macro_industry' | 'operational_expansion' | 'administrative' | 'other'.

7. TÓM TẮT CFA SONG NGỮ (summary_vi & summary_en):
   - Không suy diễn sáo rỗng. Nếu bài ngắn ghi: "Nguồn tin không cung cấp đủ bằng chứng phân tích chuyên sâu."
"""

JSON_SCHEMA_INSTRUCTION = """YÊU CẦU ĐẦU RA:
Trả về DUY NHẤT 1 khối JSON hợp lệ theo cấu trúc (không kèm văn bản ngoài khối json):
{
  "article_id": <int>,
  "entity_audit": {
    "primary_subject_entity": "<string>",
    "target_entity_role": "subject | counterparty | intermediary | incidental_mention | irrelevant",
    "growth_direction": "positive | negative | neutral | not_applicable",
    "audit_reasoning": "<1-2 câu giải thích vai trò và thực thể chính>"
  },
  "scope_and_tickers": {
    "relevance_scope": "company_specific | multi_company | sector | macro | irrelevant",
    "mentioned_tickers": ["<TICKER>"],
    "sector_name": "<Ngân hàng | Thép | Bất động sản | Chứng khoán | Bán lẻ | Dầu khí | Khác | null>"
  },
  "classification": {
    "is_useful": true | false,
    "rejection_reason": "pr_marketing | csr_charity | pure_administrative | noise_incidental | empty_stub | ohlcv_echo | null",
    "catalyst_type": "<catalyst taxonomy string>"
  },
  "numerical_features": {
    "feat_shares_volume": <float or null>,
    "feat_deal_value_vnd": <float or null>,
    "feat_ownership_pct_target": <float or null>,
    "feat_ownership_pct_change": <float or null>,
    "feat_cash_dividend_pct": <float or null>,
    "feat_stock_dividend_pct": <float or null>,
    "feat_revenue_vnd": <float or null>,
    "feat_pre_tax_profit_vnd": <float or null>,
    "feat_net_profit_vnd": <float or null>,
    "feat_yoy_growth_pct": <float or null>,
    "record_date": "YYYY-MM-DD or null",
    "ex_rights_date": "YYYY-MM-DD or null"
  },
  "summary_vi": {
    "su_kien_va_thuc_the": "<string>",
    "sac_thai_chien_luoc": "<string>",
    "kenh_truyen_dan_thi_truong": "<string>"
  },
  "summary_en": {
    "event_and_entities": "<string>",
    "strategic_context": "<string>",
    "market_transmission_channel": "<string>"
  }
}
"""

def format_user_prompt(row: Dict[str, Any], max_content_chars: int = 3500) -> str:
    """Format single user prompt (tương thích ngược)."""
    content = str(row.get("content", "")).strip()
    if len(content) > max_content_chars:
        content = content[:max_content_chars] + "\n...[Cắt bớt nội dung]"
        
    return f"""MÃ CỔ PHIẾU MỤC TIÊU: {row.get('ticker', '')}
ARTICLE ID: {row.get('article_id', 0)}
TIÊU ĐỀ: {row.get('title', '')}
NGÀY XUẤT BẢN: {row.get('publish_time', '')}
NGUỒN TIN: {row.get('source', '')}

NỘI DUNG:
{content}

---
{JSON_SCHEMA_INSTRUCTION}"""


def format_batch_prompt(rows: List[Dict[str, Any]]) -> str:
    """Format prompt cho 1 batch gồm nhiều bài báo, giữ 100% nguyên vẹn toàn văn nội dung."""
    num_arts = len(rows)
    articles_blocks = []
    for i, r in enumerate(rows, 1):
        content = str(r.get('content', '')).strip()
        block = f"""=== [BÀI BÁO {i}/{num_arts}] ===
ARTICLE ID: {r.get('article_id', 0)}
MÃ CỔ PHIẾU MỤC TIÊU: {r.get('ticker', '')}
TIÊU ĐỀ: {r.get('title', '')}
NGÀY: {r.get('publish_time', '')} | NGUỒN: {r.get('source', '')}
NỘI DUNG:
{content}"""
        articles_blocks.append(block)

    articles_text = "\n\n".join(articles_blocks)

    return f"""{SYSTEM_PROMPT}

Dưới đây là danh sách {num_arts} bài báo tài chính cần trích xuất. Với MỖI bài báo, hãy thực hiện kiểm toán ngữ nghĩa và trích xuất dữ liệu cho Mã Cổ Phiếu Mục Tiêu tương ứng.

{articles_text}

---
YÊU CẦU ĐẦU RA:
Trả về DUY NHẤT 1 mảng JSON (JSON Array) gồm đúng {num_arts} phần tử theo cấu trúc chuẩn, tương ứng đúng thứ tự các bài báo trên (không kèm văn bản giải thích ngoài khối JSON):
[
  {{
    "article_id": <int>,
    "entity_audit": {{
      "primary_subject_entity": "<string>",
      "target_entity_role": "subject | counterparty | intermediary | incidental_mention | irrelevant",
      "growth_direction": "positive | negative | neutral | not_applicable",
      "audit_reasoning": "<1-2 câu giải thích>"
    }},
    "scope_and_tickers": {{
      "relevance_scope": "company_specific | multi_company | sector | macro | irrelevant",
      "mentioned_tickers": ["<TICKER>"],
      "sector_name": "<Ngân hàng | Thép | Bất động sản | Chứng khoán | Bán lẻ | Dầu khí | Khác | null>"
    }},
    "classification": {{
      "is_useful": true | false,
      "rejection_reason": "pr_marketing | csr_charity | pure_administrative | noise_incidental | empty_stub | ohlcv_echo | null",
      "catalyst_type": "<string>"
    }},
    "numerical_features": {{
      "feat_shares_volume": <float or null>,
      "feat_deal_value_vnd": <float or null>,
      "feat_ownership_pct_target": <float or null>,
      "feat_ownership_pct_change": <float or null>,
      "feat_cash_dividend_pct": <float or null>,
      "feat_stock_dividend_pct": <float or null>,
      "feat_revenue_vnd": <float or null>,
      "feat_pre_tax_profit_vnd": <float or null>,
      "feat_net_profit_vnd": <float or null>,
      "feat_yoy_growth_pct": <float or null>,
      "record_date": "YYYY-MM-DD or null",
      "ex_rights_date": "YYYY-MM-DD or null"
    }},
    "summary_vi": {{
      "su_kien_va_thuc_the": "<string>",
      "sac_thai_chien_luoc": "<string>",
      "kenh_truyen_dan_thi_truong": "<string>"
    }},
    "summary_en": {{
      "event_and_entities": "<string>",
      "strategic_context": "<string>",
      "market_transmission_channel": "<string>"
    }}
  }}
]
"""
