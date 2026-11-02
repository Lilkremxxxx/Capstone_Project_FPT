#!/usr/bin/env python3
"""
scripts/prefetch_news_content.py
--------------------------------------------------------------------------------
High-Speed Pre-Fetcher & DOM Cleaner for News Articles.

Fetches raw HTML and extracts clean text (removing ads/noise/menus) into a single
ready-to-summarize dataset with a 'content' column.

This frees LLM agents (like OpenCode/Nemotron) from dealing with network requests,
400/404 errors, and complex HTML parsing—allowing them to focus 100% on summarization!
--------------------------------------------------------------------------------
"""

import os
import re
import sys
import time
import asyncio
from typing import Optional, List, Dict, Any

import httpx
import pandas as pd
from lxml import html
import trafilatura

DEFAULT_INPUT = "data/news_links_opencode.parquet"
DEFAULT_OUTPUT = "data/news_ready_opencode.parquet"

REQUEST_TIMEOUT = 12.0
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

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

async def prefetch_dataset(input_path: str, output_path: str, limit: Optional[int] = None, concurrency: int = 35):
    print("=" * 70)
    print("🚀 BẮT ĐẦU CÀO VÀ BÓC TÁCH NỘI DUNG SẴN CHO OPENCODE")
    print(f"   Input: {input_path}")
    print(f"   Output: {output_path}")
    print(f"   Concurrency: {concurrency}")
    print("=" * 70)

    if not os.path.exists(input_path):
        print(f"❌ Không tìm thấy {input_path}")
        return

    df = pd.read_parquet(input_path)
    if limit:
        df = df.head(limit)

    total = len(df)
    print(f"📊 Tổng số link cần tải nội dung: {total:,}")

    results = []
    semaphore = asyncio.Semaphore(concurrency)
    t0 = time.time()
    processed = 0

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, limits=httpx.Limits(max_connections=concurrency * 2), follow_redirects=True) as client:
        async def fetch_item(row: Dict[str, Any]):
            nonlocal processed
            async with semaphore:
                url = row["url"]
                fetch_url = normalize_url(url)
                content = ""
                pub_time = row.get("publish_time")
                try:
                    resp = await client.get(fetch_url, headers=HEADERS)
                    if resp.status_code == 200:
                        ext = clean_vietnamese_news(resp.text, url, fallback_date=pub_time)
                        if ext.get("status") == "success":
                            txt = ext.get("clean_text", "")
                            if len(txt) >= 50:
                                content = txt
                                pub_time = ext.get("publish_time") or pub_time
                except Exception:
                    pass

                processed += 1
                if content:
                    row_copy = dict(row)
                    row_copy["content"] = content
                    row_copy["publish_time"] = pub_time
                    results.append(row_copy)

                if processed % 100 == 0 or processed == total:
                    elapsed = time.time() - t0
                    spd = (processed / elapsed) * 60 if elapsed > 0 else 0
                    sys.stdout.write(
                        f"\r⏳ Tiến độ: {processed}/{total} | Tải thành công: {len(results)} | Tốc độ: {spd:.1f} bài/phút"
                    )
                    sys.stdout.flush()

        tasks = [fetch_item(row.to_dict()) for _, row in df.iterrows()]
        await asyncio.gather(*tasks)

    print(f"\n\n💾 Đang lưu {len(results):,} bài có nội dung đầy đủ sang {output_path}...")
    out_df = pd.DataFrame(results)
    out_df.to_parquet(output_path, index=False)
    
    elapsed = time.time() - t0
    print("=" * 70)
    print(f"🎉 HOÀN TẤT TRONG {elapsed/60:.2f} PHÚT!")
    print(f"   - File kết quả sẵn sàng: {output_path}")
    print(f"   - Số bài hợp lệ (có nội dung text đầy đủ): {len(out_df):,}")
    print(f"   - Các bài link hỏng/rỗng đã được tự động loại bỏ.")
    print("=" * 70)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=DEFAULT_INPUT)
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--concurrency", type=int, default=35)
    args = parser.parse_args()

    asyncio.run(prefetch_dataset(args.input, args.output, limit=args.limit, concurrency=args.concurrency))
