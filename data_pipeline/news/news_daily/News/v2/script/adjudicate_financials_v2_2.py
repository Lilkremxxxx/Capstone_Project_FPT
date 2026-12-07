#!/usr/bin/env python3
"""
script/adjudicate_financials_v2_2.py
--------------------------------------------------------------------------------
Pipeline Trọng tài LLM (Gemini 3.8 Flash Low qua agy CLI) giải quyết bất đồng
số liệu tài chính giữa bản V1 (News/v1) và V2 (News/v2).

Tính năng:
1. Trích xuất tập ứng viên bất đồng (feat_revenue_vnd, feat_net_profit_vnd)
   giữa V2.2 train-ready và V1 enriched_news_v2 -> candidates.parquet.
2. Xáo ngẫu nhiên A/B độc lập, lưu khóa riêng (khóa giải mã v1/v2), LLM bị mù bản trích xuất.
3. Hỗ trợ chia N shard, checkpoint/resume qua JSONL an toàn.
4. Chế độ pilot 20 bài (seed=3) xuất pilot_20.jsonl và pilot_20_review.csv.
5. Kiểm soát Quota hồi phục tự động (RESOURCE_EXHAUSTED cooldown).
--------------------------------------------------------------------------------
"""

import os
import json
import time
import re
import argparse
import subprocess
import threading
import random
import signal
import concurrent.futures
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple

import pandas as pd
import numpy as np

# Đường dẫn thư mục
SCRIPT_DIR = Path(__file__).resolve().parent
V2_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = V2_DIR.parent
DATA_V2_2_DIR = V2_DIR / "data_v2_2"
ADJUDICATION_DIR = DATA_V2_2_DIR / "adjudication"

TRAIN_READY_PATH = DATA_V2_2_DIR / "train_ready_multimodal_news_v2_2.parquet"
V1_ENRICHED_PATH = PROJECT_ROOT / "v1" / "data" / "enriched_news_v2.parquet"
CANDIDATES_PATH = ADJUDICATION_DIR / "candidates.parquet"

FIELDS = [
    "feat_revenue_vnd",
    "feat_net_profit_vnd",
    "feat_pre_tax_profit_vnd",
    "feat_yoy_growth_pct"
]

FIELD_LABELS = {
    "feat_revenue_vnd": "Doanh thu thuần / Tổng thu nhập hoạt động (VND)",
    "feat_net_profit_vnd": "Lợi nhuận sau thuế / Lãi ròng (VND)",
    "feat_pre_tax_profit_vnd": "Lợi nhuận trước thuế (VND)",
    "feat_yoy_growth_pct": "Tăng trưởng cùng kỳ YoY (%)"
}

QUOTA_LOCK = threading.Lock()
QUOTA_RESUME_TIME = 0.0
STOP_REQUESTED = threading.Event()


def handle_stop_signal(signum, frame):
    sig_name = "SIGTERM" if signum == signal.SIGTERM else "SIGINT"
    print(f"\n🛑 Nhận tín hiệu dừng ({sig_name}). Đang hoàn tất các tác vụ đang chạy...", flush=True)
    STOP_REQUESTED.set()


signal.signal(signal.SIGTERM, handle_stop_signal)
signal.signal(signal.SIGINT, handle_stop_signal)


def parse_args():
    parser = argparse.ArgumentParser(description="Pipeline Trọng tài LLM số liệu tài chính V1 vs V2.")
    parser.add_argument("--prepare-candidates", action="store_true", help="Trích xuất tập ứng viên bất đồng và lưu candidates.parquet")
    parser.add_argument("--num-shards", type=int, default=6, help="Tổng số shard cần chia (mặc định: 6)")
    parser.add_argument("--shard", type=int, default=1, help="Số thứ tự shard hiện tại (1-indexed, mặc định: 1)")
    parser.add_argument("--profile", type=int, default=0, help="Profile accN (1-10) để chạy môi trường agy cách ly. 0 = dùng môi trường hiện tại")
    parser.add_argument("--concurrency", type=int, default=1, help="Số luồng đồng thời trong mỗi shard (mặc định: 1)")
    parser.add_argument("--pilot", action="store_true", help="Chạy chế độ thử nghiệm pilot 20 bài với seed=3")
    parser.add_argument("--pilot-size", type=int, default=20, help="Số lượng bài chạy pilot (mặc định: 20)")
    parser.add_argument("--seed", type=int, default=3, help="Seed ngẫu nhiên lấy mẫu pilot (mặc định: 3)")
    parser.add_argument("--model", type=str, default="gemini-3.8-flash-low", help="Tên model agy (mặc định: gemini-3.8-flash-low)")
    parser.add_argument("--limit", type=int, default=0, help="Giới hạn số bài xử lý trong lần chạy (0 = toàn bộ)")
    parser.add_argument("--batch-size", type=int, default=1, help="Kích thước batch bài báo trong 1 prompt (mặc định: 1)")
    parser.add_argument("--sweep", type=int, default=0, help="Sweep K (1..num-shards): chia lại các bài CHƯA xong của --sweep-shards cho nhiều account")
    parser.add_argument("--orig-num-shards", type=int, default=6, help="Số shard gốc (để tái tạo phân bổ stride)")
    parser.add_argument("--sweep-shards", type=str, default="", help="Danh sách shard gốc cần quét, vd '2,5,6' (chỉ các shard đã dừng)")
    return parser.parse_args()


