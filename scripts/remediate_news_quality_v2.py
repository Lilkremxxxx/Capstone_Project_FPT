#!/usr/bin/env python3
"""
scripts/remediate_news_quality_v2.py
--------------------------------------------------------------------------------
Phase 3+4 Deterministic Quality Remediation Engine based on review.md v5.

Implements 7 Deterministic Validators:
1. SCALAR_SEMANTIC_VALIDATOR:
   - Money != automatically deal_value (strictly excludes fees, taxes, profits, etc.)
   - EBT vs EAT Migration (Accounting Sanity)
   - Co-occurring EBT extraction

2. EVENT_SUBJECT_VALIDATOR:
   - Target entity role classification (subject, intermediary, counterparty, mismatch)
   - Routine bond filings

3. BACKFILL_CONSISTENCY_VALIDATOR:
   - Atomic propagation: summary -> parsed fields -> mechanism -> evidence
   - Secondary catalysts audit
   - Metadata synchronization

4. CROSS_ENTITY_PROVENANCE_GUARD (NEW - review.md §1):
   - For each active monetary feature, validate source_sentence mentions the
     target ticker (or its aliases). If provenance attributes numbers from
     company B to company A's row, zero out that feature.

5. SECTOR_SCOPE_FEATURE_GUARD (NEW - review.md §5):
   - For scope=sector articles, zero out ALL company-level dense features
     unless provenance source_sentence explicitly mentions the target ticker.
   - Prevents sector aggregates from masquerading as company-specific features.

6. SPARSE_CONTENT_MECHANISM_GUARD (NEW - review.md §8):
   - For articles with content < 200 chars, mark financial_mechanism as
     hypothesis-only and strip speculative language not supported by source.

7. HOLDOUT_EXPORT (NEW - review.md §Freeze Gate):
   - Export 100-article diverse holdout across multiple tickers and categories
     for final acceptance testing.
--------------------------------------------------------------------------------
"""

import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

import sys
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.offline_enrichment_pipeline import (
    clean_article_content,
    classify_relevance_scope,
    is_obvious_ticker_leak_data,
    is_third_party_custodian,
    is_counterparty_lending_resolution
)

# -----------------------------------------------------------------------------
# 1. SUMMARY JSON PARSER & QUADRILLION PRECISION
# -----------------------------------------------------------------------------

def fix_quadrillion_precision(sum_vi: str, sum_en: str) -> str:
    """Replaces 'X trillion' with 'X quadrillion' when X is 'triệu tỷ' in Vietnamese."""
    if not sum_vi or not sum_en or not isinstance(sum_vi, str) or not isinstance(sum_en, str):
        return sum_en

    vi_matches = re.findall(r"(\d+(?:[.,]\d+)?)\s*triệu\s+tỷ", sum_vi, flags=re.I)
    if not vi_matches:
        if "triệu tỷ" in sum_vi.lower() and "trillion" in sum_en.lower():
            return re.sub(r"\btrillion\b", "quadrillion", sum_en, flags=re.I)
        return sum_en

    res_en = sum_en
    for num_str in vi_matches:
        num_norm = num_str.replace(",", ".")
        num_pat = re.escape(num_norm).replace(r"\.", r"[.,]")
        pat = rf"\b({num_pat})\s*trillion\b"
        res_en = re.sub(pat, r"\1 quadrillion", res_en, flags=re.I)

    return res_en


def parse_summary_json(json_str: str, lang: str = "vi") -> Tuple[str, str, str, str]:
    if not isinstance(json_str, str) or not json_str.strip():
        return "", "", "", ""
    try:
        d = json.loads(json_str)
    except Exception:
        return json_str, "", "", json_str

    if not isinstance(d, dict):
        return str(d), "", "", str(d)

    if lang == "vi":
        ev = (d.get("su_kien_va_thuc_the") or d.get("event_and_entities") or "")
        ctx = (d.get("sac_thai_chien_luoc") or d.get("strategic_context") or "")
        trans = (d.get("kenh_truyen_dan_thi_truong") or d.get("market_transmission_channel") or "")
    else:
        ev = (d.get("event_and_entities") or d.get("su_kien_va_thuc_the") or "")
        ctx = (d.get("strategic_context") or d.get("sac_thai_chien_luoc") or "")
        trans = (d.get("market_transmission_channel") or d.get("kenh_truyen_dan_thi_truong") or "")

    ev, ctx, trans = str(ev).strip(), str(ctx).strip(), str(trans).strip()
    full_text = " ".join([p for p in [ev, ctx, trans] if p]).strip()
    return ev, ctx, trans, full_text

# -----------------------------------------------------------------------------
# 2. VALIDATOR 1: SCALAR SEMANTIC VALIDATION RULES
# -----------------------------------------------------------------------------

DEAL_TRIGGERS = [
    "thương vụ", "mua bán sáp nhập", "m&a", "chuyển nhượng cổ phần", "chuyển nhượng phần vốn",
    "chuyển nhượng dự án", "mua lại cổ phần", "mua lại dự án", "thoái vốn", "góp vốn", "rót vốn",
    "phát hành trái phiếu", "chào bán trái phiếu", "phát hành riêng lẻ", "chào bán riêng lẻ",
    "chào bán cổ phiếu", "huy động vốn", "vay hợp vốn", "tổng mức đầu tư", "quy mô đầu tư",
    "vốn đầu tư dự án", "giá trị hợp đồng", "gói thầu", "mua lại cổ phiếu quỹ", "mua cổ phiếu quỹ",
    "chào mua công khai", "chào bán thêm", "phát hành thêm", "phát hành esop",
    "chuyển nhượng", "phát hành", "chào bán"
]
NON_DEAL_TRIGGERS = [
    # Bank loan / credit facility / borrowing (not M&A equity deal)
    "khoản vay", "vay vốn", "vay tối đa", "hạn mức tín dụng", "vay tại ngân hàng", "vay ngân hàng", "hạn mức vay", "thấu chi", "hợp đồng tín dụng",
    # Receivables / payables / debt
    "khoản phải thu", "phải thu", "phải trả", "nợ phải trả", "công nợ", "khoản nợ", "nợ khó đòi",
    # Dividends / Payouts (must not be generic deal_value_vnd)
    "cổ tức", "chia cổ tức", "trả cổ tức", "chi trả cổ tức", "tạm ứng cổ tức", "thanh toán cổ tức", "tỷ lệ cổ tức", "payout", "trả tiền mặt", "chia thưởng",
    # Secondary market trading / liquidity / foreign flow
    "khối ngoại", "mua ròng", "bán ròng", "tự doanh", "thanh khoản", "khớp lệnh", "khối lượng giao dịch", "toàn sàn", "toàn thị trường", "vn-index", "vnindex", "chốt phiên", "phiên giao dịch", "phiên hôm nay", "tăng trần", "giảm sàn", "room ngoại",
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
    "giá gas", "giá xăng", "giá dầu", "giá heo", "heo hơi", "đồng/kg", "giá vé", "vé máy bay", "giá vàng", "giá gạo",
    # NPL / Sector aggregates / Balance sheet items (review.md §2)
    "nợ xấu", "tổng nợ xấu", "tổng tài sản", "tổng dư nợ", "dư nợ tín dụng", "tổng huy động", "nim", "casa",
]

def is_valid_deal_value(val: float, title: str, src_sentence: str, ticker: str = "") -> bool:
    """Validates whether a numerical scalar is legitimately a corporate deal / transaction."""
    if val is None or pd.isna(val) or val <= 0:
        return False

    combined = f"{(title or '')} {(src_sentence or '')}".lower()

    if any(junk in combined for junk in NON_DEAL_TRIGGERS):
        return False

    # Below 50M VND without explicit security context cannot be a corporate deal
    if val < 50_000_000 and not any(k in combined for k in ["cổ phiếu", "trái phiếu", "chào bán"]):
        return False

    if not any(k in combined for k in DEAL_TRIGGERS):
        return False

    return True

# -----------------------------------------------------------------------------
# 3. CROSS-ENTITY PROVENANCE GUARD (review.md §1)
# -----------------------------------------------------------------------------

SECURITIES_ARMS = {
    'ACB': ['acbs', 'chứng khoán acb'],
    'BID': ['bsc', 'chứng khoán bidv', 'chứng khoán ngân hàng đầu tư'],
    'CTG': ['cts', 'chứng khoán vietinbank', 'chứng khoán công thương'],
    'TCB': ['tcbs', 'chứng khoán kỹ thương', 'chứng khoán techcombank'],
    'VCB': ['vcbs', 'chứng khoán vietcombank', 'chứng khoán ngoại thương'],
    'VPB': ['vpbanks', 'chứng khoán vpbank'],
    'MBB': ['mbs', 'chứng khoán mb', 'chứng khoán quân đội'],
    'HDB': ['hds', 'hdbs', 'chứng khoán hd', 'chứng khoán hdbank'],
    'TPB': ['tps', 'chứng khoán tiên phong'],
    'SHB': ['shbs', 'chứng khoán sài gòn - hà nội'],
    'SSI': ['ssi research', 'bộ phận phân tích ssi', 'khối nghiên cứu ssi'],
    'VND': ['vndirect research', 'bộ phận nghiên cứu vndirect'],
    'VCI': ['vietcap research', 'bộ phận nghiên cứu vietcap'],
}

def is_broker_analyst_leak(src_text: str, ticker: str) -> bool:
    """Checks if the target ticker is merely acting as a broker/research analyst for another firm."""
    if not src_text:
        return False
    src_low = src_text.lower()
    t = ticker.strip().upper()
    arms = SECURITIES_ARMS.get(t, [])
    has_arm = any(re.search(rf'\b{re.escape(a)}\b', src_low) for a in arms)
    if not has_arm:
        if re.search(rf'(?:báo cáo|nhận định|khuyến nghị|dự báo|ước tính|phân tích)\s+của\s+(?:chứng khoán|ctck)\s+{t.lower()}\b', src_low):
            has_arm = True

    if has_arm:
        stock_codes = [m for m in re.findall(r'\b[A-Z]{3}\b', src_text) if m != t and m not in ['VND', 'USD', 'BCTC', 'KQKD', 'HOSE', 'HNX', 'UPCOM', 'ĐHĐCĐ', 'HDQT', 'NII', 'NPL', 'CASA', 'LNTT', 'LNST', 'EBT', 'EAT']]
        other_subjects = re.findall(r'(?:ctcp|tập đoàn|công ty|ngân hàng|doanh nghiệp)\s+([A-ZÀ-Ỹa-zà-ỹ0-9\s.,-]+?)(?:\s*\((?:hose|hnx|upcom)?\s*:?\s*([a-z]{3})\)|\s+ghi nhận|\s+đạt|\s+báo lãi|\s+ước đạt|\s+dự kiến)', src_text, re.I)
        if stock_codes or other_subjects:
            return True
    return False

def is_other_stock_volume_or_ownership(src_text: str, ticker: str, feat_key: str) -> bool:
    """Checks if trading volume or equity ownership belongs to a non-target stock (e.g. DXG selling LDG)."""
    if feat_key not in ['shares_volume', 'ownership_pct_target', 'ownership_pct_change']:
        return False
    t_upper = ticker.strip().upper()
    other_stock_matches = re.findall(r'(?:cổ phiếu|cp|cổ phần|vốn)\s+([A-Z]{3})\b', src_text)
    for ost in other_stock_matches:
        if ost != t_upper and ost not in ['VND', 'USD', 'BCTC', 'KQKD', 'HOSE', 'HNX', 'UPCOM', 'ĐHĐCĐ', 'HDQT']:
            target_stock = re.search(rf'(?:cổ phiếu|cp|cổ phần|vốn)\s+{re.escape(t_upper)}\b', src_text)
            if not target_stock:
                return True
    return False

# -----------------------------------------------------------------------------
# SUBSIDIARY HIERARCHY & DETECTOR (review.md §1: subsidiary fact != parent scalar)
# -----------------------------------------------------------------------------

KNOWN_SUBSIDIARY_MAP = {
    'CII': {
        'tickers': {'CEE', 'LGC', 'NBB'},
        'phrases': [
            'cầu đường cii', 'cii b&r', 'xây dựng hạ tầng cii', 'cii e&c',
            'bot ninh thuận', 'bot trung lương', 'xa lộ hà nội', 'bot xa lộ hà nội',
            'đầu tư cầu đường cii', 'đầu tư xây dựng hạ tầng cii', 'năm bảy bảy'
        ]
    },
    'FPT': {
        'tickers': {'FRT', 'FOX', 'FTS'},
        'phrases': [
            'fpt retail', 'bán lẻ fpt', 'fpt telecom', 'viễn thông fpt',
            'fpt online', 'fpt software', 'long châu', 'chứng khoán fpt'
        ]
    },
    'VIC': {
        'tickers': {'VHM', 'VRE', 'VFS'},
        'phrases': [
            'vinfast', 'vinhomes', 'vincom retail', 'vinsmart', 'vinpearl',
            'vinmec', 'vinschool', 'bất động sản vinhomes'
        ]
    },
    'MSN': {
        'tickers': {'MCH', 'MSR', 'MML'},
        'phrases': [
            'masan consumer', 'tiêu dùng masan', 'masan meatlife',
            'masan high-tech', 'wincommerce', 'winmart', 'phúc long'
        ]
    },
    'GAS': {
        'tickers': {'PGD', 'PGS', 'PVG', 'CNG'},
        'phrases': ['pv gas south', 'pv gas d', 'pv gas city', 'cng việt nam', 'khí miền nam']
    },
    'GEX': {
        'tickers': {'VGC', 'GEE'},
        'phrases': ['gelex electric', 'thiết bị điện gelex', 'viglacera', 'cadivi', 'thibidi']
    },
    'DXG': {
        'tickers': {'DXS'},
        'phrases': ['đất xanh services', 'dịch vụ bất động sản đất xanh', 'đất xanh miền bắc', 'đất xanh miền trung']
    },
    'VJC': {
        'tickers': set(),
        'phrases': ['vietjet thái', 'thai vietjet']
    },
    'ACB': {
        'tickers': {'ACBS'},
        'phrases': ['chứng khoán acb', 'chứng khoán acbs', 'acbs']
    },
    'TCB': {
        'tickers': {'TCBS'},
        'phrases': ['chứng khoán kĩ thương', 'chứng khoán kỹ thương', 'tcbs']
    },
    'MBB': {
        'tickers': {'MBS'},
        'phrases': ['chứng khoán mb', 'mbs', 'mbbank campuchia']
    },
    'VPB': {
        'tickers': {'VPBankS'},
        'phrases': ['chứng khoán vpbank', 'vpbanks', 'fe credit']
    },
    'SSI': {
        'tickers': set(),
        'phrases': ['quản lý quỹ ssi', 'ssiam']
    }
}

