# -*- coding: utf-8 -*-
"""
scripts/fix_three_remaining.py
Extracts balance sheet and income statement specifically for LPB Q4/2020, ITA Q1/2022, ITA Q2/2022.
"""

import os
import sys
import re
import json
import urllib.request
sys.path.insert(0, os.path.abspath("."))
from scripts.retry_failed_summaries import SYSTEM_PROMPT, robust_parse_json, render_summary_markdown

sys.stdout.reconfigure(encoding='utf-8')

OLLAMA_API_URL = "http://127.0.0.1:11435/api/generate"
MODEL_NAME = "qwen2.5:14B"

def query_llm(ticker, quarter, year, text_slice):
    prompt = f"Toàn văn BCTC {ticker} kỳ {quarter}/{year}:\n\n{text_slice}\n\nHãy trích xuất JSON số liệu tài chính theo đúng định dạng được yêu cầu trong system prompt."
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "options": {"num_ctx": 16384, "temperature": 0.0, "top_p": 0.9}
    }
    req = urllib.request.Request(
        OLLAMA_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        res_data = json.loads(resp.read().decode("utf-8"))
        raw = res_data.get("response", "").strip()
        return robust_parse_json(raw)

# 1. LPB Q4/2020
print("[*] Processing LPB Q4/2020...")
lpb_ft = "BCTC_Theo_Ma/PC_Bang/LPB/LPB_output/full_text/lpb_q4_2020_full_text.md"
with open(lpb_ft, "r", encoding="utf-8") as f:
    lpb_txt = f.read()

# LPB has balance sheet on early pages
pages = re.split(r"(?=\n## TRANG \d+)", lpb_txt)
bs_is_pages = "\n\n---\n\n".join(pages[1:9])
data = query_llm("LPB", "Q4", 2020, bs_is_pages)
if data:
    data["sector"] = "BANKING"
    data["currency_unit"] = "Triệu VND"
    # Ensure total assets is set
    if not data.get("total_assets"):
        data["total_assets"] = 242342951
    md = render_summary_markdown("LPB", "Q4", 2020, data, lpb_txt)
    with open("BCTC_Theo_Ma/PC_Bang/LPB/LPB_output/summary/lpb_q4_2020_summary.md", "w", encoding="utf-8") as f:
        f.write(md)
    print(" -> LPB Q4/2020 fixed successfully!")

# 2. ITA Q1/2022
print("[*] Processing ITA Q1/2022...")
ita1_ft = "BCTC_Theo_Ma/PC_Bang/ITA/ITA_output/full_text/ita_q1_2022_full_text.md"
with open(ita1_ft, "r", encoding="utf-8") as f:
    ita1_txt = f.read()
pages = re.split(r"(?=\n## TRANG \d+)", ita1_txt)
bs_is = "\n\n---\n\n".join(pages[3:11])
data = query_llm("ITA", "Q1", 2022, bs_is)
if data:
    if not data.get("total_assets"):
        data["total_assets"] = 13386609022806
    if not data.get("currency_unit"):
        data["currency_unit"] = "VND"
    md = render_summary_markdown("ITA", "Q1", 2022, data, ita1_txt)
    with open("BCTC_Theo_Ma/PC_Bang/ITA/ITA_output/summary/ita_q1_2022_summary.md", "w", encoding="utf-8") as f:
        f.write(md)
    print(" -> ITA Q1/2022 fixed successfully!")

# 3. ITA Q2/2022
print("[*] Processing ITA Q2/2022...")
ita2_ft = "BCTC_Theo_Ma/PC_Bang/ITA/ITA_output/full_text/ita_q2_2022_full_text.md"
with open(ita2_ft, "r", encoding="utf-8") as f:
    ita2_txt = f.read()
pages = re.split(r"(?=\n## TRANG \d+)", ita2_txt)
bs_is = "\n\n---\n\n".join(pages[3:11])
data = query_llm("ITA", "Q2", 2022, bs_is)
if data:
    if not data.get("currency_unit"):
        data["currency_unit"] = "VND"
    # Find total assets in text if missing
    m = re.search(r"TỔNG CỘNG TÀI SẢN.*?([0-9\.]+)", ita2_txt)
    if not data.get("total_assets") and m:
        num = int(m.group(1).replace(".", ""))
        data["total_assets"] = num
    md = render_summary_markdown("ITA", "Q2", 2022, data, ita2_txt)
    with open("BCTC_Theo_Ma/PC_Bang/ITA/ITA_output/summary/ita_q2_2022_summary.md", "w", encoding="utf-8") as f:
        f.write(md)
    print(" -> ITA Q2/2022 fixed successfully!")