def is_diff(s_v2: pd.Series, s_v1: pd.Series) -> pd.Series:
    """Xác định bất đồng giữa hai chuỗi số liệu tài chính (> 5% hoặc một bên 0 một bên khác 0)."""
    v2 = s_v2.fillna(0.0)
    v1 = s_v1.fillna(0.0)
    c_zero = ((v2 == 0) & (v1 != 0)) | ((v2 != 0) & (v1 == 0))
    denom = np.maximum(np.abs(v2), np.abs(v1))
    diff_pct = np.where(denom > 0, np.abs(v2 - v1) / denom, 0.0)
    c_diff = (v2 != 0) & (v1 != 0) & (diff_pct > 0.05)
    return c_zero | c_diff


def build_candidates_dataset(train_ready_path: Path, v1_path: Path, out_path: Path, seed: int = 42) -> pd.DataFrame:
    """Tạo tập ứng viên bất đồng và lưu candidates.parquet kèm gán khóa mù A/B ngẫu nhiên."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"📖 Đang đọc Train-ready V2.2: {train_ready_path}...")
    df_v2 = pd.read_parquet(train_ready_path)
    print(f"📖 Đang đọc V1 Enriched: {v1_path}...")
    df_v1 = pd.read_parquet(v1_path)

    cols_v2_keep = ["article_id", "ticker", "title", "content", "url", "publish_time"] + FIELDS
    cols_v1_keep = ["ticker", "url"] + FIELDS

    merged = pd.merge(df_v2[cols_v2_keep], df_v1[cols_v1_keep], on=["ticker", "url"], suffixes=("_v2", "_v1"))

    diff_rev = is_diff(merged["feat_revenue_vnd_v2"], merged["feat_revenue_vnd_v1"])
    diff_np = is_diff(merged["feat_net_profit_vnd_v2"], merged["feat_net_profit_vnd_v1"])
    mask = diff_rev | diff_np

    candidates = merged[mask].copy().sort_values("article_id").reset_index(drop=True)

    # Gán khóa xáo ngẫu nhiên A/B (seed cố định để tái lập 100%)
    np.random.seed(seed)
    is_a_v2 = np.random.rand(len(candidates)) > 0.5
    candidates["key_A"] = np.where(is_a_v2, "v2", "v1")
    candidates["key_B"] = np.where(is_a_v2, "v1", "v2")

    for col in FIELDS:
        col_v2 = f"{col}_v2"
        col_v1 = f"{col}_v1"
        candidates[f"{col}_A"] = np.where(is_a_v2, candidates[col_v2], candidates[col_v1])
        candidates[f"{col}_B"] = np.where(is_a_v2, candidates[col_v1], candidates[col_v2])

    candidates.to_parquet(out_path, index=False)
    print(f"✅ Đã lưu {len(candidates):,} bài ứng viên bất đồng vào {out_path}")
    print(f"   - Phân bố khóa A: v2 = {(candidates['key_A'] == 'v2').sum():,}, v1 = {(candidates['key_A'] == 'v1').sum():,}")
    return candidates


def format_num_display(val: Any, is_pct: bool = False) -> str:
    """Format số liệu hiển thị thân thiện, ghi rõ tỷ/triệu VND hoặc %."""
    if val is None or pd.isna(val):
        return "null"
    try:
        fval = float(val)
    except (ValueError, TypeError):
        return str(val)

    if fval == 0.0:
        return "0"

    if is_pct:
        return f"{fval:.2f}%"

    abs_val = abs(fval)
    if abs_val >= 1e12:
        return f"{fval:,.0f} ({fval / 1e12:.2f} nghìn tỷ VND)"
    elif abs_val >= 1e9:
        return f"{fval:,.0f} ({fval / 1e9:.2f} tỷ VND)"
    elif abs_val >= 1e6:
        return f"{fval:,.0f} ({fval / 1e6:.2f} triệu VND)"
    else:
        return f"{fval:,.0f} VND"


def build_adjudication_prompt(row: Dict[str, Any]) -> str:
    """Tạo prompt chuẩn CFA phân xử số liệu tài chính cho 1 bài báo."""
    art_id = int(row["article_id"])
    ticker = str(row["ticker"]).strip()
    title = str(row.get("title", "")).strip()
    content = str(row.get("content", "")).strip()[:6000]

    lines = []
    lines.append("Bạn là Trọng tài Tài chính CFA độc lập phân định tính chính xác của số liệu tài chính trích xuất từ tin tức báo chí.")
    lines.append(f"Mã chứng khoán mục tiêu (Target Ticker): {ticker}")
    lines.append(f"Tiêu đề: {title}")
    lines.append("Nội dung bài báo:")
    lines.append(content)
    lines.append("")
    lines.append(f"Dưới đây là 2 phương án trích xuất ứng viên (A và B) cho 4 chỉ số tài chính của {ticker}:")

    for col in FIELDS:
        label = FIELD_LABELS[col]
        is_pct = (col == "feat_yoy_growth_pct")
        val_a = row.get(f"{col}_A")
        val_b = row.get(f"{col}_B")
        str_a = format_num_display(val_a, is_pct=is_pct)
        str_b = format_num_display(val_b, is_pct=is_pct)
        lines.append(f"- {col} ({label}):")
        lines.append(f"  + Phương án A: {str_a}")
        lines.append(f"  + Phương án B: {str_b}")

    lines.append("")
    lines.append("QUY TẮC PHÁN QUYẾT BẮT BUỘC:")
    lines.append(f"1. CHỦ THỂ: Chỉ chấp nhận số liệu THỰC TẾ của chính công ty {ticker} (công ty mẹ hoặc hợp nhất). TUYỆT ĐỐI KHÔNG lấy số liệu của công ty con, công ty liên kết, đối tác, hoặc toàn ngành.")
    lines.append("2. THỰC TẾ VS KẾ HOẠCH: Chỉ lấy số liệu THỰC TẾ đã đạt được/công bố (kể cả cách diễn đạt như 'đạt hơn 400 tỷ', 'xấp xỉ'). Chú ý: nếu câu vừa nêu số thực tế đạt được vừa so sánh tỷ lệ hoàn thành mục tiêu (ví dụ 'đạt hơn 400 tỷ đồng, hoàn thành 72,73% mục tiêu'), thì số thực tế vẫn là 400 tỷ đồng và is_plan=false. TUYỆT ĐỐI KHÔNG lấy số KẾ HOẠCH, mục tiêu ĐHĐCĐ, dự báo, dự phóng. Nếu bài báo chỉ nêu kế hoạch/mục tiêu, hoặc không có số liệu thực tế của kỳ, giá trị đúng (correct_value) BẮT BUỘC là null và đánh dấu is_plan=true nếu số liệu được bài nhắc tới là kế hoạch.")
    lines.append("3. KỲ BÁO CÁO: Ưu tiên số liệu của KỲ CHÍNH mà bài báo đang công bố KQKD (vd quý gần nhất Q3/2024 hoặc cả năm FY2023). Tránh lấy nhầm số lũy kế 6T/9T khi bài báo cáo quý (hoặc ngược lại); không lấy số nền cùng kỳ năm trước làm số kỳ này.")
    lines.append("4. VERDICT (Quyết định):")
    lines.append("   - 'A': Phương án A đúng/chính xác hơn, B sai.")
    lines.append("   - 'B': Phương án B đúng/chính xác hơn, A sai.")
    lines.append("   - 'both': Cả A và B đều đúng (hoặc tương đương nhau trong sai số làm tròn).")
    lines.append("   - 'neither': Cả A và B đều sai (vd cả hai cùng lấy số kế hoạch làm thực tế, hoặc cả hai lấy nhầm số công ty con).")
    lines.append("5. ĐƠN VỊ VÀ ĐỊNH DẠNG SỐ:")
    lines.append("   - Quy tắc đơn vị: tỷ = 1e9 VND, nghìn tỷ / ngàn tỷ = 1e12, triệu = 1e6; ví dụ '1.5 ngàn tỷ' = 1.5e12.")
    lines.append("   - Dấu phân cách: Tiếng Việt dùng '.' làm phân cách phần nghìn và ',' làm dấu thập phân, nhưng một số nguồn dùng quy ước tiếng Anh ('.' là thập phân, ',' là phần nghìn): hãy phán đoán theo ngữ cảnh.")
    lines.append("   - 'value_text': BẮT BUỘC trả về chuỗi số + đơn vị nguyên văn đúng như được viết trong bài báo (verbatim), ví dụ '400 tỷ đồng', '1.5 ngàn tỷ', '262 tỷ đồng', '-45%' (hoặc null nếu không tìm thấy số liệu).")
    lines.append("")
    lines.append("YÊU CẦU ĐẦU RA:")
    lines.append("Trả về DUY NHẤT một khối JSON hợp lệ theo format sau (không kèm văn bản giải thích ngoài khối JSON):")
    lines.append("```json")
    lines.append("{")
    lines.append(f'  "article_id": {art_id},')
    lines.append('  "adjudication": {')
    lines.append('    "feat_revenue_vnd": {')
    lines.append('      "verdict": "A | B | both | neither",')
    lines.append('      "value_text": "<chuỗi số + đơn vị nguyên văn trong bài báo (verbatim) hoặc null>",')
    lines.append('      "correct_value": <float_VND or null>,')
    lines.append('      "period": "<vd Q3/2024, FY2023, 9T/2024 hoặc null>",')
    lines.append('      "is_plan": <true | false>,')
    lines.append('      "evidence_quote": "<trích nguyên văn câu chứa số liệu <= 200 ký tự hoặc null>"')
    lines.append('    },')
    lines.append('    "feat_net_profit_vnd": {')
    lines.append('      "verdict": "A | B | both | neither",')
    lines.append('      "value_text": "<chuỗi số + đơn vị nguyên văn trong bài báo (verbatim) hoặc null>",')
    lines.append('      "correct_value": <float_VND or null>,')
    lines.append('      "period": "<vd Q3/2024, FY2023, 9T/2024 hoặc null>",')
    lines.append('      "is_plan": <true | false>,')
    lines.append('      "evidence_quote": "<trích nguyên văn câu chứa số liệu <= 200 ký tự hoặc null>"')
    lines.append('    },')
    lines.append('    "feat_pre_tax_profit_vnd": {')
    lines.append('      "verdict": "A | B | both | neither",')
    lines.append('      "value_text": "<chuỗi số + đơn vị nguyên văn trong bài báo (verbatim) hoặc null>",')
    lines.append('      "correct_value": <float_VND or null>,')
    lines.append('      "period": "<vd Q3/2024, FY2023, 9T/2024 hoặc null>",')
    lines.append('      "is_plan": <true | false>,')
    lines.append('      "evidence_quote": "<trích nguyên văn câu chứa số liệu <= 200 ký tự hoặc null>"')
    lines.append('    },')
    lines.append('    "feat_yoy_growth_pct": {')
    lines.append('      "verdict": "A | B | both | neither",')
    lines.append('      "value_text": "<chuỗi số + đơn vị nguyên văn trong bài báo (verbatim) hoặc null>",')
    lines.append('      "correct_value": <float_pct or null>,')
    lines.append('      "period": "<vd Q3/2024, FY2023, 9T/2024 hoặc null>",')
    lines.append('      "is_plan": <true | false>,')
    lines.append('      "evidence_quote": "<trích nguyên văn câu chứa số liệu <= 200 ký tự hoặc null>"')
    lines.append('    }')
    lines.append('  }')
    lines.append("}")
    lines.append("```")

    return "\n".join(lines)


def parse_reset_seconds(text: str) -> int:
    """Parse chuỗi reset dạng '3h16m42s', '45m', '2h' thành số giây."""
    m = re.search(r"Resets in\s+([0-9a-z\s]+?)(?:\.|\"|\n|$)", text, re.IGNORECASE)
    if not m:
        return 1800
    time_str = m.group(1).strip()
    total_sec = 0
    h_m = re.search(r"(\d+)\s*h", time_str)
    if h_m:
        total_sec += int(h_m.group(1)) * 3600
    m_m = re.search(r"(\d+)\s*m", time_str)
    if m_m:
        total_sec += int(m_m.group(1)) * 60
    s_m = re.search(r"(\d+)\s*s", time_str)
    if s_m:
        total_sec += int(s_m.group(1))
    return max(total_sec, 60)


def wait_for_quota_cooldown():
    """Nếu đang trong thời gian cooldown hạn ngạch, các luồng tự động ngủ chờ."""
    global QUOTA_RESUME_TIME
    while True:
        with QUOTA_LOCK:
            now = time.time()
            rem = QUOTA_RESUME_TIME - now
        if rem <= 0:
            break
        sleep_chunk = min(rem, 30.0)
        time.sleep(sleep_chunk)


def call_agy_model(prompt: str, model: str = "gemini-3.8-flash-low", profile: int = 0, timeout_sec: int = 120) -> Optional[str]:
    """Gọi agy CLI non-interactively, tự động chờ nếu chạm quota."""
    global QUOTA_RESUME_TIME

    # Isolate each account through agy-as (own HOME, D-Bus, keyring). Setting HOME alone
    # leaks the parent's D-Bus/keyring, so every shard ended up on one account.
    env = os.environ.copy()
    if profile > 0:
        cmd = [str(Path.home() / ".local/bin/agy-as"), f"acc{profile}", "--model", model, "-p", prompt]
    else:
        cmd = ["agy", "--model", model, "-p", prompt]

    while True:
        wait_for_quota_cooldown()

        try:
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout_sec, env=env)
            if res.returncode == 0 and res.stdout.strip():
                return res.stdout
            
            out_combined = (res.stdout or "") + (res.stderr or "")
            if "RESOURCE_EXHAUSTED" in out_combined or "quota reached" in out_combined.lower():
                wait_sec = parse_reset_seconds(out_combined) + 30
                with QUOTA_LOCK:
                    now = time.time()
                    if now + wait_sec > QUOTA_RESUME_TIME:
                        QUOTA_RESUME_TIME = now + wait_sec
                        resume_dt = datetime.now() + timedelta(seconds=wait_sec)
                        print("\n🚨 [RESOURCE_EXHAUSTED] Hạn ngạch API đã chạm giới hạn!")
                        print(f"⏳ Tự động ngủ chờ hồi phục trong {str(timedelta(seconds=int(wait_sec)))}... (Tiếp tục lúc {resume_dt.strftime('%H:%M:%S')})")
                wait_for_quota_cooldown()
                continue
            
            # Lỗi khác, in nhẹ để debug nếu cần
            return None
        except subprocess.TimeoutExpired:
            print(f"⚠️ agy command timeout ({timeout_sec}s)")
            return None
        except Exception as e:
            print(f"⚠️ Lỗi gọi agy: {e}")
            return None


def extract_adjudication_json(text: str) -> Optional[Dict[str, Any]]:
    """Trích xuất khối JSON adjudication từ phản hồi của LLM."""
    if not text:
        return None
    text = text.strip()

    # Tìm ```json ... ```
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if m:
        try:
            obj = json.loads(m.group(1))
            if "adjudication" in obj or "article_id" in obj:
                return obj
        except Exception:
            pass

    # Tìm { ... } bao ngoài lớn nhất
    first_brace = text.find("{")
    last_brace = text.rfind("}")
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        candidate = text[first_brace:last_brace + 1]
        try:
            obj = json.loads(candidate)
            if "adjudication" in obj or "article_id" in obj:
                return obj
        except Exception:
            pass

    return None


def adjudicate_single_row(
    row: Dict[str, Any],
    model: str = "gemini-3.8-flash-low",
    profile: int = 0,
    timeout_sec: int = 120,
    max_retries: int = 5
) -> Tuple[Optional[Dict[str, Any]], float, Optional[str]]:
    """
    Xử lý phân xử LLM cho 1 bài báo với cơ chế retry tối đa 5 lần:
    - Exponential backoff + jitter trên agy errors, timeouts, 429/RESOURCE_EXHAUSTED/quota.
    - Log chi tiết từng lần retry vào shard log.
    """
    global QUOTA_RESUME_TIME
    art_id = int(row["article_id"])
    ticker = str(row.get("ticker", "")).strip()
    prompt = build_adjudication_prompt(row)

    # Isolate each account through agy-as (own HOME, D-Bus, keyring). Setting HOME alone
    # leaks the parent's D-Bus/keyring, so every shard ended up on one account.
    env = os.environ.copy()
    if profile > 0:
        cmd = [str(Path.home() / ".local/bin/agy-as"), f"acc{profile}", "--model", model, "-p", prompt]
    else:
        cmd = ["agy", "--model", model, "-p", prompt]
    t0 = time.time()

    for attempt in range(1, max_retries + 1):
        if STOP_REQUESTED.is_set():
            return None, time.time() - t0, "stopped"

        wait_for_quota_cooldown()

        try:
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout_sec, env=env)
            out_combined = (res.stdout or "") + (res.stderr or "")

            # 1. Kiểm tra lỗi 429 / RESOURCE_EXHAUSTED / quota text
            # Only a real agy error counts as quota: "429" can appear in article numbers/evidence.
            err_text = (res.stderr or "") + ("" if res.returncode == 0 else (res.stdout or ""))
            if res.stdout and res.stdout.lstrip().startswith("AGY_ERROR"):
                err_text += res.stdout
            is_429 = ("RESOURCE_EXHAUSTED" in err_text) or ("code 429" in err_text) or ("quota reached" in err_text.lower())
            if is_429:
                if "resets in" in out_combined.lower():
                    wait_sec = parse_reset_seconds(out_combined) + 30
                    with QUOTA_LOCK:
                        now = time.time()
                        if now + wait_sec > QUOTA_RESUME_TIME:
                            QUOTA_RESUME_TIME = now + wait_sec
                            resume_dt = datetime.now() + timedelta(seconds=wait_sec)
                            print(f"\n🚨 [RESOURCE_EXHAUSTED] Hạn ngạch API đã chạm giới hạn! Tự động chờ đến {resume_dt.strftime('%H:%M:%S')}", flush=True)
                    wait_for_quota_cooldown()
                    continue

                if attempt < max_retries:
                    backoff = min(60.0, (2.0 ** attempt) + random.uniform(0.5, 2.5))
                    err_snip = out_combined.strip().replace("\n", " ")[:100]
                    print(f"⚠️ [RETRY {attempt}/{max_retries}] [429/QUOTA] #{art_id} ({ticker}): 429 / quota text ({err_snip}). Backing off {backoff:.2f}s...", flush=True)
                    time.sleep(backoff)
                    continue
                else:
                    return None, time.time() - t0, f"429/quota error: {out_combined.strip()[:100]}"

            # 2. Kiểm tra lỗi exit code != 0
            if res.returncode != 0:
                if attempt < max_retries:
                    backoff = min(60.0, (2.0 ** attempt) + random.uniform(0.5, 2.5))
                    err_snip = out_combined.strip().replace("\n", " ")[:100]
                    print(f"⚠️ [RETRY {attempt}/{max_retries}] [AGY_ERROR] #{art_id} ({ticker}): exit {res.returncode} ({err_snip}). Backing off {backoff:.2f}s...", flush=True)
                    time.sleep(backoff)
                    continue
                else:
                    return None, time.time() - t0, f"agy exit {res.returncode}"

            # 3. Trích xuất JSON adjudication
            raw_output = res.stdout or ""
            parsed = extract_adjudication_json(raw_output)
            if parsed and ("adjudication" in parsed):
                dur = time.time() - t0
                rec = {
                    "article_id": art_id,
                    "ticker": ticker,
                    "key_A": row["key_A"],
                    "key_B": row["key_B"],
                    "adjudication": parsed["adjudication"],
                    "duration_sec": round(dur, 2),
                    "timestamp": datetime.now().isoformat()
                }
                return rec, dur, None
            else:
                if attempt < max_retries:
                    backoff = min(60.0, (2.0 ** attempt) + random.uniform(0.5, 2.5))
                    print(f"⚠️ [RETRY {attempt}/{max_retries}] [PARSE_FAIL] #{art_id} ({ticker}): JSON extraction failed. Backing off {backoff:.2f}s...", flush=True)
                    time.sleep(backoff)
                    continue
                else:
                    return None, time.time() - t0, "JSON parse fail"

        except subprocess.TimeoutExpired:
            if attempt < max_retries:
                backoff = min(60.0, (2.0 ** attempt) + random.uniform(0.5, 2.5))
                print(f"⚠️ [RETRY {attempt}/{max_retries}] [TIMEOUT] #{art_id} ({ticker}): agy timeout ({timeout_sec}s). Backing off {backoff:.2f}s...", flush=True)
                time.sleep(backoff)
                continue
            else:
                return None, time.time() - t0, f"timeout ({timeout_sec}s)"

        except Exception as e:
            if attempt < max_retries:
                backoff = min(60.0, (2.0 ** attempt) + random.uniform(0.5, 2.5))
                print(f"⚠️ [RETRY {attempt}/{max_retries}] [EXCEPTION] #{art_id} ({ticker}): {e}. Backing off {backoff:.2f}s...", flush=True)
                time.sleep(backoff)
                continue
            else:
                return None, time.time() - t0, f"exception: {e}"

    return None, time.time() - t0, "exhausted retries"


def load_completed_ids(jsonl_path: Path) -> set:
    """Tải tập hợp các article_id đã hoàn thành trong checkpoint."""
    completed = set()
    if jsonl_path.exists():
        with open(jsonl_path, "r", encoding="utf-8") as f:
            for line in f:
                line_str = line.strip()
                if line_str:
                    try:
                        record = json.loads(line_str)
                        completed.add(int(record["article_id"]))
                    except Exception:
                        pass
    return completed


def save_review_csv(records: List[Dict[str, Any]], candidates_df: pd.DataFrame, csv_path: Path):
    """
    Tạo pilot_20_review.csv với các cột:
    article_id, ticker, title, field, A, B, khóa, verdict, giá trị, period, is_plan, evidence
    """
    id_to_meta = {int(r["article_id"]): r for _, r in candidates_df.iterrows()}
    rows = []

    # Deduplicate records by article_id, keeping the latest
    seen_ids = set()
    deduped_records = []
    for rec in reversed(records):
        aid = int(rec["article_id"])
        if aid not in seen_ids:
            seen_ids.add(aid)
            deduped_records.append(rec)
    deduped_records.reverse()

    for rec in deduped_records:
        art_id = int(rec["article_id"])
        meta = id_to_meta.get(art_id, {})
        ticker = meta.get("ticker", rec.get("ticker", ""))
        title = meta.get("title", "")
        key_a = meta.get("key_A", rec.get("key_A", ""))
        key_b = meta.get("key_B", rec.get("key_B", ""))
        khoa_str = f"A={key_a.upper()}, B={key_b.upper()}"

        adj_dict = rec.get("adjudication", {})
        for col in FIELDS:
            field_adj = adj_dict.get(col, {})
            val_a = meta.get(f"{col}_A")
            val_b = meta.get(f"{col}_B")
            verdict = field_adj.get("verdict", "")
            val_text = field_adj.get("value_text")
            correct_val = field_adj.get("correct_value")
            period = field_adj.get("period")
            is_plan = field_adj.get("is_plan")
            evidence = field_adj.get("evidence_quote")

            rows.append({
                "article_id": art_id,
                "ticker": ticker,
                "title": title,
                "field": col,
                "A": val_a,
                "B": val_b,
                "khóa": khoa_str,
                "verdict": verdict,
                "value_text": val_text,
                "giá trị": correct_val,
                "period": period,
                "is_plan": is_plan,
                "evidence": evidence
            })

    review_df = pd.DataFrame(rows)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    review_df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"📊 Đã lưu review CSV ({len(review_df)} dòng) tại {csv_path}")
    return review_df


def main():
    args = parse_args()
    ADJUDICATION_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Chuẩn bị tập ứng viên nếu cần hoặc nếu chưa có file candidates.parquet
    if args.prepare_candidates or not CANDIDATES_PATH.exists():
        build_candidates_dataset(TRAIN_READY_PATH, V1_ENRICHED_PATH, CANDIDATES_PATH)

    candidates = pd.read_parquet(CANDIDATES_PATH)
    total_candidates = len(candidates)
    print(f"📂 Đã nạp candidates.parquet: {total_candidates:,} bài.")

    # 2. Xác định tập bài cần chạy (Pilot hoặc Shard)
    if args.pilot:
        print(f"🔬 CHẾ ĐỘ PILOT: Lấy {args.pilot_size} bài ngẫu nhiên với seed={args.seed}...")
        work_df = candidates.sample(n=args.pilot_size, random_state=args.seed).sort_values("article_id").reset_index(drop=True)
        output_jsonl = ADJUDICATION_DIR / f"pilot_{args.pilot_size}.jsonl"
        review_csv = ADJUDICATION_DIR / f"pilot_{args.pilot_size}_review.csv"
    elif args.sweep > 0:
        # Quét lại các bài chưa xong của các shard đã dừng, chia đều cho num-shards tiến trình
        src = [int(x) for x in args.sweep_shards.split(",") if x.strip()]
        n = args.num_shards
        done_ids = set()
        for f in ADJUDICATION_DIR.glob("results_*.jsonl"):
            done_ids |= load_completed_ids(f)
        pool = pd.concat([candidates.iloc[(s - 1)::args.orig_num_shards] for s in src])
        pool = pool[~pool["article_id"].astype(int).isin(done_ids)].sort_values("article_id")
        work_df = pool.iloc[(args.sweep - 1)::n].copy().reset_index(drop=True)
        output_jsonl = ADJUDICATION_DIR / f"results_sweep_{args.sweep}.jsonl"
        review_csv = ADJUDICATION_DIR / f"results_sweep_{args.sweep}_review.csv"
        print(f"🧹 SWEEP {args.sweep}/{n} trên shard {src}: {len(work_df):,} bài.")
    else:
        # Chia shard K / N
        k = args.shard
        n = args.num_shards
        assert 1 <= k <= n, f"Shard k={k} phải trong khoảng 1..{n}"
        # Phân phối theo stride để cân bằng ticker
        work_df = candidates.iloc[(k - 1)::n].copy().reset_index(drop=True)
        output_jsonl = ADJUDICATION_DIR / f"results_shard_{k}.jsonl"
        review_csv = ADJUDICATION_DIR / f"results_shard_{k}_review.csv"
        print(f"⚡ SHARD {k}/{n}: Phân bổ {len(work_df):,} bài.")

    if args.limit > 0:
        work_df = work_df.head(args.limit).copy()

    # 3. Checkpoint và resume (bỏ qua article_ids đã có trong results_shard_K.jsonl)
    completed_ids = load_completed_ids(output_jsonl)
    print(f"💾 Checkpoint: {len(completed_ids):,} bài đã xong tại {output_jsonl.name}")

    pending_rows = [r for _, r in work_df.iterrows() if int(r["article_id"]) not in completed_ids]
    print(f"⏳ Số bài còn lại cần xử lý: {len(pending_rows):,} bài.")

    if not pending_rows:
        print("🎉 Toàn bộ bài đã hoàn thành!")
        # Nếu đã xong, tạo/cập nhật lại review CSV
        all_completed_records = []
        with open(output_jsonl, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        all_completed_records.append(json.loads(line.strip()))
                    except Exception:
                        pass
        save_review_csv(all_completed_records, candidates, review_csv)
        return

    # 4. Vòng lặp xử lý từng bài (hỗ trợ đa luồng ThreadPoolExecutor)
    t_start = time.time()
    num_success = 0
    num_fail = 0
    done_count = 0
    total_to_process = len(pending_rows)
    total_shard_articles = len(work_df)
    FILE_LOCK = threading.Lock()

    # Nạp các bản ghi cũ từ checkpoint nếu có
    all_records = []
    if output_jsonl.exists():
        with open(output_jsonl, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        all_records.append(json.loads(line.strip()))
                    except Exception:
                        pass

    def worker_task(row_dict: Dict[str, Any]):
        nonlocal done_count, num_success, num_fail
        if STOP_REQUESTED.is_set():
            return
        art_id = int(row_dict["article_id"])
        ticker = str(row_dict.get("ticker", "")).strip()

        rec, dur, err_msg = adjudicate_single_row(
            row_dict,
            model=args.model,
            profile=args.profile,
            timeout_sec=120,
            max_retries=5
        )

        with FILE_LOCK:
            done_count += 1
            idx = done_count
            elapsed = time.time() - t_start
            speed = done_count / max(elapsed, 1.0) * 60.0
            if rec:
                if art_id not in completed_ids:
                    with open(output_jsonl, "a", encoding="utf-8") as f:
                        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        f.flush()
                    completed_ids.add(art_id)
                    all_records.append(rec)
                    num_success += 1
                print(f"[{idx}/{total_to_process} | Shard {len(completed_ids)}/{total_shard_articles} | {speed:.1f} art/min] ✅ #{art_id} ({ticker}) - {dur:.2f}s", flush=True)
            else:
                num_fail += 1
                print(f"[{idx}/{total_to_process} | Shard {len(completed_ids)}/{total_shard_articles} | {speed:.1f} art/min] ❌ #{art_id} ({ticker}) FAILED ({err_msg}) - {dur:.2f}s", flush=True)

    rows_data = []
    for r in pending_rows:
        if hasattr(r, "to_dict"):
            rows_data.append(r.to_dict())
        else:
            rows_data.append(dict(r))

    if args.concurrency <= 1:
        for r in rows_data:
            if STOP_REQUESTED.is_set():
                break
            worker_task(r)
    else:
        print(f"⚡ Khởi chạy ThreadPoolExecutor với {args.concurrency} luồng đồng thời...", flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as executor:
            futures = [executor.submit(worker_task, r) for r in rows_data]
            for f in concurrent.futures.as_completed(futures):
                try:
                    f.result()
                except Exception as exc:
                    print(f"⚠️ Unhandled worker exception: {exc}", flush=True)

    t_total = time.time() - t_start
    print("=" * 80)
    print(f"🏁 KẾT QUẢ ĐỢT CHẠY: {num_success} thành công, {num_fail} thất bại / Tổng {total_to_process} bài.")
    if total_to_process > 0:
        print(f"⏱️ Tổng thời gian: {t_total:.1f}s | Tốc độ: {(num_success / max(t_total, 1.0)) * 60.0:.1f} bài/phút")

    # 5. Xuất review CSV
    save_review_csv(all_records, candidates, review_csv)


if __name__ == "__main__":
    main()
