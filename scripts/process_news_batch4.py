#!/usr/bin/env python3
"""
scripts/process_news_batch4.py
--------------------------------------------------------------------------------
High-Throughput Batch-4 Dedicated Worker Pipeline for Format B News Summaries.

Architecture:
- Batch Size = 4 articles per API request (reduces RPM consumption by 75%).
- Append-Only Checkpointing (data/format_b_results.jsonl):
  * Appends batch results immediately in 0.001s, eliminating 108MB DataFrame disk lock.
- Periodic Master Sync:
  * Syncs completed records from JSONL to data/news.parquet every 200 articles.
- 1 Dedicated Worker Per Key:
  * 1 worker attached to each active Gemini API key.
  * Pacing: 7.0s between requests (~8.5 RPM, completely safe from Google's 15 RPM cap).
  * Exponential Backoff: 10s -> 20s -> 40s -> 60s when encountering temporary RPM limits.
  * Self-retires worker only after 8 consecutive 429s (>6 minutes).
--------------------------------------------------------------------------------
"""

from __future__ import annotations
import os
import sys
import json
import time
import asyncio
import signal
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional

import httpx
import pandas as pd
from dotenv import load_dotenv

load_dotenv("/home/zafkiel/Workspace/CapstoneProject/.env")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.offline_enrichment_pipeline import (
    clean_article_content,
    MarketContextEngine,
    enrich_single_article
)

MASTER_PARQUET = Path("data/news.parquet")
CHECKPOINT_JSONL = Path("data/format_b_results.jsonl")
ENRICHED_V2_JSONL = Path("data/enriched_news_v2.jsonl")
LOG_FILE = Path("logs/process_news_batch4.log")
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
PID_FILE = Path("logs/process_news_batch4.pid")
PID_FILE.write_text(str(os.getpid()))

class TeeLogger:
    def __init__(self, filename: Path):
        self.terminal = sys.stdout
        self.log = open(filename, "a", encoding="utf-8")

    def write(self, message):
        try:
            if self.terminal and not self.terminal.closed:
                self.terminal.write(message)
                self.terminal.flush()
        except Exception:
            pass
        try:
            self.log.write(message)
            self.log.flush()
        except Exception:
            pass

    def flush(self):
        try:
            if self.terminal and not self.terminal.closed:
                self.terminal.flush()
        except Exception:
            pass
        try:
            self.log.flush()
        except Exception:
            pass

_logger = TeeLogger(LOG_FILE)
sys.stdout = _logger
sys.stderr = _logger

VALID_CATALYST_TYPES = [
    "earnings_release",
    "ownership_change",
    "dividend_issuance",
    "m_and_a",
    "legal_penalty",
    "macro_industry",
    "operational_expansion",
    "administrative",
    "other"
]

