# -*- coding: utf-8 -*-
"""Migrate pipeline outputs from output/ to BCTC_Theo_Ma/PC_Tuan/<TICKER>/<TICKER>_output/{summary,full_text}/."""

import os
import sys
import glob
import shutil
import re

sys.stdout.reconfigure(encoding="utf-8")

SRC_DIR = "output"
BASE_DIR = os.path.join("BCTC_Theo_Ma", "PC_Tuan")

files = glob.glob(os.path.join(SRC_DIR, "*.md"))
print(f"[*] Found {len(files)} markdown output files to migrate from {SRC_DIR}")

counts = {"VRE": 0, "KDH": 0, "PDR": 0, "OTHER": 0}

for fpath in sorted(files):
    fname = os.path.basename(fpath)
    # Pattern: {ticker}_{quarter}_{year}_full_text.md or {ticker}_{quarter}_{year}_summary.md
    m = re.match(r"^([a-zA-Z0-9]+)_(q\d)_(\d{4})_(full_text|summary)\.md$", fname, re.IGNORECASE)
    if not m:
        print(f"  [?] Skipping unmatched filename: {fname}")
        continue

    ticker = m.group(1).upper()
    quarter = m.group(2).upper()
    year = m.group(3)
    doc_type = m.group(4).lower()  # 'full_text' or 'summary'

    ticker_dest_dir = os.path.join(BASE_DIR, ticker, f"{ticker}_output", doc_type)
    os.makedirs(ticker_dest_dir, exist_ok=True)

    dest_path = os.path.join(ticker_dest_dir, fname)
    shutil.copy2(fpath, dest_path)
    if ticker in counts:
        counts[ticker] += 1
    else:
        counts["OTHER"] += 1

print("\n[+] Migration summary:")
for t, c in counts.items():
    print(f"  - {t}: {c} files transferred")

print(f"[OK] Total files migrated: {sum(counts.values())}")
