#!/usr/bin/env python3
"""
scripts/fetch_vietstock_remaining_content.py
--------------------------------------------------------------------------------
Reliable Full-Text Content Extractor for Remaining Empty Articles in data/news.parquet.

Finds all rows in data/news.parquet where content length < 50 or is empty,
fetches web pages asynchronously via httpx (concurrency=15, pacing=80ms),
extracts full body text via lxml / trafilatura, and checkpoints to data/news.parquet every 500 articles.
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
REQUEST_TIMEOUT = 14.0
CHECKPOINT_INTERVAL = 500

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def clean_vietstock_html(raw_html: str, url: str) -> Optional[str]:
    if not raw_html:
        return None
    try:
        tree = html.fromstring(raw_html)
    except Exception:
        return None

    if "vietstock.vn" in url:
        containers = tree.xpath('//div[contains(@class, "article-content")]')
        if containers:
            content_div = containers[0]
            for bad in content_div.xpath(
                './/script | .//style | .//*[contains(@class, "share")] | '
                './/*[contains(@class, "social")] | .//*[contains(@class, "modal")] | '
                './/*[contains(@class, "popup")] | .//*[contains(@class, "rightdetail")]'
            ):
                try:
                    bad.getparent().remove(bad)
                except Exception:
                    pass

            paragraphs = []
            for p in content_div.xpath('.//p | .//h2 | .//h3 | .//div[contains(@class, "single_post_text")]'):
                t = p.text_content().strip()
                if t and len(t) > 20 and not any(k in t.lower() for k in [
                    "chính sách quyền riêng tư", "quý khách hàng", "vst.init", "hotline: 0908"
                ]):
                    paragraphs.append(t)
            
            clean_text = "\n\n".join(paragraphs) if paragraphs else content_div.text_content().strip()
        else:
            clean_text = trafilatura.extract(raw_html, output_format="txt") or ""
    else:
        # CafeF / generic
        noise_xpaths = [
            '//ul[contains(@class, "tinlienquan")]',
            '//div[contains(@class, "link-content")]',
            '//div[contains(@class, "author")]',
            '//div[contains(@class, "tags")]',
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
        clean_text = trafilatura.extract(cleaned_html, output_format="txt") or ""

    lines = [l.strip() for l in clean_text.split("\n") if len(l.strip()) > 15]
    result = "\n".join(lines)
    return result if len(result) >= 50 else None


async def fetch_item(client: httpx.AsyncClient, idx: int, url: str, sem: asyncio.Semaphore) -> Dict[str, Any]:
    async with sem:
        await asyncio.sleep(0.08)  # Anti-WAF pacing
        for attempt in range(2):
            try:
                resp = await client.get(url, timeout=REQUEST_TIMEOUT)
                if resp.status_code == 200:
                    body = clean_vietstock_html(resp.text, url)
                    if body:
                        return {"index": idx, "status": "success", "content": body}
                    else:
                        return {"index": idx, "status": "no_body", "content": None}
                elif resp.status_code in (404, 410):
                    return {"index": idx, "status": "dead_link", "content": None}
                elif resp.status_code in (403, 429):
                    await asyncio.sleep(1.5 * (attempt + 1))
                    continue
                else:
                    return {"index": idx, "status": f"http_{resp.status_code}", "content": None}
            except Exception:
                if attempt == 0:
                    await asyncio.sleep(0.8)
                    continue
                return {"index": idx, "status": "exception", "content": None}
        return {"index": idx, "status": "retries_exhausted", "content": None}


async def main_async(concurrency: int = 15):
    if not os.path.exists(PARQUET_FILE):
        print(f"❌ File {PARQUET_FILE} không tồn tại!")
        return

    df = pd.read_parquet(PARQUET_FILE)
    print(f"📊 Đã nạp {len(df):,} bản ghi từ {PARQUET_FILE}")

    # Articles where content is missing or very short
    target_mask = df["content"].isna() | (df["content"].str.len() < 50)
    target_indices = df[target_mask].index.tolist()
    total_targets = len(target_indices)

    print(f"🎯 Số bài cần lấy nội dung toàn văn: {total_targets:,}")
    if total_targets == 0:
        print("✅ Tất cả bài báo đã có full content!")
        return

    sem = asyncio.Semaphore(concurrency)
    limits = httpx.Limits(max_keepalive_connections=25, max_connections=concurrency + 5)

    success_count = 0
    fail_count = 0
    processed = 0
    t0 = time.time()

    print(f"🚀 Bắt đầu quét vét Full Content (Concurrency={concurrency}, Pacing=80ms)...\n")

    async with httpx.AsyncClient(headers=HEADERS, limits=limits, follow_redirects=True) as client:
        batch_size = 50
        for b_start in range(0, total_targets, batch_size):
            b_indices = target_indices[b_start : b_start + batch_size]
            tasks = [fetch_item(client, idx, df.at[idx, "url"], sem) for idx in b_indices]
            results = await asyncio.gather(*tasks)

            for res in results:
                idx = res["index"]
                if res["status"] == "success" and res["content"]:
                    df.at[idx, "content"] = res["content"]
                    success_count += 1
                else:
                    fail_count += 1
                processed += 1

            if processed % CHECKPOINT_INTERVAL == 0 or processed == total_targets:
                elapsed = time.time() - t0
                speed = (processed / elapsed) * 60 if elapsed > 0 else 0
                print(
                    f"⏳ [Quét Vét Content] {processed}/{total_targets} | "
                    f"Thành công: {success_count:,} | Link chết/rỗng: {fail_count:,} | Tốc độ: {speed:.1f} bài/phút"
                )
                df.to_parquet(PARQUET_FILE, index=False)

    print("\n" + "=" * 70)
    print("🎉 HOÀN TẤT QUÉT VÉT CONTENT MASTER TABLE!")
    print(f"Tổng số bài đã xử lý: {processed:,}")
    print(f"Tải thành công: {success_count:,}")
    print(f"Link chết / rỗng: {fail_count:,}")
    print(f"File lưu trữ: {PARQUET_FILE}")
    print("=" * 70)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=15)
    args = parser.parse_args()
    asyncio.run(main_async(concurrency=args.concurrency))
