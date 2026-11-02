# -*- coding: utf-8 -*-
"""Benchmark full quarter BCTC extraction using Qwen2.5-VL:7B via Ollama.

Usage:
    python test_full_quarter_qwen_vl.py --pdf data/raw/pdf/2024/Q1/HPG/168c6e9c9632f7d8f61ef755fc0ac749e681955c97ba7e506838f1be26d379b6.pdf
"""

import os
import sys
import time
import json
import base64
import argparse
from typing import List, Dict, Any, Tuple, Optional

import fitz  # PyMuPDF
import requests

# Fix Windows console UTF-8 output
sys.stdout.reconfigure(encoding="utf-8")

# Import pipeline validator
sys.path.insert(0, os.path.abspath("."))
try:
    from financial_pipeline.src.pipeline.financial_validator import FinancialCoverageValidator
    from financial_pipeline.src.processing.section_detector import SectionDetector
    VALIDATOR_AVAILABLE = True
except Exception as e:
    VALIDATOR_AVAILABLE = False
    print(f"[!] Warning: Validator modules not loaded ({e})")


import gc

def render_page_b64(doc: fitz.Document, pno_0based: int, dpi: int = 90) -> str:
    page = doc.load_page(pno_0based)
    pix = page.get_pixmap(dpi=dpi)
    b64_str = base64.b64encode(pix.tobytes("jpeg")).decode("utf-8")
    del pix
    del page
    gc.collect()
    return b64_str


def call_qwen25_vl(
    img_b64: str,
    host: str = "http://localhost:11434",
    model: str = "qwen2.5vl:7b",
    timeout: int = 120
) -> Tuple[bool, str, float]:
    endpoint = f"{host.rstrip('/')}/api/generate"
    prompt = "Trích xuất nguyên văn toàn bộ nội dung và bảng biểu trong hình ảnh này thành văn bản Markdown table."
    payload = {
        "model": model,
        "prompt": prompt,
        "images": [img_b64],
        "stream": False,
        "options": {
            "num_predict": 1500,
            "temperature": 0.1
        }
    }
    t0 = time.time()
    try:
        r = requests.post(endpoint, json=payload, timeout=timeout)
        dur = time.time() - t0
        if r.status_code == 200:
            res_text = r.json().get("response", "").strip()
            return True, res_text, dur
        else:
            return False, f"HTTP {r.status_code}", dur
    except Exception as e:
        return False, str(e), time.time() - t0


