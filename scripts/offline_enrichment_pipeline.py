#!/usr/bin/env python3
"""
scripts/offline_enrichment_pipeline.py
--------------------------------------------------------------------------------
Phase 1-4 Offline Enrichment & Provenance Backfilling Engine for Processed News.

Upgrades existing processed news WITHOUT spending any LLM API quota:
1. Content Normalization: Strips related news, sidebar timestamps, and boilerplate.
2. Rule-Based Provenance: Locates exact source_sentence for numerical features,
   audits accounting definition (e.g. pre-tax vs after-tax profit).
3. Multi-label Hierarchical Catalyst Taxonomy: Primary, Secondary & Confidence weighting.
4. Causal Timing & Benchmark-Adjusted Market Reaction:
   - Separates publication_time, effective_session, and forward reaction windows.
   - Calculates VN-Index benchmark return and Excess Return (Alpha).
   - Identifies market reaction regimes as auxiliary diagnostic target.
5. Grounded Explanation Schema:
   - Grounded Evidence (trích dẫn nguyên văn) vs Financial Mechanism.
   - Multi-horizon Impact Dimensions (Fundamental, Short-term, Long-term).
--------------------------------------------------------------------------------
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


def is_obvious_ticker_leak_data(ticker: str, title: str, content: str = "") -> bool:
    """Identifies false-positive ticker collisions caused by loose alias matching."""
    t = (ticker or "").strip().upper()
    title_lower = (title or "").lower()
    content_lower = (content or "")[:400].lower()
    combined = f"{title_lower} {content_lower}"

    if t == "ACB":
        # Loose alias 'Á Châu' matched 'châu Á' / 'Hòn Ngọc Á Châu' / 'AIG'
        if "châu tinh trì" in combined or "vua hài" in combined:
            return True
        if "nguyên liệu á châu" in combined or "nguyên liệu á châu aig" in combined or "tập đoàn nguyên liệu á châu" in combined:
            return True
        if "hòn ngọc á châu" in combined:
            return True
        if "virus hanta" in combined or "hanta" in combined:
            return True

    if t == "PNJ":
        # Loose alias 'Phú Nhuận' matched district administrative/crime news
        pn_district_kws = [
            "quận phú nhuận", "q. phú nhuận", "địa bàn quận phú nhuận",
            "ở quận phú nhuận", "tại quận phú nhuận", "khu vực quận phú nhuận",
            "phường ... quận phú nhuận"
        ]
        if any(k in combined for k in pn_district_kws) and not any(k in combined for k in ["vàng", "pnj", "trang sức"]):
            return True

    if t == "BID":
        if "bid việt nam" in combined or "bidgroup" in combined:
            return True

    if t == "ITA":
        if "bồn cầu" in combined or "thiết bị vệ sinh hita" in combined or "bồn cầu 1 khối hita" in combined:
            return True

    if t == "DGC":
        if "bệnh viện đức giang" in combined or "bv đức giang" in combined:
            return True

    if t == "HAH":
        if "lumira ville" in combined or "mảnh ghép đưa hải an" in combined:
            return True

    return False


def is_third_party_custodian(ticker: str, title: str, content: str = "") -> bool:
    """
    Detects if the target bank is merely a custodian / payment intermediary
    executing a tax enforcement or garnishment order on a customer/taxpayer account.
    """
    t = (ticker or "").strip().upper()
    bank_tickers = {
        'ACB', 'BID', 'CTG', 'TCB', 'VCB', 'VPB', 'MBB', 'STB', 'HDB', 'TPB',
        'VIB', 'SHB', 'LPB', 'MSB', 'SSB', 'OCB', 'EIB', 'BAB', 'NAB', 'BVB'
    }
    if t not in bank_tickers:
        return False

    combined = f"{(title or '')} {(content or '')[:600]}".lower()
    tax_kws = [
        "cơ quan thuế yêu cầu", "phong toả, trích tiền", "phong tỏa, trích tiền",
        "trừ tiền từ tài khoản", "cưỡng chế trích tiền", "cưỡng chế phong tỏa",
        "khẩn trương phong toả", "khẩn trương phong tỏa", "khẩn trương trừ tiền",
        "trích tiền từ tài khoản được mở tại", "trích tiền từ tài khoản của"
    ]
    if any(k in combined for k in tax_kws):
        return True

    return False


def is_counterparty_lending_resolution(ticker: str, title: str, content: str = "") -> bool:
    """
    Detects if the target bank is merely a lender/counterparty where another company's
    board of directors approved a routine borrowing or credit limit resolution.
    e.g. 'CTS: Nghị quyết HĐQT về việc phê duyệt hạn mức vay vốn tại ACB - Chi nhánh Định Công'
    """
    t = (ticker or "").strip().upper()
    bank_tickers = {
        'ACB', 'BID', 'CTG', 'TCB', 'VCB', 'VPB', 'MBB', 'STB', 'HDB', 'TPB',
        'VIB', 'SHB', 'LPB', 'MSB', 'SSB', 'OCB', 'EIB', 'BAB', 'NAB', 'BVB'
    }
    if t not in bank_tickers:
        return False

    title_lower = (title or "").lower()
    if re.search(r"^[a-z0-9]{3,5}\s*:\s*(?:nghị quyết|thông báo|hđqt)", title_lower):
        prefix_ticker = title.split(":")[0].strip().upper()
        if prefix_ticker != t and prefix_ticker != "":
            if any(k in title_lower for k in ["vay vốn tại", "tín dụng tại", "hạn mức tại", "bảo lãnh tại", "mở tài khoản tại"]):
                return True
    return False


def classify_relevance_scope(
    ticker: str,
    title: str,
    content: str = "",
    catalyst_type: str = "",
    rejection_reason: str = ""
) -> str:
    """
    Classifies an article into:
    - 'company_specific': Firm-level news directly focused on the ticker.
    - 'sector': Industry-wide, system-wide, or multi-bank peer news.
    - 'macro': Macroeconomic indicators, central bank policies, systemic regulations.
    - 'incidental_mention': Third-party news where target company is only an intermediary/custodian/lender.
    - 'irrelevant': False-positive ticker collisions / entity mismatches.
    """
    t_clean = (ticker or "").strip().upper()
    title_str = (title or "").strip()
    title_lower = title_str.lower()
    title_upper = title_str.upper()
    reason_lower = (rejection_reason or "").lower()

    # 0. Check False-Positive Ticker Leaks / Entity Mismatches -> 'irrelevant'
    if is_obvious_ticker_leak_data(ticker, title, content) or any(k in reason_lower for k in ["ngoại cảnh", "không thuộc về doanh nghiệp", "trùng khớp alias", "entity mismatch"]):
        return "irrelevant"

    # 0b. Check Third-party incidental / custodian / payment intermediary -> 'incidental_mention'
    if is_third_party_custodian(ticker, title, content) or is_counterparty_lending_resolution(ticker, title, content):
        return "incidental_mention"

    # 1. Macro indicators
    macro_kws = [
        "kinh tế vĩ mô", "ngân hàng nhà nước", "chính sách tiền tệ",
        "lạm phát", "gdp", "cpi", "tỷ giá trung tâm", "fed",
        "lãi suất điều hành", "vn-index", "chỉ số giá tiêu dùng"
    ]
    if any(k in title_lower for k in macro_kws) and (not t_clean or not re.search(rf"\b{t_clean}\b", title_upper)):
        return "macro"

    # 2. Sector / Industry indicators
    sector_kws = [
        "toàn ngành", "các ngân hàng", "28 ngân hàng", "29 ngân hàng",
        "ngành thép", "ngành ngân hàng", "ngành bđs", "nhóm ngân hàng",
        "hệ thống ngân hàng", "ngành bán lẻ", "toàn hệ thống",
        "nợ xấu ngân hàng", "nim ngân hàng", "casa ngân hàng",
        "các doanh nghiệp thép", "các công ty chứng khoán"
    ]
    if any(k in title_lower for k in sector_kws) and (not t_clean or not re.search(rf"\b{t_clean}\b", title_upper)):
        return "sector"

    if catalyst_type == "macro_industry" and (not t_clean or not re.search(rf"\b{t_clean}\b", title_upper)):
        return "sector"

    # 3. Company Specific default for ticker-matched articles
    return "company_specific"


# -----------------------------------------------------------------------------
# 2. RULE-BASED PROVENANCE & ACCOUNTING SPAN LOCATOR
# -----------------------------------------------------------------------------

def split_sentences(text: str) -> List[str]:
    """Splits Vietnamese text into sentences cleanly."""
    raw_s = re.split(r"(?<=[.!?\n])\s+", text)
    res = []
    for s in raw_s:
        s_clean = s.strip()
        if len(s_clean) > 8:
            res.append(s_clean)
    return res


def locate_numerical_provenance(
    num_feats: Dict[str, Any],
    cleaned_content: str
) -> Dict[str, Any]:
    """
    Finds exact source sentences and audits accounting definitions (EBT vs EAT).
    """
    if not num_feats or not isinstance(num_feats, dict):
        return {}

    sentences = split_sentences(cleaned_content)
    provenance_results = {}

    for field, val in num_feats.items():
        if val is None:
            continue

        matched_entry = None

        if "vnd" in field or field == "deal_value_vnd":
            # Monetary amounts (billion / trillion VND)
            bil = abs(val) / 1e9
            tril = abs(val) / 1e12

            patterns = []
            if bil >= 1.0:
                patterns.append(re.compile(rf"(?<![\d.]){bil:,.0f}".replace(",", r"[.,]?") + r"(?:\s*tỷ|\s*nghìn tỷ|\s*ngàn tỷ|\s*đ)", re.I))
                patterns.append(re.compile(rf"(?<![\d.]){bil:,.1f}".replace(",", r"[.,]?") + r"(?:\s*tỷ|\s*nghìn tỷ|\s*ngàn tỷ|\s*đ)", re.I))
            if tril >= 1.0:
                patterns.append(re.compile(rf"(?<![\d.]){tril:,.1f}".replace(",", r"[.,]?") + r"(?:\s*triệu tỷ|\s*nghìn tỷ)", re.I))
                patterns.append(re.compile(rf"(?<![\d.]){tril:,.2f}".replace(",", r"[.,]?") + r"(?:\s*triệu tỷ|\s*nghìn tỷ)", re.I))

            # Direct number match
            patterns.append(re.compile(rf"(?<![\d.]){abs(val):,.0f}".replace(",", r"[.,]?"), re.I))

            for s in sentences:
                for p in patterns:
                    if p.search(s):
                        matched_entry = s
                        break
                if matched_entry:
                    break

            if matched_entry:
                corrected_field = field
                # Strict audit for deal_value_vnd: Must be genuine corporate deal/transaction
                if field == "deal_value_vnd":
                    s_lower = matched_entry.lower()
                    non_deal_kws = [
                        # Dividends / Payouts
                        "cổ tức", "chia cổ tức", "trả cổ tức", "chi trả cổ tức", "tạm ứng cổ tức", "thanh toán cổ tức", "tỷ lệ cổ tức", "payout", "trả tiền mặt", "chia thưởng",
                        # Secondary market trading / liquidity / foreign flow
                        "khối ngoại", "mua ròng", "bán ròng", "tự doanh", "thanh khoản", "khớp lệnh", "khối lượng giao dịch", "toàn sàn", "toàn thị trường", "vn-index", "vnindex", "chốt phiên", "phiên giao dịch", "phiên hôm nay", "tăng trần", "giảm sàn",
                        # Bank deposit balances & credit limits
                        "tiền gửi", "chứng chỉ tiền gửi", "sổ tiết kiệm", "gói tín dụng",
                        # Earnings / Revenue / Provision reversals
                        "lợi nhuận", "lãi ròng", "lợi nhuận sau thuế", "lợi nhuận trước thuế", "lnst", "lntt", "doanh thu", "lãi thuần", "thu nhập thuần", "lãi chuyển nhượng", "hoàn nhập",
                        # Taxes / Fees / Fines / Account freezes
                        "phí dịch vụ", "biểu phí", "phí chuyển", "thu phí", "phí quản lý", "mất phí", "miễn phí", "phí giao dịch", "phí thẻ", "phí duy trì", "phí thường niên",
                        "nợ thuế", "tiền thuế", "cưỡng chế thuế", "phong toả", "phong tỏa", "trích tiền", "trừ tiền", "xử phạt", "phạt nguội", "truy thu",
                        # Personal wealth / Celebrities
                        "khối tài sản", "tài sản của", "người giàu", "châu tinh trì", "tỷ phú",
                        # Commodities / Consumer prices
                        "giá gas", "giá xăng", "giá dầu", "giá heo", "heo hơi", "đồng/kg", "giá vé", "vé máy bay", "giá vàng", "giá gạo"
                    ]
                    deal_kws = [
                        "thương vụ", "mua bán sáp nhập", "m&a", "chuyển nhượng cổ phần", "chuyển nhượng phần vốn",
                        "chuyển nhượng dự án", "mua lại cổ phần", "mua lại dự án", "thoái vốn", "góp vốn", "rót vốn",
                        "phát hành trái phiếu", "chào bán trái phiếu", "phát hành riêng lẻ", "chào bán riêng lẻ",
                        "chào bán cổ phiếu", "huy động vốn", "vay hợp vốn", "tổng mức đầu tư", "quy mô đầu tư",
                        "vốn đầu tư dự án", "giá trị hợp đồng", "gói thầu", "mua lại cổ phiếu quỹ", "mua cổ phiếu quỹ",
                        "chào mua công khai", "chào bán thêm", "phát hành thêm", "phát hành esop",
                        "chuyển nhượng", "phát hành", "chào bán"
                    ]
                    # Disqualify if negative/zero, non-deal trigger found, sub-50M without security context, or missing deal trigger
                    if (
                        val <= 0
                        or any(k in s_lower for k in non_deal_kws)
                        or (val < 50_000_000 and not any(k in s_lower for k in ["cổ phiếu", "trái phiếu", "chào bán"]))
                        or not any(k in s_lower for k in deal_kws)
                    ):
                        continue

                # Accounting sanity check for net_profit vs pre-tax profit
                if field == "net_profit_vnd":
                    s_lower = matched_entry.lower()
                    if "trước thuế" in s_lower and "sau thuế" not in s_lower:
                        corrected_field = "pre_tax_profit_vnd"
                    elif "sau thuế" in s_lower or "lãi ròng" in s_lower or "lợi nhuận thuần" in s_lower:
                        corrected_field = "net_profit_vnd"

                if corrected_field != field:
                    provenance_results[corrected_field] = {
                        "field": corrected_field,
                        "original_field": field,
                        "value": val,
                        "unit": "VND",
                        "source_sentence": matched_entry,
                        "confidence": 0.98,
                        "accounting_audited": True
                    }
                    provenance_results[field] = None
                else:
                    provenance_results[field] = {
                        "field": field,
                        "original_field": field,
                        "value": val,
                        "unit": "VND",
                        "source_sentence": matched_entry,
                        "confidence": 0.95,
                        "accounting_audited": True
                    }

        elif "pct" in field:
            # Percentages
            val_abs = abs(val)
            pat = re.compile(rf"(?<![\d.]){val_abs:g}\s*%", re.I)
            candidates = []

            for s in sentences:
                if pat.search(s):
                    score = 1
                    s_lower = s.lower()
                    if "cash" in field and ("tiền mặt" in s_lower or "tiền" in s_lower):
                        score += 10
                    elif "stock" in field and ("cổ phiếu" in s_lower or "thưởng" in s_lower):
                        score += 10
                    elif "growth" in field and ("tăng" in s_lower or "giảm" in s_lower or "cùng kỳ" in s_lower):
                        score += 10
                    candidates.append((score, s))

            if candidates:
                candidates.sort(key=lambda x: x[0], reverse=True)
                provenance_results[field] = {
                    "field": field,
                    "original_field": field,
                    "value": val,
                    "unit": "%",
                    "source_sentence": candidates[0][1],
                    "confidence": 0.95
                }

        elif field == "shares_volume":
            # Shares volume
            mil = val / 1e6
            bil = val / 1e9
            patterns = [
                re.compile(rf"(?<![\d.]){mil:,.0f}".replace(",", r"[.,]?") + r"\s*(?:triệu\s*cp|triệu\s*cổ phiếu)", re.I),
                re.compile(rf"(?<![\d.]){mil:,.2f}".replace(",", r"[.,]?") + r"\s*(?:triệu\s*cp|triệu\s*cổ phiếu)", re.I),
                re.compile(rf"(?<![\d.]){bil:,.2f}".replace(",", r"[.,]?") + r"\s*(?:tỷ\s*cp|tỷ\s*cổ phiếu)", re.I),
                re.compile(rf"(?<![\d.]){bil:,.1f}".replace(",", r"[.,]?") + r"\s*(?:tỷ\s*cp|tỷ\s*cổ phiếu)", re.I),
                re.compile(rf"(?<![\d.]){val:,.0f}".replace(",", r"[.,]?"), re.I),
            ]
            for s in sentences:
                for p in patterns:
                    if p.search(s):
                        matched_entry = s
                        break
                if matched_entry:
                    break

            if matched_entry:
                provenance_results[field] = {
                    "field": field,
                    "original_field": field,
                    "value": val,
                    "unit": "shares",
                    "source_sentence": matched_entry,
                    "confidence": 0.95
                }

    return provenance_results


# -----------------------------------------------------------------------------
# 3. MULTI-LABEL HIERARCHICAL CATALYST TAXONOMY MAPPER
# -----------------------------------------------------------------------------

def map_hierarchical_catalyst_multilabel(
    is_useful: bool,
    catalyst_type: str,
    num_feats: Dict[str, Any],
    title: str,
    summary_vi: Dict[str, str]
) -> Dict[str, Any]:
    """
    Maps events into a realistic Multi-label Hierarchical Taxonomy:
    Identifies Primary Catalyst, all co-occurring Secondary Catalysts,
    and assigns confidence weights to prevent over-attending to minor side-events.
    """
    title_lower = title.lower()
    t_context = (title + " " + " ".join(summary_vi.values())).lower()

    if not is_useful:
        if any(w in t_context for w in ["giải thưởng", "vinh danh", "hội nghị", "sản phẩm mới", "ứng dụng", "nền tảng"]):
            return {
                "primary": "governance.brand_marketing",
                "secondary": [],
                "confidence": {"governance.brand_marketing": 0.95}
            }
        elif any(w in t_context for w in ["cbtt", "công bố thông tin", "tuân thủ", "ubck", "đổi tên", "địa chỉ"]):
            return {
                "primary": "governance.administrative_filing",
                "secondary": [],
                "confidence": {"governance.administrative_filing": 0.95}
            }
        else:
            return {
                "primary": "governance.procedural",
                "secondary": [],
                "confidence": {"governance.procedural": 0.90}
            }

    c_type = str(catalyst_type).lower()
    detected_tags = []

    # 1. Dividend & Capital Actions
    cash_val = num_feats.get("cash_dividend_pct")
    stock_val = num_feats.get("stock_dividend_pct")

    if stock_val or "cổ tức bằng cổ phiếu" in t_context or "cổ phiếu thưởng" in t_context:
        detected_tags.append(("corporate_action.dividend.stock_dividend", 0.95 if "cổ tức" in title_lower else 0.85))
    if cash_val or "cổ tức bằng tiền" in t_context or "tiền mặt" in title_lower:
        detected_tags.append(("corporate_action.dividend.cash_dividend", 0.95 if "tiền mặt" in title_lower else 0.85))
    if "cổ phiếu quỹ" in t_context or "mua lại" in title_lower:
        detected_tags.append(("corporate_action.treasury_buyback", 0.90 if "cổ phiếu quỹ" in title_lower else 0.80))
    is_routine_bond_filing = any(w in title_lower for w in ["đăng ký giao dịch trái phiếu", "hủy bỏ đăng ký giao dịch", "tạm ngừng giao dịch"])
    if is_routine_bond_filing:
        detected_tags.append(("governance.administrative_filing", 0.95))
    elif any(w in t_context for w in ["trái phiếu", "phát hành trái phiếu", "chào bán trái phiếu"]):
        detected_tags.append(("corporate_action.debt_issuance", 0.95 if "trái phiếu" in title_lower else 0.85))
    if any(w in t_context for w in ["tăng vốn", "vốn điều lệ", "chào bán riêng lẻ", "phát hành riêng lẻ", "chào bán cổ phiếu"]):
        detected_tags.append(("corporate_action.capital_increase", 0.90 if any(w in title_lower for w in ["tăng vốn", "chào bán", "phát hành"]) else 0.80))
    if any(w in t_context for w in ["bán vốn", "thoái vốn"]):
        detected_tags.append(("corporate_action.m_and_a_restructuring", 0.90))

    # 2. Earnings & Guidance Actions (Explicitly requires earnings/revenue performance plan context)
    guidance_kws = [
        "kế hoạch lợi nhuận", "kế hoạch doanh thu", "kế hoạch kinh doanh",
        "chỉ tiêu lợi nhuận", "chỉ tiêu doanh thu", "mục tiêu lợi nhuận",
        "mục tiêu doanh thu", "kế hoạch năm", "đhđcđ thông qua kế hoạch"
    ]
    if any(w in t_context for w in guidance_kws) or (any(w in title_lower for w in ["kế hoạch", "mục tiêu"]) and any(w in title_lower for w in ["lợi nhuận", "doanh thu", "lãi", "kinh doanh", "đhđcđ"])):
        detected_tags.append(("earnings.guidance_target", 0.90 if any(w in title_lower for w in ["kế hoạch", "mục tiêu"]) else 0.80))

    net_prof = num_feats.get("net_profit_vnd")
    growth = num_feats.get("yoy_growth_pct")

    if (net_prof is not None and net_prof < 0) or any(w in title_lower for w in ["báo lỗ", "lỗ nặng", "lỗ ròng", "lỗ sau thuế"]):
        detected_tags.append(("earnings.financial_result.loss_reported", 0.95))
    elif growth is not None and growth < 0:
        detected_tags.append(("earnings.financial_result.profit_decline", 0.90))
    elif (growth is not None and growth > 0) or (net_prof is not None and net_prof > 0):
        detected_tags.append(("earnings.financial_result.profit_growth", 0.90))

    # 3. Ownership Actions (Insider trading - exclude bond/product offerings or retail sales)
    is_offering = any(w in title_lower for w in ["chào bán", "phát hành", "bán lẻ", "bán hàng", "bán vốn"])
    if any(w in title_lower for w in ["hoàn tất mua", "đăng ký mua", "nâng sở hữu", "gom cp", "mua vào"]) or (
        "mua" in title_lower and any(w in title_lower for w in ["cp", "cổ phiếu", "lãnh đạo", "chủ tịch", "tổng giám đốc", "vợ", "chồng", "con"])
    ):
        detected_tags.append(("ownership.insider_buy", 0.95))
    elif not is_offering and (
        any(w in title_lower for w in ["hoàn tất bán", "đăng ký bán", "hạ tỷ lệ", "giảm sở hữu", "bán bớt", "bán ra"]) or (
            "bán" in title_lower and any(w in title_lower for w in ["cp", "cổ phiếu", "lãnh đạo", "chủ tịch", "tổng giám đốc", "vợ", "chồng", "con"])
        )
    ):
        detected_tags.append(("ownership.insider_sell", 0.95))

    # 4. Other catalysts
    if c_type == "m_and_a":
        detected_tags.append(("corporate_action.m_and_a_restructuring", 0.90))
    elif c_type == "legal_penalty":
        detected_tags.append(("legal_risk.regulatory_penalty", 0.95))
    elif c_type == "operational_expansion":
        detected_tags.append(("operations.business_expansion", 0.85))
    elif c_type == "macro_industry":
        detected_tags.append(("macro.sector_dynamics", 0.85))

    # Dedup
    tag_dict = {}
    for tag, conf in detected_tags:
        if tag not in tag_dict:
            tag_dict[tag] = conf

    if not tag_dict:
        tag_dict = {f"{c_type}.general": 0.80}

    # Sort tags by confidence descending
    sorted_items = sorted(tag_dict.items(), key=lambda x: x[1], reverse=True)
    primary = sorted_items[0][0]
    secondary = [t[0] for t in sorted_items[1:]]

    return {
        "primary": primary,
        "secondary": secondary,
        "confidence": tag_dict
    }


# -----------------------------------------------------------------------------
# 4. CAUSAL TIMING & BENCHMARK-ADJUSTED MARKET CONTEXT ENGINE
# -----------------------------------------------------------------------------

class MarketContextEngine:
    def __init__(
        self,
        prices_path: Path = Path("data/prices.parquet"),
        macro_path: Path = Path("data/macro.parquet"),
        vnindex_path: Path = Path("data/vnindex.parquet")
    ):
        df_p = pd.read_parquet(prices_path)
        df_p["time"] = pd.to_datetime(df_p["time"])
        df_p["date"] = df_p["time"].dt.date

        # VN-Index Benchmark
        if vnindex_path.exists():
            df_vn = pd.read_parquet(vnindex_path)
            df_vn["time"] = pd.to_datetime(df_vn["time"])
            df_vn["date"] = df_vn["time"].dt.date
            df_vn = df_vn.sort_values("time").reset_index(drop=True)
            c_vn = df_vn["close"]
            df_vn["vn_return_1d"] = (c_vn.pct_change(1) * 100).round(2)
            df_vn["vn_fwd_return_1d"] = ((df_vn["close"].shift(-1) / c_vn - 1) * 100).round(2)
            df_vn["vn_fwd_return_5d"] = ((df_vn["close"].shift(-5) / c_vn - 1) * 100).round(2)
            df_vn["vn_fwd_return_20d"] = ((df_vn["close"].shift(-20) / c_vn - 1) * 100).round(2)
            self.vnindex_df = df_vn
            vn_ret_map = df_vn[["date", "vn_return_1d"]].dropna()
        else:
            self.vnindex_df = None
            vn_ret_map = pd.DataFrame(columns=["date", "vn_return_1d"])

        # Merge VN-Index 1d return for rolling beta calculation
        merged_p = pd.merge(df_p, vn_ret_map, on="date", how="left")

        # Compute technicals, volatility, beta and forward returns per ticker
        t_dfs = []
        for ticker, grp in merged_p.groupby("ticker"):
            grp = grp.sort_values("time").copy()
            c = grp["close"]
            v = grp["volume"]
            ret1d = c.pct_change(1) * 100

            # Historical indicators (T-1 backwards)
            grp["return_1d"] = ret1d.round(2)
            grp["return_5d"] = (c.pct_change(5) * 100).round(2)
            grp["return_20d"] = (c.pct_change(20) * 100).round(2)

            vol_ma20 = v.rolling(20, min_periods=5).mean()
            grp["vol_ratio_20d"] = (v / (vol_ma20 + 1e-6)).round(2)

            delta = c.diff()
            gain = (delta.where(delta > 0, 0)).rolling(14, min_periods=5).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(14, min_periods=5).mean()
            rs = gain / (loss + 1e-6)
            grp["rsi_14"] = (100 - (100 / (1 + rs))).round(1)

            sma20 = c.rolling(20, min_periods=5).mean()
            grp["price_vs_sma20_pct"] = ((c / sma20 - 1) * 100).round(2)

            # Volatility 20d & Rolling Beta 60d vs VN-Index
            grp["volatility_20d"] = (ret1d.rolling(20, min_periods=5).std()).round(2)
            if "vn_return_1d" in grp.columns:
                rolling_cov = ret1d.rolling(60, min_periods=20).cov(grp["vn_return_1d"])
                rolling_var = grp["vn_return_1d"].rolling(60, min_periods=20).var()
                grp["beta_60d"] = (rolling_cov / (rolling_var + 1e-6)).fillna(1.0).round(2)
            else:
                grp["beta_60d"] = 1.0

            # Forward reaction returns (future target)
            grp["fwd_return_1d"] = ((grp["close"].shift(-1) / c - 1) * 100).round(2)
            grp["fwd_return_5d"] = ((grp["close"].shift(-5) / c - 1) * 100).round(2)
            grp["fwd_return_20d"] = ((grp["close"].shift(-20) / c - 1) * 100).round(2)

            t_dfs.append(grp)

        self.prices_df = pd.concat(t_dfs).sort_values(["ticker", "time"]).reset_index(drop=True)

        # Macro
        self.macro_df = pd.read_parquet(macro_path) if macro_path.exists() else None
        if self.macro_df is not None:
            self.macro_df["time"] = pd.to_datetime(self.macro_df["time"])
            self.macro_df = self.macro_df.sort_values("time").reset_index(drop=True)

    def get_market_and_labels(
        self,
        ticker: str,
        publish_time_str: str,
        short_term_sentiment: str = "neutral"
    ) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
        try:
            pub_dt = pd.to_datetime(publish_time_str)
        except Exception:
            return {}, {}, {}

        t_sub = self.prices_df[self.prices_df["ticker"] == ticker]
        if t_sub.empty:
            return {}, {}, {}

        # 1. Causal timing:
        # In Vietnam, trading session ends at 15:00. Weekend: Sat(5), Sun(6).
        is_after_market = pub_dt.hour >= 15 or pub_dt.weekday() >= 5
        effective_session = "next_day_ato" if is_after_market else "intraday_or_atc"

        # T0 is the latest trading day closed before market could absorb news
        prior_records = t_sub[t_sub["time"] < pub_dt]
        if prior_records.empty:
            return {}, {}, {}

        t0_row = prior_records.iloc[-1]
        t0_date_str = str(t0_row["time"].date())

        causal_time = {
            "publication_time": publish_time_str,
            "effective_session": effective_session,
            "t0_date": t0_date_str
        }

        # Market Context (T0 and historical indicators)
        vol_20d = float(t0_row["volatility_20d"]) if pd.notna(t0_row["volatility_20d"]) else 1.5
        beta_val = float(t0_row["beta_60d"]) if pd.notna(t0_row["beta_60d"]) else 1.0

        market_context = {
            "ohlcv": {
                "open": float(t0_row["open"]),
                "high": float(t0_row["high"]),
                "low": float(t0_row["low"]),
                "close": float(t0_row["close"]),
                "volume": int(t0_row["volume"])
            },
            "technical_features": {
                "return_1d_pct": float(t0_row["return_1d"]) if pd.notna(t0_row["return_1d"]) else None,
                "return_5d_pct": float(t0_row["return_5d"]) if pd.notna(t0_row["return_5d"]) else None,
                "return_20d_pct": float(t0_row["return_20d"]) if pd.notna(t0_row["return_20d"]) else None,
                "rsi_14": float(t0_row["rsi_14"]) if pd.notna(t0_row["rsi_14"]) else None,
                "vol_ratio_20d": float(t0_row["vol_ratio_20d"]) if pd.notna(t0_row["vol_ratio_20d"]) else None,
                "price_vs_sma20_pct": float(t0_row["price_vs_sma20_pct"]) if pd.notna(t0_row["price_vs_sma20_pct"]) else None,
                "volatility_20d": vol_20d,
                "beta_60d": beta_val
            }
        }

        # Forward reaction returns (Raw)
        fwd_1d = float(t0_row["fwd_return_1d"]) if pd.notna(t0_row["fwd_return_1d"]) else None
        fwd_5d = float(t0_row["fwd_return_5d"]) if pd.notna(t0_row["fwd_return_5d"]) else None
        fwd_20d = float(t0_row["fwd_return_20d"]) if pd.notna(t0_row["fwd_return_20d"]) else None

        # VN-Index Benchmark Return, Excess Return, Abnormal Return & Volatility Adjusted Return
        vn_fwd_5d = None
        excess_5d = None
        abnormal_5d = None
        risk_adj_5d = None

        if self.vnindex_df is not None:
            vn_prior = self.vnindex_df[self.vnindex_df["time"] < pub_dt]
            if not vn_prior.empty:
                vn_t0 = vn_prior.iloc[-1]
                if pd.notna(vn_t0["vn_fwd_return_5d"]):
                    vn_fwd_5d = float(vn_t0["vn_fwd_return_5d"])
                    if fwd_5d is not None:
                        excess_5d = round(fwd_5d - vn_fwd_5d, 2)
                        abnormal_5d = round(fwd_5d - (beta_val * vn_fwd_5d), 2)
                        # Volatility-adjusted return (excess return scaled by 5-day expected volatility)
                        exp_vol_5d = float(vol_20d * np.sqrt(5))
                        risk_adj_5d = float(round(excess_5d / (exp_vol_5d + 1e-4), 2))

        # Primary Target: Direction (Based on Excess Return if available, else raw return)
        eval_ret = excess_5d if excess_5d is not None else fwd_5d
        if eval_ret is not None:
            if eval_ret >= 1.0:
                direction = "UP"
            elif eval_ret <= -1.0:
                direction = "DOWN"
            else:
                direction = "FLAT"
        else:
            direction = "UNKNOWN"

        # Auxiliary Target: Market Reaction Regime (Diagnostic, never main prediction target to prevent leakage)
        reaction_regime = "neutral_drift"
        if fwd_5d is not None:
            if short_term_sentiment == "positive":
                if fwd_5d >= 1.0:
                    reaction_regime = "congruent_bullish"
                elif fwd_5d <= -1.0:
                    reaction_regime = "counterfactual_sell_the_news"
            elif short_term_sentiment == "negative":
                if fwd_5d <= -1.0:
                    reaction_regime = "congruent_bearish"
                elif fwd_5d >= 1.0:
                    reaction_regime = "counterfactual_priced_in"

        labels = {
            "forward_return_1d": fwd_1d,
            "forward_return_5d": fwd_5d,
            "forward_return_20d": fwd_20d,
            "vnindex_return_5d": vn_fwd_5d,
            "excess_return_5d": excess_5d,
            "abnormal_return_5d": abnormal_5d,
            "risk_adjusted_return_5d": risk_adj_5d,
            "direction": direction,
            "reaction_regime": reaction_regime
        }

        return causal_time, market_context, labels


# -----------------------------------------------------------------------------
# 5. GROUNDED REASONING SCHEMA: EVIDENCE vs. MULTI-HORIZON IMPACT
# -----------------------------------------------------------------------------

def split_grounded_evidence_and_mechanism(
    summary_vi: Dict[str, str],
    summary_en: Dict[str, str],
    is_useful: bool,
    primary_catalyst: str
) -> Dict[str, Any]:
    """
    Decouples raw grounded facts from theoretical market transmission mechanisms
    and decomposes impact into 3 realistic dimensions (Fundamental, Sentiment, Long-term).
    """
    ev_vi = summary_vi.get("su_kien_va_thuc_the", "")

    mech_vi = f"{summary_vi.get('sac_thai_chien_luoc', '')} | {summary_vi.get('kenh_truyen_dan_thi_truong', '')}".strip(" |")

    # Multi-horizon impact dimensions
    if not is_useful:
        dimensions = {
            "fundamental": "neutral",
            "short_term_sentiment": "neutral",
            "long_term_business": "neutral"
        }
    elif any(neg in primary_catalyst for neg in ["loss", "decline", "sell", "penalty"]):
        dimensions = {
            "fundamental": "negative",
            "short_term_sentiment": "negative",
            "long_term_business": "neutral"
        }
    elif "stock_dividend" in primary_catalyst or "capital_increase" in primary_catalyst:
        dimensions = {
            "fundamental": "mixed",      # Dilution vs. Capital Adequacy
            "short_term_sentiment": "positive",  # High payout & bonus attraction
            "long_term_business": "positive"     # Stronger charter capital
        }
    elif "treasury_buyback" in primary_catalyst or "insider_buy" in primary_catalyst:
        dimensions = {
            "fundamental": "positive",
            "short_term_sentiment": "positive",
            "long_term_business": "positive"
        }
    else:
        dimensions = {
            "fundamental": "neutral",
            "short_term_sentiment": "neutral",
            "long_term_business": "neutral"
        }

    return {
        "grounded_evidence": [ev_vi] if ev_vi else [],
        "financial_mechanism": mech_vi,
        "impact_dimensions": dimensions
    }


# -----------------------------------------------------------------------------
# 6. UNIFIED OFFLINE ENRICHER FUNCTION (FROZEN PRODUCTION SCHEMA)
# -----------------------------------------------------------------------------

def extract_author(content: str, source: str = "") -> str:
    """
    Extracts journalist or editorial author from article tail or falls back to news source.
    """
    if not content or not isinstance(content, str):
        src_clean = "Vietstock" if "vietstock" in str(source).lower() else ("CafeF" if "cafef" in str(source).lower() else ("TinNhanhChungKhoan" if "tinnhanh" in str(source).lower() else str(source)))
        return f"Ban biên tập {src_clean}" if src_clean else "Không rõ"

    lines = [l.strip() for l in content.split("\n") if l.strip()]
    if not lines:
        src_clean = "Vietstock" if "vietstock" in str(source).lower() else ("CafeF" if "cafef" in str(source).lower() else ("TinNhanhChungKhoan" if "tinnhanh" in str(source).lower() else str(source)))
        return f"Ban biên tập {src_clean}" if src_clean else "Không rõ"

    # Scan last 4 lines of article
    for l in reversed(lines[-4:]):
        # 1. Matches: 'Tác giả: ...', 'Bài: ...', 'Theo ...', 'Nguồn: ...'
        m = re.match(r"^(?:Tác giả|Bài viết|Bài|Theo|Nguồn)\s*[:]\s*(.+)$", l, re.I)
        if m:
            val = m.group(1).strip()
            if 2 < len(val) < 50:
                return val
        # 2. Matches '(Theo ...)'
        m = re.match(r"^\((?:Theo|Nguồn)\s*([^)]+)\)$", l, re.I)
        if m:
            val = m.group(1).strip()
            if 2 < len(val) < 50:
                return f"Theo {val}"
        # 3. Capitalized Vietnamese Name (2 to 4 words)
        m = re.match(r"^([A-ZÀ-Ỹ][a-zà-ỹ]+(?:\s+[A-ZÀ-Ỹ][a-zà-ỹ]+){1,3})$", l)
        if m and len(l.split()) in [2, 3, 4] and not any(k in l.lower() for k in ["cổ phiếu", "thị trường", "ngân hàng", "công ty", "tổng cộng", "liên hệ", "báo cáo", "chứng khoán", "xem thêm", "đọc thêm"]):
            return l

    src_name = "Vietstock" if "vietstock" in str(source).lower() else ("CafeF" if "cafef" in str(source).lower() else ("TinNhanhChungKhoan" if "tinnhanh" in str(source).lower() else str(source)))
    return f"Ban biên tập {src_name}" if src_name else "Không rõ"


def enrich_single_article(
    raw_article: Dict[str, Any],
    market_engine: MarketContextEngine
) -> Dict[str, Any]:
    """
    Enriches one processed article into the Frozen Canonical Production Schema.
    """
    raw_content = raw_article.get("content", "")
    ticker = raw_article.get("ticker", "")
    title = raw_article.get("title", "")
    pub_time = str(raw_article.get("publish_time", ""))
    source_val = raw_article.get("source", "Unknown")
    is_useful = raw_article.get("is_useful", True)
    catalyst_type = raw_article.get("catalyst_type", "other")
    rejection_reason = raw_article.get("rejection_reason", "")
    num_feats = raw_article.get("numerical_features", {})
    sum_vi = raw_article.get("summary_vi", {})
    sum_en = raw_article.get("summary_en", {})

    # 1. Clean content
    cleaned_content = clean_article_content(raw_content, ticker, title)

    # 1b. Check ticker leaks and third-party custodian roles
    if is_obvious_ticker_leak_data(ticker, title, cleaned_content):
        is_useful = False
        catalyst_type = "administrative"
        rejection_reason = f"Tin tức ngoại cảnh bị kéo nhầm do trùng khớp alias ('{ticker}'). Không thuộc về doanh nghiệp mục tiêu."
    elif is_third_party_custodian(ticker, title, cleaned_content):
        is_useful = False
        catalyst_type = "administrative"
        rejection_reason = "Doanh nghiệp mục tiêu chỉ đóng vai trò ngân hàng/trung gian thanh toán thực hiện cưỡng chế tài khoản đối với bên thứ ba, không phải đối tượng chịu chế tài tài chính."
    elif is_counterparty_lending_resolution(ticker, title, cleaned_content):
        is_useful = False
        catalyst_type = "administrative"
        rejection_reason = "Nghị quyết HĐQT của doanh nghiệp khác về việc thiết lập hạn mức tín dụng/vay vốn tại ngân hàng mục tiêu. Doanh nghiệp mục tiêu chỉ đóng vai trò đối tác cấp tín dụng."
    elif any(w in title.lower() for w in ["đăng ký giao dịch trái phiếu", "hủy bỏ đăng ký giao dịch đối với trái phiếu", "tạm ngừng giao dịch đối với trái phiếu"]) and len(cleaned_content) < 300:
        is_useful = False
        catalyst_type = "administrative"
        rejection_reason = "Thông báo thủ tục hành chính định kỳ về việc đăng ký/hủy bỏ đăng ký giao dịch trái phiếu, không chứa thông tin tài chính trọng yếu."

    # 2. Extract Provenance & audit accounting
    provenance = locate_numerical_provenance(num_feats, cleaned_content)

    # 3. Map multi-label hierarchical catalyst
    catalysts = map_hierarchical_catalyst_multilabel(is_useful, catalyst_type, num_feats, title, sum_vi)

    # 4. Decoupled reasoning & multi-horizon impact
    grounded_reasoning = split_grounded_evidence_and_mechanism(
        sum_vi, sum_en, is_useful, catalysts["primary"]
    )

    # 5. Causal timing, market context, and labels
    sentiment_hint = grounded_reasoning["impact_dimensions"]["short_term_sentiment"]
    causal_time, market_context, labels = market_engine.get_market_and_labels(
        ticker, pub_time, sentiment_hint
    )

    # 6. Author and Publication Date extraction
    author_val = extract_author(raw_content, source_val)
    pub_date_val = pub_time[:10] if len(pub_time) >= 10 else causal_time.get("t0_date", "")

    # 7. Relevance Scope (company_specific vs sector vs macro vs incidental_mention vs irrelevant)
    scope_val = classify_relevance_scope(ticker, title, cleaned_content, catalyst_type, rejection_reason)

    # Return Frozen ML Schema
    return {
        "news": {
            "article_id": raw_article.get("index"),
            "ticker": ticker,
            "title": title,
            "relevance_scope": scope_val,
            "publish_time": pub_time,
            "date": pub_date_val,
            "author": author_val,
            "source": source_val,
            "url": raw_article.get("url"),
            "content": cleaned_content,
            "grounded_evidence": grounded_reasoning["grounded_evidence"],
            "financial_mechanism": grounded_reasoning["financial_mechanism"],
            "provenance_spans": provenance,
            "catalysts": catalysts,
            "impact_dimensions": grounded_reasoning["impact_dimensions"],
            "market_context": market_context,
            "causal_time": causal_time,
            "labels": labels,
            "metadata": {
                "raw_content_length": len(raw_content),
                "cleaned_content_length": len(cleaned_content),
                "relevance_scope": scope_val,
                "is_useful": is_useful,
                "rejection_reason": raw_article.get("rejection_reason", "")
            }
        }
    }