def is_subsidiary_fact_leak(ticker: str, feat_key: str, src_sentence: str, content: str = "", title: str = "") -> Tuple[bool, str]:
    """Detects whether a quantitative fact belongs to a subsidiary rather than the parent company."""
    if not src_sentence:
        return False, "valid"

    t_upper = ticker.strip().upper()
    src_low = src_sentence.lower()
    title_low = (title or "").lower()

    # 1. Target-specific known subsidiary check
    sub_info = KNOWN_SUBSIDIARY_MAP.get(t_upper)
    if sub_info:
        for st in sub_info.get('tickers', set()):
            if re.search(rf'\b{st}\b', src_sentence):
                if not any(k in src_low for k in [f'{t_upper.lower()} hợp nhất', f'công ty mẹ {t_upper.lower()}', f'toàn {t_upper.lower()}']):
                    return True, f'subsidiary_ticker_{st}'

        for sp in sub_info.get('phrases', []):
            if sp in src_low or (sp in title_low and not any(k in src_low for k in [f'{t_upper.lower()} hợp nhất', f'toàn tập đoàn'])):
                if not any(k in src_low for k in [f'{t_upper.lower()} hợp nhất', f'công ty mẹ {t_upper.lower()}', f'toàn tập đoàn {t_upper.lower()}']):
                    return True, f'subsidiary_phrase_{sp}'

    # 2. General syntactic subsidiary indicators in Vietnamese
    gen_sub_patterns = [
        re.compile(rf'(?:công ty con|công ty thành viên|đơn vị thành viên|công ty liên kết)\s+(?:của|thuộc)?\s*([a-z0-9\s.,-]+)', re.I),
        re.compile(r'([a-z0-9\s.,-]+?)\s+(?:của|thuộc)\s+(?:ctcp|tập đoàn|ngân hàng)?\s*' + re.escape(t_upper.lower()), re.I)
    ]
    for pat in gen_sub_patterns:
        m = pat.search(src_low)
        if m:
            sub_name = m.group(1).strip()
            aliases = _get_ticker_aliases(t_upper)
            if not any(a in sub_name for a in aliases):
                return True, 'general_subsidiary_indicator'

    # 3. Distinct ticker in parentheses or header: (HOSE: XYZ), (mã XYZ) where XYZ != ticker
    m_other_ticker = re.findall(r'(?:(?:HOSE|HNX|UPCoM)\s*:\s*|mã\s+(?:chứng\s+khoán\s+)?)([A-Z]{3})\b', src_sentence)
    for ot in m_other_ticker:
        if ot != t_upper and ot not in ['VND', 'USD', 'BCTC', 'KQKD', 'ĐHCĐ', 'HDQT']:
            return True, f'distinct_ticker_in_source_{ot}'

    return False, "valid"

# Ticker -> list of lowercase aliases that indicate this company is the subject
ENTITY_ALIASES = {
    'ACB': ['acb', 'á châu', 'ngân hàng á châu', 'asia commercial'],
    'BID': ['bid', 'bidv', 'ngân hàng đầu tư', 'ngân hàng đầu tư và phát triển', 'ngân hàng tmcp đầu tư và phát triển'],
    'CTG': ['ctg', 'vietinbank', 'ngân hàng công thương', 'ngân hàng tmcp công thương'],
    'TCB': ['tcb', 'techcombank'],
    'VCB': ['vcb', 'vietcombank', 'ngân hàng ngoại thương', 'ngân hàng tmcp ngoại thương'],
    'VPB': ['vpb', 'vpbank'],
    'MBB': ['mbb', 'mbbank', 'mb bank', 'ngân hàng quân đội', 'ngân hàng tmcp quân đội'],
    'STB': ['stb', 'sacombank'],
    'HDB': ['hdb', 'hdbank', 'hd bank', 'phát triển tphcm'],
    'TPB': ['tpb', 'tpbank', 'tiên phong'],
    'VIB': ['vib', 'ngân hàng quốc tế', 'ngân hàng quốc tế việt nam', 'ngân hàng tmcp quốc tế'],
    'SHB': ['shb', 'sài gòn - hà nội'],
    'LPB': ['lpb', 'liên việt', 'lienvietpostbank'],
    'MSB': ['msb', 'ngân hàng hàng hải', 'ngân hàng tmcp hàng hải'],
    'SSB': ['ssb', 'đông nam á', 'seabank'],
    'OCB': ['ocb', 'ngân hàng phương đông', 'ngân hàng tmcp phương đông'],
    'EIB': ['eib', 'eximbank'],
    'BAB': ['bab', 'bắc á'],
    'NAB': ['nab', 'nam á'],
    'BVB': ['bvb', 'bản việt'],
    # Non-bank tickers in universe
    'FPT': ['fpt', 'tập đoàn fpt', 'công nghệ fpt'],
    'VNM': ['vnm', 'vinamilk', 'sữa việt nam'],
    'VIC': ['vic', 'vingroup', 'tập đoàn vingroup'],
    'VHM': ['vhm', 'vinhomes'],
    'HPG': ['hpg', 'hòa phát', 'thép hòa phát'],
    'NKG': ['nkg', 'nam kim', 'thép nam kim'],
    'PDR': ['pdr', 'phát đạt', 'bất động sản phát đạt'],
    'DXG': ['dxg', 'đất xanh', 'tập đoàn đất xanh'],
    'FRT': ['frt', 'fpt retail', 'bán lẻ fpt'],
    'DCM': ['dcm', 'đạm cà mau', 'phân bón cà mau', 'phân bón dầu khí cà mau'],
    'PNJ': ['pnj', 'vàng bạc đá quý phú nhuận'],
    'GAS': ['gas', 'pvgas', 'pv gas', 'tổng công ty khí việt nam'],
    'PLX': ['plx', 'petrolimex', 'tập đoàn xăng dầu'],
    'SSI': ['ssi', 'chứng khoán ssi', 'chứng khoán sài gòn'],
    'VND': ['vnd', 'vndirect', 'chứng khoán vndirect'],
    'HCM': ['hsc', 'chứng khoán tp.hcm', 'chứng khoán hcm', 'chứng khoán tp hồ chí minh', 'ctck hcm', 'cổ phiếu hcm'],
    'REE': ['ree', 'cơ điện lạnh ree', 'ctcp cơ điện lạnh'],
    'KDH': ['kdh', 'khang điền'],
    'NLG': ['nlg', 'nam long'],
    'DGC': ['dgc', 'đức giang'],
    'BCM': ['bcm', 'becamex'],
    'KBC': ['kbc', 'kinh bắc'],
    'ITA': ['ita', 'tân tạo'],
    'HAH': ['hah', 'hải an'],
    'MSN': ['msn', 'masan', 'tập đoàn masan'],
    'SAB': ['sab', 'sabeco', 'bia sài gòn'],
    'TCH': ['tch', 'hoàng huy'],
    'VRE': ['vre', 'vincom retail'],
    'GVR': ['gvr', 'tập đoàn công nghiệp cao su việt nam'],
    'MWG': ['mwg', 'thế giới di động'],
    'VCI': ['vci', 'vietcap', 'chứng khoán bản việt', 'chứng khoán vietcap'],
    'NVL': ['nvl', 'novaland'],
    'HAG': ['hag', 'hoàng anh gia lai'],
    'BVH': ['bvh', 'bảo việt'],
    'SBT': ['sbt', 'thành thành công biên hòa', 'ttc agri'],
    'CII': ['cii', 'đầu tư hạ tầng kỹ thuật'],
    'DPM': ['dpm', 'đạm phú mỹ'],
    'GMD': ['gmd', 'gemadept'],
    'HSG': ['hsg', 'hoa sen', 'thép hoa sen'],
    'POW': ['pow', 'pv power', 'điện lực dầu khí'],
    'PVD': ['pvd', 'khoan dầu khí'],
    'VJC': ['vjc', 'vietjet'],
    # Extra common tickers appearing in roundups
    'VSC': ['vsc', 'container việt nam'],
    'IDC': ['idc', 'idico'],
    'KPF': ['kpf'],
    'LAF': ['laf'],
    'THG': ['thg'],
    'SVN': ['svn'],
    'DAE': ['dae'],
    'BST': ['bst'],
    'FLC': ['flc', 'flchomes'],
    'THAIHOLDINGS': ['thaiholdings', 'bầu thụy'],
    'PET': ['pet', 'dịch vụ tổng hợp dầu khí'],
    'KDC': ['kdc', 'kido'],
}

NEGATIVE_TARGET_ALIASES = {
    'FPT': ['fpt retail', 'bán lẻ fpt', 'bán lẻ kỹ thuật số fpt', 'frt', 'long châu', 'nhà thuốc long châu'],
    'DXG': ['đất xanh services', 'dxs', 'dịch vụ bất động sản đất xanh'],
    'VIC': ['vincom retail', 'vre', 'vinfast', 'vfs', 'vinhomes', 'vhm'],
    'VHM': ['vincom retail', 'vre', 'vinfast', 'vfs'],
}


def _get_ticker_aliases(ticker: str) -> List[str]:
    """Returns lowercase aliases for a ticker, including the ticker itself."""
    t = ticker.strip().upper()
    base = [t.lower()]
    if t in ENTITY_ALIASES:
        base.extend(ENTITY_ALIASES[t])
    return list(set(base))


def _source_mentions_ticker(source_sentence: str, ticker: str) -> bool:
    """Check if a provenance source sentence mentions the target ticker or any of its aliases."""
    if not source_sentence:
        return False
    src_low = source_sentence.lower()
    aliases = _get_ticker_aliases(ticker)
    return any(re.search(rf"\b{re.escape(a)}\b", src_low) for a in aliases)


def parse_vietnamese_number(num_str: str) -> float:
    """Parses Vietnamese formatted financial numbers distinguishing decimals from thousand separators."""
    s = num_str.strip()
    if ',' in s and '.' in s:
        if s.rfind(',') > s.rfind('.'):
            s = s.replace('.', '').replace(',', '.')
        else:
            s = s.replace(',', '')
    elif ',' in s:
        parts = s.split(',')
        if len(parts) == 2 and len(parts[1]) in [1, 2]:
            s = s.replace(',', '.')
        else:
            s = s.replace(',', '')
    elif '.' in s:
        parts = s.split('.')
        if len(parts) == 2 and len(parts[1]) in [1, 2]:
            pass
        else:
            s = s.replace('.', '')
    return float(s)


def is_title_dedicated_to_ticker(title: str, ticker: str) -> bool:
    """Check if the article title is focused primarily on the target ticker."""
    t_upper = ticker.strip().upper()
    aliases = _get_ticker_aliases(t_upper)
    title_lower = (title or "").lower()
    roundup_kws = ['sự kiện chứng khoán', 'điểm tin', 'top 10', 'khối ngoại', 'bản tin', 'nhận định thị trường', 'chuyển động thị trường', 'theo dấu dòng tiền', 'tổng hợp']
    if any(k in title_lower for k in roundup_kws):
        return False
    brokers = {'SSI', 'VND', 'HCM', 'VCI', 'MBS', 'BSC', 'BSI', 'CTS', 'SHS', 'FTS', 'AGR', 'VDS', 'TVS', 'ORS', 'APG', 'VIX'}
    other_peer_found = 0
    broker_found = 0
    for ot, o_aliases in ENTITY_ALIASES.items():
        if ot != t_upper and any(re.search(rf'\b{re.escape(a)}\b', title_lower) for a in o_aliases):
            if ot in brokers:
                broker_found += 1
            else:
                other_peer_found += 1
    if other_peer_found >= 1 or broker_found >= 2:
        return False
    return any(re.search(rf'\b{re.escape(a)}\b', title_lower) for a in aliases)



def is_third_party_subject(title: str, ticker: str) -> bool:
    """Check if title shows another company is subject while target bank is only a portfolio holding or creditor."""
    if not title:
        return False
    t_upper = ticker.strip().upper()
    aliases = _get_ticker_aliases(t_upper)
    title_clean = re.sub(r'[\"“”\'«»]', '', title).lower()

    # If title is dedicated to ticker, it is NEVER a third-party subject
    if is_title_dedicated_to_ticker(title, t_upper):
        return False

    # If the title refers to target company leadership, insiders, or major shareholders trading target stock
    insider_or_fund_terms = [
        'tổng giám đốc', 'tgđ', 'phó tgđ', 'phó tổng', 'chủ tịch', 'hđqt',
        'thành viên hđqt', 'ban kiểm soát', 'kế toán trưởng', 'người nội bộ',
        'người liên quan', 'cổ đông', 'cổ đông lớn', 'quỹ ngoại', 'khối ngoại',
        'nhà đầu tư', 'dragon capital', 'pyn elite', 'scic', 'vina capital'
    ]
    if any(k in title_clean for k in insider_or_fund_terms) and any(re.search(rf'\b{re.escape(a)}\b', title_clean) for a in aliases):
        return False

    # If title starts with target company's corporate name
    if any(re.search(rf'^\s*(?:ctcp\s+)?{re.escape(a)}\b', title_clean) for a in aliases):
        return False

    # 1. Genuine third-party corporate portfolio holding (another corporation investing in target shares)
    t_regex_pat = '|'.join([re.escape(a) for a in aliases])
    if re.search(rf'(?:trích lập dự phòng|ôm(?:\s+full)?|gồng lỗ|lỗ gần|danh mục tự doanh)\s+.*?\b({t_regex_pat})\b', title_clean):
        # Ensure it is another corporation, not an investor/fund or target leader
        if not any(k in title_clean for k in ['nhà đầu tư', 'quỹ', 'cổ đông', 'lãnh đạo', 'chủ tịch', 'tgđ', 'tổng giám đốc']):
            return True

    # 2. Company paying off debt to target bank (target bank is merely the creditor)
    if re.search(rf'(?:trả hết nợ|thanh toán nợ|tất toán nợ|trả nợ vay)\s+(?:tại|cho|ở)?\s*.*?\b({t_regex_pat})\b', title_clean):
        if not any(k in title_clean for k in ['áp lực', 'kế hoạch', 'huy động', 'phát hành', 'đáo hạn', 'trái phiếu']):
            return True

    return False


# -----------------------------------------------------------------------------
# 1.5. MARKET & SECTOR AGGREGATE DETECTOR (General Multi-Sector Guard)
# -----------------------------------------------------------------------------

MARKET_SECTOR_AGGREGATE_PHRASES = [
    # Exchange / Market-wide aggregates
    'trên hose', 'trên hnx', 'trên upcom', 'toàn sàn', 'toàn thị trường', 'toàn hệ thống', 'toàn khối',
    'khối ngoại bán ròng trên', 'khối ngoại mua ròng trên',
    'thanh khoản thị trường', 'thanh khoản toàn thị trường', 'dư nợ margin toàn thị trường',
    # Banking industry aggregates
    '28 ngân hàng', '27 ngân hàng', '29 ngân hàng', 'toàn ngành ngân hàng', 'hệ thống ngân hàng',
    'các ngân hàng', 'các nhà băng', 'thanh khoản ngành', 'nợ xấu toàn ngành', 'nợ xấu ngân hàng',
    # Steel & Construction materials
    'tổng lợi nhuận ngành thép', 'lợi nhuận ngành thép', 'ngành thép', 'các doanh nghiệp thép',
    'nhóm thép', 'thị trường thép', 'toàn ngành vật liệu', 'ngành vật liệu xây dựng', 'sản lượng toàn ngành',
    # Real estate & Construction
    'ngành bất động sản', 'ngành bđs', 'doanh nghiệp bđs', 'doanh nghiệp địa ốc', 'thị trường bđs',
    'ngành xây dựng', 'toàn ngành xây dựng', 'cơn bĩ cực ngành bđs',
    # Securities & Finance
    'ngành chứng khoán', 'các công ty chứng khoán', 'nhóm chứng khoán', 'thị phần toàn ngành',
    'tổng lợi nhuận ngành chứng khoán', 'lợi nhuận ngành chứng khoán',
    # Retail, Consumer, Agriculture, Energy, Chemicals
    'ngành bán lẻ', 'thị trường bán lẻ', 'toàn ngành bán lẻ',
    'ngành dầu khí', 'nhóm dầu khí', 'thị trường dầu khí',
    'ngành phân bón', 'thị trường phân bón', 'ngành thủy sản', 'ngành dệt may',
    # General industry aggregates
    'tổng lợi nhuận ngành', 'lợi nhuận toàn ngành', 'lợi nhuận ngành', 'doanh thu toàn ngành',
    'tăng trưởng toàn ngành', 'sản lượng ngành', 'toàn ngành'
]