SYSTEM_PROMPT = """Bạn là chuyên gia phân tích dữ liệu định lượng và tình báo tài chính (Quantitative Financial Intelligence Analyst) chuyên sâu về thị trường chứng khoán Việt Nam.
Nhiệm vụ: Bạn đóng vai trò Bước 1 (Feature Extraction & Grounded Summarization) trong quy trình sàng lọc 2 bước (kết hợp với OpenJev Guardrail ở Bước 2).
YÊU CẦU CỐT LÕI: TẤT CẢ CÁC BÀI BÁO (100%), KỂ CẢ CÁC BÀI MANG TÍNH THỦ TỤC HÀNH CHÍNH, PR THƯƠNG HIỆU HOẶC BỊ ĐỀ XUẤT REJECT, BẮT BUỘC PHẢI ĐƯỢC TÓM TẮT ĐẦY ĐỦ CẢ 3 KHÍA CẠNH FORMAT B VÀ TRÍCH XUẤT ĐẦY ĐỦ CÁC TRƯỜNG DỮ LIỆU. TUYỆT ĐỐI KHÔNG ĐƯỢC BỎ TRỐNG HAY TÓM TẮT QUA LOA CHO BÀI REJECT!

QUY TẮC BẮT BUỘC:
1. 'is_useful': Đặt là true nếu bài báo chứa thông tin tài chính, kết quả kinh doanh, giao dịch cổ đông lớn, dự án, pháp lý... có thể tác động trực tiếp đến định giá hoặc biến động giá cổ phiếu. Đặt là false nếu là tin thủ tục hành chính thuần túy, vinh danh giải thưởng PR, đổi địa chỉ, lịch họp thường niên không kèm tài liệu trọng yếu...
2. 'rejection_reason': Nếu is_useful=false, nêu ngắn gọn lý do từ chối (1-2 câu) làm căn cứ đối soát cho OpenJev ở Bước 2. Nếu is_useful=true, để trống "".
3. 'catalyst_type': BẮT BUỘC chọn 1 trong 8 nhãn sau:
   - "earnings_release": BCTC, ước tính doanh thu/lợi nhuận, kết quả kinh doanh.
   - "ownership_change": Giao dịch nội bộ, cổ đông lớn, thoái vốn, mua bán cp quỹ.
   - "dividend_issuance": Cổ tức tiền mặt, cổ tức cổ phiếu, ESOP, phát hành quyền mua/tăng vốn.
   - "m_and_a": Mua bán sáp nhập, thâu tóm, chuyển nhượng dự án, liên doanh.
   - "legal_penalty": Khởi tố, thanh tra thuế, xử phạt UBCK, tranh chấp pháp lý.
   - "macro_industry": Chính sách ngành, thuế quan, lãi suất, giá hàng hóa tác động toàn ngành.
   - "operational_expansion": Khởi công dự án mới, ký kết hợp đồng thương mại lớn, mở rộng nhà máy.
   - "administrative": Thủ tục hành chính, thay đổi địa chỉ phòng GD, thông báo họp, vinh danh PR (thường is_useful=false).
   - "other": Tin khác không thuộc các nhóm trên.
   * QUY TẮC CUSTODIAN / THIRD-PARTY INCIDENTAL: Nếu doanh nghiệp mục tiêu (ngân hàng như ACB, BID, CTG...) chỉ đóng vai trò ngân hàng/trung gian thanh toán thực hiện lệnh phong tỏa hoặc trích tiền từ tài khoản của bên thứ ba (khách hàng, người nộp thuế) theo yêu cầu của cơ quan thuế/nhà nước, BẮT BUỘC gán is_useful=false, catalyst_type="administrative", relevance_scope="incidental_mention" (TUYỆT ĐỐI KHÔNG gán legal_penalty vì ngân hàng không phải là đối tượng bị xử phạt).
4. 'relevance_scope': BẮT BUỘC chọn 1 trong 5 nhãn sau:
   - "company_specific": Tin tức tập trung trực tiếp và riêng biệt vào chính mã cổ phiếu / doanh nghiệp mục tiêu.
   - "sector": Báo cáo phân tích toàn ngành, số liệu tổng hợp đa ngân hàng / đa doanh nghiệp cùng ngành (ví dụ: NIM toàn ngành, CASA 28 ngân hàng, nợ xấu hệ thống).
   - "macro": Tin tức chính sách vĩ mô, lãi suất điều hành NHNN, tỷ giá, CPI, GDP tác động đến toàn thị trường.
   - "incidental_mention": Sự kiện xảy ra với bên thứ ba (khách hàng, đối tác) và doanh nghiệp mục tiêu chỉ được nhắc tới với vai trò trung gian, lưu ký, ngân hàng mở tài khoản.
   - "irrelevant": Tin tức ngoại cảnh bị kéo nhầm do trùng khớp từ khóa / alias (ví dụ: diễn viên Châu Tinh Trì, tập đoàn AIG, dự án Hòn Ngọc Á Châu, địa bàn quận Phú Nhuận).
5. 'numerical_features' (RAW SCALARS CHO MLP/TABULAR):
   Trích xuất các con số định lượng thô (dạng số float/int, nếu không có để null) để tránh hiện tượng vỡ token (BPE fragmentation):
   - "shares_volume": Số lượng cổ phiếu (đăng ký mua/bán, phát hành, thưởng... dạng số).
   - "deal_value_vnd": Tổng giá trị giao dịch / thương vụ M&A / chuyển nhượng / phát hành trái phiếu / chia cổ tức tiền mặt tính bằng VNĐ (dạng số).
     TUYỆT ĐỐI KHÔNG trích xuất: phí dịch vụ / biểu phí chuyển tiền (ví dụ 5.500đ), tiền nợ thuế hoặc tiền bị cưỡng chế của khách hàng cá nhân/doanh nghiệp khác, khối tài sản cá nhân của người nổi tiếng/diễn viên, giá hàng hóa tiêu dùng (giá gas, xăng, heo hơi), giá trị giao dịch bán ròng thị trường nói chung.
   - "ownership_pct_target": Tỷ lệ sở hữu dự kiến sau giao dịch (% float, ví dụ 5.67).
   - "ownership_pct_change": Tỷ lệ sở hữu thay đổi (% float, ví dụ 0.11 hoặc -1.5).
   - "cash_dividend_pct": Tỷ lệ cổ tức tiền mặt (% so với mệnh giá 10.000đ, ví dụ 7.0 = 700đ/cp).
   - "stock_dividend_pct": Tỷ lệ cổ tức bằng cổ phiếu / thưởng cổ phiếu (% float, ví dụ 13.0).
   - "revenue_vnd": Doanh thu đạt được trong kỳ (nếu là tin BCTC/kế hoạch, dạng số).
   - "pre_tax_profit_vnd": Lợi nhuận trước thuế trong kỳ (nếu là tin BCTC/kế hoạch, dạng số).
   - "net_profit_vnd": Lợi nhuận sau thuế trong kỳ (nếu là tin BCTC/kế hoạch, dạng số).
   LƯU Ý KẾ TOÁN QUAN TRỌNG: Tuyệt đối không nhầm lẫn Lợi nhuận trước thuế với Lợi nhuận sau thuế. Nếu bài báo ghi "lợi nhuận trước thuế" hoặc "kế hoạch trước thuế", BẮT BUỘC ghi vào "pre_tax_profit_vnd", để "net_profit_vnd" là null. Chỉ ghi vào "net_profit_vnd" nếu bài báo nêu rõ "sau thuế" hoặc "lãi ròng".
   - "yoy_growth_pct": Tốc độ tăng trưởng so với cùng kỳ (% float, ví dụ 17.5).
   - "record_date": Ngày đăng ký cuối cùng (ĐKCC) định dạng "YYYY-MM-DD" (nếu có, không có thì null).
   - "ex_rights_date": Ngày giao dịch không hưởng quyền (GDKHQ) định dạng "YYYY-MM-DD" (nếu có, không có thì null).
6. 'author': Tên tác giả / phóng viên nếu có ở cuối hoặc đầu bài viết (ví dụ: 'Minh An', 'Hoàng Giang', 'Thu Hương'). Nếu không có tên cụ thể thì để null.
7. 'summary_vi' (FORMAT B - 3 KHÍA CẠNH, BẮT BUỘC CHO MỌI BÀI BÁO KỂ CẢ KHI is_useful=false):
   - 'su_kien_va_thuc_the': Thực thể chính (Doanh nghiệp, tên cá nhân lãnh đạo/cổ đông liên quan kèm thân thế/chức vụ/tỷ lệ sở hữu). Nêu rõ sự việc diễn ra kèm toàn bộ số liệu định lượng (nếu có). Với tin thủ tục/PR/reject, nêu rõ nội dung văn bản, danh hiệu hoặc sự kiện hành chính được đề cập. Tuyệt đối không làm tròn bừa bãi.
   - 'sac_thai_chien_luoc': Động cơ, bối cảnh thực tế đằng sau. Với tin hữu ích: bối cảnh chiến lược, cơ cấu danh mục, bổ sung vốn lưu động, mở rộng kinh doanh... Với tin bị reject: nêu rõ bản chất là hoạt động tuân thủ quy chế định kỳ, quản trị hành chính thông thường hoặc truyền thông thương hiệu, không phản ánh chuyển biến chiến lược kinh doanh cốt lõi. 100% bám sát bài báo, TUYỆT ĐỐI KHÔNG tự suy đoán, KHÔNG chém gió nhận định cá nhân.
   - 'kenh_truyen_dan_thi_truong': Kênh tác động cụ thể. Với tin hữu ích: thay đổi cơ cấu cổ đông, áp lực cung cầu ngắn hạn trên sàn, pha loãng, dòng tiền kinh doanh... Với tin bị reject: ghi rõ không có kênh truyền dẫn tác động trực tiếp hay trọng yếu lên định giá, dòng tiền hay cung cầu cổ phiếu trên thị trường.
   * QUY TẮC BẢO THỦ ĐỐI VỚI BÀI BÁO NGẮN / CÔNG BỐ THÔNG TIN NGHÈO THÔNG TIN (< 150 TỪ): TUYỆT ĐỐI KHÔNG tự suy diễn mở rộng ra sức khỏe tài chính toàn diện, quản trị thanh khoản xuất sắc hay niềm tin nhà đầu tư. Chỉ ghi nhận chính xác sự việc thực tế phát sinh và ghi rõ "bài viết không cung cấp đủ dữ liệu để đánh giá cấu trúc vốn hay sức khỏe tài chính toàn diện".
8. 'summary_en': Dịch chính xác 3 khía cạnh trên sang tiếng Anh (event_and_entities, strategic_context, market_transmission_channel).
   * QUY TẮC BẮT BUỘC VỀ ĐƠN VỊ TIỀN TỆ KHI DỊCH SANG EN:
     - triệu VNĐ -> million VND (10^6)
     - tỷ VNĐ -> billion VND (10^9)
     - nghìn tỷ / ngàn tỷ VNĐ -> trillion VND (10^12)
     - triệu tỷ VNĐ -> quadrillion VND (10^15)
     TUYỆT ĐỐI KHÔNG dịch "triệu tỷ" thành "trillion" (sai lệch 1.000 lần!).

YÊU CẦU BATCH PROCESSING:
Bạn nhận được danh sách nhiều bài báo được đánh số [BÀI BÁO 1], [BÀI BÁO 2]... kèm 'article_id'.
Nhiệm vụ: Trích xuất và tóm tắt Format B ĐẦY ĐỦ CHO TỪNG BÀI BÁO (100% các bài, không bỏ sót bài nào).
Định dạng trả về duy nhất là 1 khối JSON hợp lệ:
{
  "batch_results": [
    {
      "article_id": int,
      "author": str or null,
      "is_useful": bool,
      "rejection_reason": str,
      "catalyst_type": str,
      "relevance_scope": str,
      "numerical_features": {
        "shares_volume": float or null,
        "deal_value_vnd": float or null,
        "ownership_pct_target": float or null,
        "ownership_pct_change": float or null,
        "cash_dividend_pct": float or null,
        "stock_dividend_pct": float or null,
        "revenue_vnd": float or null,
        "pre_tax_profit_vnd": float or null,
        "net_profit_vnd": float or null,
        "yoy_growth_pct": float or null,
        "record_date": str or null,
        "ex_rights_date": str or null
      },
      "summary_vi": {
        "su_kien_va_thuc_the": str,
        "sac_thai_chien_luoc": str,
        "kenh_truyen_dan_thi_truong": str
      },
      "summary_en": {
        "event_and_entities": str,
        "strategic_context": str,
        "market_transmission_channel": str
      }
    }
  ]
}
"""