def run_full_quarter_benchmark(
    pdf_path: str,
    ticker: str = "HPG",
    year: int = 2024,
    quarter: str = "Q1",
    model: str = "qwen2.5vl:7b",
    dpi: int = 100,
    max_pages: Optional[int] = None,
    output_md: str = "quarterly_qwen25_output.md"
):
    print("=" * 70)
    print("🚀 BENCHMARK TOÀN BỘ 1 QUÝ BCTC BẰNG QWEN2.5-VL:7B")
    print("=" * 70)
    print(f"[*] File PDF:     {pdf_path}")
    print(f"[*] Mã CP / Quý:  {ticker} {quarter}/{year}")
    print(f"[*] Vision Model: {model}")
    print(f"[*] Render DPI:   {dpi}")

    if not os.path.exists(pdf_path):
        print(f"[-] Lỗi: Không tìm thấy file {pdf_path}")
        return

    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    pages_to_process = min(total_pages, max_pages) if max_pages else total_pages
    print(f"[*] Tổng số trang trong tài liệu: {total_pages} trang (Tiến hành test: {pages_to_process} trang)")
    print("-" * 70)

    extracted_pages = []
    vlm_pages_count = 0
    native_pages_count = 0
    total_chars = 0
    total_start_time = time.time()

    for idx in range(pages_to_process):
        pno = idx + 1
        page = doc[idx]
        native_text = page.get_text().strip()
        imgs = page.get_images()

        # Hybrid strategy:
        # If native text is rich (>120 chars) and not purely scan cover, use native text (instant 0.01s)
        # If text is empty or sparse (<120 chars) with image -> dispatch to Qwen2.5-VL
        needs_vlm = len(native_text) < 120 or (len(imgs) > 0 and len(native_text) < 150)

        if needs_vlm:
            img_b64 = render_page_b64(doc, idx, dpi=dpi)
            success, text, dur = call_qwen25_vl(img_b64, model=model)
            if success:
                vlm_pages_count += 1
                total_chars += len(text)
                extracted_pages.append({"page": pno, "text": text, "is_vlm": True, "duration": dur})
                print(f"  [Trang {pno:02d}/{pages_to_process}] 🖼️ QWEN-VL: {dur:5.2f}s | {len(text):4d} ký tự | {'Bảng biểu OK' if '|' in text else 'Văn bản'}")
            else:
                print(f"  [Trang {pno:02d}/{pages_to_process}] ❌ Lỗi Qwen-VL: {text}")
                extracted_pages.append({"page": pno, "text": native_text, "is_vlm": False, "duration": dur})
        else:
            native_pages_count += 1
            total_chars += len(native_text)
            extracted_pages.append({"page": pno, "text": native_text, "is_vlm": False, "duration": 0.01})
            print(f"  [Trang {pno:02d}/{pages_to_process}] ⚡ NATIVE:   0.01s | {len(native_text):4d} ký tự")

    total_time = time.time() - total_start_time
    doc.close()

    print("\n" + "=" * 70)
    print("⏱️ TỔNG KẾT THỜI GIAN & HIỆU NĂNG CHO 1 QUÝ")
    print("=" * 70)
    print(f"  - Tổng thời gian hoàn tất:  {total_time:.2f} giây ({total_time / 60:.2f} phút)")
    print(f"  - Số trang đã quét:         {pages_to_process} trang")
    print(f"  - Số trang dùng Qwen2.5-VL: {vlm_pages_count} trang")
    print(f"  - Số trang dùng Native text: {native_pages_count} trang")
    if vlm_pages_count > 0:
        vlm_time = sum(p["duration"] for p in extracted_pages if p["is_vlm"])
        print(f"  - Tốc độ trung bình Qwen-VL: {vlm_time / vlm_pages_count:.2f} giây / trang")
    print(f"  - Tổng số ký tự trích xuất:  {total_chars:,} ký tự")

    # Pipeline Quality Gate evaluation
    if VALIDATOR_AVAILABLE and extracted_pages:
        class DummyPage:
            def __init__(self, pno, text):
                self.page_number = pno
                self.text = text

        full_doc_text = "\n\n".join(p["text"] for p in extracted_pages if p["text"])
        page_objs = [DummyPage(p["page"], p["text"]) for p in extracted_pages]
        
        detector = SectionDetector()
        sections = detector.detect_sections(page_objs)

        print("\n" + "=" * 70)
        print("📊 ĐÁNH GIÁ CHẤT LƯỢNG PIPELINE (FINANCIAL QUALITY GATE)")
        print("=" * 70)
        for sname, stext in sections.items():
            char_str = f"{len(stext):,} ký tự" if stext else "0 ký tự"
            print(f"  - {sname:<25}: {'✅ TÌM THẤY' if stext else '❌ THIẾU'} ({char_str})")

        cov_res = FinancialCoverageValidator.validate(
            ticker=ticker,
            full_text=full_doc_text,
            sections=sections
        )
        print(f"\n  * Loại hình doanh nghiệp: {cov_res.industry_type}")
        print(f"  * Core Coverage Score:   {cov_res.core_coverage_score * 100:.1f}%")
        print(f"  * Total Coverage Score:  {cov_res.total_coverage_score * 100:.1f}%")
        print(f"  * OCR Garbage Ratio:     {cov_res.ocr_garbage_ratio * 100:.2f}%")
        print(f"  * Trạng thái Quality Gate:{'✅ ĐẠT (PASSED)' if cov_res.quality_gate_passed else '❌ TỪ CHỐI (REJECTED)'}")
        if cov_res.failure_reasons:
            print(f"  * Cảnh báo/Lý do:        {'; '.join(cov_res.failure_reasons)}")

    # Save to Markdown
    with open(output_md, "w", encoding="utf-8") as f:
        f.write(f"# Báo cáo trích xuất BCTC {ticker} {quarter}/{year}\n\n")
        f.write(f"- File PDF: `{pdf_path}`\n")
        f.write(f"- Model: `{model}`\n")
        f.write(f"- Tổng thời gian: `{total_time:.2f}s ({total_time / 60:.2f} phút)`\n\n")
        f.write("## Nội dung trích xuất từng trang:\n\n")
        for p in extracted_pages:
            f.write(f"### Trang {p['page']} ({'Qwen-VL' if p['is_vlm'] else 'Native'})\n\n")
            f.write(p["text"] + "\n\n---\n\n")

    print(f"\n[OK] Đã lưu toàn bộ nội dung Markdown ra file: {output_md}")
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark Qwen2.5-VL on full quarter BCTC")
    parser.add_argument("--pdf", type=str, default="data/raw/pdf/2024/Q1/HPG/168c6e9c9632f7d8f61ef755fc0ac749e681955c97ba7e506838f1be26d379b6.pdf")
    parser.add_argument("--ticker", type=str, default="HPG")
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--quarter", type=str, default="Q1")
    parser.add_argument("--model", type=str, default="qwen2.5vl:7b")
    parser.add_argument("--dpi", type=int, default=100)
    parser.add_argument("--max-pages", type=int, default=None)
    parser.add_argument("--output", type=str, default="quarterly_qwen25_output.md")

    args = parser.parse_args()
    run_full_quarter_benchmark(
        pdf_path=args.pdf,
        ticker=args.ticker,
        year=args.year,
        quarter=args.quarter,
        model=args.model,
        dpi=args.dpi,
        max_pages=args.max_pages,
        output_md=args.output
    )
