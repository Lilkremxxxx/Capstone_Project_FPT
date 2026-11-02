#!/usr/bin/env python3
"""
scripts/process_news_multikey_format_b.py
--------------------------------------------------------------------------------
Production Dedicated-Worker Multi-Key Pipeline for Master Dataset (data/news.parquet).

Architecture:
- 1 Dedicated Worker Per Key:
  * Each active API key has exactly 1 worker attached to it.
  * Worker executes 1 request, sleeps >= 6.0s (strictly enforcing <= 10 RPM per key).
  * Prevents any possibility of 15 RPM burst rate limit violations.
  * When a key hits daily quota (429), only that key's worker sleeps for 30 mins;
    all other workers continue running.
- High-Integrity Grounding & Format B:
  * 3 Independent Aspects: su_kien_va_thuc_the, sac_thai_chien_luoc, kenh_truyen_dan_thi_truong.
  * Structured Numerical Tags (raw scalars):
    shares_volume, deal_value_vnd, ownership_pct_target, ownership_pct_change,
    cash_dividend_pct, stock_dividend_pct, revenue_vnd, net_profit_vnd, yoy_growth_pct.
  * Microstructure ex_rights_date calculation (1 business day before record_date).
  * Strict 8-class catalyst_type Enum.
  * Instant Noise Filtering: is_useful=false for administrative filings.
- Atomic Checkpointing:
  * Checkpoints to temporary parquet and atomically renames every 50 articles.
--------------------------------------------------------------------------------
"""

import os
import sys
import json
import time
import asyncio
import httpx
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(PROJECT_ROOT / ".env")
load_dotenv()

PARQUET_FILE = Path("data/news.parquet")

VALID_CATALYST_TYPES = [
    "earnings_release",
    "ownership_change",
    "dividend_issuance",
    "m_and_a",
    "legal_penalty",
    "macro_industry",
    "operational_expansion",
    "administrative",
    "other"
]

