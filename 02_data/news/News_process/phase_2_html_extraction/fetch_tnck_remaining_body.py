#!/usr/bin/env python3
"""
scripts/fetch_tnck_remaining_body.py
--------------------------------------------------------------------------------
Gentle Full-Body Text Extractor for Remaining TNCK Articles.

Identifies articles in data/news_tinnhanhchungkhoan.parquet that currently only
have Sapo text (content == sapo), fetches the web page gently (concurrency=6, pacing=120ms),
extracts the complete article body via trafilatura + DOM fallbacks,
and updates data/news_tinnhanhchungkhoan.parquet.
--------------------------------------------------------------------------------
"""

import os
import re
import sys
import time
import asyncio
import html as html_lib
from typing import Optional, Dict, Any, List

import httpx
import pandas as pd
from lxml import html
import trafilatura

PARQUET_FILE = "data/news_tinnhanhchungkhoan.parquet"
REQUEST_TIMEOUT = 14.0
CHECKPOINT_INTERVAL = 250

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def extract_full_body(raw_html: str) -> Optional[str]:
    if not raw_html:
        return None
    try:
        tree = html.fromstring(raw_html)
    except Exception:
        return None

    # Strip noisy widgets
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

    if not raw_text or len(raw_text) < 150:
        body_els = tree.xpath('//div[contains(@class, "article__body")] | //div[contains(@class, "content")]')
        if body_els:
            raw_text = body_els[0].text_content().strip()

    raw_text = html_lib.unescape(raw_text)
    lines = [l.strip() for l in raw_text.split("\n") if len(l.strip()) > 10]
    clean_text = "\n\n".join(lines)

    return clean_text if len(clean_text) > 150 else None


async def fetch_item(client: httpx.AsyncClient, idx: int, url: str, sem: asyncio.Semaphore) -> Dict[str, Any]:
    async with sem:
        await asyncio.sleep(0.12)  # Gentle pacing to avoid WAF rate-limiting
        for attempt in range(3):
            try:
                resp = await client.get(url, timeout=REQUEST_TIMEOUT)
                if resp.status_code == 200:
                    body = extract_full_body(resp.text)
                    if body:
                        return {"index": idx, "status": "success", "content": body}
                    else:
                        return {"index": idx, "status": "no_body", "content": None}
                elif resp.status_code in (403, 429):
                    await asyncio.sleep(1.5 * (attempt + 1))
                    continue
                else:
                    return {"index": idx, "status": "http_error", "content": None}
            except Exception:
                if attempt < 2:
                    await asyncio.sleep(1.0)
                    continue
                return {"index": idx, "status": "exception", "content": None}
        return {"index": idx, "status": "retries_exhausted", "content": None}


async def main_async(concurrency: int = 6):
    if not os.path.exists(PARQUET_FILE):
        print(f"❌ File {PARQUET_FILE} không tồn tại!")
        return

    df = pd.read_parquet(PARQUET_FILE)
    print(f"📊 Đã nạp {len(df):,} bản ghi từ {PARQUET_FILE}")

    # Articles where content equals sapo (or is very short <= 400 chars while sapo exists)
    target_mask = (df["content"] == df["sapo"]) | (df["content"].str.len() <= 400)
    target_indices = df[target_mask].index.tolist()
    total_targets = len(target_indices)

    print(f"🎯 Số bài cần lấy full body text: {total_targets:,}")
    if total_targets == 0:
        print("✅ Tất cả bài báo đã có full body!")
        return

    sem = asyncio.Semaphore(concurrency)
    limits = httpx.Limits(max_keepalive_connections=15, max_connections=concurrency + 5)

    success_count = 0
    fail_count = 0
    processed = 0
    t0 = time.time()

    print(f"🚀 Bắt đầu quét vét Full Body (Concurrency={concurrency}, Pacing=120ms)...\n")

    async with httpx.AsyncClient(headers=HEADERS, limits=limits, follow_redirects=True) as client:
        batch_size = 30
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
                    f"⏳ [Full Body TNCK] {processed}/{total_targets} | "
                    f"Nâng cấp thành công: {success_count:,} | Giữ Sapo: {fail_count:,} | Tốc độ: {speed:.1f} bài/phút"
                )
                df.to_parquet(PARQUET_FILE, index=False)

    print("\n" + "=" * 70)
    print("🎉 HOÀN TẤT NÂNG CẤP FULL BODY CHO TIN NHANH CHỨNG KHOÁN!")
    print(f"Tổng số bài đã xử lý: {processed:,}")
    print(f"Đã nâng cấp Full Body thành công: {success_count:,}")
    print(f"Số bài giữ nguyên Sapo (tin vắn ảnh): {fail_count:,}")
    print(f"File lưu trữ: {PARQUET_FILE}")
    print("=" * 70)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=6)
    args = parser.parse_args()
    asyncio.run(main_async(concurrency=args.concurrency))
