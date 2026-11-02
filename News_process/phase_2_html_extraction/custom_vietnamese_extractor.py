#!/usr/bin/env python3
"""
News_process/phase_2_html_extraction/custom_vietnamese_extractor.py
--------------------------------------------------------------------------------
Phase 2: Production-Grade Custom Content Extractor for Vietnamese Financial Sites.
Combines:
  1. LXML XPath Node Pruning (removes banners, social shares, related articles).
  2. Trafilatura Core Text Algorithm (maintains sentence flow & paragraph breaks).
  3. Domain-Specific Selectors (Vietstock .article-content, CafeF .contentdetail).
  4. Regex Cleaning (removes hotlines, email, disclaimers).
  5. Sapo / Meta-Description Fallback (if main body is behind paywall or image-only).
--------------------------------------------------------------------------------
"""

import re
from typing import Dict, Any, Optional
from lxml import html
import trafilatura

DOMAIN_NOISE_XPATHS = [
    '//div[contains(@class, "banner")]',
    '//div[contains(@class, "tinlienquan")]',
    '//div[contains(@class, "box-tinkhac")]',
    '//div[contains(@class, "link-content")]',
    '//div[contains(@class, "content_source")]',
    '//div[contains(@class, "author")]',
    '//p[contains(@class, "source")]',
    '//div[contains(@class, "tags")]',
    '//div[contains(@class, "social")]',
    '//div[contains(@class, "rightdetail")]',
    '//div[contains(@class, "modal")]',
    '//div[contains(@class, "popup")]',
    '//script',
    '//style',
    '//footer',
    '//header',
]

AD_PATTERNS = [
    r"contact center",
    r"hotline",
    r"chi nhánh/phòng giao dịch",
    r"tham khảo tại đây",
    r"mọi thông tin chi tiết",
    r"quý khách hàng",
    r"chính sách quyền riêng tư",
    r"028 \d{2} \d{3} \d{3}",
]

def clean_vietnamese_news_content(raw_html: str, url: str, fallback_date: Optional[str] = None) -> Dict[str, Any]:
    if not raw_html or len(raw_html.strip()) < 50:
        return {"status": "error", "message": "Empty or too short HTML"}

    try:
        tree = html.fromstring(raw_html)
    except Exception as e:
        return {"status": "error", "message": f"HTML parse error: {e}"}

    # 1. Trích xuất thời gian xuất bản
    date_els = tree.xpath(
        '//meta[@property="article:published_time"]/@content | '
        '//*[@class="pdate"]/@datetime | //*[@class="pdate"]/text() | '
        '//*[@class="date"]/text() | //meta[@name="pubdate"]/@content'
    )
    publish_time = date_els[0].strip() if date_els else fallback_date

    # 2. Xử lý chuyên biệt theo từng Domain
    if "vietstock.vn" in url:
        containers = tree.xpath('//div[contains(@class, "article-content")]')
        if containers:
            content_div = containers[0]
            # Prune noisy children inside Vietstock
            for bad in content_div.xpath('.//script | .//style | .//*[contains(@class, "share")] | .//*[contains(@class, "date")]'):
                try:
                    bad.getparent().remove(bad)
                except Exception:
                    pass
            paragraphs = []
            for p in content_div.xpath('.//p | .//h2 | .//h3 | .//div[contains(@class, "single_post_text")]'):
                t = p.text_content().strip()
                if len(t) > 20 and not any(re.search(pat, t, re.I) for pat in AD_PATTERNS):
                    paragraphs.append(t)
            clean_text = "\n\n".join(paragraphs) if paragraphs else (trafilatura.extract(raw_html, output_format="txt") or "")
        else:
            clean_text = trafilatura.extract(raw_html, output_format="txt") or ""
    else:
        # Prune general noisy nodes
        for xp in DOMAIN_NOISE_XPATHS:
            for el in tree.xpath(xp):
                try:
                    el.getparent().remove(el)
                except Exception:
                    pass

        cleaned_html = html.tostring(tree, encoding="unicode")
        raw_text = trafilatura.extract(cleaned_html, output_format="txt") or ""

        # Filter inline ads
        lines = [
            line.strip() for line in raw_text.split("\n")
            if line.strip() and not any(re.search(pat, line, re.I) for pat in AD_PATTERNS)
        ]
        clean_text = "\n".join(lines).strip()

    # 3. Sapo / Meta Description Fallback nếu bài quá ngắn
    if len(clean_text) < 50:
        desc_els = tree.xpath(
            '//meta[@name="description"]/@content | '
            '//meta[@property="og:description"]/@content | '
            '//input[@id="hdSapo"]/@value'
        )
        if desc_els and len(desc_els[0].strip()) >= 30:
            clean_text = desc_els[0].strip()

    return {
        "status": "success",
        "publish_time": publish_time,
        "clean_text": clean_text,
        "char_count": len(clean_text)
    }

if __name__ == "__main__":
    test_html = "<html><body><div class='article-content'><p>ACB báo lãi kỷ lục quý 3 đạt 5.000 tỷ đồng.</p></div></body></html>"
    res = clean_vietnamese_news_content(test_html, "https://vietstock.vn/2023/10/acb-bao-lai.htm")
    print("Extractor test output:", res)