def is_sector_or_market_aggregate(src_text: str, ticker: str, feat_key: str, val=None) -> Tuple[bool, str]:
    """Detects if a provenance fact belongs to market/exchange aggregates or industry totals."""
    if not src_text:
        return False, "valid"
    t_upper = ticker.strip().upper()
    aliases = _get_ticker_aliases(t_upper)
    src_low = src_text.lower()

    # 1. Multi-line provenance: if aggregate is in one line and ticker is only in another line
    lines = [l.strip() for l in src_low.split('\n') if l.strip()]
    if len(lines) > 1:
        for line in lines:
            if any(term in line for term in ['trên hose', 'trên hnx', 'toàn sàn', 'toàn thị trường', 'tổng lợi nhuận ngành', 'ngành thép']) or re.search(r'\b(?:2[0-9]|3[0-9])\s*ngân hàng\b', line):
                has_t = any(re.search(rf'\b{re.escape(a)}\b', line) for a in aliases)
                if not has_t:
                    return True, 'aggregate_in_peer_line'

    # 2. Check multi-bank aggregate regex
    if re.search(r'\b(?:2[0-9]|3[0-9])\s*ngân hàng\b', src_low):
        if not any(f'riêng {a}' in src_low for a in aliases):
            return True, 'multi_bank_aggregate'

    # 3. Check for presence of aggregate phrases
    matched = [term for term in MARKET_SECTOR_AGGREGATE_PHRASES if term in src_low]
    if matched:
        company_bound = False
        for a in aliases:
            if any(pat in src_low for pat in [
                f'riêng {a}', f'{a} đạt', f'{a} ghi nhận', f'{a} tăng', f'{a} giảm',
                f'{a} lãi', f'{a} lỗ', f'{a} doanh thu', f'{a} khớp', f'{a} phát hành',
                f'cổ phiếu {a}', f'cp {a}', f'lãi ròng của {a}', f'lợi nhuận của {a}',
                f'doanh thu của {a}', f'lợi nhuận sau thuế của {a}', f'thép {a}', f'ngân hàng {a}'
            ]):
                company_bound = True
                break
        if not company_bound:
            return True, 'sector_aggregate_not_company'

    # 4. Feature-specific rules
    if feat_key == 'shares_volume':
        if any(term in src_low for term in ['trên hose', 'trên hnx', 'toàn sàn', 'toàn thị trường', 'khối ngoại bán ròng', 'khối ngoại mua ròng', 'mua ròng', 'bán ròng', 'toàn ngành', 'thanh khoản']):
            if not any(k in src_low for k in [f'riêng {a}' for a in aliases] + [f'{a} khớp lệnh' for a in aliases] + [f'{a} phát hành' for a in aliases]):
                return True, 'exchange_or_flow_volume_not_company'

    if feat_key in ['net_profit_vnd', 'pre_tax_profit_vnd', 'yoy_growth_pct']:
        if any(term in src_low for term in ['tổng lợi nhuận ngành', 'lợi nhuận toàn ngành', 'lợi nhuận ngành thép', 'lợi nhuận ngành ngân hàng', 'lợi nhuận ngành bđs', 'ngành vật liệu xây dựng', 'toàn ngành', 'tổng nợ xấu', 'tổng dư nợ']):
            company_bound = any(f'riêng {a}' in src_low or f'{a} đạt' in src_low or f'{a} báo lãi' in src_low for a in aliases)
            if not company_bound:
                return True, 'sector_profit_not_company'

    return False, "valid"


def should_keep_sector_financial(src_text: str, ticker: str, feat_key: str) -> bool:
    """Validates whether a financial scalar in a sector article genuinely belongs to the standalone company."""
    if not src_text:
        return False
    src_low = src_text.lower()
    t = ticker.strip().upper()
    aliases = _get_ticker_aliases(t)

    # 1. Multi-bank / industry aggregate phrases
    if re.search(r'\b(?:2[0-9]|3[0-9])\s*ngân hàng\b', src_low):
        return False
    if any(k in src_low for k in [
        'toàn ngành', 'toàn hệ thống', 'toàn sàn', 'toàn thị trường', 'tổng lợi nhuận',
        'lợi nhuận toàn ngành', 'lợi nhuận ngành', 'doanh thu toàn ngành', 'tổng thu nhập',
        'nợ xấu ngành', 'dư nợ ngành', 'tín dụng toàn ngành', 'tăng trưởng toàn ngành',
        'khối ngoại', 'tự doanh', 'thanh khoản', 'vốn hóa', 'bức tranh'
    ]):
        return False

    # 2. Comparison phrases where ticker is benchmark
    if any(k in src_low for k in [f'thấp hơn cả {t.lower()}', f'cao hơn cả {t.lower()}', f'sau {t.lower()}', f'kém {t.lower()}', f'vượt {t.lower()}']):
        return False

    # 3. Check broker analyst leak
    if is_broker_analyst_leak(src_text, t):
        return False

    # 4. Check standalone reporting
    has_standalone = False
    for a in aliases:
        if any(pat in src_low for pat in [
            f'{a} đạt', f'{a} báo lãi', f'{a} ghi nhận', f'{a} mang về',
            f'lợi nhuận của {a}', f'lãi ròng của {a}', f'doanh thu của {a}',
            f'lũy kế cả năm của {a}', f'lợi nhuận trước thuế {a} đạt',
            f'lợi nhuận {a} đạt', f'kết quả của {a}'
        ]):
            has_standalone = True
            break

    if not has_standalone:
        if any(src_text.startswith(f'{a}\n') or src_text.startswith(f'{a.upper()}\n') for a in aliases):
            has_standalone = True

    return has_standalone


def check_fact_validity(ticker: str, feat_key: str, entry: dict, content: str, title: str) -> Tuple[bool, str]:
    """Strictly validates whether a provenance fact belongs to the target company."""
    if not entry or not isinstance(entry, dict):
        return False, 'no_entry'
    src = str(entry.get('source_sentence', '')).strip()
    if not src:
        return False, 'empty_source'

    t_upper = ticker.strip().upper()
    target_aliases = _get_ticker_aliases(t_upper)
    title_dedicated = is_title_dedicated_to_ticker(title, t_upper)

    # 1. Expand short source sentence using content
    expanded_src = src
    if len(src) < 100 or '\n' in src:
        for line in content.split('\n'):
            if src in line and len(line.strip()) > len(expanded_src):
                expanded_src = line.strip()
                break

    src_lower = expanded_src.lower()

    # 2. Broker / Analyst Report Leak Check (e.g. ACBS analyzing Gemadept)
    if is_broker_analyst_leak(expanded_src, t_upper):
        return False, 'broker_analyst_leak'

    # 3. Other stock trading volume / equity ownership leak (e.g. DXG selling LDG shares)
    if is_other_stock_volume_or_ownership(expanded_src, t_upper, feat_key):
        return False, 'other_stock_leak'

    # 3.5. Subsidiary Fact Leak Check (review.md §1: subsidiary fact != parent scalar)
    is_sub_leak, sub_reason = is_subsidiary_fact_leak(t_upper, feat_key, expanded_src, content, title)
    if is_sub_leak:
        return False, sub_reason

    # 4. Check negative aliases for ticker (e.g. FPT Retail when ticker is FPT)
    neg_aliases = NEGATIVE_TARGET_ALIASES.get(t_upper, [])
    for na in neg_aliases:
        if na in src_lower:
            if not any(k in src_lower for k in ['tập đoàn fpt', 'fpt hợp nhất', 'ctcp fpt', 'toàn tập đoàn']):
                return False, f'negative_alias_{na}'

    # 5. Target ticker check
    has_target = any(re.search(rf'\b{re.escape(a)}\b', src_lower, re.I) for a in target_aliases)
    if not has_target:
        # Check other entity mention in sentence
        other_entity_in_sentence = False
        for ot, o_al in ENTITY_ALIASES.items():
            if ot != t_upper and any(re.search(rf'\b{re.escape(a)}\b', src_lower) for a in o_al):
                other_entity_in_sentence = True
                break

        if not other_entity_in_sentence:
            for other_code in re.findall(r'\b[A-Z]{3}\b', expanded_src):
                if other_code != t_upper and other_code not in ['VND', 'USD', 'BCTC', 'KQKD', 'HOSE', 'HNX', 'UPCOM', 'ĐHĐCĐ', 'HDQT', 'NII', 'NPL', 'CASA', 'LNTT', 'LNST', 'EBT', 'EAT']:
                    other_entity_in_sentence = True
                    break

        corporate_kws = ['ngân hàng', 'công ty', 'tập đoàn', 'công ty mẹ', 'doanh nghiệp', 'toàn hệ thống', 'hợp nhất', 'đại hội đồng cổ đông', 'đhđcđ', 'kế hoạch năm', 'lũy kế', 'doanh thu', 'lợi nhuận', 'lãi ròng']
        has_corp = any(re.search(rf'\b{k}\b', src_lower) for k in corporate_kws)
        if title_dedicated and not other_entity_in_sentence and has_corp:
            has_target = True
        else:
            return False, 'target_not_in_source'

    # 6. Check if target ticker is only an object / preposition
    t_regex_pat = '|'.join([re.escape(a) for a in target_aliases])
    prep_patterns = [
        re.compile(rf'(?:ôm(?:\s+full)?|nắm giữ|đầu tư|danh mục|mua vào|bán ra)\s+(?:cổ phiếu|cp)\s+.*?\b({t_regex_pat})\b', re.I),
        re.compile(rf'(?:trả hết nợ|thanh toán nợ|trả nợ|vay nợ|vay vốn|dư nợ|hạn mức tín dụng)\s+(?:tại|cho|với|ở)?\s*.*?\b({t_regex_pat})\b', re.I),
        re.compile(rf'(?:phong tỏa|phong toả|trích tiền|cưỡng chế)\s+.*?(?:tại|mở tại)\s+.*?\b({t_regex_pat})\b', re.I)
    ]
    for p in prep_patterns:
        if p.search(src_lower):
            first_words = ' '.join(src_lower.split()[:8])
            if not any(a in first_words for a in target_aliases):
                return False, 'target_is_only_preposition_object'

    # 7. Deal Value qualification
    if feat_key == 'deal_value_vnd':
        if not is_valid_deal_value(entry.get('value'), title, expanded_src, t_upper):
            return False, 'invalid_deal_value'

    # 8. Ownership specific check
    if feat_key in ['ownership_pct_target', 'ownership_pct_change']:
        if 'room ngoại' in src_lower:
            return False, 'room_ngoai_not_ownership'
        if 'tổng tài sản' in src_lower and ('%' in src_lower or 'tỷ lệ' in src_lower):
            return False, 'pct_of_assets_not_ownership'
        for other_t, other_al in ENTITY_ALIASES.items():
            if other_t == t_upper:
                continue
            for o_al in other_al:
                if re.search(rf'(?:cổ phiếu|cp|cổ phần|vốn|tại)\s+{re.escape(o_al)}\b', src_lower):
                    if not re.search(rf'(?:cổ phiếu|cp|cổ phần|vốn|tại)\s+{re.escape(target_aliases[0])}\b', src_lower):
                        return False, f'ownership_of_other_stock_{o_al}'

    # 9. Pre-tax profit specific check
    if feat_key == 'pre_tax_profit_vnd':
        if any(seg in src_lower for seg in ['mảng ', 'khối ', 'chi nhánh ']):
            if not any(k in src_lower for k in ['hợp nhất', 'toàn tập đoàn', 'toàn ngân hàng']):
                return False, 'segment_profit_not_consolidated'

    # 10. Multi-Sector Market & Industry Aggregate Guard (All 48 tickers)
    if feat_key in ['yoy_growth_pct', 'shares_volume', 'net_profit_vnd', 'pre_tax_profit_vnd', 'deal_value_vnd', 'revenue_vnd']:
        is_agg, agg_reason = is_sector_or_market_aggregate(expanded_src, t_upper, feat_key, entry.get('value'))
        if is_agg:
            return False, agg_reason

    return True, 'valid'


# -----------------------------------------------------------------------------
# 2. SECTOR & MACRO SCOPE DETECTOR (review.md §5 & Regression Tests)
# -----------------------------------------------------------------------------

SECTOR_PHRASES = [
    # Banking industry aggregates
    r'toàn ngành ngân hàng', r'hệ thống ngân hàng', r'các ngân hàng', r'nhóm ngân hàng',
    r'nợ xấu ngân hàng', r'nim ngân hàng', r'casa ngân hàng', r'lãi suất ngân hàng',
    r'lợi nhuận ngân hàng', r'cổ phiếu ngân hàng', r'kết quả kinh doanh ngân hàng',
    r'lợi nhuận ngành ngân hàng', r'tín dụng ngân hàng', r'tăng trưởng tín dụng ngân hàng',
    # Steel & Materials aggregates
    r'các doanh nghiệp thép', r'ngành thép', r'nhóm thép', r'thị trường thép',
    r'ngành vật liệu xây dựng', r'nhóm vật liệu xây dựng', r'ngành xây dựng', r'nhóm xây dựng',
    # Securities & Financial services
    r'các công ty chứng khoán', r'ngành chứng khoán', r'nhóm chứng khoán', r'khối tự doanh',
    r'thị phần toàn ngành', r'dư nợ margin',
    # Real estate & Construction
    r'ngành bất động sản', r'doanh nghiệp bđs', r'nhóm bđs', r'thị trường bđs', r'cơn bĩ cực ngành bđs',
    # Retail, Energy, Chemicals, Agriculture
    r'ngành bán lẻ', r'thị trường bán lẻ', r'ngành phân bón', r'thị trường phân bón',
    r'ngành dầu khí', r'nhóm dầu khí', r'thị trường dầu khí',
    r'ngành hóa chất', r'nhóm hóa chất', r'ngành thủy sản', r'ngành dệt may',
    # General market/roundup indicators
    r'bức tranh lợi nhuận', r'mùa báo cáo tài chính', r'top doanh nghiệp', r'nhóm cổ phiếu',
    r'toàn ngành', r'toàn hệ thống', r'toàn thị trường', r'toàn sàn',
    r'tổng lợi nhuận ngành', r'lợi nhuận toàn ngành', r'thanh khoản toàn thị trường',
    # Multi-institution numbers
    r'\b(?:2[0-9]|3[0-9])\s*ngân hàng\b'
]
PAT_SECTOR = re.compile('|'.join(SECTOR_PHRASES), re.I)


def detect_sector_or_macro_scope(ticker: str, title: str, content: str) -> Tuple[bool, str]:
    """Detects whether an article belongs to sector or macro scope."""
    title_lower = (title or "").lower()
    content_lower = (content or "")[:600].lower()

    macro_kws = [
        "kinh tế vĩ mô", "ngân hàng nhà nước", "chính sách tiền tệ",
        "lạm phát", "gdp", "cpi", "tỷ giá trung tâm", "fed",
        "lãi suất điều hành", "vn-index"
    ]
    if any(k in title_lower for k in macro_kws) and not is_title_dedicated_to_ticker(title, ticker):
        return True, "macro"

    if is_title_dedicated_to_ticker(title, ticker):
        return False, "company_specific"

    peer_count = 0
    for ot, o_al in ENTITY_ALIASES.items():
        if any(re.search(rf"\b{re.escape(a)}\b", title_lower) for a in o_al):
            peer_count += 1
            if peer_count >= 2:
                break
    if peer_count >= 2:
        return True, "sector"

    if PAT_SECTOR.search(title_lower):
        return True, "sector"

    if PAT_SECTOR.search(content_lower):
        if any(w in title_lower for w in ["thị trường", "ngành", "nhóm", "các", "loạt", "phân hóa", "dòng tiền", "thấp hơn cả", "ranh giới", "điểm sáng", "tâm điểm", "dẫn dắt", "kỳ vọng", "bức tranh", "lộ trình"]):
            return True, "sector"

    return False, "company_specific"