SYSTEM_PROMPT = """Bạn là chuyên gia phân tích dữ liệu định lượng và tình báo tài chính (Quantitative Financial Intelligence Analyst) chuyên sâu về thị trường chứng khoán Việt Nam.
Nhiệm vụ: Bạn đóng vai trò Bước 1 (Feature Extraction & Grounded Summarization) trong quy trình sàng lọc 2 bước (kết hợp với OpenJev Guardrail ở Bước 2).
YÊU CẦU CỐT LÕI: TẤT CẢ CÁC BÀI BÁO (100%), KỂ CẢ CÁC BÀI MANG TÍNH THỦ TỤC HÀNH CHÍNH, PR THƯƠNG HIỆU HOẶC BỊ ĐỀ XUẤT REJECT, BẮT BUỘC PHẢI ĐƯỢC TÓM TẮT ĐẦY ĐỦ CẢ 3 KHÍA CẠNH FORMAT B VÀ TRÍCH XUẤT ĐẦY ĐỦ CÁC TRƯỜNG DỮ LIỆU. TUYỆT ĐỐI KHÔNG ĐƯỢC BỎ TRỐNG HAY TÓM TẮT QUA LOA CHO BÀI REJECT!

QUY TẮC BẮT BUỘC:
1. 'is_useful': Đặt là true nếu bài báo chứa thông tin tài chính, kết quả kinh doanh, giao dịch cổ đông lớn, dự án, pháp lý... có thể tác động trực tiếp đến định giá hoặc biến động giá cổ phiếu. Đặt là false nếu là tin thủ tục hành chính thuần túy, vinh danh giải thưởng PR, đổi địa chỉ, lịch họp thường niên không kèm tài liệu trọng yếu...
2. 'rejection_reason': Nếu is_useful=false, nêu ngắn gọn lý do từ chối (1-2 câu) làm căn cứ đối soát cho OpenJev ở Bước 2. Nếu is_useful=true, để trống "".
3. 'catalyst_type': BẮT BUỘC chọn 1 trong 8 nhãn sau:
   - "earnings_release": BCTC, ước tính doanh thu/lợi nhuận, kết quả kinh doanh.
   - "ownership_change": Giao dịch nội bộ, cổ đông lớn, thoái vốn, mua bán cp quỹ.
   - "dividend_issuance": Cổ tức tiền mặt, cổ tức cổ phiếu, ESOP, phát hành quyền mua/tăng vốn.
   - "m_and_a": Mua bán sáp nhập, thâu tóm, chuyển nhượng dự án, liên doanh.
   - "legal_penalty": Khởi tố, thanh tra thuế, xử phạt UBCK, tranh chấp pháp lý.
   - "macro_industry": Chính sách ngành, thuế quan, lãi suất, giá hàng hóa tác động toàn ngành.
   - "operational_expansion": Khởi công dự án mới, ký kết hợp đồng thương mại lớn, mở rộng nhà máy.
   - "administrative": Thủ tục hành chính, thay đổi địa chỉ phòng GD, thông báo họp, vinh danh PR (thường is_useful=false).
   - "other": Tin khác không thuộc các nhóm trên.
4. 'numerical_features' (RAW SCALARS CHO MLP/TABULAR):
   Trích xuất các con số định lượng thô (dạng số float/int, nếu không có để null) để tránh hiện tượng vỡ token (BPE fragmentation):
   - "shares_volume": Số lượng cổ phiếu (đăng ký mua/bán, phát hành, thưởng... dạng số).
   - "deal_value_vnd": Tổng giá trị giao dịch / chia cổ tức / dự án tính bằng VNĐ (dạng số).
   - "ownership_pct_target": Tỷ lệ sở hữu dự kiến sau giao dịch (% float, ví dụ 5.67).
   - "ownership_pct_change": Tỷ lệ sở hữu thay đổi (% float, ví dụ 0.11 hoặc -1.5).
   - "cash_dividend_pct": Tỷ lệ cổ tức tiền mặt (% so với mệnh giá 10.000đ, ví dụ 7.0 = 700đ/cp).
   - "stock_dividend_pct": Tỷ lệ cổ tức bằng cổ phiếu / thưởng cổ phiếu (% float, ví dụ 13.0).
   - "revenue_vnd": Doanh thu đạt được trong kỳ (nếu là tin BCTC).
   - "net_profit_vnd": Lợi nhuận sau thuế trong kỳ (nếu là tin BCTC).
   - "yoy_growth_pct": Tốc độ tăng trưởng so với cùng kỳ (% float, ví dụ 17.5).
   - "record_date": Ngày đăng ký cuối cùng (ĐKCC) định dạng "YYYY-MM-DD" (nếu có, không có thì null).
   - "ex_rights_date": Ngày giao dịch không hưởng quyền (GDKHQ) định dạng "YYYY-MM-DD" (nếu có, không có thì null).
5. 'summary_vi' (FORMAT B - 3 KHÍA CẠNH, BẮT BUỘC CHO MỌI BÀI BÁO KỂ CẢ KHI is_useful=false):
   - 'su_kien_va_thuc_the': Thực thể chính (Doanh nghiệp, tên cá nhân lãnh đạo/cổ đông liên quan kèm thân thế/chức vụ/tỷ lệ sở hữu). Nêu rõ sự việc diễn ra kèm toàn bộ số liệu định lượng (nếu có). Với tin thủ tục/PR/reject, nêu rõ nội dung văn bản, danh hiệu hoặc sự kiện hành chính được đề cập. Tuyệt đối không làm tròn bừa bãi.
   - 'sac_thai_chien_luoc': Động cơ, bối cảnh thực tế đằng sau. Với tin hữu ích: bối cảnh chiến lược, cơ cấu danh mục, bổ sung vốn lưu động, mở rộng kinh doanh... Với tin bị reject: nêu rõ bản chất là hoạt động tuân thủ quy chế định kỳ, quản trị hành chính thông thường hoặc truyền thông thương hiệu, không phản ánh chuyển biến chiến lược kinh doanh cốt lõi. 100% bám sát bài báo, TUYỆT ĐỐI KHÔNG tự suy đoán, KHÔNG chém gió nhận định cá nhân.
   - 'kenh_truyen_dan_thi_truong': Kênh tác động cụ thể. Với tin hữu ích: thay đổi cơ cấu cổ đông, áp lực cung cầu ngắn hạn trên sàn, pha loãng, dòng tiền kinh doanh... Với tin bị reject: ghi rõ không có kênh truyền dẫn tác động trực tiếp hay trọng yếu lên định giá, dòng tiền hay cung cầu cổ phiếu trên thị trường.
6. 'summary_en': Dịch chính xác 3 khía cạnh trên sang tiếng Anh (event_and_entities, strategic_context, market_transmission_channel).

Định dạng trả về duy nhất: Đúng 1 khối JSON hợp lệ, chú ý escape dấu ngoặc kép trong các chuỗi string:
{
  "is_useful": bool,
  "rejection_reason": str,
  "catalyst_type": str,
  "numerical_features": {
    "shares_volume": float or null,
    "deal_value_vnd": float or null,
    "ownership_pct_target": float or null,
    "ownership_pct_change": float or null,
    "cash_dividend_pct": float or null,
    "stock_dividend_pct": float or null,
    "revenue_vnd": float or null,
    "net_profit_vnd": float or null,
    "yoy_growth_pct": float or null,
    "record_date": str or null,
    "ex_rights_date": str or null
  },
  "summary_vi": {
    "su_kien_va_thuc_the": str,
    "sac_thai_chien_luoc": str,
    "kenh_truyen_dan_thi_truong": str
  },
  "summary_en": {
    "event_and_entities": str,
    "strategic_context": str,
    "market_transmission_channel": str
  }
}
"""

