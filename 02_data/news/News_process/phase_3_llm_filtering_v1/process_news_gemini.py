#!/usr/bin/env python3
"""
scripts/process_news_gemini.py
--------------------------------------------------------------------------------
Production-Grade High-Throughput Pipeline for Financial News Extraction,
Filtering, Summarization, and Translation using Gemini Flash Models & Multi-Key Pool.

Advanced Features:
- Multi-Model Quota Cascading:
  gemini-3.5-flash-lite -> gemini-3.1-flash-lite -> gemini-3.1-flash-lite-preview -> gemini-3-flash-preview -> gemini-3.5-flash
  (Multiplies daily capacity by utilizing distinct per-model quotas across active keys!)
- URL Normalizer for Vietstock: automatically fixes HTTP 400 on excessively long URL slugs
- Pre-flight Key Health Check: detects & disables zero-quota projects automatically
- Dynamic Key Rotation across active healthy keys with rate-limiting & 429 backoff
- Robust Content Extraction for Cafef & Vietstock (removes noise/ads/related links)
- Single-Pass Semantic Filtering: drops BCTC/OHLCV/Macro duplicate tables & admin noise
- Causal Chain Summarization (70-100 words in Vietnamese + English translation)
- Atomic Checkpoint to data/processed_news.jsonl (Zero data loss, 100% resumable)
- Real-time heartbeat file data/pipeline_status.json for monitoring
- Strict Privacy: zero raw key logging, zero token leaks
--------------------------------------------------------------------------------
"""

import os
import re
import sys
import time
import json
import asyncio
from typing import Optional, List, Dict, Any, Set
from dataclasses import dataclass
from datetime import datetime

import httpx
import pandas as pd
from lxml import html
import trafilatura
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from google.genai.errors import APIError

# ==============================================================================
# 1. CONFIGURATION & SCHEMA DEFINITION
# ==============================================================================
load_dotenv()

INPUT_PARQUET = "data/news_links.parquet"
OUTPUT_JSONL = "data/processed_news.jsonl"
OUTPUT_PARQUET = "data/processed_news.parquet"
STATUS_JSON = "data/pipeline_status.json"

# Danh sách model dự phòng theo thứ tự ưu tiên (Mỗi model có hạn ngạch ngày riêng biệt!)
CANDIDATE_MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-3.1-flash-lite-preview",
    "gemini-3-flash-preview",
]

REQUEST_TIMEOUT = 15.0
KEY_MIN_INTERVAL = 3.8       # Seconds between requests per key (~15 RPM safety)
KEY_COOLDOWN_ON_429 = 65.0   # Cooldown when hitting temporary minute RPM limit

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

class NewsQualityFilterAndSummary(BaseModel):
    is_useful: bool = Field(
        description="True nếu tin chứa thông tin định tính quan trọng (Qualitative Alpha) mà dữ liệu số không phản ánh được. False nếu chỉ lặp lại số liệu BCTC/giá/vĩ mô hoặc thủ tục/PR."
    )
    category: str = Field(
        description="Phân loại nhóm tin: [CHIEN_LUOC_MA, NHAN_SU_CAP_CAO, DU_AN_HOP_DONG, CHINH_SACH_VI_MO_NGANH, BIEN_DONG_CO_DONG_LON, PHAP_LY_RUI_RO_SU_CO, TRUNG_LAP_SO_LIEU, THU_TUC_PR]"
    )
    rejection_reason: str = Field(
        description="Lý do ngắn gọn nếu loại bỏ (dưới 15 từ). Nếu is_useful=True thì để trống."
    )
    summary_vi: str = Field(
        description="Tóm tắt tiếng Việt chuẩn 70 - 100 từ theo cấu trúc: [Sự kiện cốt lõi] -> [Nguyên nhân/Bối cảnh định tính] -> [Tác động kỳ vọng]. Để trống nếu is_useful=False."
    )
    summary_en: str = Field(
        description="Bản dịch tiếng Anh tương đương của summary_vi phục vụ đa ngữ (chuẩn phong cách tài chính CFA). Để trống nếu is_useful=False."
    )

def normalize_url(url: str) -> str:
    """Loại bỏ ký tự thừa và rút gọn slug siêu dài của Vietstock để tránh lỗi HTTP 400 Bad Request từ server IIS."""
    url = re.sub(r"\s+", "", url)
    if "vietstock.vn" in url and len(url) > 150:
        m = re.search(r"/(\d{4}/\d{2})/.*?(-\d+-\d+\.htm)$", url)
        if m:
            return f"https://vietstock.vn/{m.group(1)}/news{m.group(2)}"
    return url

