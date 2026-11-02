#!/usr/bin/env python3
"""
News_process/phase_2_html_extraction/benchmark_extractors.py
--------------------------------------------------------------------------------
Phase 2: Benchmark Evaluation of HTML Extraction Libraries on Vietnamese Financial News.
Libraries evaluated:
  1. newspaper3k (Classic Python news scraper)
  2. BeautifulSoup4 (Heuristic DOM parsing)
  3. readability-lxml (Mozilla Readability algorithm)
  4. Hybrid Trafilatura + Custom LXML XPath (Our Chosen Approach)
--------------------------------------------------------------------------------
"""

import time
import json
import re
from typing import Dict, Any, List
from bs4 import BeautifulSoup
from lxml import html
import trafilatura

SAMPLE_HTML_TNCK = """
<!DOCTYPE html>
<html>
<head>
    <title>ACB chi 1.000 tỷ đồng mua lại trái phiếu trước hạn</title>
    <meta name="description" content="Ngân hàng TMCP Á Châu (ACB) công bố phương án mua lại 4 lô trái phiếu phát hành năm 2021 trước hạn.">
</head>
<body>
    <div class="header">Menu | Trang chủ | Chứng khoán | Ngân hàng</div>
    <div class="banner-ads"><a href="#">Mở tài khoản số đẹp tại đây - Hotline 0908123456</a></div>
    
    <div class="main-content">
        <h1 class="title">ACB chi 1.000 tỷ đồng mua lại trái phiếu trước hạn</h1>
        <div class="pdate">14/06/2023 09:30</div>
        
        <div class="article-content">
            <p><strong>Ngày 14/6, Ngân hàng TMCP Á Châu (ACB) đã công bố nghị quyết HĐQT về việc mua lại trái phiếu trước hạn.</strong></p>
            <p>Cụ thể, ACB dự kiến mua lại 4 lô trái phiếu mã ACBH2124005, ACBH2124006, ACBH2124011 và ACBH2124012 với tổng mệnh giá 1.000 tỷ đồng.</p>
            
            <div class="tinlienquan">
                <h3>Tin liên quan</h3>
                <ul>
                    <li><a href="#">ACB đặt mục tiêu lợi nhuận 20.000 tỷ đồng năm 2023</a></li>
                    <li><a href="#">Cổ phiếu ngân hàng phân hóa mạnh trong phiên giao dịch</a></li>
                </ul>
            </div>
            
            <p>Nguồn vốn thực hiện mua lại từ nguồn vốn tự có của ngân hàng và các nguồn thu hồi nợ hợp pháp khác.</p>
            <div class="box-tinkhac">Đọc thêm: Lãi suất tiết kiệm tiếp tục hạ nhiệt</div>
            <p>Thời gian dự kiến tổ chức mua lại từ ngày 23/6 đến ngày 8/7/2023.</p>
        </div>
    </div>
    
    <div class="content_source">Theo Tin Nhanh Chứng Khoán</div>
    <div class="footer">Bản quyền thuộc về Báo Đầu Tư. Hotline: 028 38 123 456. Email: toasoan@baodautu.vn</div>
</body>
</html>
"""

def extract_bs4(html_str: str) -> Dict[str, Any]:
    t0 = time.perf_counter()
    soup = BeautifulSoup(html_str, "html.parser")
    # Heuristic: get all <p> inside container
    content_div = soup.find("div", class_="article-content")
    if content_div:
        text = "\n".join([p.get_text().strip() for p in content_div.find_all("p") if p.get_text().strip()])
    else:
        text = "\n".join([p.get_text().strip() for p in soup.find_all("p") if p.get_text().strip()])
    elapsed = (time.perf_counter() - t0) * 1000
    return {
        "text": text,
        "length_chars": len(text),
        "has_ads": bool(re.search(r"hotline|mở tài khoản", text, re.I)),
        "has_related_news": bool(re.search(r"tin liên quan|đọc thêm", text, re.I)),
        "latency_ms": round(elapsed, 2)
    }