def compute_ex_rights_date(record_date_str: str) -> Optional[str]:
    if not record_date_str:
        return None
    try:
        dt = datetime.strptime(str(record_date_str).strip(), "%Y-%m-%d")
        wd = dt.weekday()
        if wd == 0:    # Monday -> Friday
            ex_dt = dt - timedelta(days=3)
        elif wd == 6:  # Sunday -> Friday
            ex_dt = dt - timedelta(days=2)
        else:
            ex_dt = dt - timedelta(days=1)
        return ex_dt.strftime("%Y-%m-%d")
    except Exception:
        return None


def extract_json_from_response(raw_text: str) -> Optional[Dict[str, Any]]:
    if not raw_text:
        return None
    raw = raw_text.strip()
    if raw.startswith("```json"):
        raw = raw[7:]
    if raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]
    raw = raw.strip()
    res = None
    try:
        res = json.loads(raw, strict=False)
    except Exception:
        try:
            start = raw.find("{")
            end = raw.rfind("}")
            if start != -1 and end != -1:
                sub = raw[start:end+1]
                try:
                    res = json.loads(sub, strict=False)
                except Exception:
                    import re
                    sub_cleaned = re.sub(r",\s*([}\]])", r"\1", sub)
                    res = json.loads(sub_cleaned, strict=False)
        except Exception:
            pass

    if isinstance(res, dict):
        return res
    if isinstance(res, list):
        return {"batch_results": res}
    return None


