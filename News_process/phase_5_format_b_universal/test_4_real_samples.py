#!/usr/bin/env python3
"""
scripts/test_4_real_samples.py
--------------------------------------------------------------------------------
Generates Format B summaries for 4 carefully selected sample articles:
1. Giao dịch cổ đông lớn / Lãnh đạo nội bộ (Ownership / Insider)
2. Cổ tức & Tăng vốn điều lệ (Dividend & Capital Issuance)
3. Kết quả kinh doanh / Tăng trưởng lợi nhuận (Earnings / Financial Performance)
4. Tin thủ tục hành chính thuần túy (Administrative Noise - Rejection test)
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
keys = [k.strip() for k in os.getenv("GEMINI_API_KEYS", "").split(",") if k.strip()]
API_KEY = keys[0] if keys else os.getenv("GEMINI_API_KEY", "")

PARQUET_FILE = "data/news.parquet"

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
   - 'su_kien_va_thuc_the': Nêu rõ thực thể chính (Doanh nghiệp, tên cá nhân lãnh đạo/cổ đông liên quan kèm thân thế/chức vụ/tỷ lệ sở hữu nếu bài viết có nêu). Tóm tắt sự kiện cốt lõi kèm TOÀN BỘ SỐ LIỆU ĐỊNH LƯỢNG (doanh thu, lợi nhuận, số lượng cổ phiếu, giá trị giao dịch, tỷ lệ %...). Tuyệt đối không làm tròn bừa bãi hay bỏ sót số liệu. Với bài bị reject/hành chính, nêu chính xác nội dung văn bản hay sự kiện diễn ra.
   - 'sac_thai_chien_luoc': Động cơ, bối cảnh thực tế đằng sau. Với tin hữu ích: bối cảnh chiến lược, cơ cấu danh mục, bổ sung vốn lưu động, mở rộng kinh doanh... Với tin bị reject: nêu rõ bản chất là hoạt động tuân thủ quy chế định kỳ, quản trị hành chính thông thường hoặc truyền thông thương hiệu, không phản ánh chuyển biến chiến lược kinh doanh cốt lõi. 100% bám sát dữ kiện bài báo, TUYỆT ĐỐI KHÔNG tự suy đoán, KHÔNG chém gió nhận định cá nhân.
   - 'kenh_truyen_dan_thi_truong': Kênh tác động cụ thể (thay đổi cơ cấu cổ đông, áp lực cung cầu ngắn hạn trên sàn, pha loãng, dòng tiền kinh doanh...). Với tin bị reject: ghi rõ không có kênh truyền dẫn tác động trực tiếp hay trọng yếu lên định giá, dòng tiền hay cung cầu cổ phiếu trên thị trường.
5. 'summary_en': Dịch chính xác 3 khía cạnh trên sang tiếng Anh (event_and_entities, strategic_context, market_transmission_channel).

Định dạng trả về duy nhất: Đúng 1 khối JSON hợp lệ. Schema:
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

def main():
    df = pd.read_parquet(PARQUET_FILE)
    print(f"📊 Đã nạp {len(df):,} bản ghi từ {PARQUET_FILE}.")

    # 1. Giao dịch cổ đông / Thay đổi sở hữu
    m1 = (df["ticker"].isin(["MWG", "FPT", "HPG", "VHM"])) & (df["title"].str.contains("đăng ký mua|đăng ký bán|đã mua|đã bán|mua xong", case=False, na=False)) & (df["content"].str.len() > 800)
    s1 = ("GIAO DỊCH LÃNH ĐẠO / CỔ ĐÔNG NỘI BỘ", df[m1].iloc[0])

    # 2. Cổ tức & Tăng vốn
    m2 = (df["title"].str.contains("chốt quyền chia cổ tức 20%|trả cổ tức tiền mặt|chi trả cổ tức", case=False, na=False)) & (df["content"].str.len() > 800)
    s2 = ("CỔ TỨC & TĂNG VỐN ĐIỀU LỆ", df[m2].iloc[0])

    # 3. Kết quả kinh doanh BCTC
    m3 = (df["ticker"].isin(["FPT", "HPG", "VNM"])) & (df["title"].str.contains("lợi nhuận|báo lãi|doanh thu 9 tháng|doanh thu quý", case=False, na=False)) & (df["content"].str.len() > 1000)
    s3 = ("KẾT QUẢ KINH DOANH & TĂNG TRƯỞNG LỢI NHUẬN", df[m3].iloc[0])

    # 4. Tin thủ tục hành chính thuần túy (Noise)
    m4 = (df["title"].str.contains("thay đổi thông tin về địa chỉ đặt trụ sở chi nhánh|thành lập phòng giao dịch", case=False, na=False)) & (df["content"].str.len() > 200)
    s4 = ("TIN HÀNH CHÍNH / NHIỄU (TEST TỰ ĐỘNG REJECT)", df[m4].iloc[0])

    samples = [s1, s2, s3, s4]

    headers = {"Content-Type": "application/json"}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

    print(f"\n🚀 Bắt đầu sinh thử nghiệm 4 bài báo mẫu...")
    print("=" * 80)

    for i, (cat_name, row) in enumerate(samples, 1):
        ticker = row["ticker"]
        title = row["title"]
        source = row["source"]
        date = str(row["publish_time"])[:10]
        content = str(row["content"])
        url_link = row["url"]

        print(f"\n{'='*80}")
        print(f"📌 BÀI TEST {i}: [{cat_name}]")
        print(f"Mã CK: {ticker} | Nguồn: {source} | Ngày đăng: {date}")
        print(f"Tiêu đề: {title}")
        print(f"Link: {url_link}")
        print(f"Độ dài bài gốc: {len(content):,} ký tự")
        print(f"\n[Trích đoạn mở đầu bài gốc]:\n{content[:400]}...\n")

        prompt = f"""MÃ CỔ PHIẾU PHÂN TÍCH: {ticker}
TIÊU ĐỀ BÀI BÁO: {title}

NỘI DUNG TOÀN VĂN:
{content[:4000]}
"""
        payload = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.1,
                "maxOutputTokens": 4096
            }
        }

        t0 = time.time()
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=35)
            elapsed = time.time() - t0
            if resp.status_code == 200:
                raw_json = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                data = json.loads(raw_json, strict=False)
                print(f"⏱️ Gemini xử lý thành công trong {elapsed:.2f}s:")
                print(json.dumps(data, ensure_ascii=False, indent=2))
            else:
                print(f"❌ Lỗi HTTP {resp.status_code}: {resp.text[:200]}")
        except Exception as e:
            print(f"❌ Lỗi Exception: {e}")

        print("=" * 80)
        time.sleep(1.0)

if __name__ == "__main__":
    main()
