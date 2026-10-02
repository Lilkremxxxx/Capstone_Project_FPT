#!/usr/bin/env python3
"""
scripts/populate_news_content.py
--------------------------------------------------------------------------------
High-Throughput Full-Text Content Populator for data/news.parquet.

Reads data/news.parquet, identifies rows missing 'content', fetches raw HTML,
cleans DOM noise (ads, menus, scripts, related news), and updates 'content' directly.

Checkpoints to data/news.parquet every 500 articles to ensure zero data loss.
--------------------------------------------------------------------------------
"""

import os
import re
import sys
import time
import asyncio
from typing import Optional, Dict, Any, List

import httpx
import pandas as pd
from lxml import html
import trafilatura

PARQUET_FILE = "data/news.parquet"
REQUEST_TIMEOUT = 12.0
CHECKPOINT_INTERVAL = 500

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

def normalize_url(url: str) -> str:
    url = re.sub(r"\s+", "", str(url))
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

async def run_populator(concurrency: int = 50, limit: Optional[int] = None):
    print("=" * 70)
    print("🚀 TIẾN TRÌNH LẤP ĐẦY CỘT CONTENT CHO DATA/NEWS.PARQUET")
    print(f"   Concurrency: {concurrency}")
    print("=" * 70)

    if not os.path.exists(PARQUET_FILE):
        print(f"❌ Không tìm thấy file {PARQUET_FILE}!")
        return

    df = pd.read_parquet(PARQUET_FILE)
    total_all = len(df)
    
    # Tìm các bài chưa có content
    missing_mask = df["content"].isna() | (df["content"] == "")
    pending_indices = df[missing_mask].index.tolist()

    if limit is not None and limit > 0:
        pending_indices = pending_indices[:limit]

    total_pending = len(pending_indices)
    print(f"📊 Tổng số bài trong master table: {total_all:,}")
    print(f"   - Đã có content: {total_all - len(df[missing_mask]):,}")
    print(f"   - Cần tải content đợt này: {total_pending:,}")

    if total_pending == 0:
        print("✅ Tất cả các bài báo đã có đầy đủ content!")
        return

    semaphore = asyncio.Semaphore(concurrency)
    stats = {"processed": 0, "success": 0, "empty_or_error": 0, "start_time": time.time()}
    lock = asyncio.Lock()
    updates = {}  # index -> (content, status, publish_time)

    def save_checkpoint():
        if not updates:
            return
        print(f"\n💾 Đang lưu checkpoint {len(updates):,} bài vào {PARQUET_FILE}...")
        for idx, (cnt, st, pt) in updates.items():
            df.loc[idx, "content"] = cnt
            if st:
                df.loc[idx, "status"] = st
            if pt and pd.isna(df.loc[idx, "publish_time"]):
                df.loc[idx, "publish_time"] = pt
        df.to_parquet(PARQUET_FILE, index=False)
        updates.clear()
        print("   ✅ Đã lưu checkpoint an toàn.")

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, limits=httpx.Limits(max_connections=concurrency * 2), follow_redirects=True) as client:
        async def fetch_worker(idx: int):
            row = df.loc[idx]
            url = row["url"]
            fetch_url = normalize_url(url)
            content = ""
            status = None
            pub_time = None

            async with semaphore:
                try:
                    resp = await client.get(fetch_url, headers=HEADERS)
                    if resp.status_code == 200:
                        ext = clean_vietnamese_news(resp.text, url, fallback_date=row.get("publish_time"))
                        if ext.get("status") == "success":
                            txt = ext.get("clean_text", "")
                            if len(txt) >= 50:
                                content = txt
                                pub_time = ext.get("publish_time")
                            else:
                                status = "invalid_link"  # PDF link / empty page
                    elif resp.status_code in [404, 410]:
                        status = "invalid_link"
                except Exception:
                    pass

                async with lock:
                    stats["processed"] += 1
                    if content:
                        stats["success"] += 1
                    else:
                        stats["empty_or_error"] += 1

                    updates[idx] = (content, status, pub_time)

                    if stats["processed"] % 50 == 0 or stats["processed"] == total_pending:
                        elapsed = time.time() - stats["start_time"]
                        spd = (stats["processed"] / elapsed) * 60 if elapsed > 0 else 0
                        sys.stdout.write(
                            f"\r⏳ [Tải Content] Tiến độ: {stats['processed']}/{total_pending} | "
                            f"Thành công: {stats['success']:,} | Link rỗng/lỗi: {stats['empty_or_error']:,} | "
                            f"Tốc độ: {spd:.1f} bài/phút"
                        )
                        sys.stdout.flush()

                    if len(updates) >= CHECKPOINT_INTERVAL:
                        save_checkpoint()

        tasks = [fetch_worker(idx) for idx in pending_indices]
        await asyncio.gather(*tasks)

    # Lưu lần cuối
    save_checkpoint()

    total_time = time.time() - stats["start_time"]
    print("\n" + "=" * 70)
    print(f"🎉 HOÀN THÀNH LẤP ĐẦY CONTENT TRONG {total_time/60:.2f} PHÚT!")
    print(f"   - Đã xử lý: {stats['processed']:,} bài")
    print(f"   - Tải thành công nội dung: {stats['success']:,} bài")
    print(f"   - Link rỗng/chết: {stats['empty_or_error']:,} bài")
    print("=" * 70)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=50, help="Số luồng tải song song (mặc định: 50)")
    parser.add_argument("--limit", type=int, default=None, help="Giới hạn số bài test")
    args = parser.parse_args()

    asyncio.run(run_populator(concurrency=args.concurrency, limit=args.limit))