def build_batch_prompt(items: List[Dict[str, Any]]) -> str:
    parts = []
    for i, it in enumerate(items, 1):
        raw_c = str(it.get("content", ""))
        cleaned_c = clean_article_content(raw_c, it.get("ticker", ""), it.get("title", ""))
        content_snippet = cleaned_c[:4000]
        parts.append(f"""[BÀI BÁO {i}] (article_id: {i})
MÃ CỔ PHIẾU: {it['ticker']}
TIÊU ĐỀ: {it['title']}
NỘI DUNG TOÀN VĂN:
{content_snippet}
""")
    return "\n----------------------------------------\n".join(parts)


def extract_retry_delay(resp_text: str, resp_json: Optional[dict] = None) -> float:
    if resp_json and isinstance(resp_json, dict):
        for det in resp_json.get("error", {}).get("details", []):
            if "RetryInfo" in det.get("@type", ""):
                d_str = str(det.get("retryDelay", "")).rstrip("s")
                try:
                    return float(d_str)
                except Exception:
                    pass
    import re
    m = re.search(r"Please retry in ([0-9.]+)s", resp_text)
    if m:
        try:
            return float(m.group(1))
        except Exception:
            pass
    return 30.0


async def call_gemini_batch_with_fallback(client: httpx.AsyncClient, key: str, prompt: str):
    """Tries models in order for this specific key."""
    models = [
        "gemini-flash-lite-latest",
        "gemini-3.1-flash-lite-preview",
        "gemini-3-flash-preview",
        "gemini-3.5-flash-lite",
        "gemini-flash-latest",
        "gemini-3.8-flash",
    ]
    headers = {"Content-Type": "application/json"}
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.1,
            "maxOutputTokens": 4500
        }
    }

    last_retry_delay = 30.0
    last_status = 429
    daily_exhausted_count = 0
    for m in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
        try:
            resp = await client.post(url, headers=headers, json=payload, timeout=25.0)
            if resp.status_code == 200:
                raw_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                parsed = extract_json_from_response(raw_text)
                if parsed and "batch_results" in parsed:
                    return parsed["batch_results"], m, 200, 0.0
            elif resp.status_code == 429:
                err_text = resp.text
                err_low = err_text.lower()
                is_rpd = (
                    "generaterequestsperday" in err_low
                    or "limit: 500" in err_low
                    or 'quota_limit_value": "0"' in err_low
                    or 'quota_limit_value\": \"0\"' in err_low
                    or "exceeded your current quota" in err_low
                )
                if is_rpd:
                    daily_exhausted_count += 1
                    continue
                last_status = 429
                try:
                    last_retry_delay = extract_retry_delay(err_text, resp.json())
                except Exception:
                    last_retry_delay = extract_retry_delay(err_text, None)
                await asyncio.sleep(0.5)
                continue
            elif resp.status_code in (400, 401, 403):
                return None, "none", resp.status_code, 0.0
            elif resp.status_code in (404, 503):
                last_status = resp.status_code
                if resp.status_code == 503:
                    await asyncio.sleep(0.5)
                continue
        except Exception:
            continue

    if daily_exhausted_count == len(models):
        return None, "none", 429001, 0.0

    return None, "none", last_status, last_retry_delay



def sync_jsonl_to_parquet(jsonl_path: Path, parquet_path: Path):
    """Syncs processed results from JSONL back into master news.parquet at lightning speed using vectorized pandas."""
    if not jsonl_path.exists() or not parquet_path.exists():
        return 0

    print(f"\n🔄 [Auto-Sync] Đang đồng bộ kết quả từ {jsonl_path} vào {parquet_path}...")
    try:
        results = []
        with open(jsonl_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        results.append(json.loads(line))
                    except Exception:
                        pass

        if not results:
            return 0

        df = pd.read_parquet(parquet_path)
        delta_df = pd.DataFrame(results)
        if "index" not in delta_df.columns:
            return 0

        delta_df = delta_df.drop_duplicates(subset=["index"], keep="last").set_index("index")

        # Chuẩn hóa JSON strings cho các cột dict
        for col in ["numerical_features", "summary_vi", "summary_en"]:
            if col in delta_df.columns:
                delta_df[col] = delta_df[col].apply(lambda x: x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))

        if "catalyst_type" in delta_df.columns:
            delta_df["category"] = delta_df["catalyst_type"]

        valid_idx = delta_df.index.intersection(df.index)
        cols_to_update = [
            "is_useful", "rejection_reason", "category", "catalyst_type",
            "numerical_features", "summary_vi", "summary_en", "model_used",
            "status", "updated_at"
        ]
        for col in cols_to_update:
            if col in delta_df.columns:
                df.loc[valid_idx, col] = delta_df.loc[valid_idx, col]

        tmp_path = parquet_path.parent / f"{parquet_path.name}.tmp"
        df.to_parquet(tmp_path, index=False)
        tmp_path.replace(parquet_path)
        print(f"✅ [Auto-Sync] Đã cập nhật thành công {len(valid_idx):,} bài vào {parquet_path} (Vectorized Sync).\n")
        return len(valid_idx)
    except Exception as e:
        print(f"❌ [Auto-Sync Error]: {e}")
        return 0


