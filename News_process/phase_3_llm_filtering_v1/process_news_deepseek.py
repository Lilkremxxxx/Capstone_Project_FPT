#!/usr/bin/env python3
"""
scripts/process_news_deepseek.py
--------------------------------------------------------------------------------
Production Pipeline for Financial News Extraction, Semantic Filtering,
Summarization (Qualitative Alpha), and CFA-Style Translation using DeepSeek API.

Designed for Antigravity with:
- Asynchronous high-throughput processing via AsyncOpenAI
- Robust HTML parsing & cleaning for Cafef & Vietstock
- Causal Chain Summarization (70-100 words in Vietnamese + English translation)
- Atomic Checkpoint to data/processed_news.jsonl & periodic sync to Parquet
- Graceful handling for rate limits (429) and balance exhaustion (402/insufficient quota)
--------------------------------------------------------------------------------
"""

import os
import re
import sys
import time
import json
import asyncio
from typing import Optional, List, Dict, Any, Set
from datetime import datetime

import httpx
import pandas as pd
from lxml import html
import trafilatura
from dotenv import load_dotenv
from openai import AsyncOpenAI, APIError, AuthenticationError, BadRequestError

# ==============================================================================
# 1. CONFIGURATION & SCHEMA DEFINITION
# ==============================================================================
load_dotenv()

DEFAULT_INPUT_PARQUET = "data/news_links_antigravity.parquet"
OUTPUT_JSONL = "data/processed_news.jsonl"
OUTPUT_PARQUET = "data/processed_news.parquet"
STATUS_JSON = "data/pipeline_status.json"

MODEL_NAME = "deepseek-chat"
BASE_URL = "https://api.deepseek.com"
REQUEST_TIMEOUT = 25.0

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

SYSTEM_PROMPT = """Bạn là chuyên gia thẩm định dữ liệu tài chính cho mô hình Transformer Đa nhiệm (Multi-Task Multimodal Transformer).
Mô hình ĐÃ CÓ các kênh dữ liệu định lượng riêng biệt: Chuỗi giá OHLCV 30 ngày, Các chỉ số BCTC quý (Doanh thu, LNST, P/E, EPS), Điểm số ESG, và Chuỗi số liệu vĩ mô (DXY, US10Y, Brent Oil, USD/VND).

Nhiệm vụ của bạn là thẩm định bài báo tài chính được cung cấp:

1. QUY TẮC LOẠI BỎ (is_useful = false):
- LOẠI BỎ (category = "TRUNG_LAP_SO_LIEU"):
  + Tin chỉ thuần thuật lại số liệu BCTC/BCTN (doanh thu tăng bao nhiêu %, lãi ròng bao nhiêu tỷ) mà không có phân tích chiến lược hay bối cảnh định tính mới.
  + Tin biến động phiên giao dịch (hôm nay giá cổ phiếu tăng/giảm, khối ngoại bán ròng, nhận định phân tích kỹ thuật đồ thị RSI/MACD).
  + Tin tường thuật thuần túy biến động giá số liệu vĩ mô (giá dầu Brent đêm qua giảm 2%, tỷ giá USD/VND hôm nay tăng 10 đồng, chỉ số DXY lập đỉnh).
- LOẠI BỎ (category = "THU_TUC_PR"):
  + Tin thủ tục hành chính văn bản (thông báo thay đổi mẫu dấu, đổi địa chỉ PGD, thông báo mời họp ĐHĐCĐ, chốt danh sách cổ đông).
  + Tin PR thương hiệu, marketing khuyến mãi (ngày 8/3, ưu đãi mở thẻ), hoạt động xã hội từ thiện hoặc vinh danh nhận giải thưởng (như IR Awards).

2. QUY TẮC GIỮ LẠI (is_useful = true):
Chỉ giữ lại tin tức mang tính ĐỊNH TÍNH ĐỘC NHẤT (Qualitative Alpha) mà bảng số liệu không thể hiện được:
- CHIEN_LUOC_MA: Chiến lược phát triển dài hạn, M&A, thâu tóm, thoái vốn công ty con, tái cấu trúc tập đoàn, mở rộng hệ sinh thái mới.
- NHAN_SU_CAP_CAO: Biến động nhân sự chủ chốt (Chủ tịch, TGĐ, Ban kiểm soát, Kế toán trưởng được bổ nhiệm, từ nhiệm, khởi tố).
- DU_AN_HOP_DONG: Dự án đầu tư mới, trúng các gói thầu lớn, mở rộng nhà máy hoặc quy mô sản xuất.
- CHINH_SACH_VI_MO_NGANH: Chính sách thuế (chống bán phá giá), hạn ngạch, nới room tín dụng, nâng hạng thị trường hoặc cơ chế tác động định tính của biến động vĩ mô (tỷ giá, giá dầu) lên hoạt động cụ thể của doanh nghiệp {TICKER}.
- BIEN_DONG_CO_DONG_LON: Giao dịch cá mập/khối ngoại làm thay đổi cơ cấu sở hữu lớn, đối tác chiến lược tham gia vào doanh nghiệp.
- PHAP_LY_RUI_RO_SU_CO: Thanh tra chuyên ngành, kiện tụng, tranh chấp hợp đồng, sự cố vận hành, tin đồn thị trường và văn bản đính chính.

3. YÊU CẦU TÓM TẮT (Nếu is_useful = true):
- Độ dài chuẩn: 70 – 100 từ tiếng Việt.
- Nội dung gồm đúng 3 ý:
  + Ý 1: Sự kiện cốt lõi (Ai, việc gì, quy mô ra sao).
  + Ý 2: Bối cảnh định tính hoặc nguyên nhân chiến lược thúc đẩy.
  + Ý 3: Tác động kỳ vọng đối với vị thế cạnh tranh, dòng tiền hay rủi ro cổ phiếu.
- summary_en: Dịch sát nghĩa, dùng văn phong tài chính chuẩn quốc tế (CFA style).

BẮT BUỘC TRẢ VỀ JSON THUẦN TÚY với cấu trúc sau:
{{
  "is_useful": true hoặc false,
  "category": "CHIEN_LUOC_MA" | "NHAN_SU_CAP_CAO" | "DU_AN_HOP_DONG" | "CHINH_SACH_VI_MO_NGANH" | "BIEN_DONG_CO_DONG_LON" | "PHAP_LY_RUI_RO_SU_CO" | "TRUNG_LAP_SO_LIEU" | "THU_TUC_PR",
  "rejection_reason": "Lý do ngắn gọn nếu loại bỏ (dưới 15 từ). Nếu is_useful=true thì để chuỗi rỗng",
  "summary_vi": "Tóm tắt 70-100 từ tiếng Việt theo 3 ý. Nếu is_useful=false thì để chuỗi rỗng",
  "summary_en": "Bản dịch tiếng Anh CFA style. Nếu is_useful=false thì để chuỗi rỗng"
}}
"""

