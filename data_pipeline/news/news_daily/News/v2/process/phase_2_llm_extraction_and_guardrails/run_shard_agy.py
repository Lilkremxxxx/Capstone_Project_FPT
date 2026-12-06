#!/usr/bin/env python3
"""
v2/phase_2_llm_extraction_and_guardrails/run_shard_agy.py
--------------------------------------------------------------------------------
Script điều phối trích xuất DYNAMIC BATCHING V2 cho 1 Shard cụ thể.
Sử dụng Antigravity CLI (agy --model gemini-3.8-flash-low).
HOÀN TOÀN KHÔNG CẦN API KEY NGOẠI VI!

Tính năng cao cấp:
1. Dynamic Batching thông minh: Tự động gom 1-5 bài dựa trên độ dài ký tự thực tế.
   - Bài ngắn: Gom 4 - 5 bài/batch.
   - Bài trung bình: Gom 2 - 3 bài/batch.
   - Bài dài (>= 8.000 ký tự): Chạy 1 bài/batch riêng biệt.
   - TUYỆT ĐỐI KHÔNG CẮT TỈA NỘI DUNG (Bảo toàn 100% full content).
2. Kiểm soát Token Output: Giới hạn tối đa 5 bài/batch, bảo đảm output JSON 
   không bao giờ vượt quá 3.000 tokens (an toàn tuyệt đối dưới ngưỡng 8.192 completion tokens).
3. Thread-safe & Process-safe Append JSONL Checkpointing.
4. Tự động Resume 100%: Quét checkpoint tức thì, tiếp tục từ bài kế tiếp.
5. Hiển thị ETA & Progress chi tiết theo từng Batch và số bài hoàn thành.
--------------------------------------------------------------------------------
"""

import sys
import json
import time
import re
import argparse
import subprocess
import threading
from pathlib import Path
from datetime import datetime, timedelta
import concurrent.futures
from typing import Dict, List, Any, Optional

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
V2_DIR = PROJECT_ROOT / "v2"
SHARDS_DIR = V2_DIR / "data" / "shards"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from v2.phase_2_llm_extraction_and_guardrails.prompt_spec import format_batch_prompt
from v2.phase_2_llm_extraction_and_guardrails.worker_runner import normalize_llm_record

def parse_args():
    parser = argparse.ArgumentParser(description="Chạy dynamic batching agy worker cho 1 Shard V2.")
    parser.add_argument("--shard", type=int, required=True, choices=[1, 2, 3, 4], help="Số thứ tự Shard (1, 2, 3, hoặc 4)")
    parser.add_argument("--profile", type=int, default=0, choices=list(range(0, 11)), help="Số thứ tự Profile account độc lập (1-10). Mặc định: tự động chọn theo số shard")
    parser.add_argument("--concurrency", type=int, default=1, help="Số luồng đồng thời (Mỗi terminal tương ứng 1 account nên mặc định: 1)")
    parser.add_argument("--model", type=str, default="gemini-3.8-flash-low", help="Tên model trong agy (mặc định: gemini-3.8-flash-low)")
    parser.add_argument("--limit", type=int, default=0, help="Số bài tối đa cần chạy (0 = toàn bộ shard)")
    parser.add_argument("--max-batch-chars", type=int, default=12000, help="Ngân sách ký tự tối đa cho 1 batch nội dung (mặc định: 12000)")
    parser.add_argument("--max-batch-arts", type=int, default=5, help="Số bài tối đa trong 1 batch (mặc định: 5)")
    parser.add_argument("--tail", type=int, default=0, help="Chỉ xử lý N bài cuối cùng trong hàng đợi còn lại")
    parser.add_argument("--reverse", action="store_true", help="Chạy ngược từ cuối hàng đợi về đầu để chạy song song 2 worker")
    return parser.parse_args()