def detect_company_specific_action_in_roundup(ticker: str, title: str, content: str) -> Tuple[bool, str]:
    """Detects whether a multi-company roundup article contains a specific action for the target ticker."""
    if not content:
        return False, ""
    t_upper = ticker.strip().upper()
    lines = content.split("\n")

    insider_titles = r'(?:tổng\s+giám\s+đốc|tgđ|phó\s+tổng|chủ\s+tịch|thành\s+viên\s+hđqt|hđqt|kế\s+toán\s+trưởng|ban\s+kiểm\s+soát|người\s+nội\s+bộ|người\s+liên\s+quan|người\s+có\s+liên\s+quan)'
    fund_titles = r'(?:quỹ\s+ngoại|cổ\s+đông\s+lớn|nhà\s+đầu\s+tư|quỹ\s+đầu\s+tư|dragon\s+capital|pyn\s+elite|vina\s*capital|kim\s+vietnam)'

    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
        # Look for a paragraph or bullet discussing target ticker
        if re.search(rf'\b{t_upper}\b', line_clean):
            # 1. Insider sell
            if re.search(rf'{insider_titles}.*?(?:đã\s+bán|đăng\s+ký\s+bán|bán\s+bớt|thoái\s+vốn|bán\s+ra)', line_clean, re.I) or re.search(rf'(?:đã\s+bán|đăng\s+ký\s+bán|bán\s+bớt|bán\s+ra)\s+.*?{insider_titles}', line_clean, re.I):
                return True, "ownership.insider_sell"
            # 2. Insider buy
            if re.search(rf'{insider_titles}.*?(?:đã\s+mua|đăng\s+ký\s+mua|mua\s+vào|gom)', line_clean, re.I) or re.search(rf'(?:đã\s+mua|đăng\s+ký\s+mua|mua\s+vào)\s+.*?{insider_titles}', line_clean, re.I):
                return True, "ownership.insider_buy"
            # 3. Major shareholder / fund sell
            if re.search(rf'{fund_titles}.*?(?:đã\s+bán|đăng\s+ký\s+bán|thoái\s+vốn|bán\s+ra)', line_clean, re.I) or re.search(rf'(?:đã\s+bán|đăng\s+ký\s+bán|bán\s+ra)\s+.*?(?:giảm\s+tỷ\s+lệ|giảm\s+lượng|xuống\s+[0-9]+)', line_clean, re.I):
                return True, "ownership.insider_sell"
            # 4. Major shareholder / fund buy
            if re.search(rf'{fund_titles}.*?(?:đã\s+mua|đăng\s+ký\s+mua|nâng\s+sở\s+hữu|mua\s+vào)', line_clean, re.I) or re.search(rf'(?:đã\s+mua|đăng\s+ký\s+mua|mua\s+vào)\s+.*?(?:tăng\s+tỷ\s+lệ|nâng\s+lên)', line_clean, re.I):
                return True, "ownership.insider_buy"
            # 5. Dividend
            if any(k in line_clean.lower() for k in ["trả cổ tức", "chia cổ tức", "tạm ứng cổ tức"]):
                return True, "corporate_action.dividend.cash_dividend" if "tiền" in line_clean.lower() else "corporate_action.dividend.stock_dividend"
            # 6. Capital increase / Bond issuance
            if any(k in line_clean.lower() for k in ["phát hành trái phiếu", "chào bán trái phiếu"]):
                return True, "corporate_action.debt_issuance"
            if any(k in line_clean.lower() for k in ["tăng vốn", "chào bán cổ phiếu", "phát hành thêm"]):
                return True, "corporate_action.capital_increase"

    return False, ""


# -----------------------------------------------------------------------------
# 3. MAIN REMEDIATION PIPELINE
# -----------------------------------------------------------------------------