def normalize_url(url: str) -> str:
    url = re.sub(r"\s+", "", url)
    if "vietstock.vn" in url and len(url) > 150:
        m = re.search(r"/(\d{4}/\d{2})/.*?(-\d+-\d+\.htm)$", url)
        if m:
            return f"https://vietstock.vn/{m.group(1)}/news{m.group(2)}"
    return url

def clean_vietnamese_news(raw_html: str, url: str, fallback_date: Optional[str] = None) -> Dict[str, Any]:
    if not raw_html:
        return {"status": "error", "message": "Empty HTML"}
    
    try:
        tree = html.fromstring(raw_html)
    except Exception as e:
        return {"status": "error", "message": f"HTML parse error: {e}"}

    date_els = tree.xpath(
        '//meta[@property="article:published_time"]/@content | '
        '//*[@class="pdate"]/@datetime | //*[@class="pdate"]/text() | '
        '//*[@class="date"]/text() | //meta[@name="pubdate"]/@content'
    )
    publish_time = date_els[0].strip() if date_els else fallback_date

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
# 2. ARTICLE PROCESSOR USING DEEPSEEK
# ==============================================================================
async def process_single_article(
    http_client: httpx.AsyncClient,
    openai_client: AsyncOpenAI,
    item: Dict[str, Any]
) -> tuple[Optional[Dict[str, Any]], bool]:
    """
    Returns: (result_dict, is_fatal_balance_error)
    """
    ticker = item["ticker"]
    url = item["url"]
    source = item["source"]
    fallback_date = item.get("publish_time")
    
    # 1. Fetch HTML
    fetch_url = normalize_url(url)
    try:
        resp = await http_client.get(fetch_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return None, False
        html_content = resp.text
    except Exception:
        return None, False

    # 2. Bóc tách & Làm sạch DOM
    extracted = clean_vietnamese_news(html_content, url, fallback_date=fallback_date)
    if extracted["status"] != "success":
        return None, False
    
    clean_text = extracted["clean_text"]
    if len(clean_text) < 50:
        return None, False

    # 3. Thẩm định ngữ nghĩa & Tóm tắt qua DeepSeek
    user_prompt = f"""Đánh giá và tóm tắt bài báo tài chính sau:
Mã cổ phiếu: {ticker}
Nguồn tin: {source}
Tiêu đề: {item.get('title', '')}

Nội dung bài viết:
{clean_text[:4000]}
"""

    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = await openai_client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT.format(TICKER=ticker)},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.1
            )
            raw_content = response.choices[0].message.content
            ai_data = json.loads(raw_content)

            result = {
                "url": url,
                "ticker": ticker,
                "source": source,
                "publish_time": extracted["publish_time"],
                "is_useful": bool(ai_data.get("is_useful", False)),
                "category": ai_data.get("category", "THU_TUC_PR"),
                "rejection_reason": ai_data.get("rejection_reason", ""),
                "summary_vi": ai_data.get("summary_vi", ""),
                "summary_en": ai_data.get("summary_en", ""),
                "word_count_vi": len(ai_data.get("summary_vi", "").split()),
                "word_count_en": len(ai_data.get("summary_en", "").split()),
                "model_used": MODEL_NAME,
                "processed_at": datetime.now().isoformat()
            }
            return result, False

        except APIError as e:
            err_msg = str(e).lower()
            if "insufficient balance" in err_msg or "balance" in err_msg or "402" in err_msg:
                print(f"\n💳 [DEEPSEEK BALANCE EXHAUSTED] Số dư tài khoản DeepSeek đã hết ({e}).")
                return None, True  # Fatal error: Stop pipeline
            if "429" in err_msg or "rate limit" in err_msg:
                await asyncio.sleep(3.0 * (attempt + 1))
                continue
            if attempt == max_retries - 1:
                return None, False
            await asyncio.sleep(2.0)
        except Exception as e:
            if attempt == max_retries - 1:
                return None, False
            await asyncio.sleep(1.5)

    return None, False