# ==============================================================================
# 2. KEY POOL MANAGER (MULTI-MODEL QUOTA CASCADING)
# ==============================================================================
@dataclass
class KeyState:
    index: int
    masked_id: str
    client: genai.Client
    is_disabled: bool = False
    disable_reason: str = ""
    last_used: float = 0.0
    cooldown_until: float = 0.0
    current_model_idx: int = 0
    total_calls: int = 0
    total_errors: int = 0

    def get_current_model(self) -> Optional[str]:
        if self.current_model_idx < len(CANDIDATE_MODELS):
            return CANDIDATE_MODELS[self.current_model_idx]
        return None

    def advance_model(self) -> bool:
        """Chuyển sang model tiếp theo trong danh sách khi model hiện tại hết quota ngày."""
        self.current_model_idx += 1
        if self.current_model_idx < len(CANDIDATE_MODELS):
            next_model = CANDIDATE_MODELS[self.current_model_idx]
            self.cooldown_until = 0.0
            print(f"\n[KEY UPGRADE] Key #{self.index} ({self.masked_id}) nâng cấp lên model tiếp theo: {next_model}")
            return True
        else:
            self.is_disabled = True
            self.disable_reason = "Hết toàn bộ quota các model hôm nay"
            print(f"\n[KEY EXHAUSTED] Key #{self.index} ({self.masked_id}) đã hoàn thành toàn bộ hạn ngạch ngày.")
            return False

class DynamicKeyPool:
    def __init__(self, raw_keys: List[str]):
        self.keys: List[KeyState] = []
        for i, k in enumerate(raw_keys):
            masked = k[:6] + "..." + k[-4:] if len(k) > 10 else f"KEY_{i+1}"
            client = genai.Client(api_key=k)
            self.keys.append(KeyState(index=i+1, masked_id=masked, client=client))
        self.lock = asyncio.Lock()
        self.current_idx = 0

    async def preflight_health_check(self):
        """Kiểm tra sức khỏe ban đầu và tìm model khả dụng tốt nhất cho từng Key."""
        print("🔍 Đang kiểm tra sức khỏe và hạn ngạch khả dụng cho từng Key...")
        for k in self.keys:
            model_found = False
            for m_idx in range(len(CANDIDATE_MODELS)):
                model_name = CANDIDATE_MODELS[m_idx]
                try:
                    await asyncio.to_thread(
                        k.client.models.generate_content,
                        model=model_name,
                        contents="ping"
                    )
                    k.current_model_idx = m_idx
                    model_found = True
                    print(f"   ✅ Key #{k.index} [{k.masked_id}]: SẴN SÀNG với model '{model_name}'")
                    break
                except Exception as e:
                    err_str = str(e)
                    if "quota_limit_value': '0'" in err_str:
                        break
                    elif (
                        "GenerateRequestsPerDay" in err_str
                        or "PerDay" in err_str
                        or "limit: 500" in err_str
                    ):
                        continue
                    elif "RESOURCE_EXHAUSTED" in err_str or "503" in err_str:
                        k.current_model_idx = m_idx
                        k.cooldown_until = time.time() + 30.0
                        model_found = True
                        print(f"   ⏳ Key #{k.index} [{k.masked_id}]: SẴN SÀNG với model '{model_name}' (Chờ hồi phục RPM/503 30s)")
                        break
                    else:
                        break

            if not model_found:
                k.is_disabled = True
                k.disable_reason = "Không còn model nào khả dụng hoặc Zero Quota"
                print(f"   ⚠️ Key #{k.index} [{k.masked_id}]: TẠM NGHỈ ({k.disable_reason})")

        active_count = sum(1 for k in self.keys if not k.is_disabled)
        print(f"🎯 Tổng kết Key Pool: {active_count}/{len(self.keys)} Keys sẵn sàng vận hành.")

    def active_key_count(self) -> int:
        now = time.time()
        return sum(1 for k in self.keys if not k.is_disabled and now >= k.cooldown_until)

    def total_available_keys(self) -> int:
        return sum(1 for k in self.keys if not k.is_disabled)

    async def acquire_key(self) -> Optional[KeyState]:
        """Lấy một key khả dụng theo cơ chế Round-Robin kèm Rate-Limiting. Trả về None nếu hết hạn ngạch ngày."""
        while True:
            async with self.lock:
                now = time.time()
                available_keys = [k for k in self.keys if not k.is_disabled]
                if not available_keys:
                    return None

                for _ in range(len(available_keys)):
                    k = available_keys[self.current_idx % len(available_keys)]
                    self.current_idx = (self.current_idx + 1) % len(available_keys)
                    
                    if now >= k.cooldown_until:
                        time_since_last = now - k.last_used
                        if time_since_last < KEY_MIN_INTERVAL:
                            wait_needed = KEY_MIN_INTERVAL - time_since_last
                            await asyncio.sleep(wait_needed)
                        
                        k.last_used = time.time()
                        k.total_calls += 1
                        return k
                
            await asyncio.sleep(2.0)

    def mark_429(self, key: KeyState, err_msg: str):
        """Xử lý thông minh khi gặp 429 / 503: Chuyển model nếu hết hạn ngạch ngày, hoặc cooldown nếu chạm RPM/spikes."""
        if "quota_limit_value': '0'" in err_msg:
            key.is_disabled = True
            key.disable_reason = "Zero Quota"
            print(f"\n[KEY DISABLED] Key #{key.index} ({key.masked_id}) có quota = 0.")
        elif (
            "GenerateRequestsPerDay" in err_msg
            or "PerDay" in err_msg
            or "limit: 500" in err_msg
        ):
            print(f"\n[KEY DAILY LIMIT] Key #{key.index} ({key.masked_id} / {key.get_current_model()}) đã hết hạn ngạch ngày.")
            has_next = key.advance_model()
            if not has_next:
                key.cooldown_until = time.time() + 86400.0
        else:
            # Trích xuất thời gian chờ do Google gợi ý nếu có (vd: retry in 54.7s)
            cooldown = KEY_COOLDOWN_ON_429
            m = re.search(r"retry in ([\d\.]+)s", err_msg)
            if m:
                try:
                    cooldown = max(float(m.group(1)) + 5.0, 30.0)
                except Exception:
                    pass
            
            key.cooldown_until = time.time() + cooldown
            key.total_errors += 1
            print(f"\n[KEY COOLDOWN] Key #{key.index} ({key.masked_id} / {key.get_current_model()}) chạm RPM/Spike limit. Nghỉ {cooldown:.0f}s...")

