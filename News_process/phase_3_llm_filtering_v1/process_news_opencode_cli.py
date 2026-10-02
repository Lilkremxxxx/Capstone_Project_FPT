#!/usr/bin/env python3
"""
scripts/process_news_opencode_cli.py
--------------------------------------------------------------------------------
100% FREE Financial News Processing Engine using OpenCode's Internal Nemotron 3 Ultra.

Features:
- Calls OpenCode directly via CLI (opencode run -m opencode/nemotron-3-ultra-free)
- ZERO external API keys needed (NO DeepSeek, NO Gemini, NO OpenAI required!)
- Completely free of charge
- Reads:  data/news_links_opencode.parquet
- Writes: data/processed_news_opencode.jsonl & data/processed_news_opencode.parquet
- Automatically skips already processed articles (resumable)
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

OPENCODE_BIN = "/home/zafkiel/.nvm/versions/node/v24.18.0/lib/node_modules/opencode-ai/bin/opencode.exe"
MODEL_ID = "opencode/nemotron-3-ultra-free"

DEFAULT_INPUT_PARQUET = "data/news_links_opencode.parquet"
OUTPUT_JSONL = "data/processed_news_opencode.jsonl"
OUTPUT_PARQUET = "data/processed_news_opencode.parquet"

REQUEST_TIMEOUT = 25.0
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

SYSTEM_INSTRUCTION = """Bạn là chuyên gia thẩm định dữ liệu tài chính cho mô hình Transformer Đa nhiệm.
Nhiệm vụ: Thẩm định bài báo tài chính tiếng Việt và trả về duy nhất định dạng JSON thuần túy (không markdown, không giải thích ngoài JSON).

1. LOẠI BỎ (is_useful = false):
- category = "TRUNG_LAP_SO_LIEU": Thuần thuật lại số liệu BCTC quý, biến động giá phiên, giá dầu/tỷ giá hàng ngày.
- category = "THU_TUC_PR": Thay đổi mẫu dấu, đổi địa chỉ PGD chi nhánh, thông báo họp ĐHĐCĐ, PR khuyến mãi, giải thưởng.

2. GIỮ LẠI (is_useful = true):
- CHIEN_LUOC_MA: Chiến lược phát triển dài hạn, M&A, thâu tóm, thoái vốn, tái cấu trúc tập đoàn.
- NHAN_SU_CAP_CAO: Bổ nhiệm/từ nhiệm Chủ tịch, TGĐ, Ban kiểm soát, Kế toán trưởng.
- DU_AN_HOP_DONG: Dự án mới, trúng thầu lớn, mở rộng quy mô.
- CHINH_SACH_VI_MO_NGANH: Chính sách thuế, hạn ngạch, nới room tín dụng tác động định tính đến {TICKER}.
- BIEN_DONG_CO_DONG_LON: Giao dịch cá mập/khối ngoại làm thay đổi cơ cấu sở hữu lớn.
- PHAP_LY_RUI_RO_SU_CO: Thanh tra, kiện tụng, rủi ro pháp lý, đính chính tin đồn.

3. TÓM TẮT:
- summary_vi: 70-100 từ tiếng Việt gồm 3 ý: [Sự kiện] -> [Nguyên nhân định tính] -> [Tác động kỳ vọng]. Để trống nếu is_useful=false.
- summary_en: Bản dịch tiếng Anh CFA style tương ứng. Để trống nếu is_useful=false.

