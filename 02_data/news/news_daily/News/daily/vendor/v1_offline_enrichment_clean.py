"""Vendored verbatim from git history (repo /home/zafkiel/Workspace/CapstoneProject, branch news):
    path   scripts/offline_enrichment_pipeline.py
    commit 6575638 (last commit touching the file; file is deleted from the working tree, still in HEAD 372c53d)
    lines  1-186 (module header + content normalizer: KNOWN_SIDEBAR_HEADLINES, prune_enumerated_listings,
           clean_article_content). Nothing below line 186 is needed by stage A.
V1 applied clean_article_content to every row of data/news.parquet (scripts/remediate_news_quality_review.py,
step 1), and the stored V2.2 `content` equals <per-source V1 cleaner> followed by this function (checked on 24
re-fetched V2.2 URLs, see daily/validate_cleaning.py). Do not edit: changes here change the text the LLM sees.
"""
from __future__ import annotations
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Optional

import pandas as pd
import numpy as np

# -----------------------------------------------------------------------------
# 1. CONTENT NORMALIZER & BOILERPLATE REMOVAL (ANTI-SEMANTIC CONTAMINATION)
# -----------------------------------------------------------------------------

# Known recurring sidebar headlines crawled from Vietstock / CafeF recommendation widgets
KNOWN_SIDEBAR_HEADLINES = [
    "Đại gia JC&C tổ chức đại hội bất thường",
    "Ngành bia Việt Nam khởi sắc",
    "Vì sao kiểm toán nghi ngờ khả năng hoạt động liên tục của Đại Thiên Lộc",
    "Chi phí hoạt động gia tăng, Phú Hưng Life báo lỗ",
    "Dow Jones giảm 3 phiên liên tiếp",
    "Giá dầu rút khỏi đỉnh trong phiên",
    "Ba cổ phiếu ngân hàng vào MSCI",
    "Quỹ ETF NAV hơn 13 ngàn tỷ sẽ mua mạnh",
    "SACOMBANK CARE - Hoạch định",
    "VIB 30 năm: Từ số hóa giao dịch",
    "Chủ tịch bị bắt, Dược Bảo Châu kinh doanh ra sao",
    "Chủ thương hiệu thuốc ho Bổ phế",
    "Quản lý kỳ vọng nhà đầu tư: Yếu tố then chốt",
    "Công ty nông nghiệp của ông Trần Bá Dương còn lỗ",
    "THACO lãi gần 5.5 ngàn tỷ",
    "Chủ điện mặt trời Hồng Liêm 3 báo lãi",
    "TNR Holdings Việt Nam chi hơn 546 tỷ trả lãi",
    "DFC chốt quyền cổ tức tiền mặt",
    "VNECO4 vỡ kế hoạch phát hành riêng lẻ",
    "Vốn chủ âm gần 5.8 ngàn tỷ, kiểm toán nghi ngờ",
    "Kinh tế khó khăn, công ty thời trang của gia đình ông Jonathan",
    "Doanh nghiệp du lịch vẫn khó trong quý 2",
    "Ngành nước quý 2: Nhiều đơn vị bứt phá",
    "Nhịp đập Thị trường",
]

def prune_enumerated_listings(lines: List[str], max_items: int = 8) -> List[str]:
    """Prunes massive directory lists (e.g. IR Awards 459 companies) where individual tickers appear once."""
    company_line_pat = re.compile(r"(\((?:HOSE|HNX|UPCoM):\s*[A-Z0-9]+\)|^(?:CTCP|Ngân hàng|Tổng công ty|Tập đoàn)\b)", re.I)
    new_lines = []
    current_list_block = []

    for l in lines:
        if company_line_pat.search(l) and len(l) < 130:
            current_list_block.append(l)
        else:
            if len(current_list_block) > max_items:
                new_lines.extend(current_list_block[:3])
                new_lines.append(f"[... Đã lược bớt danh sách {len(current_list_block) - 4} doanh nghiệp niêm yết ...]")
                new_lines.append(current_list_block[-1])
            else:
                new_lines.extend(current_list_block)
            current_list_block = []
            new_lines.append(l)

    if len(current_list_block) > max_items:
        new_lines.extend(current_list_block[:3])
        new_lines.append(f"[... Đã lược bớt danh sách {len(current_list_block) - 4} doanh nghiệp niêm yết ...]")
        new_lines.append(current_list_block[-1])
    else:
        new_lines.extend(current_list_block)

    return new_lines