def run_remediation_v2():
    news_path = Path("data/news.parquet")
    if not news_path.exists():
        news_path = Path("data/archive/news.parquet")
    enriched_path = Path("data/enriched_news_v2.parquet")
    train_path = Path("data/train_ready_useful_news_v2.parquet")

    logging.info(f"Loading {news_path} and {enriched_path}...")
    df_news = pd.read_parquet(news_path)
    df_en = pd.read_parquet(enriched_path)

    # Load pristine baseline features if available to prevent cascaded over-pruning
    backup_path = Path("data/archive/backup_pre_quality_remediation/enriched_news_v2.parquet")
    if backup_path.exists():
        logging.info(f"Loading pristine baseline from {backup_path} to evaluate unpruned ground truth...")
        df_orig = pd.read_parquet(backup_path)
        for col in [
            "feat_deal_value_vnd", "mask_deal_value",
            "feat_net_profit_vnd", "mask_net_profit",
            "feat_pre_tax_profit_vnd", "mask_pre_tax_profit",
            "feat_revenue_vnd", "mask_revenue",
            "feat_yoy_growth_pct", "mask_yoy_growth",
            "feat_shares_volume", "mask_shares_volume",
            "feat_cash_dividend_pct", "mask_cash_dividend",
            "feat_stock_dividend_pct", "mask_stock_dividend",
            "feat_ownership_pct_target", "mask_ownership_pct_target",
            "feat_ownership_pct_change", "mask_ownership_pct_change",
            "provenance_spans", "catalysts", "is_useful", "rejection_reason"
        ]:
            if col in df_orig.columns:
                df_en[col] = df_orig[col].values

    total_rows = len(df_en)
    assert len(df_news) == total_rows, f"Row count mismatch: news={len(df_news)}, enriched={len(df_en)}"
    logging.info(f"Loaded {total_rows:,} records across both datasets.")

    article_ids = df_en["article_id"].values
    df_news["article_id"] = article_ids
    df_news.index = article_ids

    # -------------------------------------------------------------------------
    # EXTRACT FAST WORKING ARRAYS / LISTS (Eliminates DataFrame .iloc/.at overhead)
    # -------------------------------------------------------------------------
    titles = df_en["title"].tolist()
    tickers = df_en["ticker"].tolist()
    contents = df_en["content"].tolist()
    summary_vi = df_en["summary_vi"].tolist()
    summary_en = df_en["summary_en"].tolist()
    is_useful = [bool(x) for x in df_en["is_useful"]]
    catalyst_types = [str(x) for x in df_en["catalyst_type"]]
    relevance_scopes = [
        "company_specific" if str(x) == "incidental_mention" else str(x)
        for x in df_en["relevance_scope"]
    ]
    rejection_reasons = [str(x) for x in df_en["rejection_reason"]]

    feat_deal_val = df_en["feat_deal_value_vnd"].to_numpy(dtype=float).copy()
    mask_deal_val = df_en["mask_deal_value"].to_numpy(dtype=int).copy()
    feat_net_prof = df_en["feat_net_profit_vnd"].to_numpy(dtype=float).copy()
    mask_net_prof = df_en["mask_net_profit"].to_numpy(dtype=int).copy()
    feat_pre_tax = df_en["feat_pre_tax_profit_vnd"].to_numpy(dtype=float).copy()
    mask_pre_tax = df_en["mask_pre_tax_profit"].to_numpy(dtype=int).copy()
    feat_revenue = df_en["feat_revenue_vnd"].to_numpy(dtype=float).copy()
    mask_revenue = df_en["mask_revenue"].to_numpy(dtype=int).copy()
    feat_yoy_growth = df_en["feat_yoy_growth_pct"].to_numpy(dtype=float).copy()
    mask_yoy_growth = df_en["mask_yoy_growth"].to_numpy(dtype=int).copy()
    feat_shares_vol = df_en["feat_shares_volume"].to_numpy(dtype=float).copy()
    mask_shares_vol = df_en["mask_shares_volume"].to_numpy(dtype=int).copy()
    feat_cash_div = df_en["feat_cash_dividend_pct"].to_numpy(dtype=float).copy()
    mask_cash_div = df_en["mask_cash_dividend"].to_numpy(dtype=int).copy()
    feat_stock_div = df_en["feat_stock_dividend_pct"].to_numpy(dtype=float).copy()
    mask_stock_div = df_en["mask_stock_dividend"].to_numpy(dtype=int).copy()
    feat_own_target = df_en["feat_ownership_pct_target"].to_numpy(dtype=float).copy()
    mask_own_target = df_en["mask_ownership_pct_target"].to_numpy(dtype=int).copy()
    feat_own_change = df_en["feat_ownership_pct_change"].to_numpy(dtype=float).copy()
    mask_own_change = df_en["mask_ownership_pct_change"].to_numpy(dtype=int).copy()

    prov_spans = [
        json.loads(p) if isinstance(p, str) and p.strip() else (p.copy() if isinstance(p, dict) else {})
        for p in df_en["provenance_spans"]
    ]

    # -------------------------------------------------------------------------
    # STEP 1: Content Cleaner & Start-of-Content Title Deduplication
    # -------------------------------------------------------------------------
    logging.info("Step 1: Running upgraded content cleaner with start-of-content title deduplication...")
    contents = [clean_article_content(contents[i], tickers[i], titles[i]) for i in range(total_rows)]

    # -------------------------------------------------------------------------
    # STEP 2: Grounding on Sparse Disclosures (ACB12512 & Routine Bond Filings like ACB12601)
    # -------------------------------------------------------------------------
    logging.info("Step 2: Enforcing strict grounding & synchronizing financial_mechanism on sparse disclosures...")
    
    # 2A. Case ACB12512
    grounded_vi_12512 = {
        "su_kien_va_thuc_the": "Ngân hàng TMCP Á Châu (ACB) công bố hoàn tất tất toán dư nợ đối với lô trái phiếu mã ACB12512.",
        "sac_thai_chien_luoc": "Hoạt động tất toán nghĩa vụ nợ của lô trái phiếu cụ thể theo lịch trình đến hạn; thông báo hành chính định kỳ.",
        "kenh_truyen_dan_thi_truong": "Giảm nghĩa vụ nợ đối với lô trái phiếu ACB12512; bài công bố không cung cấp đủ dữ liệu để đánh giá cấu trúc vốn hay sức khỏe tài chính toàn diện của ngân hàng."
    }
    grounded_en_12512 = {
        "event_and_entities": "Asia Commercial Joint Stock Bank (ACB) announced the full settlement of outstanding debt for bond code ACB12512.",
        "strategic_context": "Settlement of debt obligations for the specific bond lot upon maturity; routine administrative disclosure.",
        "market_transmission_channel": "Reduces debt obligations for bond lot ACB12512; the disclosure provides insufficient data to assess the bank's comprehensive capital structure or overall financial health."
    }
    json_vi_12512 = json.dumps(grounded_vi_12512, ensure_ascii=False)
    json_en_12512 = json.dumps(grounded_en_12512, ensure_ascii=False)
    rej_msg_12512 = "Công bố thông tin tất toán dư nợ trái phiếu định kỳ, mang tính thủ tục hành chính và không kèm báo cáo tài chính trọng yếu."

    for idx in range(total_rows):
        if tickers[idx] == "ACB" and "acb12512" in titles[idx].lower():
            summary_vi[idx] = json_vi_12512
            summary_en[idx] = json_en_12512
            catalyst_types[idx] = "administrative"
            is_useful[idx] = False
            rejection_reasons[idx] = rej_msg_12512

    # 2B. Routine Bond Registration Filings (e.g. ACB12601 and all similar routine exchange notices)
    bond_filing_kws = ["đăng ký giao dịch trái phiếu", "hủy bỏ đăng ký giao dịch đối với trái phiếu", "hủy bỏ đăng ký giao dịch", "tạm ngừng giao dịch đối với trái phiếu"]
    routine_bond_count = 0
    for idx in range(total_rows):
        r_title = titles[idx]
        r_content = contents[idx]
        r_ticker = tickers[idx]
        t_low = r_title.lower()

        if any(k in t_low for k in bond_filing_kws) and len(r_content) < 400:
            routine_bond_count += 1
            grounded_bond_vi = {
                "su_kien_va_thuc_the": f"Công bố thông tin về việc đăng ký/hủy bỏ đăng ký giao dịch trái phiếu của {r_ticker}.",
                "sac_thai_chien_luoc": "Hoạt động công bố thông tin hành chính định kỳ theo quy định niêm yết/đăng ký giao dịch trái phiếu.",
                "kenh_truyen_dan_thi_truong": "Bài công bố là thủ tục đăng ký giao dịch trái phiếu thông thường, không chứa dữ liệu tài chính trọng yếu tác động trực tiếp lên định giá cổ phiếu."
            }
            grounded_bond_en = {
                "event_and_entities": f"Regulatory disclosure regarding the trading registration/cancellation of bonds of {r_ticker}.",
                "strategic_context": "Routine administrative disclosure in accordance with exchange bond registration regulations.",
                "market_transmission_channel": "Standard bond trading registration procedure containing no material financial data directly impacting stock valuation."
            }
            summary_vi[idx] = json.dumps(grounded_bond_vi, ensure_ascii=False)
            summary_en[idx] = json.dumps(grounded_bond_en, ensure_ascii=False)
            is_useful[idx] = False
            catalyst_types[idx] = "administrative"
            rejection_reasons[idx] = "Thông báo thủ tục hành chính định kỳ về việc đăng ký/hủy bỏ đăng ký giao dịch trái phiếu, không chứa thông tin tài chính trọng yếu."

    logging.info(f"Routine Bond Filings: Grounded and reclassified {routine_bond_count} routine bond notices.")

    # -------------------------------------------------------------------------
    # STEP 3: VALIDATOR 2 - EVENT SUBJECT VALIDATOR (Intermediary & Counterparty)
    # -------------------------------------------------------------------------
    logging.info("Step 3: Enforcing Event Subject Validator (Intermediary & Counterparty)...")
    custodian_count = 0
    counterparty_count = 0

    for idx in range(total_rows):
        r_ticker = tickers[idx]
        r_title = titles[idx]
        r_content = contents[idx]

        # Intermediary: bank executing tax freeze/garnishment on customers
        if is_third_party_custodian(r_ticker, r_title, r_content):
            custodian_count += 1
            is_useful[idx] = False
            catalyst_types[idx] = "administrative"
            relevance_scopes[idx] = "incidental_mention"
            rejection_reasons[idx] = "Doanh nghiệp mục tiêu chỉ đóng vai trò ngân hàng/trung gian thanh toán thực hiện cưỡng chế tài khoản đối với bên thứ ba, không phải đối tượng chịu chế tài tài chính."

        # Counterparty: another company's resolution setting up credit line at target bank
        elif is_counterparty_lending_resolution(r_ticker, r_title, r_content):
            counterparty_count += 1
            is_useful[idx] = False
            catalyst_types[idx] = "administrative"
            relevance_scopes[idx] = "incidental_mention"
            rejection_reasons[idx] = "Nghị quyết HĐQT của doanh nghiệp khác về việc thiết lập hạn mức tín dụng/vay vốn tại ngân hàng mục tiêu. Doanh nghiệp mục tiêu chỉ đóng vai trò đối tác cấp tín dụng."

        # Third-party portfolio holding or loan repayment
        elif is_third_party_subject(r_title, r_ticker):
            counterparty_count += 1
            is_useful[idx] = False
            catalyst_types[idx] = "administrative"
            relevance_scopes[idx] = "incidental_mention"
            rejection_reasons[idx] = "Doanh nghiệp mục tiêu chỉ đóng vai trò đối tác tín dụng/cổ phiếu trong danh mục đầu tư của bên thứ ba, không phải chủ thể sự kiện."

    logging.info(f"Subject Validator: Re-classified {custodian_count} custodian/intermediary articles and {counterparty_count} counterparty lending articles.")

    # -------------------------------------------------------------------------
    # STEP 4: Entity Mismatch / Ticker Collision Gate (Châu Tinh Trì, AIG, Phú Nhuận)
    # -------------------------------------------------------------------------
    logging.info("Step 4: Reconciling relevance_scope for entity mismatches & ticker collisions...")
    entity_leak_count = 0
    for idx in range(total_rows):
        r_ticker = tickers[idx]
        r_title = titles[idx]
        r_content = contents[idx]
        reason = str(rejection_reasons[idx])

        if is_obvious_ticker_leak_data(r_ticker, r_title, r_content) or any(k in reason.lower() for k in ["ngoại cảnh", "không thuộc về doanh nghiệp", "trùng khớp alias", "entity mismatch"]):
            entity_leak_count += 1
            is_useful[idx] = False
            catalyst_types[idx] = "administrative"
            relevance_scopes[idx] = "irrelevant"
            rejection_reasons[idx] = f"Tin tức ngoại cảnh bị kéo nhầm do trùng khớp alias ('{r_ticker}'). Không thuộc về doanh nghiệp mục tiêu."

    logging.info(f"Entity Mismatch Gate: Reconciled {entity_leak_count} articles to relevance_scope='irrelevant'.")

    # -------------------------------------------------------------------------
    # STEP 4b: VALIDATOR - SECTOR & MACRO SCOPE GUARD (review.md §5 & §Freeze Gate)
    # -------------------------------------------------------------------------
    logging.info("Step 4b: Reconciling relevance_scope for sector and macro articles...")
    sector_scope_count = 0
    for idx in range(total_rows):
        cur_scope = relevance_scopes[idx]
        if cur_scope in ["irrelevant", "incidental_mention"]:
            continue

        is_sec, detected_sc = detect_sector_or_macro_scope(tickers[idx], titles[idx], contents[idx])
        if is_sec:
            sector_scope_count += 1
            relevance_scopes[idx] = detected_sc

    logging.info(f"Scope Guard: Reconciled {sector_scope_count} articles to sector/macro scope.")

    # -------------------------------------------------------------------------
    # STEP 5: VALIDATOR 1 - SCALAR SEMANTIC VALIDATOR & EBT MIGRATION
    # -------------------------------------------------------------------------
    logging.info("Step 5: Executing Scalar Semantic Validator (Audit deal_value_vnd & Migrate EBT vs EAT)...")
    disqualified_deals = 0
    kept_deals = 0
    ebt_migrated_count = 0
    ebt_extracted_count = 0
    pat_pre_tax = re.compile(r'(?:lợi nhuận trước thuế|lntt)\s*(?:đạt|ước đạt|khoảng|hơn|gần|lũy kế)?\s*([0-9.,]+)\s*(tỷ|nghìn tỷ|ngàn tỷ|triệu tỷ)', re.I)
    pat_pre_tax_rev = re.compile(r'([0-9.,]+)\s*(tỷ|nghìn tỷ|ngàn tỷ|triệu tỷ)\s*(?:đồng)?\s*(?:lợi nhuận trước thuế|lntt)', re.I)

    for idx in range(total_rows):
        deal_val = feat_deal_val[idx]
        deal_mask = mask_deal_val[idx]
        net_val = feat_net_prof[idx]
        net_mask = mask_net_prof[idx]
        pre_val = feat_pre_tax[idx]
        pre_mask = mask_pre_tax[idx]
        title = titles[idx]
        r_scope = relevance_scopes[idx]
        prov_dict = prov_spans[idx]

        # Zero out all company-level dense features for non-useful / incidental / irrelevant articles
        if r_scope in ["irrelevant", "incidental_mention"] or not is_useful[idx]:
            feat_deal_val[idx] = 0.0
            mask_deal_val[idx] = 0
            feat_net_prof[idx] = 0.0
            mask_net_prof[idx] = 0
            feat_pre_tax[idx] = 0.0
            mask_pre_tax[idx] = 0
            feat_revenue[idx] = 0.0
            mask_revenue[idx] = 0
            feat_yoy_growth[idx] = 0.0
            mask_yoy_growth[idx] = 0
            feat_shares_vol[idx] = 0.0
            mask_shares_vol[idx] = 0
            feat_cash_div[idx] = 0.0
            mask_cash_div[idx] = 0
            feat_stock_div[idx] = 0.0
            mask_stock_div[idx] = 0
            feat_own_target[idx] = 0.0
            mask_own_target[idx] = 0
            feat_own_change[idx] = 0.0
            mask_own_change[idx] = 0
            if isinstance(prov_dict, dict):
                for k in ["deal_value_vnd", "net_profit_vnd", "pre_tax_profit_vnd", "revenue_vnd",
                          "yoy_growth_pct", "shares_volume", "cash_dividend_pct", "stock_dividend_pct",
                          "ownership_pct_target", "ownership_pct_change"]:
                    prov_dict[k] = None
            continue

        # --- A. EBT vs EAT Accounting Migration ---
        np_entry = prov_dict.get("net_profit_vnd") if isinstance(prov_dict, dict) else None
        if isinstance(np_entry, dict):
            src_s = str(np_entry.get("source_sentence", "")).lower()
            field_val = np_entry.get("field", "")
            # If audited as pre_tax_profit_vnd OR source sentence contains 'trước thuế' without 'sau thuế'
            if field_val == "pre_tax_profit_vnd" or ("trước thuế" in src_s and "sau thuế" not in src_s):
                ebt_migrated_count += 1
                migrated_val = np_entry.get("value", net_val)
                np_entry["field"] = "pre_tax_profit_vnd"
                prov_dict["pre_tax_profit_vnd"] = np_entry
                prov_dict["net_profit_vnd"] = None

                pre_val = float(migrated_val) if migrated_val is not None else 0.0
                pre_mask = 1 if migrated_val is not None else 0
                net_val = 0.0
                net_mask = 0

        # --- B. Deal Value Strict Qualification ---
        src_sentence = ""
        if isinstance(prov_dict, dict) and "deal_value_vnd" in prov_dict and isinstance(prov_dict["deal_value_vnd"], dict):
            src_sentence = prov_dict["deal_value_vnd"].get("source_sentence", "")

        if r_scope in ["irrelevant", "incidental_mention"]:
            valid_deal = False
        elif deal_mask == 1:
            valid_deal = is_valid_deal_value(deal_val, title, src_sentence, ticker=tickers[idx])
        else:
            valid_deal = False

        if valid_deal:
            kept_deals += 1
            feat_deal_val[idx] = deal_val
            mask_deal_val[idx] = 1
        else:
            if deal_mask == 1:
                disqualified_deals += 1
            feat_deal_val[idx] = 0.0
            mask_deal_val[idx] = 0
            if isinstance(prov_dict, dict) and "deal_value_vnd" in prov_dict:
                prov_dict["deal_value_vnd"] = None

        # --- C. Co-occurring Pre-tax Profit Extraction (Both EAT & EBT) ---
        if pre_mask == 0 and r_scope == "company_specific":
            t_curr = tickers[idx]
            if is_title_dedicated_to_ticker(title, t_curr):
                content_str = contents[idx]
                for line in content_str.split("\n"):
                    line_s = line.strip()
                    if not line_s or len(line_s) < 15:
                        continue
                    line_low = line_s.lower()
                    if any(seg in line_low for seg in ["mảng ", "khối ", "chi nhánh ", "công ty con", "công ty liên kết"]):
                        continue
                    if any(na in line_low for na in NEGATIVE_TARGET_ALIASES.get(t_curr, [])):
                        continue
                    other_found = False
                    for ot, o_al in ENTITY_ALIASES.items():
                        if ot != t_curr and any(re.search(rf"\b{re.escape(a)}\b", line_low) for a in o_al):
                            other_found = True
                            break
                    if other_found:
                        continue

                    m_ebt = pat_pre_tax.search(line_s) or pat_pre_tax_rev.search(line_s)
                    if m_ebt:
                        raw_num = m_ebt.group(1)
                        try:
                            val_ebt = parse_vietnamese_number(raw_num)
                            unit = m_ebt.group(2).lower()
                            if "triệu tỷ" in unit: mult = 1e15
                            elif "nghìn tỷ" in unit or "ngàn tỷ" in unit: mult = 1e12
                            else: mult = 1e9
                            actual_ebt = val_ebt * mult
                            if actual_ebt > 0:
                                pre_val = actual_ebt
                                pre_mask = 1
                                ebt_extracted_count += 1
                                if isinstance(prov_dict, dict):
                                    prov_dict["pre_tax_profit_vnd"] = {
                                        "field": "pre_tax_profit_vnd",
                                        "original_field": "pre_tax_profit_vnd",
                                        "value": actual_ebt,
                                        "unit": "VND",
                                        "source_sentence": line_s,
                                        "confidence": 0.95,
                                        "accounting_audited": True
                                    }
                                break
                        except Exception:
                            pass

        feat_net_prof[idx] = net_val
        mask_net_prof[idx] = net_mask
        feat_pre_tax[idx] = pre_val
        mask_pre_tax[idx] = pre_mask

    logging.info(f"Accounting Migration: Migrated {ebt_migrated_count} records from net_profit_vnd -> pre_tax_profit_vnd.")
    logging.info(f"Co-occurring EBT Extraction: Extracted {ebt_extracted_count} missing pre-tax profits from content.")
    logging.info(f"Deal Value Audit: Disqualified {disqualified_deals} non-deals. Kept {kept_deals} genuine corporate transactions.")

    # -------------------------------------------------------------------------
    # STEP 5b: VALIDATOR 4 - CROSS-ENTITY PROVENANCE GUARD (review.md §1)
    # -------------------------------------------------------------------------
    logging.info("Step 5b: Executing Cross-Entity Provenance Guard...")
    cross_entity_purged = 0
    all_target_features = [
        (feat_net_prof, mask_net_prof, "net_profit_vnd"),
        (feat_pre_tax, mask_pre_tax, "pre_tax_profit_vnd"),
        (feat_deal_val, mask_deal_val, "deal_value_vnd"),
        (feat_revenue, mask_revenue, "revenue_vnd"),
        (feat_shares_vol, mask_shares_vol, "shares_volume"),
        (feat_yoy_growth, mask_yoy_growth, "yoy_growth_pct"),
        (feat_cash_div, mask_cash_div, "cash_dividend_pct"),
        (feat_stock_div, mask_stock_div, "stock_dividend_pct"),
        (feat_own_target, mask_own_target, "ownership_pct_target"),
        (feat_own_change, mask_own_change, "ownership_pct_change"),
    ]

    for idx in range(total_rows):
        ticker = tickers[idx]
        title = titles[idx]
        content = contents[idx]
        prov_dict = prov_spans[idx]

        for f_arr, m_arr, prov_key in all_target_features:
            if m_arr[idx] != 1:
                continue
            entry = prov_dict.get(prov_key) if isinstance(prov_dict, dict) else None
            if not isinstance(entry, dict):
                continue

            is_valid, reason = check_fact_validity(ticker, prov_key, entry, content, title)
            if not is_valid:
                cross_entity_purged += 1
                f_arr[idx] = 0.0
                m_arr[idx] = 0
                prov_dict[prov_key] = None

    logging.info(f"Cross-Entity Guard: Purged {cross_entity_purged} cross-entity provenance leaks.")

    # -------------------------------------------------------------------------
    # STEP 5c: VALIDATOR 5 - SECTOR SCOPE FEATURE GUARD (review.md §4: fact_scope != article_scope)
    # -------------------------------------------------------------------------
    logging.info("Step 5c: Executing Sector Scope Feature Guard (fact_scope != article_scope)...")
    sector_features_zeroed = 0
    for idx in range(total_rows):
        scope = relevance_scopes[idx]
        if scope not in ["sector", "macro"]:
            continue

        ticker = tickers[idx]
        prov_dict = prov_spans[idx]

        for f_arr, m_arr, prov_key in all_target_features:
            if m_arr[idx] != 1:
                continue
            entry = prov_dict.get(prov_key) if isinstance(prov_dict, dict) else None
            src = ""
            val = None
            if isinstance(entry, dict):
                src = str(entry.get("source_sentence", ""))
                val = entry.get("value")

            # 1. Market/Sector aggregate check (e.g. HOSE turnover, sector totals, 27 banks loan balance)
            is_agg, agg_reason = is_sector_or_market_aggregate(src, ticker, prov_key, val)
            if is_agg:
                sector_features_zeroed += 1
                f_arr[idx] = 0.0
                m_arr[idx] = 0
                if isinstance(prov_dict, dict):
                    prov_dict[prov_key] = None
                continue

            # 2. Peer / Subsidiary leak check: ensure the fact strictly belongs to target_ticker
            is_valid, reason = check_fact_validity(ticker, prov_key, entry, contents[idx], titles[idx])
            if not is_valid:
                sector_features_zeroed += 1
                f_arr[idx] = 0.0
                m_arr[idx] = 0
                if isinstance(prov_dict, dict):
                    prov_dict[prov_key] = None
                continue

            # 3. For financial metrics, additionally verify standalone company reporting
            if prov_key in ["net_profit_vnd", "pre_tax_profit_vnd", "revenue_vnd", "yoy_growth_pct"]:
                keep_fin = should_keep_sector_financial(src, ticker, prov_key)
                if not keep_fin:
                    sector_features_zeroed += 1
                    f_arr[idx] = 0.0
                    m_arr[idx] = 0
                    if isinstance(prov_dict, dict):
                        prov_dict[prov_key] = None
                    continue

    logging.info(f"Sector Scope Guard: Zeroed out {sector_features_zeroed} sector-aggregate features from company-level slots.")

    # -------------------------------------------------------------------------
    # STEP 5e: STRICT INVARIANT ENFORCEMENT ACROSS ALL ROWS
    # -------------------------------------------------------------------------
    logging.info("Step 5e: Enforcing strict mask-scalar invariants across all 61,173 rows...")
    for f_arr, m_arr, prov_key in all_target_features:
        for idx in range(total_rows):
            if np.isnan(f_arr[idx]) or abs(f_arr[idx]) == 0.0 or not is_useful[idx] or relevance_scopes[idx] in ["irrelevant", "incidental_mention"]:
                f_arr[idx] = 0.0
                m_arr[idx] = 0
                if isinstance(prov_spans[idx], dict) and prov_key in prov_spans[idx]:
                    prov_spans[idx][prov_key] = None
            else:
                m_arr[idx] = 1

    # -------------------------------------------------------------------------
    # STEP 6: VALIDATOR 3 - BACKFILL CONSISTENCY & REASONING SYNCHRONIZATION
    # -------------------------------------------------------------------------
    logging.info("Step 6: Executing Backfill Consistency Validator (Synchronizing reasoning, catalysts & masks)...")
    vi_parsed = [parse_summary_json(s, lang="vi") for s in summary_vi]
    en_parsed = [parse_summary_json(s, lang="en") for s in summary_en]

    df_en["sum_event_vi"] = [p[0] for p in vi_parsed]
    df_en["sum_context_vi"] = [p[1] for p in vi_parsed]
    df_en["sum_transmission_vi"] = [p[2] for p in vi_parsed]
    df_en["text_summary_vi"] = [p[3] for p in vi_parsed]

    # Synchronize financial_mechanism & grounded_evidence strictly from summary_vi
    new_fin_mech = []
    new_grounded_ev = []
    for ctx, trans, ev in zip(df_en["sum_context_vi"], df_en["sum_transmission_vi"], df_en["sum_event_vi"]):
        mech = f"{ctx} | {trans}".strip(" |")
        new_fin_mech.append(mech)
        new_grounded_ev.append(np.array([ev], dtype=object) if ev else np.array([], dtype=object))

    # STEP 5d: SPARSE CONTENT MECHANISM GUARD (review.md §8) applied to financial_mechanism
    sparse_mechanism_count = 0
    SPECULATIVE_PHRASES = [
        "quy mô lớn", "tác động mạnh", "tác động trực tiếp", "tác động đáng kể",
        "tăng cường liên kết", "tăng cường thanh khoản", "đảm bảo car",
        "đảm bảo tỷ lệ an toàn vốn", "hỗ trợ cấu trúc vốn", "tối ưu hóa cấu trúc",
        "nâng cao năng lực tài chính", "cải thiện sức mạnh tài chính",
        "mở rộng quy mô", "gia tăng đáng kể", "tín hiệu tích cực mạnh",
        "phản ánh chiến lược dài hạn", "bước đi chiến lược",
    ]
    for idx in range(total_rows):
        if not is_useful[idx]:
            continue
        if len(contents[idx]) >= 200:
            continue
        mech = new_fin_mech[idx]
        if not mech:
            continue
        mech_lower = mech.lower()
        has_speculation = any(sp in mech_lower for sp in SPECULATIVE_PHRASES)
        if has_speculation:
            sparse_mechanism_count += 1
            cleaned_mech = mech
            for sp in SPECULATIVE_PHRASES:
                cleaned_mech = re.sub(re.escape(sp), "", cleaned_mech, flags=re.IGNORECASE)
            cleaned_mech = re.sub(r"\s{2,}", " ", cleaned_mech).strip(" |.,;")
            if cleaned_mech:
                cleaned_mech = f"[hypothesis] {cleaned_mech}"
            else:
                cleaned_mech = "[hypothesis] Thông tin ngắn gọn, chưa đủ dữ liệu để đánh giá cơ chế tài chính."
            new_fin_mech[idx] = cleaned_mech

    logging.info(f"Sparse Content Guard: Marked {sparse_mechanism_count} mechanisms as hypothesis on short articles.")
    df_en["financial_mechanism"] = new_fin_mech
    df_en["grounded_evidence"] = new_grounded_ev

    # English summary quadrillion precision
    fixed_ev_en = [fix_quadrillion_precision(summary_vi[i], en_parsed[i][0]) for i in range(total_rows)]
    fixed_ctx_en = [fix_quadrillion_precision(summary_vi[i], en_parsed[i][1]) for i in range(total_rows)]
    fixed_trans_en = [fix_quadrillion_precision(summary_vi[i], en_parsed[i][2]) for i in range(total_rows)]
    fixed_text_en = [" ".join([p for p in [fixed_ev_en[i], fixed_ctx_en[i], fixed_trans_en[i]] if p]).strip() for i in range(total_rows)]

    df_en["sum_event_en"] = fixed_ev_en
    df_en["sum_context_en"] = fixed_ctx_en
    df_en["sum_transmission_en"] = fixed_trans_en
    df_en["text_summary_en"] = fixed_text_en

    # Audit & clean catalysts: Entity-Aware Scope & Catalyst Propagation (review.md §6 & §Freeze Gate)
    cat_list = [
        json.loads(c) if isinstance(c, str) and c.strip() else (c.copy() if isinstance(c, dict) else {})
        for c in df_en["catalysts"]
    ]
    new_catalysts = []
    for idx in range(total_rows):
        cat_dict = cat_list[idx]
        t_low = titles[idx].lower()
        content_low = contents[idx].lower()
        r_ticker = tickers[idx]
        t_upper = r_ticker.strip().upper()
        t_aliases = _get_ticker_aliases(t_upper)
        is_use = is_useful[idx]
        scope = relevance_scopes[idx]

        if not is_use or scope in ["irrelevant", "incidental_mention"]:
            cat_dict["primary"] = "governance.administrative_filing" if "đăng ký giao dịch" in t_low or "trái phiếu" in t_low else "administrative.general"
            cat_dict["secondary"] = []
            if "confidence" in cat_dict and isinstance(cat_dict["confidence"], dict):
                cat_dict["confidence"] = {cat_dict["primary"]: 0.95}
        elif scope in ["sector", "macro"]:
            has_company_action, company_cat = detect_company_specific_action_in_roundup(t_upper, titles[idx], contents[idx])
            if has_company_action:
                cat_dict["primary"] = company_cat
                cat_dict["secondary"] = ["macro.sector_dynamics"]
                cat_dict["confidence"] = {company_cat: 0.9, "macro.sector_dynamics": 0.8}
                catalyst_types[idx] = "ownership_change" if "ownership" in company_cat else "corporate_action"
            else:
                catalyst_types[idx] = "macro_industry"
                cat_dict["primary"] = "macro.sector_dynamics"
                cat_dict["secondary"] = []
                cat_dict["confidence"] = {"macro.sector_dynamics": 0.9}
        else:
            sec = cat_dict.get("secondary", [])
            cleaned_sec = []
            for s in sec:
                if s == "earnings.guidance_target":
                    has_guidance = any(k in t_low for k in ["kế hoạch", "mục tiêu", "chỉ tiêu", "đhđcđ"]) and any(k in t_low for k in ["lợi nhuận", "doanh thu", "lãi", "kinh doanh", "kế hoạch năm"])
                    if has_guidance:
                        cleaned_sec.append(s)
                elif s == "corporate_action.capital_increase":
                    has_ticker_action = False
                    for line in content_low.split("\n"):
                        if any(re.search(rf"\b{re.escape(a)}\b", line) for a in t_aliases):
                            if any(k in line for k in [
                                "tăng vốn điều lệ", "tăng vốn", "phát hành thêm", "phát hành cổ phiếu",
                                "chuyển đổi trái phiếu", "chào bán cổ phiếu", "chào bán riêng lẻ",
                                "chào bán ra công chúng", "cổ tức bằng cổ phiếu", "thưởng cổ phiếu",
                                "esop", "hoán đổi cổ phiếu"
                            ]):
                                other_subject = False
                                m_cap = re.search(r'(?:tăng vốn(?:\s+điều lệ)?|phát hành|chào bán)\s+(?:của|tại)\s+([a-z0-9\s.,-]+?)(?:\s+lên|\s+để|\s+nhằm|\.|$)', line)
                                if m_cap:
                                    target_name = m_cap.group(1).strip()
                                    if not any(a in target_name for a in t_aliases):
                                        other_subject = True
                                for ot, o_al in ENTITY_ALIASES.items():
                                    if ot != t_upper and any(re.search(rf"\b{re.escape(oa)}\b", line) for oa in o_al):
                                        if any(k in line for k in ["tăng vốn", "chào bán", "phát hành", "ipo"]):
                                            other_subject = True
                                            break
                                if not other_subject:
                                    has_ticker_action = True
                                    break
                    if has_ticker_action:
                        cleaned_sec.append(s)
                elif s == "corporate_action.m_and_a_restructuring":
                    has_ticker_action = False
                    for line in content_low.split("\n"):
                        if any(re.search(rf"\b{re.escape(a)}\b", line) for a in t_aliases):
                            if any(k in line for k in ["sáp nhập", "thâu tóm", "m&a", "thoái vốn", "chuyển nhượng phần vốn", "chuyển nhượng cổ phần", "chuyển nhượng dự án"]):
                                has_ticker_action = True
                                break
                    if has_ticker_action:
                        cleaned_sec.append(s)
                elif s in ["ownership.insider_sell", "ownership.insider_buy", "ownership_change.general"]:
                    has_insider = False
                    for line in content_low.split("\n"):
                        if any(re.search(rf"\b{re.escape(a)}\b", line) for a in t_aliases):
                            if any(k in line for k in [
                                "nội bộ", "hđqt", "ban điều hành", "lãnh đạo", "cổ đông lớn",
                                "đăng ký bán", "đăng ký mua", "bán bớt", "đã bán", "đã mua", "thoái vốn",
                                "phó tổng", "tổng giám đốc", "tgđ", "chủ tịch", "thành viên",
                                "kế toán trưởng", "ban kiểm soát", "người có liên quan"
                            ]):
                                other_stock = False
                                for ost in re.findall(r'(?:cổ phiếu|cp|cổ phần|vốn)\s+([A-Z]{3})\b', line):
                                    if ost != t_upper and ost not in ['VND', 'USD', 'BCTC', 'KQKD', 'HOSE', 'HNX', 'UPCOM', 'ĐHĐCĐ', 'HDQT']:
                                        other_stock = True
                                        break
                                if not other_stock:
                                    has_insider = True
                                    break
                    if has_insider:
                        cleaned_sec.append(s)
                elif s == "macro.sector_dynamics":
                    cleaned_sec.append(s)
                else:
                    cleaned_sec.append(s)

            # --- EVENT ACTION TO CATALYST GUARDS (review.md §3) ---
            # A. Bond conversion is NOT debt issuance
            is_bond_conv = any(k in t_low or k in content_low for k in [
                "chuyển đổi trái phiếu", "phát hành cổ phiếu để chuyển đổi", "chuyển đổi trái phiếu thành cổ phiếu"
            ])
            if is_bond_conv:
                cat_dict["primary"] = "corporate_action.capital_increase"
                catalyst_types[idx] = "corporate_action"
                cleaned_sec = [s for s in cleaned_sec if s not in ["corporate_action.debt_issuance", "corporate_action.capital_increase"]]
                if "confidence" in cat_dict and isinstance(cat_dict["confidence"], dict):
                    cat_dict["confidence"].pop("corporate_action.debt_issuance", None)
                    cat_dict["confidence"]["corporate_action.capital_increase"] = 0.9

            # B. Bond early repurchase / redemption is NOT debt issuance
            is_bond_rep = any(k in t_low or k in content_low for k in [
                "mua lại trái phiếu trước hạn", "mua lại trước hạn", "thanh toán gốc lãi trái phiếu", "tất toán trước hạn trái phiếu"
            ])
            if is_bond_rep:
                if cat_dict.get("primary") == "corporate_action.debt_issuance":
                    cat_dict["primary"] = "governance.administrative_filing"
                    catalyst_types[idx] = "administrative"
                cleaned_sec = [s for s in cleaned_sec if s != "corporate_action.debt_issuance"]
                if "confidence" in cat_dict and isinstance(cat_dict["confidence"], dict):
                    cat_dict["confidence"].pop("corporate_action.debt_issuance", None)

            # C. Insider trading qualification (Phó TGĐ / TGĐ / HĐQT / Người nội bộ bán/mua)
            insider_sell_match = any(k in t_low or k in content_low for k in [
                "phó tổng giám đốc", "tổng giám đốc", "tgđ", "chủ tịch", "thành viên hđqt", "người nội bộ", "kế toán trưởng"
            ]) and any(k in t_low or k in content_low for k in ["đã bán", "đăng ký bán", "bán ra", "bán bớt"])
            if insider_sell_match:
                has_target_sold = any(re.search(rf'(?:cổ phiếu|cp|cổ phần)\s+(?:ctcp\s+)?{re.escape(a)}\b', content_low) for a in t_aliases) or any(re.search(rf'\b{re.escape(a)}\b', t_low) for a in t_aliases)
                if has_target_sold:
                    cat_dict["primary"] = "ownership.insider_sell"
                    catalyst_types[idx] = "ownership_change"
                    if "confidence" in cat_dict and isinstance(cat_dict["confidence"], dict):
                        cat_dict["confidence"] = {"ownership.insider_sell": 0.95}

            # D. Subsidiary Corporate Action & Earnings on Parent Ticker (review.md §1)
            is_sub_article = False
            sub_meta = KNOWN_SUBSIDIARY_MAP.get(t_upper)
            if sub_meta:
                for st in sub_meta.get("tickers", set()):
                    if re.search(rf'\b{st}\b', titles[idx]):
                        is_sub_article = True
                        break
                if not is_sub_article:
                    for sp in sub_meta.get("phrases", []):
                        if sp in t_low and not any(k in t_low for k in [f"{t_upper.lower()} hợp nhất", "toàn tập đoàn"]):
                            is_sub_article = True
                            break
            if is_sub_article:
                if cat_dict.get("primary") == "corporate_action.treasury_buyback":
                    cat_dict["primary"] = "operations.business_expansion"
                    catalyst_types[idx] = "operational_expansion"
                cleaned_sec = [s for s in cleaned_sec if s != "corporate_action.treasury_buyback"]
                if "confidence" in cat_dict and isinstance(cat_dict["confidence"], dict):
                    cat_dict["confidence"].pop("corporate_action.treasury_buyback", None)
                    cat_dict["confidence"]["operations.business_expansion"] = 0.85
                if cat_dict.get("primary") in ["earnings.financial_result.profit_growth", "earnings.financial_result.profit_decline"]:
                    cat_dict["primary"] = "operations.business_expansion"
                    catalyst_types[idx] = "operational_expansion"
                    if "confidence" in cat_dict and isinstance(cat_dict["confidence"], dict):
                        cat_dict["confidence"].pop("earnings.financial_result.profit_growth", None)
                        cat_dict["confidence"].pop("earnings.financial_result.profit_decline", None)
                        cat_dict["confidence"]["operations.business_expansion"] = 0.85

            # E. Forbes Global 2000 / Brand Award
            is_brand = any(k in t_low for k in ["forbes global", "forbes", "top 50 công ty", "thương hiệu mạnh", "vinh danh tại", "ghi danh trong"])
            if is_brand and not any(k in t_low for k in ["bctc", "báo lãi", "lợi nhuận tăng", "kết quả kinh doanh"]):
                if cat_dict.get("primary") == "earnings.financial_result.profit_growth":
                    cat_dict["primary"] = "governance.brand_marketing"
                    catalyst_types[idx] = "governance"
                    if "confidence" in cat_dict and isinstance(cat_dict["confidence"], dict):
                        cat_dict["confidence"].pop("earnings.financial_result.profit_growth", None)
                        cat_dict["confidence"]["governance.brand_marketing"] = 0.9

            cat_dict["secondary"] = cleaned_sec

            prim = cat_dict.get("primary", "")
            if prim in ["ownership.insider_sell", "ownership.insider_buy"]:
                has_insider = False
                for line in content_low.split("\n"):
                    if any(re.search(rf"\b{re.escape(a)}\b", line) for a in t_aliases):
                        if any(k in line for k in [
                            "nội bộ", "hđqt", "ban điều hành", "lãnh đạo", "cổ đông lớn",
                            "đăng ký bán", "đăng ký mua", "bán bớt", "đã bán", "đã mua", "thoái vốn",
                            "phó tổng", "tổng giám đốc", "tgđ", "chủ tịch", "thành viên",
                            "kế toán trưởng", "ban kiểm soát", "người có liên quan"
                        ]):
                            other_stock = False
                            for ost in re.findall(r'(?:cổ phiếu|cp|cổ phần|vốn)\s+([A-Z]{3})\b', line):
                                if ost != t_upper and ost not in ['VND', 'USD', 'BCTC', 'KQKD', 'HOSE', 'HNX', 'UPCOM', 'ĐHĐCĐ', 'HDQT']:
                                    other_stock = True
                                    break
                            if not other_stock:
                                has_insider = True
                                break
                if not has_insider:
                    cat_dict["primary"] = cleaned_sec[0] if cleaned_sec else ("earnings_release.general" if catalyst_types[idx] == "earnings_release" else "other.general")
            elif prim == "corporate_action.capital_increase":
                has_ticker_action = False
                for line in content_low.split("\n"):
                    if any(re.search(rf"\b{re.escape(a)}\b", line) for a in t_aliases):
                        if any(k in line for k in [
                            "tăng vốn điều lệ", "tăng vốn", "phát hành thêm", "phát hành cổ phiếu",
                            "chuyển đổi trái phiếu", "chào bán cổ phiếu", "chào bán riêng lẻ",
                            "chào bán ra công chúng", "cổ tức bằng cổ phiếu", "thưởng cổ phiếu",
                            "esop", "hoán đổi cổ phiếu"
                        ]):
                            other_subject = False
                            m_cap = re.search(r'(?:tăng vốn(?:\s+điều lệ)?|phát hành|chào bán)\s+(?:của|tại)\s+([a-z0-9\s.,-]+?)(?:\s+lên|\s+để|\s+nhằm|\.|$)', line)
                            if m_cap:
                                target_name = m_cap.group(1).strip()
                                if not any(a in target_name for a in t_aliases):
                                    other_subject = True
                            for ot, o_al in ENTITY_ALIASES.items():
                                if ot != t_upper and any(re.search(rf"\b{re.escape(oa)}\b", line) for oa in o_al):
                                    if any(k in line for k in ["tăng vốn", "chào bán", "phát hành", "ipo"]):
                                        other_subject = True
                                        break
                            if not other_subject:
                                has_ticker_action = True
                                break
                if not has_ticker_action:
                    fallback_cat = cleaned_sec[0] if cleaned_sec else ("operations.business_expansion" if any(k in t_low or k in content_low for k in ["dự án", "hợp tác", "đầu tư"]) else "other.general")
                    cat_dict["primary"] = fallback_cat
            elif prim == "corporate_action.m_and_a_restructuring":
                has_ticker_action = False
                for line in content_low.split("\n"):
                    if any(re.search(rf"\b{re.escape(a)}\b", line) for a in t_aliases):
                        if any(k in line for k in ["sáp nhập", "thâu tóm", "m&a", "thoái vốn", "chuyển nhượng phần vốn", "chuyển nhượng cổ phần", "chuyển nhượng dự án"]):
                            has_ticker_action = True
                            break
                if not has_ticker_action:
                    fallback_cat = cleaned_sec[0] if cleaned_sec else "other.general"
                    cat_dict["primary"] = fallback_cat

        new_catalysts.append(cat_dict)

    # Synchronize metadata dict
    new_metadata = []
    meta_list = [
        json.loads(m) if isinstance(m, str) and m.strip() else (m.copy() if isinstance(m, dict) else {})
        for m in df_en["metadata"]
    ]
    for idx in range(total_rows):
        m_dict = meta_list[idx]
        m_dict["is_useful"] = bool(is_useful[idx])
        m_dict["relevance_scope"] = str(relevance_scopes[idx])
        m_dict["rejection_reason"] = str(rejection_reasons[idx])
        new_metadata.append(m_dict)

    # -------------------------------------------------------------------------
    # STEP 7: Save Scoped data/news.parquet (61,173 rows x 27 cols)
    # -------------------------------------------------------------------------
    logging.info(f"Step 7: Saving updated {news_path}...")
    new_num_feats = []
    news_num_feats = [
        json.loads(nf) if isinstance(nf, str) and nf.strip() else (nf.copy() if isinstance(nf, dict) else {})
        for nf in df_news["numerical_features"]
    ]
    for idx in range(total_rows):
        nf_dict = news_num_feats[idx]
        if isinstance(nf_dict, dict):
            if mask_deal_val[idx] == 0:
                nf_dict["deal_value_vnd"] = None
            if mask_net_prof[idx] == 0:
                nf_dict["net_profit_vnd"] = None
            if mask_pre_tax[idx] == 1:
                nf_dict["pre_tax_profit_vnd"] = feat_pre_tax[idx]
            elif mask_pre_tax[idx] == 0:
                nf_dict["pre_tax_profit_vnd"] = None
            if mask_revenue[idx] == 0:
                nf_dict["revenue_vnd"] = None
            if mask_own_target[idx] == 0:
                nf_dict["ownership_pct_target"] = None
            if mask_own_change[idx] == 0:
                nf_dict["ownership_pct_change"] = None
            if mask_yoy_growth[idx] == 0:
                nf_dict["yoy_growth_pct"] = None
            if mask_shares_vol[idx] == 0:
                nf_dict["shares_volume"] = None
        new_num_feats.append(nf_dict)

    df_news["numerical_features"] = new_num_feats
    df_news["content"] = contents
    df_news["summary_vi"] = summary_vi
    df_news["summary_en"] = summary_en
    df_news["relevance_scope"] = relevance_scopes
    df_news["is_useful"] = is_useful
    df_news["catalyst_type"] = catalyst_types
    df_news["rejection_reason"] = rejection_reasons

    cols_news_27 = [
        'url', 'ticker', 'title', 'publish_time', 'source', 'content', 'is_useful',
        'category', 'rejection_reason', 'summary_vi', 'summary_en', 'status',
        'model_used', 'updated_at', 'cluster_id', 'is_representative', 'cluster_size',
        'log_cluster_size', 'media_burst_flag', 'cluster_source_diversity',
        'cluster_time_span_h', 'is_pre_market', 'lead_source', 'source_tier_score',
        'numerical_features', 'catalyst_type', 'relevance_scope'
    ]
    df_news_clean = df_news[cols_news_27].copy()
    df_news_clean.to_parquet(news_path, index=True)
    logging.info(f"Saved {news_path}: shape {df_news_clean.shape}")

    # Assign all updated columns back to df_en
    df_en["content"] = contents
    df_en["summary_vi"] = summary_vi
    df_en["summary_en"] = summary_en
    df_en["is_useful"] = is_useful
    df_en["catalyst_type"] = catalyst_types
    df_en["relevance_scope"] = relevance_scopes
    df_en["rejection_reason"] = rejection_reasons
    df_en["feat_deal_value_vnd"] = feat_deal_val
    df_en["mask_deal_value"] = mask_deal_val
    df_en["feat_net_profit_vnd"] = feat_net_prof
    df_en["mask_net_profit"] = mask_net_prof
    df_en["feat_pre_tax_profit_vnd"] = feat_pre_tax
    df_en["mask_pre_tax_profit"] = mask_pre_tax
    df_en["feat_revenue_vnd"] = feat_revenue
    df_en["mask_revenue"] = mask_revenue
    df_en["feat_yoy_growth_pct"] = feat_yoy_growth
    df_en["mask_yoy_growth"] = mask_yoy_growth
    df_en["feat_shares_volume"] = feat_shares_vol
    df_en["mask_shares_volume"] = mask_shares_vol
    df_en["feat_cash_dividend_pct"] = feat_cash_div
    df_en["mask_cash_dividend"] = mask_cash_div
    df_en["feat_stock_dividend_pct"] = feat_stock_div
    df_en["mask_stock_dividend"] = mask_stock_div
    df_en["feat_ownership_pct_target"] = feat_own_target
    df_en["mask_ownership_pct_target"] = mask_own_target
    df_en["feat_ownership_pct_change"] = feat_own_change
    df_en["mask_ownership_pct_change"] = mask_own_change
    df_en["provenance_spans"] = prov_spans
    df_en["catalysts"] = new_catalysts
    df_en["metadata"] = new_metadata

    # -------------------------------------------------------------------------
    # STEP 8: Save data/enriched_news_v2.parquet (61,173 rows x 78 cols)
    # -------------------------------------------------------------------------
    logging.info(f"Step 8: Saving updated {enriched_path}...")
    cols_78 = [
        'article_id', 'ticker', 'relevance_scope', 'catalyst_type', 'is_useful',
        'rejection_reason', 'publish_time', 'date', 'source', 'url', 'title',
        'text_summary_vi', 'text_summary_en', 'sum_event_vi', 'sum_context_vi',
        'sum_transmission_vi', 'sum_event_en', 'sum_context_en', 'sum_transmission_en',
        'grounded_evidence', 'financial_mechanism', 'content', 'summary_vi',
        'summary_en', 'feat_net_profit_vnd', 'feat_revenue_vnd', 'feat_pre_tax_profit_vnd',
        'feat_yoy_growth_pct', 'feat_cash_dividend_pct', 'feat_stock_dividend_pct',
        'feat_shares_volume', 'feat_deal_value_vnd', 'feat_ownership_pct_target',
        'feat_ownership_pct_change', 'mask_net_profit', 'mask_revenue',
        'mask_pre_tax_profit', 'mask_yoy_growth', 'mask_cash_dividend',
        'mask_stock_dividend', 'mask_shares_volume', 'mask_deal_value',
        'mask_ownership_pct_target', 'mask_ownership_pct_change', 'tech_return_1d_pct',
        'tech_return_5d_pct', 'tech_return_20d_pct', 'tech_rsi_14', 'tech_vol_ratio_20d',
        'tech_price_vs_sma20_pct', 'tech_volatility_20d', 'tech_beta_60d',
        'tech_ohlcv_open', 'tech_ohlcv_high', 'tech_ohlcv_low', 'tech_ohlcv_close',
        'dim_fundamental', 'dim_short_term_sentiment',
        'dim_long_term_business', 'cluster_id', 'cluster_size', 'media_burst_flag',
        'is_pre_market', 'source_tier_score', 'target_forward_return_1d',
        'target_forward_return_5d', 'target_forward_return_20d', 'target_vnindex_return_5d',
        'target_excess_return_5d', 'target_abnormal_return_5d', 'target_risk_adjusted_return_5d',
        'target_direction', 'target_reaction_regime', 'provenance_spans', 'catalysts',
        'market_context', 'labels', 'metadata'
    ]
    df_en_clean = df_en[cols_78].copy()

    # Serialize nested dictionary columns to JSON strings to prevent PyArrow from expanding into 327 struct leaf columns
    nested_cols = ["provenance_spans", "catalysts", "market_context", "labels", "metadata"]
    for col in nested_cols:
        if col in df_en_clean.columns:
            df_en_clean[col] = df_en_clean[col].apply(
                lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, (dict, list)) else (x if isinstance(x, str) else "")
            )

    df_en_clean.to_parquet(enriched_path, index=False)
    logging.info(f"Saved {enriched_path}: shape {df_en_clean.shape} (Flat 78 columns, no struct expansion)")

    # -------------------------------------------------------------------------
    # STEP 9: Re-export data/train_ready_useful_news_v2.parquet (Exact 78 cols)
    # -------------------------------------------------------------------------
    logging.info(f"Step 9: Re-exporting {train_path}...")
    df_train = df_en_clean[df_en_clean["is_useful"] == True].copy().reset_index(drop=True)
    df_train.to_parquet(train_path, index=False)
    logging.info(f"Saved {train_path}: shape {df_train.shape} (Flat 78 columns, no struct expansion)")

    # -------------------------------------------------------------------------
    # STEP 10: Export 50-Sample ACB Audit Benchmark Files (review.md §Freeze Gate)
    # -------------------------------------------------------------------------
    logging.info("Step 10: Exporting 50-sample ACB audit benchmark...")
    acb_50 = df_en_clean[df_en_clean["ticker"] == "ACB"].head(50).copy()
    audit_cols = [
        "article_id", "ticker", "publish_time", "title", "is_useful", "relevance_scope",
        "catalyst_type", "feat_deal_value_vnd", "mask_deal_value",
        "feat_pre_tax_profit_vnd", "mask_pre_tax_profit",
        "feat_net_profit_vnd", "mask_net_profit",
        "feat_yoy_growth_pct", "mask_yoy_growth",
        "feat_shares_volume", "mask_shares_volume",
        "rejection_reason", "financial_mechanism"
    ]
    archive_dir = Path("data/archive") if Path("data/archive").exists() else Path("data")
    
    # Export 50-sample files
    acb_50[audit_cols].to_csv(archive_dir / "audit_export_acb_50.csv", index=False)
    acb_50[audit_cols].to_json(archive_dir / "audit_export_acb_50.json", orient="records", force_ascii=False, indent=2)
    # Also keep 45-sample files for backward compatibility
    acb_50.head(45)[audit_cols].to_csv(archive_dir / "audit_export_acb_45.csv", index=False)
    acb_50.head(45)[audit_cols].to_json(archive_dir / "audit_export_acb_45.json", orient="records", force_ascii=False, indent=2)

    md_lines = ["# 50-Sample ACB Quality Audit Benchmark (Records #1 - #50)\n\n",
                "| # | ID | Useful | Scope | Catalyst Type | Primary Catalyst | Secondary | Deal VND | EBT VND | EAT VND | YoY% | Vol | Title |\n",
                "|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---|\n"]
    for i, (_, r) in enumerate(acb_50.iterrows()):
        d_val = f"{r['feat_deal_value_vnd']:,.0f} ({int(r['mask_deal_value'])})" if r['feat_deal_value_vnd'] > 0 else "0 (0)"
        ebt_val = f"{r['feat_pre_tax_profit_vnd']:,.0f} ({int(r['mask_pre_tax_profit'])})" if r['feat_pre_tax_profit_vnd'] > 0 else "0 (0)"
        eat_val = f"{r['feat_net_profit_vnd']:,.0f} ({int(r['mask_net_profit'])})" if r['feat_net_profit_vnd'] > 0 else "0 (0)"
        yoy_val = f"{r['feat_yoy_growth_pct']}% ({int(r['mask_yoy_growth'])})" if r['feat_yoy_growth_pct'] != 0 else "0 (0)"
        vol_val = f"{r['feat_shares_volume']:,.0f} ({int(r['mask_shares_volume'])})" if r['feat_shares_volume'] > 0 else "0 (0)"
        
        cat_item = r['catalysts']
        cat_dict = json.loads(cat_item) if isinstance(cat_item, str) else (cat_item if isinstance(cat_item, dict) else {})
        prim_c = cat_dict.get('primary', '')
        sec_c = str(cat_dict.get('secondary', []))

        t_clean = str(r['title']).replace("|", "\\|")[:55]
        md_lines.append(f"| {i+1} | {r['article_id']} | `{r['is_useful']}` | `{r['relevance_scope']}` | `{r['catalyst_type']}` | `{prim_c}` | `{sec_c}` | {d_val} | {ebt_val} | {eat_val} | {yoy_val} | {vol_val} | {t_clean} |\n")
    
    with open(archive_dir / "audit_export_acb_50.md", "w", encoding="utf-8") as f:
        f.writelines(md_lines)
    with open(archive_dir / "audit_export_acb_45.md", "w", encoding="utf-8") as f:
        f.writelines(md_lines[:48])  # header + 45 rows
    logging.info(f"Saved {archive_dir}/audit_export_acb_50.csv/.json/.md and audit_export_acb_45.*")

    # Also export CII audit cases (review.md focus)
    cii_cases_ids = [7487, 7607, 7553, 7556, 7601, 7490, 6380, 6623, 7143, 7342, 7374, 7311]
    cii_audit = df_en_clean[df_en_clean["article_id"].isin(cii_cases_ids)].copy()
    if len(cii_audit) > 0:
        cii_audit[audit_cols].to_csv(archive_dir / "audit_export_cii_cases.csv", index=False)
        cii_audit[audit_cols].to_json(archive_dir / "audit_export_cii_cases.json", orient="records", force_ascii=False, indent=2)
        md_lines_cii = ["# CII Key Audit Cases (review.md feedback verification)\n\n",
                        "| # | ID | Useful | Scope | Catalyst Type | Primary Catalyst | Secondary | NP (Mask) | Rev (Mask) | Vol (Mask) | Own% (Mask) | Title |\n",
                        "|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---|\n"]
        for i, (_, r) in enumerate(cii_audit.iterrows()):
            eat_val = f"{r['feat_net_profit_vnd']:,.0f} ({int(r['mask_net_profit'])})" if r['feat_net_profit_vnd'] > 0 else "0 (0)"
            rev_val = f"{r['feat_revenue_vnd']:,.0f} ({int(r['mask_revenue'])})" if r['feat_revenue_vnd'] > 0 else "0 (0)"
            vol_val = f"{r['feat_shares_volume']:,.0f} ({int(r['mask_shares_volume'])})" if r['feat_shares_volume'] > 0 else "0 (0)"
            own_val = f"{r['feat_ownership_pct_target']}%" if r['feat_ownership_pct_target'] > 0 else "0"
            cat_item = r['catalysts']
            cat_dict = json.loads(cat_item) if isinstance(cat_item, str) else (cat_item if isinstance(cat_item, dict) else {})
            prim_c = cat_dict.get('primary', '')
            sec_c = str(cat_dict.get('secondary', []))
            t_clean = str(r['title']).replace("|", "\\|")[:55]
            md_lines_cii.append(f"| {i+1} | {r['article_id']} | `{r['is_useful']}` | `{r['relevance_scope']}` | `{r['catalyst_type']}` | `{prim_c}` | `{sec_c}` | {eat_val} | {rev_val} | {vol_val} | {own_val} | {t_clean} |\n")
        with open(archive_dir / "audit_export_cii_cases.md", "w", encoding="utf-8") as f:
            f.writelines(md_lines_cii)
        logging.info(f"Saved {archive_dir}/audit_export_cii_cases.csv/.json/.md")

    # -------------------------------------------------------------------------
    # STEP 11: VALIDATOR 7 - HOLDOUT EXPORT (review.md §Freeze Gate)
    # -------------------------------------------------------------------------
    logging.info("Step 11: Exporting 100-article diverse holdout for freeze gate acceptance testing...")
    holdout_tickers = ['ACB', 'BID', 'CTG', 'TCB', 'VCB', 'VPB', 'MBB', 'HPG', 'FPT', 'VNM',
                       'STB', 'HDB', 'TPB', 'SSI', 'PNJ', 'DCM', 'NKG', 'PDR', 'DXG', 'MSN']
    holdout_parts = []
    # Sample 5 articles per ticker for diversity (20 tickers × 5 = 100)
    for t in holdout_tickers:
        t_df = df_en_clean[df_en_clean["ticker"] == t]
        if len(t_df) == 0:
            continue
        useful = t_df[t_df["is_useful"] == True]
        not_useful = t_df[t_df["is_useful"] == False]
        sector = t_df[t_df["relevance_scope"] == "sector"]

        samples = []
        if len(useful) > 0:
            samples.append(useful.sample(n=min(3, len(useful)), random_state=42))
        if len(not_useful) > 0:
            samples.append(not_useful.sample(n=min(1, len(not_useful)), random_state=42))
        if len(sector) > 0:
            samples.append(sector.sample(n=min(1, len(sector)), random_state=42))

        if samples:
            combined = pd.concat(samples).drop_duplicates(subset=["article_id"]).head(5)
            holdout_parts.append(combined)

    if holdout_parts:
        holdout = pd.concat(holdout_parts).reset_index(drop=True)
    else:
        holdout = df_en_clean.sample(n=100, random_state=42)

    holdout_audit_cols = [
        "article_id", "ticker", "publish_time", "title", "is_useful", "relevance_scope",
        "catalyst_type", "feat_deal_value_vnd", "mask_deal_value",
        "feat_pre_tax_profit_vnd", "mask_pre_tax_profit",
        "feat_net_profit_vnd", "mask_net_profit",
        "feat_revenue_vnd", "mask_revenue",
        "feat_yoy_growth_pct", "mask_yoy_growth",
        "feat_shares_volume", "mask_shares_volume",
        "feat_ownership_pct_target", "mask_ownership_pct_target",
        "rejection_reason", "financial_mechanism"
    ]
    holdout[holdout_audit_cols].to_csv(archive_dir / "holdout_100_diverse.csv", index=False)
    holdout[holdout_audit_cols].to_json(archive_dir / "holdout_100_diverse.json", orient="records", force_ascii=False, indent=2)

    # Also export provenance for verification
    holdout_prov_cols = ["article_id", "ticker", "title", "provenance_spans", "content"]
    holdout[holdout_prov_cols].to_json(archive_dir / "holdout_100_provenance.json", orient="records", force_ascii=False, indent=2)

    # Generate markdown
    md_lines_h = ["# 100-Article Diverse Holdout for Freeze Gate\n\n",
                  f"**Total articles**: {len(holdout)} across {holdout['ticker'].nunique()} tickers\n\n",
                  "| # | ID | Ticker | Useful | Scope | Catalyst | Deal (Mask) | EBT (Mask) | EAT (Mask) | YoY% (Mask) | Title |\n",
                  "|:--:|:--:|:------:|:------:|:-----:|:--------:|:-----------:|:----------:|:----------:|:-----------:|:------|\n"]
    for i, (_, r) in enumerate(holdout.iterrows()):
        d_val = f"{r['feat_deal_value_vnd']:,.0f} ({int(r['mask_deal_value'])})" if r['feat_deal_value_vnd'] > 0 else "0 (0)"
        ebt_val = f"{r['feat_pre_tax_profit_vnd']:,.0f} ({int(r['mask_pre_tax_profit'])})" if r['feat_pre_tax_profit_vnd'] > 0 else "0 (0)"
        eat_val = f"{r['feat_net_profit_vnd']:,.0f} ({int(r['mask_net_profit'])})" if r['feat_net_profit_vnd'] > 0 else "0 (0)"
        yoy_val = f"{r['feat_yoy_growth_pct']}% ({int(r['mask_yoy_growth'])})" if r['feat_yoy_growth_pct'] != 0 else "0 (0)"
        t_clean = str(r['title']).replace("|", "\\|")[:50]
        md_lines_h.append(f"| {i+1} | {r['article_id']} | {r['ticker']} | `{r['is_useful']}` | `{r['relevance_scope']}` | `{r['catalyst_type']}` | {d_val} | {ebt_val} | {eat_val} | {yoy_val} | {t_clean} |\n")
    with open(archive_dir / "holdout_100_diverse.md", "w", encoding="utf-8") as f:
        f.writelines(md_lines_h)
    logging.info(f"Saved {archive_dir}/holdout_100_diverse.csv/.json/.md: {len(holdout)} articles across {holdout['ticker'].nunique()} tickers")

    # -------------------------------------------------------------------------
    # SUMMARY REPORT
    # -------------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("🏆 PHASE 3+4 COMPREHENSIVE NEWS QUALITY REMEDIATION AUDIT REPORT")
    print("=" * 70)
    print(f"1. news.parquet:                     {df_news_clean.shape}")
    print(f"2. enriched_news_v2.parquet:         {df_en_clean.shape}")
    print(f"3. train_ready_useful_news_v2:       {df_train.shape}")
    print(f"4. audit_export_acb_50:              {acb_50.shape}")
    print(f"5. holdout_100_diverse:              {holdout.shape}")
    print(f"Exact 78-column schema match:        {list(df_en_clean.columns) == list(df_train.columns)}")
    print(f"\nRelevance Scopes Distribution:\n{df_en_clean['relevance_scope'].value_counts().to_string()}")
    print(f"\n--- Feature Mask Counts ---")
    print(f"Deal Values Active (mask=1):         {int(df_en_clean['mask_deal_value'].sum()):,} articles")
    print(f"Pre-tax Profit Active (mask=1):      {int(df_en_clean['mask_pre_tax_profit'].sum()):,} articles")
    print(f"Net Profit Active (mask=1):          {int(df_en_clean['mask_net_profit'].sum()):,} articles")
    print(f"Revenue Active (mask=1):             {int(df_en_clean['mask_revenue'].sum()):,} articles")
    print(f"YoY Growth Active (mask=1):          {int(df_en_clean['mask_yoy_growth'].sum()):,} articles")
    print(f"Shares Volume Active (mask=1):       {int(df_en_clean['mask_shares_volume'].sum()):,} articles")
    print(f"Ownership Active (mask=1):           {int(df_en_clean['mask_ownership_pct_target'].sum()):,} articles")
    print(f"\n--- New Validator Metrics ---")
    print(f"Cross-Entity Leaks Purged:           {cross_entity_purged}")
    print(f"Sector Features Zeroed:              {sector_features_zeroed}")
    print(f"Sparse Mechanisms Marked:            {sparse_mechanism_count}")

    # -------------------------------------------------------------------------
    # STEP 12: AUTOMATED HOLDOUT FREEZE GATE ACCEPTANCE AUDIT
    # -------------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("🔒 ACB REGRESSION TEST SUITE (review.md Mandatory Gate)")
    print("=" * 70)
    # 1. #40 [ID 263] 28-bank NII +17%
    r40 = df_en_clean[df_en_clean["article_id"] == 263].iloc[0]
    c40 = json.loads(r40["catalysts"]) if isinstance(r40["catalysts"], str) else r40["catalysts"]
    pass40 = (r40["relevance_scope"] == "sector" and 
              r40["feat_yoy_growth_pct"] == 0.0 and r40["mask_yoy_growth"] == 0 and 
              c40.get("primary") == "macro.sector_dynamics")
    print(f"Test #40 [ID 263] (28-bank NII +17%): {'PASSED ✅' if pass40 else 'FAILED ❌'}")
    print(f"   Scope: {r40['relevance_scope']} (expected 'sector') | YoY: {r40['feat_yoy_growth_pct']} (mask={r40['mask_yoy_growth']}, expected 0) | Primary: {c40.get('primary')} (expected 'macro.sector_dynamics')")

    # 2. #45 [ID 241] HDB 112B + ownership 90%
    r45 = df_en_clean[df_en_clean["article_id"] == 241].iloc[0]
    c45 = json.loads(r45["catalysts"]) if isinstance(r45["catalysts"], str) else r45["catalysts"]
    pass45 = (r45["feat_deal_value_vnd"] == 0.0 and r45["mask_deal_value"] == 0 and
              r45["feat_ownership_pct_target"] == 0.0 and r45["mask_ownership_pct_target"] == 0 and
              "corporate_action.capital_increase" not in c45.get("secondary", []) and
              c45.get("primary") == "macro.sector_dynamics")
    print(f"Test #45 [ID 241] (HDB 112B + own 90%): {'PASSED ✅' if pass45 else 'FAILED ❌'}")
    print(f"   Deal: {r45['feat_deal_value_vnd']} (expected 0) | Own: {r45['feat_ownership_pct_target']} (expected 0) | Sec: {c45.get('secondary')} (no capital_increase) | Primary: {c45.get('primary')}")

    # 3. #50 [ID 272] 216M shares toàn ngành
    r50 = df_en_clean[df_en_clean["article_id"] == 272].iloc[0]
    c50 = json.loads(r50["catalysts"]) if isinstance(r50["catalysts"], str) else r50["catalysts"]
    pass50 = (r50["relevance_scope"] == "sector" and
              r50["feat_shares_volume"] == 0.0 and r50["mask_shares_volume"] == 0 and
              c50.get("primary") == "macro.sector_dynamics")
    print(f"Test #50 [ID 272] (216M shares banking): {'PASSED ✅' if pass50 else 'FAILED ❌'}")
    print(f"   Scope: {r50['relevance_scope']} (expected 'sector') | Vol: {r50['feat_shares_volume']} (mask={r50['mask_shares_volume']}, expected 0) | Primary: {c50.get('primary')} (expected 'macro.sector_dynamics')")

    # Bonus: #47 [ID 251] nợ xấu 27 ngân hàng +10.6%
    r47 = df_en_clean[df_en_clean["article_id"] == 251].iloc[0]
    c47 = json.loads(r47["catalysts"]) if isinstance(r47["catalysts"], str) else r47["catalysts"]
    pass47 = (r47["relevance_scope"] == "sector" and
              r47["feat_yoy_growth_pct"] == 0.0 and r47["mask_yoy_growth"] == 0 and
              c47.get("primary") == "macro.sector_dynamics")
    print(f"Test #47 [ID 251] (Nợ xấu 27 bank +10.6%): {'PASSED ✅' if pass47 else 'FAILED ❌'}")
    print(f"   Scope: {r47['relevance_scope']} (expected 'sector') | YoY: {r47['feat_yoy_growth_pct']} (mask={r47['mask_yoy_growth']}, expected 0) | Primary: {c47.get('primary')}")

    # Bonus: #49 [ID 266] Virus Hanta leak
    r49 = df_en_clean[df_en_clean["article_id"] == 266].iloc[0]
    pass49 = (r49["relevance_scope"] == "irrelevant" and r49["is_useful"] == False)
    print(f"Test #49 [ID 266] (Virus Hanta leak): {'PASSED ✅' if pass49 else 'FAILED ❌'}")
    print(f"   Scope: {r49['relevance_scope']} (expected 'irrelevant') | Useful: {r49['is_useful']} (expected False)")

    print("\n" + "=" * 70)
    print("🎯 FREEZE GATE ACCEPTANCE SCORECARD (review.md §Freeze Gate)")
    print("=" * 70)
    holdout_prov_dict = {r["article_id"]: r for r in holdout[["article_id", "provenance_spans", "content"]].to_dict(orient="records")}
    check_cols = [
        ("feat_net_profit_vnd", "mask_net_profit", "net_profit_vnd"),
        ("feat_pre_tax_profit_vnd", "mask_pre_tax_profit", "pre_tax_profit_vnd"),
        ("feat_deal_value_vnd", "mask_deal_value", "deal_value_vnd"),
        ("feat_revenue_vnd", "mask_revenue", "revenue_vnd"),
        ("feat_ownership_pct_target", "mask_ownership_pct_target", "ownership_pct_target"),
        ("feat_shares_volume", "mask_shares_volume", "shares_volume"),
        ("feat_yoy_growth_pct", "mask_yoy_growth", "yoy_growth_pct"),
    ]

    holdout_leaks = 0
    holdout_invalid_deals = 0
    holdout_intermediaries = 0
    holdout_genuine_facts = 0

    for _, hr in holdout.iterrows():
        haid = hr["article_id"]
        ht = hr["ticker"]
        htitle = hr["title"]
        h_is_useful = hr["is_useful"]
        h_prov = holdout_prov_dict.get(haid, {})
        h_spans = h_prov.get("provenance_spans", {})
        if isinstance(h_spans, str):
            h_spans = json.loads(h_spans)
        h_content = str(h_prov.get("content", ""))

        if is_third_party_subject(htitle, ht) and h_is_useful:
            holdout_intermediaries += 1

        for f_col, m_col, p_key in check_cols:
            if hr[m_col] == 1:
                val = hr[f_col]
                entry = h_spans.get(p_key, {})
                ok, reason = check_fact_validity(ht, p_key, entry, h_content, htitle)
                if not ok:
                    holdout_leaks += 1
                    print(f"❌ FAIL: Holdout ID {haid} ({ht}) - {p_key} = {val} invalid: {reason}")
                else:
                    holdout_genuine_facts += 1

    print(f"1. Critical Cross-Entity Errors:      {holdout_leaks} (Target: 0)")
    print(f"2. Intermediary / Third-party in useful: {holdout_intermediaries} (Target: 0)")
    print(f"3. Verified Genuine Quantitative Facts:  {holdout_genuine_facts}")
    
    regression_all_pass = pass40 and pass45 and pass50 and pass47 and pass49
    freeze_ready = (holdout_leaks == 0) and (holdout_intermediaries == 0) and regression_all_pass
    print(f"\n>>> FREEZE GATE VERDICT: {'PASSED 🏆 - READY TO FREEZE' if freeze_ready else 'FAILED ❌ - NEEDS WORK'}")
    print("=" * 70)


if __name__ == "__main__":
    run_remediation_v2()

