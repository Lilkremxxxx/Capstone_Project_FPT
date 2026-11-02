# -*- coding: utf-8 -*-
"""
scripts/llm_semantic_summary.py
Sub-Agent 1 (Semantic Extractor): Feeds 100% full_text.md directly into qwen2.5:14B.
Zero hardcoding, zero regex keywords. Uses deep semantic understanding with 28k-32k context.
Outputs validated JSON ready for Sub-Agent 2 (Antigravity Senior Financial Auditor).
"""

import os
import sys
import glob
import re
import json
import urllib.request
import argparse
from typing import Dict, Any, Optional

sys.stdout.reconfigure(encoding='utf-8')

OLLAMA_API_URL = "http://127.0.0.1:11435/api/generate"
MODEL_NAME = "qwen2.5:14B"

SYSTEM_PROMPT = """Bạn là Chuyên gia Kiểm toán & Phân tích Tài chính Cấp cao (CFA / CPA).
Nhiệm vụ của bạn là đọc TOÀN BỘ Báo cáo tài chính (BCTC) dưới đây và trích xuất số liệu cốt lõi vào định dạng JSON duy nhất.

QUY TẮC BẮT BUỘC:
1. KHÔNG ĐOÁN MÒ, KHÔNG BỊA SỐ (ZERO HALLUCINATION). Mọi số tiền phải xuất hiện chính xác trong văn bản.
2. Tự nhận diện loại hình: "BANKING" (Ngân hàng, TCTD) hoặc "CORPORATE" (Sản xuất, Bán lẻ, BĐS, Công nghệ).
3. Xác định đơn vị tiền tệ ghi trong tài liệu: "Triệu VND", "Nghìn VND", hay "VND". Giữ nguyên giá trị số ghi trong tài liệu (không tự ý nhân chia).
4. Phải lấy số liệu của KỲ BÁO CÁO HIỆN TẠI (Cột số liệu cuối kỳ / Quý này), KHÔNG lấy số đầu năm hay số cùng kỳ năm trước.
5. Trích dẫn nguyên văn đoạn văn bản Ban Giám đốc giải trình biến động lợi nhuận (MD&A) có chữ ký CEO/CFO (nếu có trong tài liệu).

ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (CHỈ TRẢ VỀ JSON HỢP LỆ, KHÔNG KÈM GIẢI THÍCH):
```json
{
  "sector": "BANKING hoặc CORPORATE",
  "currency_unit": "Triệu VND hoặc VND",
  "total_assets": <số_nguyên>,
  "total_equity": <số_nguyên>,
  "operating_income_or_net_revenue": <số_nguyên>,
  "net_profit_before_tax": <số_nguyên>,
  "net_profit_after_tax": <số_nguyên>,
  "net_profit_parent": <số_nguyên>,
  "operating_cash_flow": <số_nguyên_hoặc_null>,
  "banking_specific": {
    "net_interest_income": <số_nguyên_hoặc_null>,
    "net_fee_income": <số_nguyên_hoặc_null>,
    "customer_loans": <số_nguyên_hoặc_null>,
    "customer_deposits": <số_nguyên_hoặc_null>,
    "loan_loss_reserves": <số_nguyên_hoặc_null>
  },
  "corporate_specific": {
    "gross_revenue": <số_nguyên_hoặc_null>,
    "cogs": <số_nguyên_hoặc_null>,
    "gross_profit": <số_nguyên_hoặc_null>,
    "inventory": <số_nguyên_hoặc_null>,
    "total_borrowings": <số_nguyên_hoặc_null>
  },
  "mda_explanation": "<Trích dẫn nguyên văn văn bản giải trình kết quả kinh doanh nếu có, hoặc để trống>"
}
```
"""

def extract_with_llm(full_text_content: str, ticker: str, quarter: str, year: int) -> Optional[Dict[str, Any]]:
    """Sends the complete full_text.md to local qwen2.5:14B with 28k context."""
    prompt = f"""Dưới đây là toàn văn Báo cáo tài chính của {ticker.upper()} kỳ {quarter.upper()}/{year}:

{full_text_content}

Hãy trích xuất JSON số liệu tài chính theo đúng quy tắc."""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "options": {
            "num_ctx": 28672,       # 28k context window fully loaded in 16GB VRAM
            "temperature": 0.05,    # Near zero temperature for strict factual accuracy
            "top_p": 0.9
        }
    }

    req = urllib.request.Request(
        OLLAMA_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            raw_response = res_data.get("response", "").strip()

            # Extract JSON block
            m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", raw_response)
            json_str = m.group(1).strip() if m else raw_response
            parsed_json = json.loads(json_str)
            return parsed_json
    except Exception as e:
        print(f"[!] Lỗi gọi mô hình LLM ({ticker} {quarter}/{year}): {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LLM Semantic Summary Extractor")
    parser.add_argument("--file", type=str, required=True, help="Path to full_text.md")
    parser.add_argument("--ticker", type=str, required=True, help="Stock ticker")
    parser.add_argument("--quarter", type=str, required=True, help="Quarter (e.g. Q4)")
    parser.add_argument("--year", type=int, required=True, help="Year (e.g. 2025)")
    args = parser.parse_args()

    with open(args.file, "r", encoding="utf-8") as f:
        text = f.read()

    print(f"[*] Đang gửi toàn văn {len(text):,} ký tự vào {MODEL_NAME} (28k context)...")
    res = extract_with_llm(text, args.ticker, args.quarter, args.year)
    if res:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print("[!] Không thể trích xuất JSON.")