# ==============================================================================
# 3. PIPELINE RUNNER & CHECKPOINT MANAGER
# ==============================================================================
async def run_pipeline(input_parquet: str = DEFAULT_INPUT_PARQUET, limit: Optional[int] = None, concurrency: int = 15):
    print("=" * 70)
    print("🚀 KHỞI ĐỘNG PIPELINE XỬ LÝ TIN TỨC TÀI CHÍNH BẰNG DEEPSEEK API")
    print(f"   Model: {MODEL_NAME} | Concurrency: {concurrency}")
    print(f"   Input: {input_parquet}")
    print("=" * 70)

    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raw_keys = os.getenv("DEEPSEEK_API_KEYS", "").split(",")
        if raw_keys and raw_keys[0].strip():
            api_key = raw_keys[0].strip()

    if not api_key:
        print("❌ Lỗi: Không tìm thấy DEEPSEEK_API_KEY trong file .env!")
        return

    openai_client = AsyncOpenAI(api_key=api_key, base_url=BASE_URL)

    # 1. Đọc checkpoint đã chạy trước đó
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
        print(f"💾 Checkpoint: Đã hoàn thành trước đó {len(processed_urls):,} link (tự động bỏ qua).")

    # 2. Đọc file đầu vào
    if not os.path.exists(input_parquet):
        print(f"❌ Lỗi: Không tìm thấy file {input_parquet}!")
        return

    df = pd.read_parquet(input_parquet)
    total_raw = len(df)
    pending_df = df[~df["url"].isin(processed_urls)].copy()

    if limit is not None and limit > 0:
        pending_df = pending_df.head(limit)

    total_pending = len(pending_df)
    print(f"📊 Tập dữ liệu: {total_raw:,} link | Cần xử lý đợt này: {total_pending:,} link.")

    if total_pending == 0:
        print("✅ Tất cả các link trong file đầu vào đã được xử lý hoàn tất!")
        return

    stats = {
        "processed": 0,
        "useful": 0,
        "dropped": 0,
        "errors": 0,
        "start_time": time.time()
    }

    semaphore = asyncio.Semaphore(concurrency)
    out_file = open(OUTPUT_JSONL, "a", encoding="utf-8")

    def update_heartbeat():
        elapsed = time.time() - stats["start_time"]
        speed = (stats["processed"] / elapsed) * 60 if elapsed > 0 else 0
        status_payload = {
            "last_updated": datetime.now().isoformat(),
            "provider": "deepseek",
            "model": MODEL_NAME,
            "completed_so_far": len(processed_urls) + stats["processed"],
            "batch_processed": stats["processed"],
            "batch_target": total_pending,
            "useful_count": stats["useful"],
            "dropped_count": stats["dropped"],
            "error_count": stats["errors"],
            "speed_per_min": round(speed, 2),
            "concurrency": concurrency
        }
        try:
            with open(STATUS_JSON, "w", encoding="utf-8") as sf:
                json.dump(status_payload, sf, ensure_ascii=False, indent=2)
        except Exception:
            pass

    stop_requested = False
    balance_exhausted = False

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, limits=httpx.Limits(max_connections=concurrency * 2), follow_redirects=True) as http_client:
        async def worker(item: Dict[str, Any]):
            nonlocal stop_requested, balance_exhausted
            if stop_requested:
                return

            async with semaphore:
                if stop_requested:
                    return

                res, is_fatal = await process_single_article(http_client, openai_client, item)
                if is_fatal:
                    stop_requested = True
                    balance_exhausted = True
                    return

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

                if stats["processed"] % 10 == 0 or stats["processed"] == total_pending:
                    update_heartbeat()
                    elapsed = time.time() - stats["start_time"]
                    speed = (stats["processed"] / elapsed) * 60 if elapsed > 0 else 0
                    sys.stdout.write(
                        f"\r⏳ [DeepSeek] Tiến độ: {stats['processed']}/{total_pending} | "
                        f"Hữu ích: {stats['useful']} | Loại bỏ: {stats['dropped']} | "
                        f"Lỗi: {stats['errors']} | Tốc độ: {speed:.1f} bài/phút"
                    )
                    sys.stdout.flush()

                # Tự động đồng bộ Parquet mỗi 100 bài
                if stats["processed"] % 100 == 0 and stats["processed"] > 0:
                    try:
                        p_df = pd.read_json(OUTPUT_JSONL, lines=True)
                        p_df.to_parquet(OUTPUT_PARQUET, index=False)
                    except Exception:
                        pass

        tasks = [worker(row.to_dict()) for _, row in pending_df.iterrows()]
        await asyncio.gather(*tasks)

    out_file.close()
    update_heartbeat()

    # Đồng bộ Parquet cuối cùng
    try:
        processed_data = []
        with open(OUTPUT_JSONL, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    processed_data.append(json.loads(line))
        if processed_data:
            df_out = pd.DataFrame(processed_data)
            df_out.to_parquet(OUTPUT_PARQUET, index=False)
            print(f"\n📦 Đã đồng bộ an toàn {len(df_out):,} bản ghi sang {OUTPUT_PARQUET}.")
    except Exception as e:
        print(f"\n⚠️ Lỗi lưu Parquet: {e}")

    total_time = time.time() - stats["start_time"]
    print("\n" + "=" * 70)
    if balance_exhausted:
        print("🛑 DỪNG PIPELINE: SỐ DƯ TÀI KHOẢN DEEPSEEK ĐÃ HẾT. ĐÃ LƯU AN TOÀN TOÀN BỘ DỮ LIỆU ĐÃ CÀO.")
    else:
        print(f"🎉 HOÀN THÀNH XỬ LÝ TRONG {total_time/60:.2f} PHÚT!")
    print(f"   - Đã xử lý đợt này: {stats['processed']:,} bài")
    print(f"   - Tin hữu ích: {stats['useful']:,}")
    print(f"   - Tin loại bỏ: {stats['dropped']:,}")
    print(f"   - Lỗi: {stats['errors']:,}")
    print("=" * 70)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Chạy pipeline bóc tách tin tức với DeepSeek")
    parser.add_argument("--input", type=str, default=DEFAULT_INPUT_PARQUET, help="Đường dẫn file parquet đầu vào")
    parser.add_argument("--limit", type=int, default=None, help="Giới hạn số lượng bài cần xử lý")
    parser.add_argument("--concurrency", type=int, default=15, help="Số luồng bất đồng bộ (mặc định: 15)")
    args = parser.parse_args()

    asyncio.run(run_pipeline(input_parquet=args.input, limit=args.limit, concurrency=args.concurrency))