def load_completed_ids(checkpoint_path: Path) -> set:
    """Tải tập hợp các article_id đã hoàn thành trong checkpoint."""
    completed = set()
    if checkpoint_path.exists():
        with open(checkpoint_path, "r", encoding="utf-8") as f:
            for line in f:
                line_str = line.strip()
                if line_str:
                    try:
                        record = json.loads(line_str)
                        completed.add(record.get("article_id"))
                    except Exception:
                        pass
    return completed


def build_dynamic_batches(rows: List[Dict[str, Any]], max_chars: int = 12000, max_articles: int = 5) -> List[List[Dict[str, Any]]]:
    """
    Thuật toán gom batch động theo độ dài nội dung:
    - Bài dài (>= 8.000 ký tự): 1 bài / 1 batch riêng.
    - Bài ngắn & vừa: gom cho tới khi chạm ngưỡng max_chars hoặc max_articles.
    - Giữ 100% nguyên vẹn nội dung bài báo, không cắt tỉa.
    """
    batches = []
    curr_batch = []
    curr_chars = 0

    for r in rows:
        c_len = len(str(r.get("content", "")))

        # Bài siêu dài đứng riêng 1 batch độc lập
        if c_len >= 8000:
            if curr_batch:
                batches.append(curr_batch)
                curr_batch = []
                curr_chars = 0
            batches.append([r])
            continue

        # Kiểm tra ngưỡng ngân sách ký tự hoặc số lượng bài
        if curr_batch and (curr_chars + c_len > max_chars or len(curr_batch) >= max_articles):
            batches.append(curr_batch)
            curr_batch = [r]
            curr_chars = c_len
        else:
            curr_batch.append(r)
            curr_chars += c_len

    if curr_batch:
        batches.append(curr_batch)

    return batches


