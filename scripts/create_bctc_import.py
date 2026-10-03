# -*- coding: utf-8 -*-
"""
scripts/create_bctc_import.py
Smart Section Slicer: Extracts only critical financial statement pages into *_bctc_import.md.
Preserves *_full_text.md 100% intact without any modification.
Reduces prompt context from ~30k tokens down to ~5k-7k tokens for fast, zero-hardcode LLM extraction.
"""

import os
import sys
import glob
import re
import argparse
import unicodedata
from typing import List, Dict

sys.stdout.reconfigure(encoding='utf-8')

def normalize_line(text: str) -> str:
    return unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8').lower()

def slice_critical_sections(full_text: str) -> str:
    """
    Slices only:
    1. Báo cáo tình hình tài chính / Bảng Cân đối kế toán
    2. Báo cáo Kết quả hoạt động kinh doanh
    3. Báo cáo Lưu chuyển tiền tệ
    4. Công văn Giải trình biến động KQKD (MD&A)
    """
    # Split by pages: "## TRANG XX / YY"
    page_blocks = re.split(r"(?=\n## TRANG \d+)", full_text)
    if len(page_blocks) <= 1:
        page_blocks = full_text.split("\n---")

    selected_pages = []
    
    # Financial statement keywords
    stmt_keywords = [
        "bang can doi ke toan",
        "tinh hinh tai chinh",
        "ket qua hoat dong kinh doanh",
        "luu chuyen tien te",
        "giai trinh bien dong ket qua kinh doanh",
        "giai trinh chenh lech loi nhuan",
        "cong van giai trinh",
        "tong cong tai san",
        "tong tai san co",
        "tong no phai tra va von chu so huu",
        "thu nhap lai thuan",
        "doanh thu thuan"
    ]

    for p in page_blocks:
        norm = normalize_line(p[:1500])
        # Include page if it contains statement headers
        if any(kw in norm for kw in stmt_keywords):
            # Exclude long detailed notes pages if they only mention the phrase in passing
            if "thuyet minh bao cao tai chinh" in norm and not any(h in norm for h in ["bang can doi", "tinh hinh tai chinh", "ket qua hoat dong kinh doanh", "luu chuyen tien te", "giai trinh"]):
                continue
            selected_pages.append(p.strip())

    # Fallback: If no pages matched, take first 10 pages and last 2 pages
    if not selected_pages:
        selected_pages = page_blocks[:10]
        if len(page_blocks) > 10:
            selected_pages.extend(page_blocks[-2:])

    header = "# BẢN TRÍCH LỌC BCTC CỐT LÕI (BCTC_IMPORT.MD)\n"
    header += "> Ghi chú: Bản tài liệu này chắt lọc độc quyền 4 biểu mẫu báo cáo cốt lõi và văn bản MD&A từ full_text.md để phục vụ LLM Semantic Extraction.\n\n"
    
    return header + "\n\n---\n\n".join(selected_pages)

def generate_bctc_import_for_ticker(ticker: str, data_root: str = "BCTC_Theo_Ma/PC_Bang") -> int:
    ticker_dir = os.path.join(data_root, ticker.upper())
    output_dir = os.path.join(ticker_dir, f"{ticker.upper()}_output")
    full_text_dir = os.path.join(output_dir, "full_text")
    import_dir = os.path.join(output_dir, "bctc_import")

    if not os.path.exists(full_text_dir):
        print(f"[!] Không tìm thấy full_text cho {ticker.upper()} tại {full_text_dir}")
        return 0

    os.makedirs(import_dir, exist_ok=True)
    files = glob.glob(os.path.join(full_text_dir, f"{ticker.lower()}_*_full_text.md"))
    print(f"[*] Tìm thấy {len(files)} files full_text cho {ticker.upper()}")

    count = 0
    for fpath in sorted(files):
        fname = os.path.basename(fpath)
        out_name = fname.replace("_full_text.md", "_bctc_import.md")
        out_path = os.path.join(import_dir, out_name)

        with open(fpath, "r", encoding="utf-8") as f:
            full_content = f.read()

        import_content = slice_critical_sections(full_content)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(import_content)

        count += 1
        orig_len = len(full_content)
        new_len = len(import_content)
        reduction = (1 - new_len / orig_len) * 100
        print(f"  [+] Created {out_name}: {orig_len:,} -> {new_len:,} ký tự (Giảm {reduction:.1f}% context)")

    print(f"[SUCCESS] Hoàn thành tạo {count} file bctc_import cho {ticker.upper()}!")
    return count

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create bctc_import.md without touching full_text.md")
    parser.add_argument("--ticker", type=str, required=True, help="Stock ticker (e.g. BID, CTG)")
    parser.add_argument("--data-root", default="BCTC_Theo_Ma/PC_Bang", help="Root data folder")
    args = parser.parse_args()

    generate_bctc_import_for_ticker(args.ticker, args.data_root)
