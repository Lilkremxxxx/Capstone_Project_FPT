#!/usr/bin/env python3
"""
scripts/test_sample_summaries.py
--------------------------------------------------------------------------------
Test script to generate Format B summaries for 4 sample articles across
different corporate categories (Ownership Change, Dividend/Issuance,
Earnings/Business Results, Administrative/Noise) using the Gemini API.

Prints full original article details alongside the generated JSON Format B summary
for direct human inspection and quality verification.
--------------------------------------------------------------------------------
"""

import os
import json
import time
import requests
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(PROJECT_ROOT / ".env")
load_dotenv()

PARQUET_FILE = "data/news.parquet"

# Load all keys from .env
keys = [k.strip() for k in os.getenv("GEMINI_API_KEYS", "").split(",") if k.strip()]
if not keys:
    raise ValueError("Không tìm thấy GEMINI_API_KEYS trong file .env!")

SYSTEM_PROMPT = """Bạn là chuyên gia phân tích dữ liệu định lượng và tình báo tài chính (Quantitative Financial Intelligence Analyst) chuyên sâu về thị trường chứng khoán Việt Nam.
Nhiệm vụ: Bạn đóng vai trò Bước 1 (Feature Extraction & Grounded Summarization) trong quy trình sàng lọc 2 bước (kết hợp với OpenJev Guardrail ở Bước 2).
YÊU CẦU CỐT LÕI: TẤT CẢ CÁC BÀI BÁO (100%), KỂ CẢ CÁC BÀI MANG TÍNH THỦ TỤC HÀNH CHÍNH, PR THƯƠNG HIỆU HOẶC BỊ ĐỀ XUẤT REJECT, BẮT BUỘC PHẢI ĐƯỢC TÓM TẮT ĐẦY ĐỦ CẢ 3 KHÍA CẠNH FORMAT B VÀ TRÍCH XUẤT CÁC TRƯỜNG DỮ LIỆU. TUYỆT ĐỐI KHÔNG ĐƯỢC BỎ TRỐNG HAY TÓM TẮT QUA LOA CHO BÀI REJECT!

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
4. 'summary_vi' (FORMAT B - 3 KHÍA CẠNH, BẮT BUỘC CHO MỌI BÀI BÁO KỂ CẢ KHI is_useful=false):
   - 'su_kien_va_thuc_the': Thực thể chính (Doanh nghiệp, tên cá nhân lãnh đạo/cổ đông liên quan kèm thân thế/chức vụ/tỷ lệ sở hữu). Nêu rõ sự việc diễn ra kèm toàn bộ số liệu định lượng (nếu có). Với tin thủ tục/PR/reject, nêu rõ nội dung văn bản, danh hiệu hoặc sự kiện hành chính được đề cập. Tuyệt đối không làm tròn bừa bãi.
   - 'sac_thai_chien_luoc': Động cơ, bối cảnh thực tế đằng sau. Với tin hữu ích: bối cảnh chiến lược, cơ cấu danh mục, bổ sung vốn lưu động, mở rộng kinh doanh... Với tin bị reject: nêu rõ bản chất là hoạt động tuân thủ quy chế định kỳ, quản trị hành chính thông thường hoặc truyền thông thương hiệu, không phản ánh chuyển biến chiến lược kinh doanh cốt lõi. 100% bám sát bài báo, TUYỆT ĐỐI KHÔNG tự suy đoán, KHÔNG chém gió nhận định cá nhân.
   - 'kenh_truyen_dan_thi_truong': Kênh tác động cụ thể. Với tin hữu ích: thay đổi cơ cấu cổ đông, áp lực cung cầu ngắn hạn trên sàn, pha loãng, dòng tiền kinh doanh... Với tin bị reject: ghi rõ không có kênh truyền dẫn tác động trực tiếp hay trọng yếu lên định giá, dòng tiền hay cung cầu cổ phiếu trên thị trường.
5. 'summary_en': Dịch chính xác 3 khía cạnh trên sang tiếng Anh (event_and_entities, strategic_context, market_transmission_channel).

Định dạng trả về duy nhất: Đúng 1 khối JSON hợp lệ, không bọc markdown thừa ngoài JSON, schema:
{
  "is_useful": bool,
  "rejection_reason": str,
  "catalyst_type": str,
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

def extract_json_text(resp_data):
    try:
        candidates = resp_data.get("candidates", [])
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts", [])
        for p in parts:
            if "text" in p and p["text"].strip():
                raw = p["text"].strip()
                if raw.startswith("```json"):
                    raw = raw[7:]
                if raw.startswith("```"):
                    raw = raw[3:]
                if raw.endswith("```"):
                    raw = raw[:-3]
                return json.loads(raw.strip())
    except Exception:
        pass
    return None

def call_gemini_smart(article_title: str, article_content: str, ticker: str):
    headers = {"Content-Type": "application/json"}
    prompt = f"""MÃ CỔ PHIẾU PHÂN TÍCH: {ticker}
TIÊU ĐỀ BÀI BÁO: {article_title}

NỘI DUNG TOÀN VĂN:
{article_content[:6000]}