def extract_json_array(text: str) -> Optional[List[Dict[str, Any]]]:
    """Trích xuất mảng JSON Array từ output của LLM."""
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(\[.*?\])\s*```", text, re.DOTALL)
    if m:
        try:
            return json.loads(m.group(1))
        except Exception:
            pass

    first_bracket = text.find("[")
    last_bracket = text.rfind("]")
    if first_bracket != -1 and last_bracket != -1 and last_bracket > first_bracket:
        candidate = text[first_bracket : last_bracket + 1]
        try:
            return json.loads(candidate)
        except Exception:
            pass

    return None


QUOTA_LOCK = threading.Lock()
QUOTA_RESUME_TIME = 0.0


def parse_reset_seconds(text: str) -> int:
    """Parse chuỗi reset dạng '3h16m42s', '45m', '2h' thành số giây."""
    m = re.search(r"Resets in\s+([0-9a-z\s]+?)(?:\.|\"|\n|$)", text, re.IGNORECASE)
    if not m:
        return 1800  # Mặc định 30 phút nếu không parse được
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
    """Nếu đang trong thời gian cooldown hạn ngạch, các luồng sẽ tự động ngủ chờ."""
    global QUOTA_RESUME_TIME
    while True:
        with QUOTA_LOCK:
            now = time.time()
            rem = QUOTA_RESUME_TIME - now
        if rem <= 0:
            break
        sleep_chunk = min(rem, 30.0)
        time.sleep(sleep_chunk)


def call_agy_model(prompt: str, model: str, profile_home: Optional[Path] = None, timeout_sec: int = 120) -> Optional[str]:
    """Gọi agy CLI non-interactively với Profile HOME tương ứng, tự động chờ nếu chạm quota."""
    global QUOTA_RESUME_TIME

    cmd = ["agy", "--model", model, "-p", prompt]
    env = None
    if profile_home and profile_home.exists():
        import os
        env = os.environ.copy()
        env["HOME"] = str(profile_home)

    while True:
        # Nếu đang có luồng khác chờ hồi phục hạn ngạch, ngủ chờ cùng
        wait_for_quota_cooldown()

        try:
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout_sec, env=env)
            if res.returncode == 0:
                return res.stdout
            
            out_combined = (res.stdout or "") + (res.stderr or "")
            if "RESOURCE_EXHAUSTED" in out_combined or "quota reached" in out_combined.lower():
                wait_sec = parse_reset_seconds(out_combined) + 30  # cộng thêm 30s buffer an toàn
                if wait_sec > 12 * 3600:
                    print(f"\n🚨 [WEEKLY QUOTA REACHED] Tài khoản đã chạm hạn ngạch tuần ({str(timedelta(seconds=int(wait_sec)))}). Cần đổi tài khoản khác!")
                    import os
                    os._exit(42)

                with QUOTA_LOCK:
                    now = time.time()
                    if now + wait_sec > QUOTA_RESUME_TIME:
                        QUOTA_RESUME_TIME = now + wait_sec
                        resume_dt = datetime.now() + timedelta(seconds=wait_sec)
                        print(f"\n🚨 [RESOURCE_EXHAUSTED] Hạn ngạch API đã chạm giới hạn!")
                        print(f"⏳ Tự động ngủ chờ hồi phục trong {str(timedelta(seconds=int(wait_sec)))}... (Dự kiến tiếp tục lúc {resume_dt.strftime('%H:%M:%S')})")
                
                # Ngủ chờ cho đến khi hết hạn ngạch
                wait_for_quota_cooldown()
                print(f"\n🔔 [QUOTA RESUME] Đã hết thời gian chờ! Tự động tiếp tục xử lý batch...")
                continue
            
            return None
        except Exception:
            return None


def process_single_batch(batch_rows: List[Dict[str, Any]], model: str, worker_name: str, profile_home: Optional[Path] = None) -> tuple[List[Dict[str, Any]], List[int], float]:
    """
    Xử lý 1 batch bài báo:
    - Trả về: (success_records, failed_article_ids, duration)
    """
    t0 = time.time()
    batch_prompt = format_batch_prompt(batch_rows)
    all_art_ids = [r["article_id"] for r in batch_rows]

    raw_output_text = None
    for retry in range(2):
        raw_output_text = call_agy_model(batch_prompt, model, profile_home=profile_home)
        if raw_output_text:
            break
        time.sleep(2)

    dur = time.time() - t0

    if not raw_output_text:
        return [], all_art_ids, dur

    parsed_array = extract_json_array(raw_output_text)
    if not parsed_array or not isinstance(parsed_array, list):
        return [], all_art_ids, dur

    id_to_orig = {r["article_id"]: r for r in batch_rows}
    success_records = []
    processed_ids = set()

    for item in parsed_array:
        art_id = item.get("article_id")
        if art_id in id_to_orig:
            orig_row = id_to_orig[art_id]
            norm_rec = normalize_llm_record(orig_row, item, model, worker_name)
            success_records.append(norm_rec)
            processed_ids.add(art_id)

    failed_ids = [aid for aid in all_art_ids if aid not in processed_ids]
    return success_records, failed_ids, dur


def main():
    args = parse_args()
    shard_file = SHARDS_DIR / f"shard_{args.shard}_of_4.parquet"
    checkpoint_file = SHARDS_DIR / f"checkpoint_shard_{args.shard}.jsonl"
    error_file = SHARDS_DIR / f"error_shard_{args.shard}.jsonl"

    if args.profile == 0:
        profile_idx = 0
        profile_home = None
    else:
        profile_idx = args.profile
        profile_home = Path.home() / ".agy_profiles" / f"acc{profile_idx}"
        if not profile_home.exists():
            profile_home = None

    import os
    if profile_home and profile_home.exists() and os.environ.get("AGY_ISOLATED_DBUS") != f"acc{profile_idx}":
        keyrings_dir = profile_home / ".local" / "share" / "keyrings"
        keyrings_dir.mkdir(parents=True, exist_ok=True)
        new_env = os.environ.copy()
        new_env["AGY_ISOLATED_DBUS"] = f"acc{profile_idx}"
        new_env["HOME"] = str(profile_home)
        cmd = [
            "dbus-run-session", "--", "bash", "-c",
            f'eval $(echo "" | gnome-keyring-daemon --unlock --components=secrets 2>/dev/null); exec python3 -u "{Path(__file__).resolve()}" ' + " ".join([f'"{arg}"' for arg in sys.argv[1:]])
        ]
        res = subprocess.run(cmd, env=new_env)
        sys.exit(res.returncode)

    print("=" * 80)
    print(f"🚀 [WORKER SHARD {args.shard}] DYNAMIC BATCHING V2 - AGY CLI")
    print(f"🤖 Model: {args.model}")
    print(f"⚡ Luồng đồng thời: {args.concurrency} worker(s)")
    if profile_home:
        print(f"👤 Isolated Profile: {profile_home.name} ({profile_home})")
    print(f"📏 Ngân sách ký tự: Max {args.max_batch_chars:,} chars / batch | Max {args.max_batch_arts} bài / batch")
    print(f"📁 Tệp Shard:      {shard_file.name}")
    print(f"💾 Checkpoint:     {checkpoint_file.name}")
    print("=" * 80)

    if not shard_file.exists():
        print(f"❌ Không tìm thấy tệp shard: {shard_file}")
        sys.exit(1)

    df_shard = pd.read_parquet(shard_file)
    total_shard = len(df_shard)

    completed_ids = load_completed_ids(checkpoint_file)
    print(f"📊 Tổng số bài trong Shard: {total_shard:,}")
    print(f"🔄 Đã hoàn thành từ trước:  {len(completed_ids):,} ({len(completed_ids)/total_shard*100:.2f}%)")

    remaining_mask = ~df_shard["article_id"].isin(completed_ids)
    remaining_df = df_shard[remaining_mask].copy().reset_index(drop=True)
    total_remaining = len(remaining_df)

    if total_remaining == 0:
        print("🎉 SHARD ĐÃ HOÀN THÀNH 100%! Không còn bài nào cần xử lý.")
        sys.exit(0)

    if args.tail > 0:
        remaining_df = remaining_df.tail(args.tail)
        print(f"⚙️ Chế độ Tail: Chỉ xử lý {len(remaining_df):,} bài cuối cùng của hàng đợi")
    elif args.limit > 0:
        remaining_df = remaining_df.head(args.limit)
        print(f"⚙️ Giới hạn xử lý lần này:   {len(remaining_df):,} bài")

    remaining_rows = [r.to_dict() for _, r in remaining_df.iterrows()]
    if args.reverse:
        remaining_rows = remaining_rows[::-1]
        print("🔄 Chế độ Đảo ngược (--reverse): Xử lý từ cuối hàng đợi ngược về trước!")

    batches = build_dynamic_batches(remaining_rows, max_chars=args.max_batch_chars, max_articles=args.max_batch_arts)
    total_batches = len(batches)

    print(f"📦 Đã gom thành:             {total_batches:,} batches động (Trung bình ~{len(remaining_rows)/total_batches:.2f} bài/batch)")
    print(f"⏳ Bắt đầu xử lý với {args.concurrency} luồng đồng thời...\n")

    worker_name = f"agy_worker_shard_{args.shard}_p{profile_idx}"
    success_articles = 0
    error_articles = 0
    done_batches = 0
    start_time_all = time.time()
    file_lock = threading.Lock()

    with open(checkpoint_file, "a", encoding="utf-8") as cp_f, open(error_file, "a", encoding="utf-8") as err_f:
        if args.concurrency <= 1:
            # Chạy tuần tự đơn luồng (Tối ưu an toàn nhất cho từng Terminal)
            for b_idx, batch in enumerate(batches, 1):
                succ_recs, fail_ids, dur = process_single_batch(batch, args.model, worker_name, profile_home=profile_home)

                with file_lock:
                    for rec in succ_recs:
                        cp_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    cp_f.flush()

                    for fid in fail_ids:
                        err_f.write(json.dumps({"article_id": fid, "time": datetime.now().isoformat()}, ensure_ascii=False) + "\n")
                    err_f.flush()

                    success_articles += len(succ_recs)
                    error_articles += len(fail_ids)
                    done_batches += 1

                    total_done_articles = len(completed_ids) + success_articles
                    pct = (total_done_articles / total_shard) * 100
                    elapsed = time.time() - start_time_all
                    avg_speed = elapsed / max(success_articles, 1)
                    rem_articles = total_shard - total_done_articles
                    eta_sec = rem_articles * avg_speed
                    eta_str = str(timedelta(seconds=int(eta_sec)))

                    b_ids_str = ",".join(str(r["article_id"]) for r in batch)
                    b_tickers = set(r["ticker"] for r in batch)
                    tick_str = ",".join(b_tickers)
                    status_str = f"OK {len(succ_recs)}/{len(batch)}" if not fail_ids else f"⚠️ ERR {len(fail_ids)}"
                    err_info = f" | Lỗi: {error_articles}" if error_articles > 0 else ""

                    print(f"[Batch {done_batches:,}/{total_batches:,} | {total_done_articles:,}/{total_shard:,} {pct:4.1f}%{err_info} | ETA {eta_str}] IDs:[{b_ids_str}] [{tick_str}] {status_str} ({dur:4.1f}s | {dur/len(batch):3.1f}s/bài)")

        else:
            # Chạy đa luồng song song
            with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as executor:
                future_to_batch = {
                    executor.submit(process_single_batch, b, args.model, worker_name, profile_home): b
                    for b in batches
                }

                for future in concurrent.futures.as_completed(future_to_batch):
                    batch = future_to_batch[future]
                    succ_recs, fail_ids, dur = future.result()

                    with file_lock:
                        for rec in succ_recs:
                            cp_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        cp_f.flush()

                        for fid in fail_ids:
                            err_f.write(json.dumps({"article_id": fid, "time": datetime.now().isoformat()}, ensure_ascii=False) + "\n")
                        err_f.flush()

                        success_articles += len(succ_recs)
                        error_articles += len(fail_ids)
                        done_batches += 1

                        total_done_articles = len(completed_ids) + success_articles
                        pct = (total_done_articles / total_shard) * 100
                        elapsed = time.time() - start_time_all
                        avg_speed = elapsed / max(success_articles, 1)
                        rem_articles = total_shard - total_done_articles
                        eta_sec = rem_articles * avg_speed
                        eta_str = str(timedelta(seconds=int(eta_sec)))

                        b_ids_str = ",".join(str(r["article_id"]) for r in batch)
                        b_tickers = set(r["ticker"] for r in batch)
                        tick_str = ",".join(b_tickers)
                        status_str = f"OK {len(succ_recs)}/{len(batch)}" if not fail_ids else f"⚠️ ERR {len(fail_ids)}"
                        err_info = f" | Lỗi: {error_articles}" if error_articles > 0 else ""

                        print(f"[Batch {done_batches:,}/{total_batches:,} | {total_done_articles:,}/{total_shard:,} {pct:4.1f}%{err_info} | ETA {eta_str}] IDs:[{b_ids_str}] [{tick_str}] {status_str} ({dur:4.1f}s | {dur/len(batch):3.1f}s/bài)")

    total_dur = time.time() - start_time_all
    print("\n" + "=" * 80)
    print(f"✅ Hoàn tất đợt chạy: Thành công {success_articles:,} bài trong {total_dur:.1f}s ({total_dur/max(success_articles, 1):.2f}s/bài).")
    print(f"💾 Checkpoint: {checkpoint_file} ({len(completed_ids) + success_articles:,}/{total_shard:,} bài)")
    print("=" * 80)

if __name__ == "__main__":
    main()