def clean_article_content(text: str, ticker: str = "", title: str = "") -> str:
    """
    Cleans raw crawled article text by:
    1. Truncating explicit related news / sidebar headings.
    2. Truncating trailing headline + timestamp widgets (Vietstock/CafeF sidebars).
    3. Pruning known recurring sidebar headlines.
    4. Deduplicating pull-quotes repeating body sentences.
    5. Pruning massive enumerated directories (IR Awards).
    """
    if not text or not isinstance(text, str):
        return ""

    cleaned = text

    # 1. Truncate at explicit related news or sidebar section headings
    cut_patterns = [
        r"\n\s*(?:Tin liên quan|Bài viết liên quan|Tin cùng chuyên mục|Sự kiện liên quan|Xem thêm|Đọc thêm|CÓ THỂ BẠN QUAN TÂM|TIN CÙNG CHUYÊN MỤC|CÁC TIN KHÁC|TIN MỚI NHẤT|TIN NỔI BẬT)[\s:]*\n.*",
        r"\n\s*ĐHĐCĐ thường niên \d{4}\s*\n\s*ĐHĐCĐ\s+[A-Z0-9]{3,5}:.*",
        r"\n\s*[A-Z0-9]{3,5}:\s+.*\n\s*\d{1,2}/\d{1,2}\s+\d{1,2}:\d{1,2}.*",
        r"\n\s*Link bài gốcLấy link!.*",
        r"\n\s*Theo Trí Thức Trẻ.*",
        r"\n\s*Bộ phận Phân tích Kỹ thuật, Phòng Tư vấn Vietstock.*",
    ]
    for pat in cut_patterns:
        cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE | re.DOTALL)

    # 2. Truncate trailing sequence of headline + timestamp (Vietstock/CafeF widgets)
    time_stamp_regex = r"(?:\d{1,2}/\d{1,2}\s+\d{1,2}:\d{1,2}|\d+\s+(?:giờ|phút|ngày)\s+trước|\d{1,2}/\d{1,2}/\d{4})"
    trailing_block_pat = rf"\n+([^\n.?!]{{10,250}})\n+\s*{time_stamp_regex}\b.*$"
    for _ in range(5):
        m = re.search(trailing_block_pat, cleaned, flags=re.DOTALL)
        if m:
            cleaned = cleaned[:m.start()].strip()
        else:
            break

    # 3. Truncate known recurring sidebar headlines if they survived
    for junk in KNOWN_SIDEBAR_HEADLINES:
        if junk in cleaned:
            cleaned = cleaned.split(junk)[0].strip()

    # 4. Filter out standalone lines that look like date stamps or relative time
    lines = cleaned.split("\n")
    clean_lines = []
    for line in lines:
        line_s = line.strip()
        if re.match(r"^\d{1,2}/\d{1,2}\s+\d{1,2}:\d{1,2}$", line_s):
            continue
        if re.match(r"^\d+\s+(?:giờ|phút|ngày)\s+trước$", line_s):
            continue
        clean_lines.append(line_s)

    # 5. Prune huge enumerated lists (e.g. IR Awards)
    clean_lines = prune_enumerated_listings(clean_lines)

    # 6. Deduplicate pull-quotes (quotation blocks that repeat earlier body sentences)
    deduped_lines = []
    for l in clean_lines:
        if not l:
            deduped_lines.append("")
            continue
        is_quote = l.startswith(('\"', '“', '‘', '«'))
        clean_l = l.strip('\"“”\'«» .').strip()
        is_dup = False
        if is_quote and len(clean_l) > 20:
            for prev in deduped_lines:
                prev_clean = prev.strip('\"“”\'«» .').strip()
                if clean_l == prev_clean or clean_l in prev_clean or prev_clean in clean_l:
                    is_dup = True
                    break
                t1 = set(clean_l.lower().split())
                t2 = set(prev_clean.lower().split())
                if len(t1) > 5 and len(t1 & t2) / len(t1) > 0.8:
                    is_dup = True
                    break
        if not is_dup:
            deduped_lines.append(l)

    # 7. Deduplicate title repeated at the very start of content (even if separated by blank lines)
    t_clean = (title or "").strip().lower()
    non_empty_indices = [i for i, l in enumerate(deduped_lines) if l.strip()]
    while len(non_empty_indices) >= 2:
        idx0 = non_empty_indices[0]
        idx1 = non_empty_indices[1]
        l0 = deduped_lines[idx0].strip().lower()
        l1 = deduped_lines[idx1].strip().lower()
        if l0 == l1 or (t_clean and l0 == t_clean and (l1 == t_clean or l1.startswith(t_clean))):
            deduped_lines = deduped_lines[idx1:]
            non_empty_indices = [i for i, l in enumerate(deduped_lines) if l.strip()]
        else:
            break

    # Normalize excessive blank lines
    res = re.sub(r"\n{3,}", "\n\n", "\n".join(deduped_lines)).strip()
    return res