Hãy phân tích và trả về đúng JSON Schema đã quy định:"""

    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.1,
            "maxOutputTokens": 2048
        }
    }

    # Verified healthy pairs with sub-second response
    healthy_pairs = [
        (keys[1], "gemini-2.5-flash"),   # Key 02
        (keys[11], "gemini-2.5-flash"),  # Key 12
        (keys[3], "gemini-2.5-flash"),   # Key 04
        (keys[4], "gemini-2.5-flash"),   # Key 05
        (keys[13], "gemini-3.8-flash"),  # Key 14
        (keys[15], "gemini-flash-latest") # Key 16
    ]

    for key, m in healthy_pairs:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=12)
            if resp.status_code == 200:
                parsed = extract_json_text(resp.json())
                if parsed:
                    masked = key[:6] + "..." + key[-4:]
                    return parsed, f"{m} (Key {masked})"
        except Exception:
            continue

    return {"error": "All healthy pairs exhausted"}, "none"


def main():
    if not os.path.exists(PARQUET_FILE):
        print(f"❌ File {PARQUET_FILE} không tồn tại!")
        return

    df = pd.read_parquet(PARQUET_FILE)
    print(f"📊 Đã nạp {len(df):,} bản ghi từ {PARQUET_FILE}.")

    samples = []

    # 1. Ownership / Insider transaction
    mask_owner = (
        (df["is_representative"] == True) &
        (df["content"].str.len() > 600) &
        (df["title"].str.contains("mua|bán|thoái vốn|cổ đông lớn|đăng ký mua|nội bộ", case=False, na=False)) &
        (df["source"].isin(["cafef_search", "vietstock", "tinnhanhchungkhoan"]))
    )
    # Pick a prominent corporate transaction (e.g. MWG, FPT, VNM, ACB)
    sub_owner = df[mask_owner & df["ticker"].isin(["MWG", "FPT", "ACB", "HPG"])]
    if not sub_owner.empty:
        samples.append(("GIAO DỊCH CỔ ĐÔNG / THAY ĐỔI SỞ HỮU", sub_owner.iloc[0]))
    elif mask_owner.any():
        samples.append(("GIAO DỊCH CỔ ĐÔNG / THAY ĐỔI SỞ HỮU", df[mask_owner].iloc[0]))

    # 2. Earnings / Financial results
    mask_earn = (
        (df["is_representative"] == True) &
        (df["content"].str.len() > 600) &
        (df["title"].str.contains("lợi nhuận|doanh thu|kết quả kinh doanh|báo lãi", case=False, na=False))
    )
    sub_earn = df[mask_earn & df["ticker"].isin(["FPT", "HPG", "VNM", "ACB"])]
    if not sub_earn.empty:
        samples.append(("KẾT QUẢ KINH DOANH / LỢI NHUẬN", sub_earn.iloc[0]))
    elif mask_earn.any():
        samples.append(("KẾT QUẢ KINH DOANH / LỢI NHUẬN", df[mask_earn].iloc[0]))

    # 3. Dividend / Capital issuance
    mask_div = (
        (df["is_representative"] == True) &
        (df["content"].str.len() > 600) &
        (df["title"].str.contains("cổ tức|phát hành|tăng vốn|chia thưởng", case=False, na=False))
    )
    sub_div = df[mask_div & df["ticker"].isin(["ACB", "FPT", "MBB"])]
    if not sub_div.empty:
        samples.append(("CỔ TỨC / PHÁT HÀNH TĂNG VỐN", sub_div.iloc[0]))
    elif mask_div.any():
        samples.append(("CỔ TỨC / PHÁT HÀNH TĂNG VỐN", df[mask_div].iloc[0]))

    # 4. Administrative / Noise article (to test rejection)
    mask_noise = (
        (df["is_representative"] == True) &
        (df["title"].str.contains("thay đổi địa chỉ|đặt trụ sở chi nhánh|thành lập phòng giao dịch|lịch nghỉ lễ", case=False, na=False))
    )
    if mask_noise.any():
        samples.append(("TIN HÀNH CHÍNH / NHIỄU (TEST BỘ LỌC TỰ ĐỘNG)", df[mask_noise].iloc[0]))

    print(f"\n🎯 Đã chọn {len(samples)} bài báo mẫu tiêu biểu để test chất lượng.")
    print("=" * 80)

    for i, (category, row) in enumerate(samples, 1):
        ticker = row["ticker"]
        title = row["title"]
        source = row["source"]
        date = str(row["publish_time"])[:10]
        content = str(row["content"])
        url = row["url"]

        print(f"\n{'#'*80}")
        print(f"MẪU {i}: [{category}]")
        print(f"Mã CK: {ticker} | Nguồn: {source} | Ngày đăng: {date}")
        print(f"Tiêu đề: {title}")
        print(f"URL: {url}")
        print(f"Độ dài bài gốc: {len(content):,} ký tự")
        print(f"Đoạn đầu bài gốc:\n{content[:350]}...\n")

        print("🤖 Đang gửi API Gemini để trích xuất tóm tắt Format B...")
        t0 = time.time()
        res_json, model_used = call_gemini_smart(title, content, ticker)
        elapsed = time.time() - t0
        print(f"⏱️ Hoàn tất trong {elapsed:.2f}s | Worker: {model_used}")
        print("-" * 80)
        print("KẾT QUẢ ĐỊNH DẠNG JSON FORMAT B:")
        print(json.dumps(res_json, ensure_ascii=False, indent=2))
        print(f"{'#'*80}\n")
        time.sleep(1.0)

if __name__ == "__main__":
    main()
