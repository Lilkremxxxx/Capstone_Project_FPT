#!/usr/bin/env python3
"""
scripts/populate_tnck_content.py
--------------------------------------------------------------------------------
High-Throughput Full-Text Content Populator for data/news_tinnhanhchungkhoan.parquet.

Reads data/news_tinnhanhchungkhoan.parquet, identifies articles missing 'content',
fetches HTML asynchronously via httpx (with gentle concurrency & backoff to prevent 403 WAF blocks),
extracts & cleans body text via trafilatura, and updates data/news_tinnhanhchungkhoan.parquet
with atomic checkpoints every 500 articles.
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

PARQUET_FILE = "data/news_tinnhanhchungkhoan.parquet"
REQUEST_TIMEOUT = 12.0
CHECKPOINT_INTERVAL = 500

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def clean_tnck_news(raw_html: str, url: str) -> Dict[str, Any]:
    if not raw_html:
        return {"status": "error", "message": "Empty HTML"}
    try:
        tree = html.fromstring(raw_html)
    except Exception as e:
        return {"status": "error", "message": f"HTML parse error: {e}"}

    noise_xpaths = [
        '//div[contains(@class, "box-relate")]',
        '//div[contains(@class, "box-author")]',
        '//div[contains(@class, "article__author")]',
        '//div[contains(@class, "article__relate")]',
        '//div[contains(@class, "article__tag")]',
        '//div[contains(@class, "tags")]',
        '//div[contains(@class, "banner")]',
        '//div[contains(@id, "ads")]',
        '//header',
        '//footer',
        '//script',
        '//style',
    ]
    for xp in noise_xpaths:
        for el in tree.xpath(xp):
            try:
                el.getparent().remove(el)
            except Exception:
                pass

    cleaned_html = html.tostring(tree, encoding="unicode")
    raw_text = trafilatura.extract(cleaned_html, output_format="txt", include_comments=False) or ""

    if not raw_text:
        body_els = tree.xpath('//div[contains(@class, "article__body")] | //div[contains(@class, "content")]')
        if body_els:
            raw_text = body_els[0].text_content().strip()

    lines = [l.strip() for l in raw_text.split("\n") if len(l.strip()) > 10]
    clean_text = "\n\n".join(lines)

    return {
        "status": "success" if len(clean_text) > 80 else "error",
        "clean_text": clean_text
    }


async def fetch_article(
    client: httpx.AsyncClient,
    idx: int,
    url: str,
    semaphore: asyncio.Semaphore
) -> Dict[str, Any]:
    async with semaphore:
        await asyncio.sleep(0.04)  # Pacing to protect from WAF
        for attempt in range(2):
            try:
                resp = await client.get(url, timeout=REQUEST_TIMEOUT)
                if resp.status_code == 200:
                    parsed = clean_tnck_news(resp.text, url)
                    return {
                        "index": idx,
                        "status": parsed["status"],
                        "content": parsed.get("clean_text", ""),
                    }
                elif resp.status_code in (403, 429):
                    await asyncio.sleep(1.0)
                    continue
                else:
                    return {
                        "index": idx,
                        "status": "error",
                        "content": "",
                        "error": f"HTTP {resp.status_code}",
                    }
            except Exception as e:
                if attempt == 0:
                    await asyncio.sleep(0.5)
                    continue
                return {
                    "index": idx,
                    "status": "error",
                    "content": "",
                    "error": str(e),
                }
        return {"index": idx, "status": "error", "content": "", "error": "Retries exhausted"}


async def main_async(concurrency: int = 15):
    if not os.path.exists(PARQUET_FILE):
        print(f"❌ Không tìm thấy file {PARQUET_FILE}!")
        return

    df = pd.read_parquet(PARQUET_FILE)
    print(f"📊 Đã nạp {len(df):,} bản ghi từ {PARQUET_FILE}")

    if "content" not in df.columns:
        df["content"] = ""

    pending_mask = df["content"].isna() | (df["content"].astype(str).str.strip() == "")
    pending_indices = df[pending_mask].index.tolist()
    total_pending = len(pending_indices)

    print(f"🎯 Số bài cần lấy nội dung: {total_pending:,} / {len(df):,}")

    if total_pending == 0:
        print("✅ Toàn bộ bài báo đã có content đầy đủ. Không cần tải thêm!")
        return

    semaphore = asyncio.Semaphore(concurrency)
    limits = httpx.Limits(max_keepalive_connections=30, max_connections=concurrency + 5)

    success_count = 0
    fail_count = 0
    processed_count = 0
    t0 = time.time()

    print(f"🚀 Bắt đầu tải nội dung TNCK (Concurrency={concurrency}, Pacing=40ms)...\n")

    async with httpx.AsyncClient(headers=HEADERS, limits=limits, follow_redirects=True) as client:
        batch_size = 60
        for b_start in range(0, total_pending, batch_size):
            b_indices = pending_indices[b_start : b_start + batch_size]
            tasks = [
                fetch_article(client, idx, df.at[idx, "url"], semaphore)
                for idx in b_indices
            ]
            results = await asyncio.gather(*tasks)

            for res in results:
                idx = res["index"]
                if res["status"] == "success" and res["content"]:
                    df.at[idx, "content"] = res["content"]
                    success_count += 1
                else:
                    fail_count += 1
                processed_count += 1

            # Checkpoint every 500 articles or end
            if processed_count % CHECKPOINT_INTERVAL == 0 or processed_count == total_pending:
                elapsed = time.time() - t0
                speed = (processed_count / elapsed) * 60 if elapsed > 0 else 0
                print(
                    f"⏳ [TNCK Content] Tiến độ: {processed_count}/{total_pending} | "
                    f"Thành công: {success_count:,} | Lỗi: {fail_count:,} | Tốc độ: {speed:.1f} bài/phút"
                )
                df.to_parquet(PARQUET_FILE, index=False)
                print(f"   💾 Checkpoint an toàn tại {PARQUET_FILE}")

    print("\n" + "=" * 70)
    print("🎉 HOÀN TẤT TRÍCH XUẤT NỘI DUNG TIN NHANH CHỨNG KHOÁN!")
    print(f"Tổng số bài đã xử lý: {processed_count:,}")
    print(f"Thành công: {success_count:,}")
    print(f"Lỗi / Rỗng: {fail_count:,}")
    print(f"File kết quả: {PARQUET_FILE}")
    print("=" * 70)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=15)
    args = parser.parse_args()
    asyncio.run(main_async(concurrency=args.concurrency))