def sync_enriched_jsonl_to_parquet(jsonl_path: Path, parquet_path: Path):
    """Syncs processed results from enriched_news_v2.jsonl into enriched_news_v2.parquet."""
    if not jsonl_path.exists():
        return 0
    try:
        print(f"\n🔄 [Auto-Sync Enriched] Đang đồng bộ kết quả từ {jsonl_path} vào {parquet_path}...")
        records = []
        with open(jsonl_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        records.append(json.loads(line))
                    except Exception:
                        pass
        if not records:
            return 0
        df = pd.DataFrame(records)
        if "article_id" in df.columns:
            df = df.drop_duplicates(subset=["article_id"], keep="last")
        tmp_path = parquet_path.parent / f"{parquet_path.name}.tmp"
        df.to_parquet(tmp_path, index=False)
        tmp_path.replace(parquet_path)
        print(f"✅ [Auto-Sync Enriched] Đã đồng bộ thành công {len(df):,} bản ghi vào {parquet_path}.\n")
        return len(df)
    except Exception as e:
        print(f"❌ [Auto-Sync Enriched Error]: {e}")
        return 0



async def main_async(
    batch_limit: Optional[int] = None,
    batch_size: int = 4,
    min_year: int = 2020,
    max_year: int = 2026,
):
    if not MASTER_PARQUET.exists():
        print(f"❌ File {MASTER_PARQUET} không tồn tại!")
        return

    print("=" * 80)
    print("🚀 KHỞI ĐỘNG PIPELINE BATCH-4 TỐM TẮT & PHÂN LOẠI TIN TỨC ĐỊNH LƯỢNG")
    print(f"File chính: {MASTER_PARQUET} | File Delta Checkpoint: {CHECKPOINT_JSONL}")
    print("=" * 80)

    # 0. Initial sync from previous run if any
    if CHECKPOINT_JSONL.exists():
        sync_jsonl_to_parquet(CHECKPOINT_JSONL, MASTER_PARQUET)

    df = pd.read_parquet(MASTER_PARQUET)
    print(f"📊 Đã nạp {len(df):,} bản ghi từ {MASTER_PARQUET}.")

    # Load already processed indices from JSONL checkpoint & enriched_news_v2
    already_done = set()
    if CHECKPOINT_JSONL.exists():
        with open(CHECKPOINT_JSONL, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        record = json.loads(line)
                        if "index" in record:
                            already_done.add(record["index"])
                    except Exception:
                        pass

    if ENRICHED_V2_JSONL.exists():
        with open(ENRICHED_V2_JSONL, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        record = json.loads(line)
                        aid = record.get("article_id")
                        if aid is not None:
                            already_done.add(aid)
                    except Exception:
                        pass

    print(f"📦 Đã hoàn tất trước đó: {len(already_done):,} bài.")

    print("📊 Đang khởi tạo MarketContextEngine để gắn nhãn thời gian thực...")
    market_engine = MarketContextEngine()
    print("✅ MarketContextEngine sẵn sàng!")

    # Scope: Thu nhỏ từ năm min_year đến max_year (mặc định 2020 - 2026)
    extracted_years = df["publish_time"].astype(str).str.extract(r"^(\d{4})")[0].astype(float)
    missing_year_mask = extracted_years.isna()
    if missing_year_mask.any():
        url_years = df.loc[missing_year_mask, "url"].astype(str).str.extract(r"-(202\d)")[0].astype(float)
        extracted_years.loc[missing_year_mask] = url_years

    year_scope_mask = (extracted_years >= min_year) & (extracted_years <= max_year)
    total_in_scope = year_scope_mask.sum()
    print(f"🎯 Scope thời gian: Từ {min_year} đến {max_year} ({total_in_scope:,} bài trong phạm vi).")

    # Target representative articles needing summary within specified year scope
    target_mask = (
        year_scope_mask &
        (df["is_representative"] == True) &
        (~df.index.isin(already_done)) &
        (df["content"].fillna("").astype(str).str.len() > 50)
    )

    # Priority 1: Legacy rejected articles
    legacy_rejected_mask = target_mask & (df["is_useful"] == False)
    # Priority 2: All remaining pending articles
    pending_remaining_mask = target_mask & (~legacy_rejected_mask)

    legacy_rejected_indices = df[legacy_rejected_mask].index.tolist()
    pending_remaining_indices = df[pending_remaining_mask].index.tolist()
    target_indices = legacy_rejected_indices + pending_remaining_indices

    print(f"🎯 Tổng số bài CẦN XỬ LÝ trong phiên: {len(target_indices):,} bài.")
    print(f"   ↳ [Ưu tiên 1] Bổ sung cho bài reject cũ: {len(legacy_rejected_indices):,} bài")
    print(f"   ↳ [Ưu tiên 2] Toàn bộ bài pending còn lại: {len(pending_remaining_indices):,} bài")

    if not target_indices:
        print("✅ Tất cả các bài báo đại diện đã có tóm tắt đầy đủ!")
        return

    # Chunk into batches of size 4
    batch_chunks = [target_indices[i : i + batch_size] for i in range(0, len(target_indices), batch_size)]
    if batch_limit:
        batch_chunks = batch_chunks[:batch_limit]
        print(f"⚙️ Giới hạn chạy: {len(batch_chunks)} batches ({len(batch_chunks) * batch_size} bài).")

    print(f"📦 Tổng số batches cần xử lý: {len(batch_chunks):,} batches (Mỗi batch = {batch_size} bài).")

    single_key = os.getenv("GEMINI_API_KEY", "").strip()
    raw_keys_str = os.getenv("GEMINI_API_KEYS", "")
    multi_keys = [k.strip() for k in raw_keys_str.split(",") if k.strip()]
    all_keys = list(dict.fromkeys(([single_key] if single_key else []) + multi_keys))
    if not all_keys:
        print("❌ Không tìm thấy API Keys trong biến môi trường GEMINI_API_KEYS hoặc GEMINI_API_KEY!")
        return

    print(f"🔑 Đang thực hiện Pre-flight Health Check cho {len(all_keys)} API Keys...")
    active_keys = []
    async with httpx.AsyncClient(timeout=15.0) as check_client:
        async def check_key(k: str):
            masked = k[:6] + "..." + k[-4:]
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent?key={k}"
                resp = await check_client.post(url, json={"contents": [{"parts": [{"text": "ping"}]}]})
                if resp.status_code in (400, 401, 403):
                    return k, False, f"HTTP {resp.status_code} (Key lỗi/bị thu hồi/tài khoản vô hiệu)"
                elif resp.status_code == 200:
                    return k, True, "OK (200)"
                elif resp.status_code == 429:
                    err_low = resp.text.lower()
                    if "generaterequestsperday" in err_low or "limit: 500" in err_low or 'quota_limit_value": "0"' in err_low:
                        # Thử model dự phòng gemini-3.1-flash-lite-preview
                        url_fb = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite-preview:generateContent?key={k}"
                        resp_fb = await check_client.post(url_fb, json={"contents": [{"parts": [{"text": "ping"}]}]})
                        if resp_fb.status_code == 200:
                            return k, True, "OK (200 trên model dự phòng)"
                        elif resp_fb.status_code in (400, 401, 403):
                            return k, False, f"HTTP {resp_fb.status_code} (Key lỗi/bị thu hồi)"
                        elif "generaterequestsperday" in resp_fb.text.lower() or "limit: 500" in resp_fb.text.lower():
                            return k, False, "HTTP 429 (Hết hạn mức ngày 500 RPD trên cả model dự phòng)"
                    return k, True, f"OK (Rate-limit tạm {resp.status_code}, worker sẽ tự backoff)"
                else:
                    return k, True, f"OK (Trạng thái {resp.status_code}, worker sẽ tự backoff)"
            except Exception as e:
                return k, True, f"OK (Tạm nghẽn mạng: {e})"


        check_results = await asyncio.gather(*[check_key(k) for k in all_keys])
        for k, ok, msg in check_results:
            masked = k[:6] + "..." + k[-4:]
            if ok:
                active_keys.append(k)
            else:
                print(f"   ⚠️ Loại bỏ Key {masked}: {msg}")

    print(f"✅ Sẵn sàng {len(active_keys)}/{len(all_keys)} API keys hợp lệ hoạt động song song.")
    if not active_keys:
        print("❌ Không có API key nào hợp lệ!")
        return

    print(f"⚡ Khởi tạo kiến trúc 1 Worker / 1 Key với Batch Size {batch_size} và Pacing 7.0s...\n")

    queue = asyncio.Queue()
    for b_idx, chunk in enumerate(batch_chunks):
        items = []
        for idx in chunk:
            row = df.loc[idx]
            items.append({
                "index": idx,
                "ticker": row["ticker"],
                "title": row["title"],
                "content": row["content"],
                "url": row.get("url", ""),
                "publish_time": str(row.get("publish_time", "")),
                "source": row.get("source", ""),
            })
        queue.put_nowait({
            "batch_id": b_idx,
            "items": items
        })

    processed_articles = 0
    success_articles = 0
    useful_articles = 0
    rejected_articles = 0
    failed_articles = 0
    t0 = time.time()

    SYNC_INTERVAL_ARTICLES = 500  # Sync to parquet every 500 articles
    last_synced_count = 0
    file_lock = asyncio.Lock()

    limits = httpx.Limits(max_keepalive_connections=50, max_connections=len(active_keys) + 5)

    async with httpx.AsyncClient(limits=limits) as client:
        async def dedicated_worker(worker_id: int, key: str):
            nonlocal processed_articles, success_articles, useful_articles, rejected_articles, failed_articles, last_synced_count
            masked = key[:6] + "..." + key[-4:]
            consecutive_429 = 0

            # Stagger startup
            await asyncio.sleep(worker_id * 0.4)

            while True:
                try:
                    task_pkg = await queue.get()
                except asyncio.CancelledError:
                    break
                if task_pkg is None:
                    queue.task_done()
                    break

                batch_items = task_pkg["items"]
                prompt = build_batch_prompt(batch_items)

                results_list, model_used, code, retry_delay = await call_gemini_batch_with_fallback(client, key, prompt)

                if code == 200 and isinstance(results_list, list) and len(results_list) > 0:
                    consecutive_429 = 0
                    queue.task_done()

                    records_to_append = []
                    enriched_to_append = []
                    # Map results to items
                    for it_idx, item in enumerate(batch_items):
                        idx = item["index"]
                        # Match by article_id (1-based) or positional fallback
                        match_res = None
                        target_aid = it_idx + 1
                        for r in results_list:
                            if r.get("article_id") == target_aid:
                                match_res = r
                                break
                        if not match_res and it_idx < len(results_list):
                            match_res = results_list[it_idx]

                        if match_res:
                            is_useful = match_res.get("is_useful", True)
                            c_type = str(match_res.get("catalyst_type", "other")).lower().strip()
                            if c_type not in VALID_CATALYST_TYPES:
                                c_type = "other"

                            num_feats = match_res.get("numerical_features", {})
                            if isinstance(num_feats, dict):
                                rec_date = num_feats.get("record_date")
                                ex_date = num_feats.get("ex_rights_date")
                                if rec_date and not ex_date:
                                    num_feats["ex_rights_date"] = compute_ex_rights_date(rec_date)
                            else:
                                num_feats = {}

                            author_res = match_res.get("author") or ""

                            rec = {
                                "index": idx,
                                "ticker": item["ticker"],
                                "title": item["title"],
                                "author": author_res,
                                "is_useful": is_useful,
                                "rejection_reason": match_res.get("rejection_reason", ""),
                                "catalyst_type": c_type,
                                "numerical_features": num_feats,
                                "summary_vi": match_res.get("summary_vi", {}),
                                "summary_en": match_res.get("summary_en", {}),
                                "model_used": f"{model_used} ({masked})",
                                "status": "completed",
                                "updated_at": datetime.now().isoformat()
                            }
                            records_to_append.append(rec)

                            # Enrich immediately into Schema v2
                            raw_article_dict = {
                                "index": idx,
                                "ticker": item["ticker"],
                                "title": item["title"],
                                "url": item.get("url", ""),
                                "publish_time": str(item.get("publish_time", "")),
                                "source": item.get("source", ""),
                                "content": item.get("content", ""),
                                "is_useful": is_useful,
                                "rejection_reason": match_res.get("rejection_reason", ""),
                                "catalyst_type": c_type,
                                "numerical_features": num_feats,
                                "summary_vi": match_res.get("summary_vi", {}),
                                "summary_en": match_res.get("summary_en", {}),
                            }
                            enriched_res = enrich_single_article(raw_article_dict, market_engine)
                            enriched_news = enriched_res["news"]
                            if author_res:
                                enriched_news["author"] = author_res
                            enriched_news["model_used"] = f"{model_used} ({masked})"
                            enriched_to_append.append(enriched_news)

                            success_articles += 1
                            if is_useful:
                                useful_articles += 1
                            else:
                                rejected_articles += 1
                        else:
                            failed_articles += 1

                    processed_articles += len(batch_items)

                    # Atomic append to both JSONL checkpoints
                    async with file_lock:
                        with open(CHECKPOINT_JSONL, "a", encoding="utf-8") as f1, \
                             open(ENRICHED_V2_JSONL, "a", encoding="utf-8") as f2:
                            for rec in records_to_append:
                                f1.write(json.dumps(rec, ensure_ascii=False) + "\n")
                            for en_rec in enriched_to_append:
                                f2.write(json.dumps(en_rec, ensure_ascii=False) + "\n")

                        elapsed = time.time() - t0
                        speed = (processed_articles / elapsed) * 60 if elapsed > 0 else 0
                        print(
                            f"⚡ [Batch Đã Xong] {processed_articles:,}/{len(target_indices):,} bài | "
                            f"Thành công: {success_articles:,} (Hữu ích: {useful_articles:,} | Reject: {rejected_articles:,}) | "
                            f"Lỗi: {failed_articles:,} | Tốc độ: {speed:.1f} bài/phút",
                            flush=True
                        )

                        # Update status JSON
                        try:
                            rem = len(target_indices) - processed_articles
                            with open("data/pipeline_status.json", "w", encoding="utf-8") as sf:
                                json.dump({
                                    "last_updated": datetime.now().isoformat(),
                                    "provider": "gemini-multi-key-batch4",
                                    "active_keys": len(active_keys),
                                    "total_target": len(target_indices),
                                    "processed_in_session": processed_articles,
                                    "success_count": success_articles,
                                    "useful_count": useful_articles,
                                    "rejected_count": rejected_articles,
                                    "failed_count": failed_articles,
                                    "remaining": rem,
                                    "speed_per_min": round(speed, 2),
                                    "est_minutes_remaining": round(rem / speed, 1) if speed > 0 else None
                                }, sf, indent=2)
                        except Exception:
                            pass

                        # Check periodic sync
                        if processed_articles - last_synced_count >= SYNC_INTERVAL_ARTICLES:
                            last_synced_count = processed_articles
                            await asyncio.to_thread(sync_jsonl_to_parquet, CHECKPOINT_JSONL, MASTER_PARQUET)
                            await asyncio.to_thread(sync_enriched_jsonl_to_parquet, ENRICHED_V2_JSONL, Path("data/enriched_news_v2.parquet"))

                elif code in (400, 401, 403):
                    queue.put_nowait(task_pkg)
                    queue.task_done()
                    print(f"🛑 [Worker {worker_id:02d} | Key {masked}] HTTP {code} (Key lỗi/bị thu hồi) -> Dừng worker.", flush=True)
                    break

                elif code == 429001:
                    queue.put_nowait(task_pkg)
                    queue.task_done()
                    print(f"🛑 [Worker {worker_id:02d} | Key {masked}] Hết hạn mức ngày (RPD) trên mọi model -> Tạm nghỉ.", flush=True)
                    break

                elif code == 429:
                    consecutive_429 += 1
                    retry_cnt = task_pkg.get("retry_429", 0) + 1
                    task_pkg["retry_429"] = retry_cnt

                    if retry_cnt <= 50:
                        queue.put_nowait(task_pkg)
                    else:
                        failed_articles += len(batch_items)
                    queue.task_done()

                    if consecutive_429 >= 15:
                        print(f"🛑 [Worker {worker_id:02d} | Key {masked}] 15 lần rate-limit liên tiếp -> Nghỉ 60s...", flush=True)
                        await asyncio.sleep(60.0)
                        consecutive_429 = 5
                        continue

                    sleep_dur = max(8.0, min(45.0, retry_delay + 1.0))
                    print(f"⏳ [Worker {worker_id:02d} | Key {masked}] Quota cooldown ({consecutive_429}/15) -> Nghỉ {sleep_dur:.1f}s theo Google API...", flush=True)
                    await asyncio.sleep(sleep_dur)
                    continue


                elif code == 503:
                    retry_cnt = task_pkg.get("retry_503", 0) + 1
                    task_pkg["retry_503"] = retry_cnt
                    if retry_cnt <= 50:
                        queue.put_nowait(task_pkg)
                    else:
                        failed_articles += len(batch_items)
                    queue.task_done()
                    print(f"⚠️ [Worker {worker_id:02d} | Key {masked}] Server tạm quá tải (503) -> Đợi 8.0s rồi thử lại...", flush=True)
                    await asyncio.sleep(8.0)
                    continue

                else:
                    if not task_pkg.get("retried"):
                        task_pkg["retried"] = True
                        queue.put_nowait(task_pkg)
                        queue.task_done()
                        await asyncio.sleep(5.0)
                        continue
                    else:
                        failed_articles += len(batch_items)
                        queue.task_done()

                # Strict pacing between requests (staying well under 15 RPM)
                await asyncio.sleep(6.5)

        loop = asyncio.get_running_loop()
        workers = [asyncio.create_task(dedicated_worker(i, k)) for i, k in enumerate(active_keys, 1)]

        def _handle_term():
            print("\n⚠️ Nhận tín hiệu dừng (SIGTERM/SIGINT), đang dừng các worker để đồng bộ...", flush=True)
            for w in workers:
                w.cancel()

        for sig in (signal.SIGTERM, signal.SIGINT):
            try:
                loop.add_signal_handler(sig, _handle_term)
            except (NotImplementedError, RuntimeError):
                pass

        async def monitor_queue():
            await queue.join()
            for _ in workers:
                await queue.put(None)

        monitor_task = asyncio.create_task(monitor_queue())
        try:
            await asyncio.gather(*workers)
        except (asyncio.CancelledError, KeyboardInterrupt):
            print("\n⚠️ Các worker đã dừng, tiến hành đồng bộ an toàn...")
        finally:
            if not monitor_task.done():
                monitor_task.cancel()
            print("\n🏁 Kết thúc phiên xử lý, đang đồng bộ toàn bộ kết quả vào Parquet...")
            sync_jsonl_to_parquet(CHECKPOINT_JSONL, MASTER_PARQUET)
            sync_enriched_jsonl_to_parquet(ENRICHED_V2_JSONL, Path("data/enriched_news_v2.parquet"))

    print("\n" + "=" * 80)
    print("🎉 PHIÊN XỬ LÝ BATCH-4 HOÀN TẤT!")
    print(f"Tổng số bài đã xử lý trong phiên: {processed_articles:,}")
    print(f"Thành công: {success_articles:,} (Hữu ích: {useful_articles:,} | Reject: {rejected_articles:,})")
    print(f"Lỗi: {failed_articles:,}")
    print(f"File checkpoint: {CHECKPOINT_JSONL}")
    print(f"File master: {MASTER_PARQUET}")
    print("=" * 80)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Batch-4 Dedicated Multi-Key Summarizer")
    parser.add_argument("--batch-limit", type=int, default=None, help="Limit number of batches to process")
    parser.add_argument("--batch-size", type=int, default=4, help="Batch size per request (default: 4)")
    parser.add_argument("--min-year", type=int, default=2020, help="Năm bắt đầu thu thập/xử lý (mặc định: 2020)")
    parser.add_argument("--max-year", type=int, default=2026, help="Năm kết thúc thu thập/xử lý (mặc định: 2026)")
    args = parser.parse_args()

    asyncio.run(main_async(
        batch_limit=args.batch_limit,
        batch_size=args.batch_size,
        min_year=args.min_year,
        max_year=args.max_year
    ))