def compute_ex_rights_date(record_date_str: str) -> str:
    if not record_date_str:
        return None
    try:
        dt = datetime.strptime(str(record_date_str).strip(), "%Y-%m-%d")
        wd = dt.weekday()
        if wd == 0:  # Monday -> Friday
            ex_dt = dt - timedelta(days=3)
        elif wd == 6: # Sunday -> Friday
            ex_dt = dt - timedelta(days=2)
        else:
            ex_dt = dt - timedelta(days=1)
        return ex_dt.strftime("%Y-%m-%d")
    except Exception:
        return None


def extract_json_from_response(raw_text: str):
    if not raw_text:
        return None
    raw = raw_text.strip()
    if raw.startswith("```json"):
        raw = raw[7:]
    if raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]
    raw = raw.strip()
    res = None
    try:
        res = json.loads(raw, strict=False)
    except Exception:
        try:
            start = raw.find("{")
            end = raw.rfind("}")
            if start != -1 and end != -1:
                res = json.loads(raw[start:end+1], strict=False)
        except Exception:
            pass

    if isinstance(res, list) and len(res) > 0 and isinstance(res[0], dict):
        return res[0]
    if isinstance(res, dict):
        return res
    return None


async def call_gemini_with_fallback(client: httpx.AsyncClient, key: str, prompt: str):
    """Tries models in order for this specific key."""
    # Active models prioritized by availability and quota
    models = [
        "gemini-flash-lite-latest",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-3.1-flash-lite-preview",
        "gemini-3-flash-preview",
    ]
    
    headers = {"Content-Type": "application/json"}
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.1,
            "maxOutputTokens": 1500
        }
    }

    for m in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
        try:
            resp = await client.post(url, headers=headers, json=payload, timeout=25.0)
            if resp.status_code == 200:
                raw_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                parsed = extract_json_from_response(raw_text)
                if parsed:
                    return parsed, m, 200
            elif resp.status_code == 429:
                # 429 on this model -> try next model in fallback list
                continue
            elif resp.status_code in (404, 503):
                # Temporary high demand on 503 -> brief pause then next model
                if resp.status_code == 503:
                    await asyncio.sleep(0.5)
                continue
        except Exception:
            continue

    return None, "none", 429


def save_atomic_checkpoint(df: pd.DataFrame, target_path: Path):
    tmp_path = target_path.parent / f"{target_path.name}.tmp"
    df.to_parquet(tmp_path, index=False)
    tmp_path.replace(target_path)


