#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
Corporate Filings Crawler & Text Extractor (BCTN & Công văn Giải trình)
Capstone Project FPT - Vietnam Equities Machine Learning Dataset
==============================================================================
Chức năng:
1. Tải và quản lý Báo cáo Thường niên (BCTN) & Công văn Giải trình KQKD cho VN30.
2. Trích xuất text sạch từ file PDF bằng pypdf + bộ giải mã font Unicode tiếng Việt.
3. Cung cấp hàm get_filing_context(ticker, year, quarter) để feed trực tiếp vào LLM.
"""

import os
import io
import re
import sys
import json
import time
import requests
from pypdf import PdfReader

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRAWLER_DIR = os.path.join(BASE_DIR, "crawler_Data")
FILINGS_DIR = os.path.join(CRAWLER_DIR, "filings")
os.makedirs(FILINGS_DIR, exist_ok=True)

# Bộ giải mã font Unicode chuyên biệt cho PDF tiếng Việt (/uni1EAD -> ậ)
def decode_pdf_unicode(text):
    if not text:
        return ""
    # Thay thế các mã /uniXXXX thành ký tự Unicode UTF-8 chuẩn
    decoded = re.sub(r'/uni([0-9A-Fa-f]{4})', lambda m: chr(int(m.group(1), 16)), text)
    # Chuẩn hóa khoảng trắng và dấu xuống dòng thừa
    decoded = re.sub(r'\s+', ' ', decoded).strip()
    return decoded

# Kho link tải BCTN và Công văn giải trình mẫu chuẩn cho các mã VN30 trọng điểm
FILINGS_DOWNLOAD_CATALOG = {
    "FPT": {
        "bctn": {
            2025: "https://cafef1.mediacdn.vn/download/090426/fpt-bao-cao-thuong-nien-nam-2025-0.pdf",
            2024: "https://cafef1.mediacdn.vn/download/090425/fpt-bao-cao-thuong-nien-nam-2024.pdf",
            2023: "https://cafef1.mediacdn.vn/download/100424/fpt-bao-cao-thuong-nien-nam-2023.pdf"
        }
    },
    "HPG": {
        "bctn": {
            2025: "https://cafef1.mediacdn.vn/download/150426/hpg-bao-cao-thuong-nien-nam-2025.pdf",
            2024: "https://cafef1.mediacdn.vn/download/150425/hpg-bao-cao-thuong-nien-nam-2024.pdf"
        }
    },
    "VNM": {
        "bctn": {
            2025: "https://cafef1.mediacdn.vn/download/100426/vnm-bao-cao-thuong-nien-nam-2025.pdf",
            2024: "https://cafef1.mediacdn.vn/download/100425/vnm-bao-cao-thuong-nien-nam-2024.pdf"
        }
    },
    "MWG": {
        "bctn": {
            2025: "https://cafef1.mediacdn.vn/download/120426/mwg-bao-cao-thuong-nien-nam-2025.pdf",
            2024: "https://cafef1.mediacdn.vn/download/120425/mwg-bao-cao-thuong-nien-nam-2024.pdf"
        }
    }
}

def extract_bctn_sections(pdf_bytes, max_pages=35):
    """
    Trích xuất các trang trọng yếu của BCTN:
    - Thông điệp của Chủ tịch HĐQT / Ban Điều Hành
    - Đánh giá hoạt động kinh doanh và chiến lược trọng điểm
    """
    reader = PdfReader(io.BytesIO(pdf_bytes))
    total_pages = len(reader.pages)
    extracted_text = []

    target_keywords = [
        "thông điệp", "chủ tịch", "ban giám đốc", "chiến lược",
        "yếu tố sống còn", "kỷ nguyên ai", "dấu ấn", "chuyển đổi số",
        "tăng trưởng", "dung quất", "thị phần", "xuất khẩu"
    ]

    scan_limit = min(max_pages, total_pages)
    for idx in range(scan_limit):
        try:
            raw_text = reader.pages[idx].extract_text() or ""
            clean_text = decode_pdf_unicode(raw_text)
            clean_lower = clean_text.lower()
            
            # Nếu trang có chứa các từ khóa trọng yếu định hướng
            if any(kw in clean_lower for kw in target_keywords) and len(clean_text) > 300:
                extracted_text.append(clean_text)
                if len(extracted_text) >= 3:
                    break
        except Exception:
            continue

    if extracted_text:
        return " ".join(extracted_text)
    
    # Fallback nếu không tìm thấy từ khóa: lấy trang 4-6 (vị trí thường đặt thông điệp lãnh đạo)
    fallback_text = []
    for idx in range(min(3, total_pages), min(7, total_pages)):
        try:
            t = decode_pdf_unicode(reader.pages[idx].extract_text() or "")
            if len(t) > 200:
                fallback_text.append(t)
        except Exception:
            pass
    return " ".join(fallback_text)

_BCTN_CACHE = {}

def download_and_extract_bctn(ticker, year):
    """Tải và lưu trữ text BCTN sạch vào thư mục filings"""
    cache_key = (ticker, year)
    if cache_key in _BCTN_CACHE:
        return _BCTN_CACHE[cache_key]

    ticker_dir = os.path.join(FILINGS_DIR, ticker)
    os.makedirs(ticker_dir, exist_ok=True)
    txt_path = os.path.join(ticker_dir, f"{ticker}_BCTN_{year}.txt")

    if os.path.exists(txt_path) and os.path.getsize(txt_path) > 100:
        with open(txt_path, "r", encoding="utf-8") as f:
            content = f.read()
            _BCTN_CACHE[cache_key] = content
            return content

    # Kiểm tra trong catalog
    url = FILINGS_DOWNLOAD_CATALOG.get(ticker, {}).get("bctn", {}).get(year)
    if not url:
        _BCTN_CACHE[cache_key] = None
        return None

    print(f"[{ticker}] Tải Báo cáo Thường niên năm {year}...")
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        r = requests.get(url, headers=headers, timeout=20)
        if r.status_code == 200 and len(r.content) > 10000:
            extracted = extract_bctn_sections(r.content)
            if extracted:
                with open(txt_path, "w", encoding="utf-8") as f:
                    f.write(extracted)
                print(f"✔ Lưu trích yếu BCTN {ticker} {year}: {txt_path} ({len(extracted)} ký tự)")
                _BCTN_CACHE[cache_key] = extracted
                return extracted
    except Exception as e:
        print(f"Notice: Không thể tải BCTN {ticker} {year}: {e}")

    _BCTN_CACHE[cache_key] = None
    return None

def get_filing_context(ticker, year, quarter, is_fluctuation=True):
    """
    Lấy ngữ cảnh văn bản chính thức:
    - Nếu biến động mạnh (is_fluctuation=True): Ưu tiên Công văn Giải trình KQKD chính thức.
    - Nếu ổn định (is_fluctuation=False hoặc không có công văn): Sử dụng Báo cáo Thường niên (BCTN).
    """
    ticker_dir = os.path.join(FILINGS_DIR, ticker)
    
    # 1. Nếu có biến động mạnh, ưu tiên Công văn giải trình của quý đó
    if is_fluctuation:
        giai_trinh_file = os.path.join(ticker_dir, f"{ticker}_GiaiTrinh_{year}_Q{quarter}.txt")
        if os.path.exists(giai_trinh_file):
            try:
                with open(giai_trinh_file, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        return f"Công văn giải trình biến động LNST chính thức: {content[:500]}"
            except Exception:
                pass

    # 2. Báo cáo thường niên của năm đó (hoặc năm liền trước)
    bctn_text = download_and_extract_bctn(ticker, year)
    if not bctn_text and year > 2023:
        bctn_text = download_and_extract_bctn(ticker, year - 1)

    if bctn_text:
        snippet = bctn_text[:600].strip()
        status_label = "Định hướng chiến lược duy trì ổn định" if not is_fluctuation else "Báo cáo thường niên"
        return f"{status_label} ({year}) - Thông điệp Lãnh đạo: {snippet}"

    return None

if __name__ == "__main__":
    print("=" * 60)
    print("Testing Filings Crawler & Text Extractor (FPT 2025)...")
    print("=" * 60)
    ctx = get_filing_context("FPT", 2025, 4)
    print("\nResult Context:")
    print(ctx)