# ==============================================================================
# 3. HTML PARSER & DOM CLEANER FOR CAFEF & VIETSTOCK
# ==============================================================================
def clean_vietnamese_news(raw_html: str, url: str, fallback_date: Optional[str] = None) -> Dict[str, Any]:
    if not raw_html:
        return {"status": "error", "message": "Empty HTML"}
    
    try:
        tree = html.fromstring(raw_html)
    except Exception as e:
        return {"status": "error", "message": f"HTML parse error: {e}"}

    # 1. Trích xuất ngày đăng
    date_els = tree.xpath(
        '//meta[@property="article:published_time"]/@content | '
        '//*[@class="pdate"]/@datetime | //*[@class="pdate"]/text() | '
        '//*[@class="date"]/text() | //meta[@name="pubdate"]/@content'
    )
    publish_time = date_els[0].strip() if date_els else fallback_date

    # 2. Xử lý đặc thù theo domain
    if "vietstock.vn" in url:
        containers = tree.xpath('//div[contains(@class, "article-content")]')
        if containers:
            content_div = containers[0]
            for bad in content_div.xpath(
                './/script | .//style | .//*[contains(@class, "share")] | '
                './/*[contains(@class, "social")] | .//*[contains(@class, "date")] | '
                './/*[contains(@class, "modal")] | .//*[contains(@class, "popup")] | '
                './/*[contains(@class, "rightdetail")]'
            ):
                bad.getparent().remove(bad)
            
            paragraphs = []
            for p in content_div.xpath('.//p | .//h2 | .//h3 | .//div[contains(@class, "single_post_text")]'):
                t = p.text_content().strip()
                if t and len(t) > 20 and not any(k in t.lower() for k in [
                    "chính sách quyền riêng tư", "quý khách hàng", "vst.init", "hotline: 0908"
                ]):
                    paragraphs.append(t)
            
            if not paragraphs:
                full_t = content_div.text_content().strip()
                lines = [
                    l.strip() for l in full_t.split("\n")
                    if len(l.strip()) > 15 and not any(k in l.lower() for k in ["function", "vst.", "vietstock", "mgc.load"])
                ]
                clean_text = "\n".join(lines)
            else:
                clean_text = "\n\n".join(paragraphs)
        else:
            clean_text = trafilatura.extract(raw_html, output_format="txt") or ""
    else:
        # Cafef hoặc nguồn khác
        noise_xpaths = [
            '//ul[contains(@class, "tinlienquan")]',
            '//div[contains(@class, "link-content")]',
            '//div[contains(@class, "content_source")]',
            '//div[contains(@class, "box-tinkhac")]',
            '//div[contains(@class, "author")]',
            '//p[contains(@class, "source")]',
            '//*[contains(@class, "footer")]',
            '//div[contains(@class, "tags")]',
        ]
        for xp in noise_xpaths:
            for el in tree.xpath(xp):
                try:
                    el.getparent().remove(el)
                except Exception:
                    pass
        
        cleaned_html = html.tostring(tree, encoding="unicode")
        raw_text = trafilatura.extract(cleaned_html, output_format="txt") or ""
        
        ad_patterns = [
            r"contact center", r"hotline", r"chi nhánh/phòng giao dịch",
            r"tham khảo tại đây", r"mọi thông tin chi tiết", r"028 \d{2} \d{3} \d{3}"
        ]
        lines = [
            line for line in raw_text.split("\n")
            if not any(re.search(pat, line, re.IGNORECASE) for pat in ad_patterns)
        ]
        clean_text = "\n".join(lines).strip()
        
        # Bổ sung dự phòng từ Sapo / Meta Description nếu văn bản bài viết quá ngắn
        if len(clean_text) < 50:
            desc_els = tree.xpath(
                '//meta[@name="description"]/@content | '
                '//meta[@property="og:description"]/@content | '
                '//input[@id="hdSapo"]/@value'
            )
            if desc_els:
                desc = desc_els[0].strip()
                if len(desc) >= 30:
                    clean_text = desc

    return {
        "status": "success",
        "publish_time": publish_time,
        "clean_text": clean_text
    }

