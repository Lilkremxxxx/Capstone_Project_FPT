# -*- coding: utf-8 -*-
"""Test script for evaluating Qwen-VL (qwen3-vl:8b via Ollama) on Vietnamese BCTC PDFs.

Usage:
    python test_qwen_vl_pdf.py --pdf data/raw/pdf/2020/Q1/MBB/047eb40f1e948ba3d3a3b0b10ae7fa91ff47cbc5ff147ca65e4d137043455ee1.pdf --pages 6
"""

import os
import sys
import time
import json
import base64
import argparse
from typing import List, Dict, Any, Optional

import fitz  # PyMuPDF
import requests

# Fix Windows console UTF-8 output
sys.stdout.reconfigure(encoding="utf-8")

def render_page_to_b64(doc: fitz.Document, page_num_1based: int, dpi: int = 100) -> str:
    page = doc[page_num_1based - 1]
    pix = page.get_pixmap(dpi=dpi)
    return base64.b64encode(pix.tobytes("jpeg")).decode("utf-8")

def call_qwen_vl(img_b64: str, host: str = "http://localhost:11434", model: str = "qwen3-vl:8b") -> Dict[str, Any]:
    endpoint = f"{host.rstrip('/')}/api/generate"
    prompt = "Trích xuất nguyên văn toàn bộ tiêu đề và bảng biểu trong hình ảnh này thành Markdown table."
    payload = {
        "model": model,
        "prompt": prompt,
        "images": [img_b64],
        "stream": True,
        "options": {
            "num_predict": 1500,
            "temperature": 0.1
        }
    }

    t0 = time.time()
    try:
        r = requests.post(endpoint, json=payload, stream=True, timeout=120)
        thinking_text = []
        response_text = []

        print("[*] Đang nhận phản hồi từ model:")
        for line in r.iter_lines():
            if not line:
                continue
            chunk = json.loads(line.decode("utf-8"))
            th = chunk.get("thinking", "")
            resp = chunk.get("response", "")
            if th:
                thinking_text.append(th)
            if resp:
                response_text.append(resp)
                print(resp, end="", flush=True)

        print()
        duration = time.time() - t0
        res_str = "".join(response_text).strip()
        th_str = "".join(thinking_text).strip()

        # Fallback if reasoning consumed tokens
        final_str = res_str
        if not final_str and th_str:
            print("[!] Model xuất kết quả trong trace suy luận, tiến hành lọc bảng...")
            lines = [l for l in th_str.split("\n") if "|" in l or "BÁO CÁO" in l.upper() or "KẾT QUẢ" in l.upper()]
            final_str = "\n".join(lines) if lines else th_str

        return {
            "success": True,
            "duration": duration,
            "text": final_str,
            "thinking": th_str,
            "response": res_str
        }
    except Exception as e:
        return {
            "success": False,
            "duration": time.time() - t0,
            "error": str(e),
            "text": ""
        }

def main():
    parser = argparse.ArgumentParser(description="Test Qwen-VL on BCTC PDF")
    parser.add_argument("--pdf", type=str, default="data/raw/pdf/2020/Q1/MBB/047eb40f1e948ba3d3a3b0b10ae7fa91ff47cbc5ff147ca65e4d137043455ee1.pdf")
    parser.add_argument("--pages", type=str, default="6")
    parser.add_argument("--dpi", type=int, default=100)
    parser.add_argument("--model", type=str, default="qwen3-vl:8b")
    args = parser.parse_args()

    print("=" * 65)
    print("🚀 KIỂM THỬ TRÍCH XUẤT BCTC BẰNG QWEN-VL (OLLAMA)")
    print("=" * 65)
    print(f"File PDF: {args.pdf}")
    print(f"Model:    {args.model}")
    print(f"Trang:    {args.pages}")

    if not os.path.exists(args.pdf):
        print(f"[-] File không tồn tại: {args.pdf}")
        return

    doc = fitz.open(args.pdf)
    pages = [int(p.strip()) for p in args.pages.split(",") if p.strip().isdigit()]

    for p in pages:
        print(f"\n>>> Đang xử lý Trang {p} (DPI {args.dpi})...")
        native = doc[p - 1].get_text()
        print(f"    [Native Text] Độ dài: {len(native)} ký tự")
        
        img_b64 = render_page_to_b64(doc, p, dpi=args.dpi)
        res = call_qwen_vl(img_b64, model=args.model)

        if res["success"]:
            print(f"\n[+] Thành công! Thời gian xử lý: {res['duration']:.2f}s")
            print(f"[+] Số ký tự trích xuất: {len(res['text'])}")
            print("-" * 50)
            print(res["text"][:1500])
            print("-" * 50)
            
            with open("test_qwen_vl_output.md", "w", encoding="utf-8") as f:
                f.write(f"# Kết quả trích xuất Trang {p} ({args.pdf})\n\n")
                f.write(f"Thời gian: {res['duration']:.2f}s\n\n")
                f.write("## Văn bản trích xuất:\n\n")
                f.write(res["text"])
            print("[OK] Đã lưu kết quả ra test_qwen_vl_output.md")
        else:
            print(f"[-] Thất bại: {res.get('error')}")

if __name__ == "__main__":
    main()