async def main_async(batch_limit: int = None):
    if not PARQUET_FILE.exists():
        print(f"❌ File {PARQUET_FILE} không tồn tại!")
        return

    df = pd.read_parquet(PARQUET_FILE)
    print(f"📊 Đã nạp {len(df):,} bản ghi từ {PARQUET_FILE}.")

    if "numerical_features" not in df.columns:
        df["numerical_features"] = None
    if "catalyst_type" not in df.columns:
        df["catalyst_type"] = None

    # Target all representative articles that have valid content and have not yet received a Format B summary
    target_mask = (
        (df["is_representative"] == True) &
        (
            (df["status"] == "pending") |
            (df["summary_vi"].isna()) |
            (df["summary_vi"].astype(str).str.strip().isin(["", "{}"]))
        ) &
        (df["content"].fillna("").astype(str).str.len() > 50)
    )

    # Priority 1: Legacy rejected articles missing Format B summary
    legacy_rejected_mask = target_mask & (df["is_useful"] == False)
    # Priority 2: All remaining pending articles
    pending_remaining_mask = target_mask & (~legacy_rejected_mask)

    legacy_rejected_indices = df[legacy_rejected_mask].index.tolist()
    pending_remaining_indices = df[pending_remaining_mask].index.tolist()

    target_indices = legacy_rejected_indices + pending_remaining_indices
    total_targets = len(target_indices)

    print(f"🎯 Tổng số bài cần sinh tóm tắt Format B: {total_targets:,}")
    print(f"   ↳ [Ưu tiên 1] Bài từng bị reject cũ (cần bổ sung tóm tắt): {len(legacy_rejected_indices):,} bài")
    print(f"   ↳ [Ưu tiên 2] Toàn bộ bài pending còn lại: {len(pending_remaining_indices):,} bài")
    if total_targets == 0:
        print("✅ Tất cả các bài báo đại diện đã được xử lý xong!")
        return

    if batch_limit:
        target_indices = target_indices[:batch_limit]
        print(f"⚙️ Giới hạn số lượng xử lý trong phiên này: {len(target_indices):,} bài.")

    raw_keys_str = os.getenv("GEMINI_API_KEYS", "")
    keys = [k.strip() for k in raw_keys_str.split(",") if k.strip()]
    if not keys:
        print("❌ Không tìm thấy API Keys trong biến môi trường GEMINI_API_KEYS!")
        return

    print(f"🔑 Tổng số API Keys trong Pool: {len(keys)} keys.")
    print(f"⚡ Khởi tạo kiến trúc 1 Worker / 1 Key với Pacing 6.0s (An toàn tuyệt đối dưới ngưỡng 15 RPM)...\n")

    queue = asyncio.Queue()
    for idx in target_indices:
        row = df.loc[idx]
        queue.put_nowait({
            "index": idx,
            "ticker": row["ticker"],
            "title": row["title"],
            "content": row["content"]
        })

    processed_count = 0
    success_count = 0
    useful_count = 0
    rejected_count = 0
    failed_count = 0
    t0 = time.time()

    CHECKPOINT_INTERVAL = 50
    save_lock = asyncio.Lock()
    df_lock = asyncio.Lock()

    limits = httpx.Limits(max_keepalive_connections=50, max_connections=len(keys) + 5)

    async with httpx.AsyncClient(limits=limits) as client:
        async def dedicated_worker(worker_id: int, key: str):
            nonlocal processed_count, success_count, useful_count, rejected_count, failed_count
            masked = key[:6] + "..." + key[-4:]
            consecutive_429 = 0
            # Stagger worker startup to avoid concurrent burst
            await asyncio.sleep(worker_id * 0.5)
            
            while not queue.empty():
                try:
                    item = await queue.get()
                except asyncio.QueueEmpty:
                    break

                idx = item["index"]
                # Skip if already processed by another worker
                if (
                    pd.notna(df.at[idx, "summary_vi"])
                    and str(df.at[idx, "summary_vi"]).strip() not in ("", "{}")
                    and df.at[idx, "status"] == "completed"
                ):
                    queue.task_done()
                    continue

                prompt = f"""MÃ CỔ PHIẾU PHÂN TÍCH: {item['ticker']}
TIÊU ĐỀ BÀI BÁO: {item['title']}

NỘI DUNG TOÀN VĂN:
{str(item['content'])[:3500]}
"""
                data, model_used, code = await call_gemini_with_fallback(client, key, prompt)

                if code == 200 and isinstance(data, dict):
                    consecutive_429 = 0
                    try:
                        is_useful = data.get("is_useful", True)

                        # Post-process ex-rights date
                        num_feats = data.get("numerical_features", {})
                        if isinstance(num_feats, dict):
                            rec_date = num_feats.get("record_date")
                            ex_date = num_feats.get("ex_rights_date")
                            if rec_date and not ex_date:
                                num_feats["ex_rights_date"] = compute_ex_rights_date(rec_date)
                            data["numerical_features"] = num_feats

                        c_type = str(data.get("catalyst_type", "other")).lower().strip()
                        if c_type not in VALID_CATALYST_TYPES:
                            c_type = "other"

                        async with df_lock:
                            df.at[idx, "is_useful"] = is_useful
                            df.at[idx, "rejection_reason"] = data.get("rejection_reason", "")
                            df.at[idx, "category"] = c_type
                            df.at[idx, "catalyst_type"] = c_type
                            df.at[idx, "numerical_features"] = json.dumps(data.get("numerical_features", {}), ensure_ascii=False)

                            sum_vi = data.get("summary_vi", {})
                            sum_en = data.get("summary_en", {})
                            df.at[idx, "summary_vi"] = json.dumps(sum_vi, ensure_ascii=False) if isinstance(sum_vi, dict) else str(sum_vi)
                            df.at[idx, "summary_en"] = json.dumps(sum_en, ensure_ascii=False) if isinstance(sum_en, dict) else str(sum_en)

                            df.at[idx, "model_used"] = f"{model_used} ({masked})"
                            df.at[idx, "status"] = "completed"
                            df.at[idx, "updated_at"] = datetime.now().isoformat()

                            success_count += 1
                            if is_useful:
                                useful_count += 1
                            else:
                                rejected_count += 1
                    except Exception as parse_err:
                        print(f"⚠️ [Worker {worker_id:02d}] Parse/Assign error on item {idx}: {parse_err}")
                        failed_count += 1

                elif code == 429:
                    consecutive_429 += 1
                    queue.task_done()
                    item_retry = item.get("retry_429", 0) + 1
                    item["retry_429"] = item_retry
                    if item_retry <= 10:
                        queue.put_nowait(item)
                    else:
                        failed_count += 1

                    wait_time = min(60.0, 10.0 * (2 ** min(consecutive_429 - 1, 3)))
                    if consecutive_429 >= 8:
                        print(f"🛑 [Worker {worker_id:02d} | Key {masked}] 8 lần 429 liên tiếp (>6 phút) -> Hết daily quota, Worker tạm dừng.", flush=True)
                        break
                    else:
                        print(f"⚠️ [Worker {worker_id:02d} | Key {masked}] Tạm rate-limit ({consecutive_429}/8) -> Nghỉ {wait_time:.0f}s rồi thử lại...", flush=True)
                        await asyncio.sleep(wait_time)
                    continue
                else:
                    # Retry item once on another worker
                    queue.task_done()
                    if not item.get("retried"):
                        item["retried"] = True
                        queue.put_nowait(item)
                        await asyncio.sleep(5.0)
                        continue
                    else:
                        failed_count += 1

                processed_count += 1
                queue.task_done()

                # Checkpoint save every 10 articles
                if processed_count % 10 == 0 or processed_count == len(target_indices):
                    async with save_lock:
                        elapsed = time.time() - t0
                        speed = (processed_count / elapsed) * 60 if elapsed > 0 else 0
                        print(
                            f"⏳ [Tiến Độ] {processed_count:,}/{len(target_indices):,} bài | "
                            f"Thành công: {success_count:,} (Hữu ích: {useful_count:,} | Reject: {rejected_count:,}) | "
                            f"Lỗi: {failed_count:,} | Tốc độ: {speed:.1f} bài/phút",
                            flush=True
                        )
                        save_atomic_checkpoint(df, PARQUET_FILE)

                # Strict per-worker pacing interval (7.0s = safe ~8.5 RPM)
                await asyncio.sleep(7.0)

        # Launch 1 worker per key
        workers = [asyncio.create_task(dedicated_worker(i, k)) for i, k in enumerate(keys, 1)]
        await asyncio.gather(*workers)

    print("\n" + "=" * 80)
    print("🎉 PHIÊN XỬ LÝ HOÀN TẤT HOẶC ĐÃ TIÊU THỤ HẾT QUOTA KHẢ DỤNG!")
    print(f"Tổng số bài đã xử lý: {processed_count:,}")
    print(f"Tóm tắt thành công (Format B): {useful_count:,}")
    print(f"Loại bỏ nhiễu/hành chính (is_useful=False): {rejected_count:,}")
    print(f"Lỗi: {failed_count:,}")
    print(f"File lưu trữ: {PARQUET_FILE}")
    print("=" * 80)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Dedicated Multi-Key Format B Summarizer")
    parser.add_argument("--batch-limit", type=int, default=None, help="Limit number of articles to process in this run")
    args = parser.parse_args()

    asyncio.run(main_async(batch_limit=args.batch_limit))