# ==============================================================================
# 4. SINGLE-PASS AI FILTER & SUMMARIZER
# ==============================================================================
SYSTEM_PROMPT = """Bạn là chuyên gia thẩm định dữ liệu tài chính cho mô hình Transformer Đa nhiệm (Multi-Task Multimodal Transformer).
Mô hình ĐÃ CÓ các kênh dữ liệu định lượng riêng biệt: Chuỗi giá OHLCV 30 ngày, Các chỉ số BCTC quý (Doanh thu, LNST, P/E, EPS), Điểm số ESG, và Chuỗi số liệu vĩ mô (DXY, US10Y, Brent Oil, USD/VND).

Nhiệm vụ của bạn là thẩm định bài báo tài chính được cung cấp:

1. QUY TẮC LOẠI BỎ (is_useful = False):
- LOẠI BỎ (category = TRUNG_LAP_SO_LIEU):
  + Tin chỉ thuần thuật lại số liệu BCTC/BCTN (doanh thu tăng bao nhiêu %, lãi ròng bao nhiêu tỷ) mà không có phân tích chiến lược hay bối cảnh định tính mới.
  + Tin biến động phiên giao dịch (hôm nay giá cổ phiếu tăng/giảm, khối ngoại bán ròng, nhận định phân tích kỹ thuật đồ thị RSI/MACD).
  + Tin tường thuật thuần túy biến động giá số liệu vĩ mô (giá dầu Brent đêm qua giảm 2%, tỷ giá USD/VND hôm nay tăng 10 đồng, chỉ số DXY lập đỉnh).
- LOẠI BỎ (category = THU_TUC_PR):
  + Tin thủ tục hành chính văn bản (thông báo thay đổi mẫu dấu, đổi địa chỉ PGD, thông báo mời họp ĐHĐCĐ, chốt danh sách cổ đông).
  + Tin PR thương hiệu, marketing khuyến mãi (ngày 8/3, ưu đãi mở thẻ), hoạt động xã hội từ thiện hoặc vinh danh nhận giải thưởng (như IR Awards).

2. QUY TẮC GIỮ LẠI (is_useful = True):
Chỉ giữ lại tin tức mang tính ĐỊNH TÍNH ĐỘC NHẤT (Qualitative Alpha) mà bảng số liệu không thể hiện được:
- CHIEN_LUOC_MA: Chiến lược phát triển dài hạn, M&A, thâu tóm, thoái vốn công ty con, tái cấu trúc tập đoàn, mở rộng hệ sinh thái mới.
- NHAN_SU_CAP_CAO: Biến động nhân sự chủ chốt (Chủ tịch, TGĐ, Ban kiểm soát, Kế toán trưởng được bổ nhiệm, từ nhiệm, khởi tố).
- DU_AN_HOP_DONG: Dự án đầu tư mới, trúng các gói thầu lớn, mở rộng nhà máy hoặc quy mô sản xuất.
- CHINH_SACH_VI_MO_NGANH: Chính sách thuế (chống bán phá giá), hạn ngạch, nới room tín dụng, nâng hạng thị trường hoặc cơ chế tác động định tính của biến động vĩ mô (tỷ giá, giá dầu) lên hoạt động cụ thể của doanh nghiệp {TICKER}.
- BIEN_DONG_CO_DONG_LON: Giao dịch cá mập/khối ngoại làm thay đổi cơ cấu sở hữu lớn, đối tác chiến lược tham gia vào doanh nghiệp.
- PHAP_LY_RUI_RO_SU_CO: Thanh tra chuyên ngành, kiện tụng, tranh chấp hợp đồng, sự cố vận hành, tin đồn thị trường và văn bản đính chính.

3. YÊU CẦU TÓM TẮT (Nếu is_useful = True):
- Độ dài chuẩn: 70 – 100 từ tiếng Việt.
- Nội dung gồm đúng 3 ý:
  + Ý 1: Sự kiện cốt lõi (Ai, việc gì, quy mô ra sao).
  + Ý 2: Bối cảnh định tính hoặc nguyên nhân chiến lược thúc đẩy.
  + Ý 3: Tác động kỳ vọng đối với vị thế cạnh tranh, dòng tiền hay rủi ro cổ phiếu.
- summary_en: Dịch sát nghĩa, dùng văn phong tài chính chuẩn quốc tế (CFA style).
"""