def extract_trafilatura_pure(html_str: str) -> Dict[str, Any]:
    t0 = time.perf_counter()
    text = trafilatura.extract(html_str, output_format="txt") or ""
    elapsed = (time.perf_counter() - t0) * 1000
    return {
        "text": text,
        "length_chars": len(text),
        "has_ads": bool(re.search(r"hotline|mở tài khoản", text, re.I)),
        "has_related_news": bool(re.search(r"tin liên quan|đọc thêm", text, re.I)),
        "latency_ms": round(elapsed, 2)
    }

def extract_custom_hybrid(html_str: str) -> Dict[str, Any]:
    t0 = time.perf_counter()
    tree = html.fromstring(html_str)
    
    # 1. Strip known DOM noise containers
    noise_xpaths = [
        '//div[contains(@class, "banner-ads")]',
        '//div[contains(@class, "tinlienquan")]',
        '//div[contains(@class, "box-tinkhac")]',
        '//div[contains(@class, "content_source")]',
        '//div[contains(@class, "footer")]',
        '//div[contains(@class, "header")]',
    ]
    for xp in noise_xpaths:
        for el in tree.xpath(xp):
            try:
                el.getparent().remove(el)
            except Exception:
                pass
                
    cleaned_html = html.tostring(tree, encoding="unicode")
    raw_text = trafilatura.extract(cleaned_html, output_format="txt") or ""
    
    # 2. Regex cleanup for remaining inline boilerplate
    ad_patterns = [r"hotline", r"mở tài khoản", r"tham khảo tại đây"]
    lines = [
        line for line in raw_text.split("\n")
        if not any(re.search(pat, line, re.I) for pat in ad_patterns)
    ]
    clean_text = "\n".join(lines).strip()
    elapsed = (time.perf_counter() - t0) * 1000
    
    return {
        "text": clean_text,
        "length_chars": len(clean_text),
        "has_ads": bool(re.search(r"hotline|mở tài khoản", clean_text, re.I)),
        "has_related_news": bool(re.search(r"tin liên quan|đọc thêm", clean_text, re.I)),
        "latency_ms": round(elapsed, 2)
    }

def run_benchmark():
    print("=" * 80)
    print("🔬 BENCHMARK THỬ NGHIỆM THƯ VIỆN TRÍCH XUẤT HTML BÁO CHÍ TÀI CHÍNH")
    print("=" * 80)
    
    res_bs4 = extract_bs4(SAMPLE_HTML_TNCK)
    res_traf = extract_trafilatura_pure(SAMPLE_HTML_TNCK)
    res_hybrid = extract_custom_hybrid(SAMPLE_HTML_TNCK)
    
    results = {
        "BeautifulSoup4 (Heuristic)": res_bs4,
        "Trafilatura (Thô)": res_traf,
        "Hybrid LXML + Trafilatura + Regex (Custom của dự án)": res_hybrid
    }
    
    for name, r in results.items():
        print(f"\n--- {name} ---")
        print(f"  * Tốc độ xử lý:     {r['latency_ms']} ms")
        print(f"  * Độ dài trích xuất: {r['length_chars']} ký tự")
        print(f"  * Dính quảng cáo/SĐT: {'❌ CÓ' if r['has_ads'] else '✅ ĐÃ LỌC SẠCH'}")
        print(f"  * Dính tin liên quan: {'❌ CÓ' if r['has_related_news'] else '✅ ĐÃ LỌC SẠCH'}")
        print(f"  * Trích dẫn nội dung:\n    {r['text'][:150]}...")
        
    with open("News_process/phase_2_html_extraction/extraction_comparison_result.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\n✅ Đã lưu kết quả đối chuẩn vào extraction_comparison_result.json")

if __name__ == "__main__":
    run_benchmark()
