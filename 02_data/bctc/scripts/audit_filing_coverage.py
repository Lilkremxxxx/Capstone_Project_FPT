# -*- coding: utf-8 -*-
"""
scripts/audit_filing_coverage.py
Comprehensive audit of filing completeness for all tickers from 2020 to 2026.
Identifies exactly which quarters exist, which are missing, and root cause.
"""

import os
import sys
import glob
import re
import json

sys.stdout.reconfigure(encoding='utf-8')

DATA_ROOT = "BCTC_Theo_Ma/PC_Bang"

expected_quarters = []
for y in range(2020, 2026):
    for q in range(1, 5):
        expected_quarters.append(f"Q{q}_{y}")
# 2026: Q1, Q2 (current period is Oct 2026)
for q in range(1, 3):
    expected_quarters.append(f"Q{q}_2026")

total_expected = len(expected_quarters) # 26 quarters

tickers = sorted([d for d in os.listdir(DATA_ROOT) if os.path.isdir(os.path.join(DATA_ROOT, d))])

print("=" * 110)
print(f"BÁO CÁO KIỂM TOÁN TÍNH ĐẦY ĐỦ DỮ LIỆU BCTC (2020 - 2026) CHO {len(tickers)} MÃ CỔ PHIẾU")
print(f"Tổng số kỳ chuẩn hóa dự kiến: {total_expected} kỳ/mã (Từ Q1/2020 đến Q2/2026)")
print("=" * 110)

audit_results = []

for ticker in tickers:
    t_dir = os.path.join(DATA_ROOT, ticker)
    
    # 1. Check raw PDFs downloaded
    raw_pdfs = glob.glob(f"{t_dir}/**/*.pdf", recursive=True)
    
    # 2. Check full_text files
    ft_files = glob.glob(f"{t_dir}/*_output/full_text/*_full_text.md")
    
    # 3. Check summary files
    sm_files = glob.glob(f"{t_dir}/*_output/summary/*_summary.md")
    
    present_quarters = set()
    for f in ft_files:
        m = re.search(r"_q(\d)_(\d{4})_full_text\.md$", os.path.basename(f).lower())
        if m:
            present_quarters.add(f"Q{m.group(1)}_{m.group(2)}")
            
    missing_quarters = [q for q in expected_quarters if q not in present_quarters]
    extra_quarters = [q for q in present_quarters if q not in expected_quarters]
    
    audit_results.append({
        "ticker": ticker,
        "raw_pdfs": len(raw_pdfs),
        "full_text": len(ft_files),
        "summary": len(sm_files),
        "present_count": len(present_quarters),
        "missing_count": len(missing_quarters),
        "missing_list": missing_quarters,
        "extra_list": extra_quarters
    })

# Print formatted table
header = f"{'Mã CP':<6} | {'PDF gốc':<8} | {'FullText':<8} | {'Summary':<8} | {'Đầy đủ':<10} | {'Thiếu':<6} | {'Danh sách các kỳ bị thiếu'}"
print(header)
print("-" * 110)

total_ft = sum(r['full_text'] for r in audit_results)
total_sm = sum(r['summary'] for r in audit_results)
total_missing = sum(r['missing_count'] for r in audit_results)

for r in audit_results:
    m_str = ", ".join(r['missing_list']) if r['missing_list'] else "100% ĐẦY ĐỦ (26/26 kỳ)"
    status = f"{r['present_count']}/26"
    print(f"{r['ticker']:<6} | {r['raw_pdfs']:<8} | {r['full_text']:<8} | {r['summary']:<8} | {status:<10} | {r['missing_count']:<6} | {m_str}")

print("-" * 110)
print(f"TỔNG CỘNG: {total_ft} files FullText | {total_sm} files Summary | Tổng cộng thiếu {total_missing} kỳ trên toàn bộ 22 mã.")
print("=" * 110)

# Write results to json for detailed analysis
with open("evaluations/filing_completeness_audit.json", "w", encoding="utf-8") as f:
    json.dump(audit_results, f, ensure_ascii=False, indent=2)