async def process_single_article(
    client: httpx.AsyncClient,
    key_pool: DynamicKeyPool,
    item: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    ticker = item["ticker"]
    url = item["url"]
    source = item["source"]
    fallback_date = item.get("publish_time")
    
    # Bước 1: Fetch HTML (kèm chuẩn hóa URL để tránh HTTP 400)
    fetch_url = normalize_url(url)
    try:
        resp = await client.get(fetch_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return None
        html_content = resp.text
    except Exception:
        return None

    # Bước 2: Bóc tách & Làm sạch DOM
    extracted = clean_vietnamese_news(html_content, url, fallback_date=fallback_date)
    if extracted["status"] != "success":
        return None
    
    clean_text = extracted["clean_text"]
    if len(clean_text) < 50:
        return None

    # Bước 3: Thẩm định ngữ nghĩa & Tóm tắt qua Gemini
    prompt = f"""Đánh giá và tóm tắt bài báo tài chính sau:
Mã cổ phiếu: {ticker}
Nguồn tin: {source}
Tiêu đề: {item.get('title', '')}

Nội dung bài viết:
{clean_text[:4000]}
"""

    max_retries = 3
    for attempt in range(max_retries):
        key_state = await key_pool.acquire_key()
        if key_state is None:
            return None

        model_name = key_state.get_current_model()
        if not model_name:
            continue

        try:
            response = await asyncio.to_thread(
                key_state.client.models.generate_content,
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT.format(TICKER=ticker),
                    response_mime_type="application/json",
                    response_schema=NewsQualityFilterAndSummary,
                    temperature=0.1
                )
            )
            ai_data = json.loads(response.text)
            
            result = {
                "url": url,
                "ticker": ticker,
                "source": source,
                "publish_time": extracted["publish_time"],
                "is_useful": ai_data.get("is_useful", False),
                "category": ai_data.get("category", "THU_TUC_PR"),
                "rejection_reason": ai_data.get("rejection_reason", ""),
                "summary_vi": ai_data.get("summary_vi", ""),
                "summary_en": ai_data.get("summary_en", ""),
                "word_count_vi": len(ai_data.get("summary_vi", "").split()),
                "word_count_en": len(ai_data.get("summary_en", "").split()),
                "model_used": model_name,
                "processed_at": datetime.now().isoformat()
            }
            return result

        except APIError as e:
            err_str = str(e)
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "503" in err_str:
                key_pool.mark_429(key_state, err_str)
                await asyncio.sleep(1.0)
            else:
                return None
        except Exception:
            return None

    return None

# ==============================================================================
# 5. BATCH RUNNER & CHECKPOINT MANAGER
# ==============================================================================
async def run_pipeline(limit: Optional[int] = None, concurrency: int = 10):
    print("=" * 70)
    print("🚀 KHỞI ĐỘNG PIPELINE XỬ LÝ TIN TỨC TÀI CHÍNH SONG SONG VỚI GEMINI FLASH")
    print("=" * 70)

    # 1. Đọc API Keys
    raw_keys = [k.strip() for k in os.getenv("GEMINI_API_KEYS", "").split(",") if k.strip()]
    if not raw_keys:
        single_key = os.getenv("GEMINI_API_KEY")
        if single_key:
            raw_keys = [single_key]
        else:
            print("❌ Lỗi: Không tìm thấy GEMINI_API_KEYS trong file .env!")
            return

    key_pool = DynamicKeyPool(raw_keys)
    await key_pool.preflight_health_check()

    # 2. Đọc Checkpoint đã chạy trước đó (Tránh trùng lặp)
    processed_urls: Set[str] = set()
    if os.path.exists(OUTPUT_JSONL):
        with open(OUTPUT_JSONL, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        obj = json.loads(line)
                        if "url" in obj:
                            processed_urls.add(obj["url"])
                    except Exception:
                        pass
        print(f"💾 Checkpoint: Đã hoàn thành trước đó {len(processed_urls):,} link (Sẽ bỏ qua các link này).")

    # 3. Đọc dữ liệu đầu vào
    if not os.path.exists(INPUT_PARQUET):
        print(f"❌ Lỗi: Không tìm thấy file {INPUT_PARQUET}!")
        return

    df = pd.read_parquet(INPUT_PARQUET)
    total_raw = len(df)
    
    # Lọc các link chưa xử lý
    pending_df = df[~df["url"].isin(processed_urls)]
    if limit:
        pending_df = pending_df.head(limit)
    
    total_pending = len(pending_df)
    print(f"📊 Tổng link dataset: {total_raw:,} | Đã xong: {len(processed_urls):,} | Cần xử lý: {total_pending:,}")
    if total_pending == 0:
        print("✅ Tất cả link đã được xử lý hoàn tất!")
        return

    # 4. Chạy song song bất đồng bộ
    semaphore = asyncio.Semaphore(concurrency)
    out_file = open(OUTPUT_JSONL, "a", encoding="utf-8")
    
    stats = {
        "processed": 0,
        "useful": 0,
        "dropped": 0,
        "errors": 0,
        "start_time": time.time()
    }

    def update_heartbeat():
        elapsed = time.time() - stats["start_time"]
        speed = (stats["processed"] / elapsed) * 60 if elapsed > 0 else 0
        status_payload = {
            "last_updated": datetime.now().isoformat(),
            "total_dataset_links": total_raw,
            "completed_so_far": len(processed_urls) + stats["processed"],
            "batch_processed": stats["processed"],
            "batch_target": total_pending,
            "useful_count": stats["useful"],
            "dropped_count": stats["dropped"],
            "error_count": stats["errors"],
            "speed_per_min": round(speed, 2),
            "active_keys": key_pool.active_key_count(),
            "total_keys": key_pool.total_available_keys()
        }
        try:
            with open(STATUS_JSON, "w", encoding="utf-8") as sf:
                json.dump(status_payload, sf, ensure_ascii=False, indent=2)
        except Exception:
            pass

    stop_requested = False
    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, limits=httpx.Limits(max_connections=50), follow_redirects=True) as http_client:

        async def worker(item: Dict[str, Any]):
            nonlocal stop_requested
            if stop_requested:
                return

            async with semaphore:
                if stop_requested:
                    return

                if key_pool.total_available_keys() == 0:
                    stop_requested = True
                    print("\n🛑 TOÀN BỘ KEY ĐÃ HOÀN THÀNH HẠN NGẠCH NGÀY. TẠM DỪNG PIPELINE ĐỂ BẢO VỆ DỮ LIỆU.")
                    return

                res = await process_single_article(http_client, key_pool, item)
                if stop_requested:
                    return

                stats["processed"] += 1
                if res is not None:
                    out_file.write(json.dumps(res, ensure_ascii=False) + "\n")
                    out_file.flush()
                    if res["is_useful"]:
                        stats["useful"] += 1
                    else:
                        stats["dropped"] += 1
                else:
                    stats["errors"] += 1

                # In tiến độ định kỳ và cập nhật heartbeat
                if stats["processed"] % 10 == 0 or stats["processed"] == total_pending:
                    update_heartbeat()
                    elapsed = time.time() - stats["start_time"]
                    speed = (stats["processed"] / elapsed) * 60 if elapsed > 0 else 0
                    active_k = key_pool.active_key_count()
                    sys.stdout.write(
                        f"\r⏳ Tiến độ: {stats['processed']}/{total_pending} | "
                        f"Hữu ích: {stats['useful']} | Loại bỏ: {stats['dropped']} | "
                        f"Lỗi: {stats['errors']} | Tốc độ: {speed:.1f} bài/phút | Keys hoạt động: {active_k}/{key_pool.total_available_keys()}"
                    )
                    sys.stdout.flush()

                # Tự động đồng bộ sang Parquet mỗi 200 bài
                if stats["processed"] % 200 == 0 and stats["processed"] > 0:
                    try:
                        p_df = pd.read_json(OUTPUT_JSONL, lines=True)
                        p_df.to_parquet(OUTPUT_PARQUET, index=False)
                    except Exception:
                        pass

        tasks = [worker(row.to_dict()) for _, row in pending_df.iterrows()]
        await asyncio.gather(*tasks)

    out_file.close()
    update_heartbeat()
    
    # 5. Tạo bản sao Parquet tổng kết
    try:
        processed_data = []
        with open(OUTPUT_JSONL, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    processed_data.append(json.loads(line))
        if processed_data:
            df_out = pd.DataFrame(processed_data)
            df_out.to_parquet(OUTPUT_PARQUET, index=False)
            print(f"\n📦 Đã đồng bộ toàn bộ kết quả sang {OUTPUT_PARQUET} ({len(df_out):,} bản ghi).")
    except Exception as e:
        print(f"\n⚠️ Lỗi khi lưu Parquet: {e}")

    total_time = time.time() - stats["start_time"]
    print("\n" + "=" * 70)
    print(f"🎉 HOÀN THÀNH LÔ XỬ LÝ TRONG {total_time/60:.2f} PHÚT!")
    print(f"   - Tổng số link đã xử lý: {stats['processed']:,}")
    print(f"   - Số tin hữu ích được giữ lại: {stats['useful']:,}")
    print(f"   - Số tin rác / trùng lặp bị loại bỏ: {stats['dropped']:,}")
    print(f"   - Lỗi kết nối / Link hỏng: {stats['errors']:,}")
    print("=" * 70)
    
    return not stop_requested

async def main_loop(limit: Optional[int] = None, concurrency: int = 8, continuous: bool = False):
    while True:
        completed = await run_pipeline(limit=limit, concurrency=concurrency)
        if completed:
            print("\n🎉🎉🎉 TOÀN BỘ DATASET ĐÃ ĐƯỢC XỬ LÝ HOÀN TẤT!")
            break
        
        if not continuous:
            break
        
        print("\n⏳ [CONTINUOUS DAEMON] Các API keys hiện đang cạn kiệt hạn ngạch.")
        print("   Hệ thống tự động nghỉ 10 phút để hạn ngạch phục hồi (theo cơ chế xoay vòng 24h & reset 0:00 UTC)...")
        await asyncio.sleep(600)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Chạy pipeline bóc tách tin tức với Gemini")
    parser.add_argument("--limit", type=int, default=None, help="Giới hạn số lượng bài cần chạy thử (vd: 50, 100)")
    parser.add_argument("--concurrency", type=int, default=8, help="Số tác vụ chạy đồng thời (mặc định: 8)")
    parser.add_argument("--continuous", action="store_true", help="Chạy ngầm liên tục, tự động ngủ chờ hồi phục quota khi hết hạn ngạch")
    args = parser.parse_args()

    asyncio.run(main_loop(limit=args.limit, concurrency=args.concurrency, continuous=args.continuous))