JSON FORMAT BẮT BUỘC:
{{
  "is_useful": true hoặc false,
  "category": "CHIEN_LUOC_MA" | "NHAN_SU_CAP_CAO" | "DU_AN_HOP_DONG" | "CHINH_SACH_VI_MO_NGANH" | "BIEN_DONG_CO_DONG_LON" | "PHAP_LY_RUI_RO_SU_CO" | "TRUNG_LAP_SO_LIEU" | "THU_TUC_PR",
  "rejection_reason": "Lý do ngắn gọn nếu loại bỏ",
  "summary_vi": "Tóm tắt tiếng Việt 3 ý",
  "summary_en": "CFA English translation"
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

async def call_nemotron(prompt: str) -> Optional[Dict[str, Any]]:
    """Gọi trực tiếp OpenCode CLI để dùng model Nemotron 3 Ultra miễn phí."""
    cmd = [
        OPENCODE_BIN,
        "run",
        "-m", MODEL_ID,
        prompt
    ]
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=45.0)
        output = stdout.decode("utf-8", errors="ignore")
        
        # Trích xuất JSON bằng regex
        m = re.search(r"\{[\s\S]*\}", output)
        if m:
            json_str = m.group(0)
            return json.loads(json_str)
    except Exception:
        pass
    return None

async def process_single_article(
    http_client: httpx.AsyncClient,
    item: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    ticker = item["ticker"]
    url = item["url"]
    source = item["source"]
    fallback_date = item.get("publish_time")
    
    fetch_url = normalize_url(url)
    try:
        resp = await http_client.get(fetch_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return None
        html_content = resp.text
    except Exception:
        return None

    extracted = clean_vietnamese_news(html_content, url, fallback_date=fallback_date)
    if extracted["status"] != "success":
        return None
    
    clean_text = extracted["clean_text"]
    if len(clean_text) < 50:
        return None

    prompt = f"""{SYSTEM_INSTRUCTION.format(TICKER=ticker)}

ĐÁNH GIÁ BÀI BÁO:
Mã cổ phiếu: {ticker}
Nguồn tin: {source}
Tiêu đề: {item.get('title', '')}

Nội dung bài viết:
{clean_text[:3500]}
"""

    ai_data = await call_nemotron(prompt)
    if not ai_data:
        return None

    return {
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
        "model_used": "nemotron-3-ultra-free",
        "processed_at": datetime.now().isoformat()
    }

async def run_pipeline(limit: Optional[int] = None, concurrency: int = 4):
    print("=" * 70)
    print("🚀 OPENCODE NEMOTRON 3 ULTRA PIPELINE (100% FREE)")
    print(f"   Model: {MODEL_ID} | Concurrency: {concurrency}")
    print(f"   Input: {DEFAULT_INPUT_PARQUET}")
    print("=" * 70)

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

    if not os.path.exists(DEFAULT_INPUT_PARQUET):
        print(f"❌ Lỗi: Không tìm thấy file {DEFAULT_INPUT_PARQUET}!")
        return

    df = pd.read_parquet(DEFAULT_INPUT_PARQUET)
    pending_df = df[~df["url"].isin(processed_urls)].copy()

    if limit is not None and limit > 0:
        pending_df = pending_df.head(limit)

    total_pending = len(pending_df)
    print(f"📊 Cần xử lý đợt này: {total_pending:,} link.")
    if total_pending == 0:
        print("✅ Tất cả các link đã hoàn thành!")
        return

    stats = {"processed": 0, "useful": 0, "dropped": 0, "errors": 0, "start_time": time.time()}
    semaphore = asyncio.Semaphore(concurrency)
    out_file = open(OUTPUT_JSONL, "a", encoding="utf-8")

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, limits=httpx.Limits(max_connections=concurrency * 2), follow_redirects=True) as http_client:
        async def worker(item: Dict[str, Any]):
            async with semaphore:
                res = await process_single_article(http_client, item)
                if res is not None:
                    stats["processed"] += 1
                    out_file.write(json.dumps(res, ensure_ascii=False) + "\n")
                    out_file.flush()
                    if res["is_useful"]:
                        stats["useful"] += 1
                    else:
                        stats["dropped"] += 1
                else:
                    stats["errors"] += 1

                total = stats["processed"] + stats["errors"]
                if total % 5 == 0 or total == total_pending:
                    elapsed = time.time() - stats["start_time"]
                    speed = (stats["processed"] / elapsed) * 60 if elapsed > 0 else 0
                    sys.stdout.write(
                        f"\r⏳ [Nemotron Free] Đã duyệt: {total}/{total_pending} | "
                        f"Thành công: {stats['processed']} (Hữu ích: {stats['useful']}, Bỏ: {stats['dropped']}) | "
                        f"Lỗi: {stats['errors']} | Tốc độ: {speed:.1f} bài/phút"
                    )
                    sys.stdout.flush()

                if stats["processed"] % 50 == 0 and stats["processed"] > 0:
                    try:
                        p_df = pd.read_json(OUTPUT_JSONL, lines=True)
                        p_df.to_parquet(OUTPUT_PARQUET, index=False)
                    except Exception:
                        pass

        tasks = [worker(row.to_dict()) for _, row in pending_df.iterrows()]
        await asyncio.gather(*tasks)

    out_file.close()

    try:
        p_df = pd.read_json(OUTPUT_JSONL, lines=True)
        p_df.to_parquet(OUTPUT_PARQUET, index=False)
        print(f"\n📦 Đã đồng bộ an toàn {len(p_df):,} bản ghi sang {OUTPUT_PARQUET}.")
    except Exception as e:
        print(f"\n⚠️ Lỗi lưu Parquet: {e}")

    total_time = time.time() - stats["start_time"]
    print("\n" + "=" * 70)
    print(f"🎉 HOÀN THÀNH XỬ LÝ TRONG {total_time/60:.2f} PHÚT!")
    print(f"   - Đã xử lý thành công: {stats['processed']:,} bài")
    print(f"   - Tin hữu ích: {stats['useful']:,}")
    print(f"   - Tin loại bỏ: {stats['dropped']:,}")
    print(f"   - Lỗi: {stats['errors']:,}")
    print("=" * 70)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Chạy xử lý tin tức với Nemotron 3 Ultra miễn phí")
    parser.add_argument("--limit", type=int, default=None, help="Giới hạn số bài test")
    parser.add_argument("--concurrency", type=int, default=4, help="Số luồng song song (khuyên dùng 3-5)")
    args = parser.parse_args()

    asyncio.run(run_pipeline(limit=args.limit, concurrency=args.concurrency))
