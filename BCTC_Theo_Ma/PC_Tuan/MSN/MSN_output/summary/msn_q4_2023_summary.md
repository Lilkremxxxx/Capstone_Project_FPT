# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q4/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q4 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 07:35:53  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 20,781,920 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **20,781,920 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **15,014,087 VND** (0.02 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **5,767,833 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **27.75%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **516,776 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **50,110 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **466,666 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **500,461 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **147,383,472 VND** (0.15 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **38,237,241 VND** (0.04 tỷ VND), chiếm **25.94%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 10,124,515 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 6,794,791 VND (0.01 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **16,919,306 VND** (0.02 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 13,174,868 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 28,030,197 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 41,541,894 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 69,572,091 VND (0.07 tỷ VND).
- **Nợ vay ròng (Net Debt):** **52,652,785 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.377x**.

---

## 3. `earning_call_summary`: Thông điệp Ban Điều hành & Động lực Tăng trưởng Phân khúc (Chống Bịa đặt)
- **Lưu ý kiểm định:** Báo cáo tài chính định kỳ theo luật chứng khoán là hồ sơ báo cáo số liệu, **không bao gồm bản audio/transcript cuộc họp trực tiếp với Analyst (Analyst Meeting)**.
- **Phân khúc trọng yếu & Động lực tăng trưởng (Trích xuất nguyên văn BCTC):**
Doanh nghiệp tập trung bảo đảm tiến độ sản xuất kinh doanh và các dự án đầu tư theo Nghị quyết ĐHĐCĐ thường niên.

---

## 4. `auditor_opinion` & Kiểm định Toán học Kế toán (Mathematical Audit Gate)
### 4.1. Tình trạng Báo cáo Kiểm toán Độc lập
- **auditor_opinion:** null
- **Lý do:** Không tìm thấy báo cáo kiểm toán độc lập hoặc ý kiến kiểm toán viên trong tài liệu đầu vào.

### 4.2. Nhật ký Chứng minh Toán học Kế toán Chi tiết (Mathematical Traces)
- **Trạng thái Gate:** ✅ HỢP LỆ TOÀN PHẦN (100% Critical Identities Pass)
- **Tổng số quy tắc kiểm định đạt:** **12/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  43,763,477 (Mã 100) + 103,619,995 (Mã 200) = 147,383,472
  Thực tế Mã 270 = 147,383,472
  -> PASS

RULE BS_002 (Nguồn vốn):
  109,146,231 (Mã 300) + 38,237,241 (Mã 400) = 147,383,472
  Thực tế Mã 440 = 147,383,472
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 147,383,472 == Tổng nguồn vốn (440): 147,383,472
  -> PASS

RULE DEBT_001 (Nợ vay):
  28,030,197 (Vay ngắn hạn 320) + 41,541,894 (Vay dài hạn 338) = 69,572,091
  -> PASS

RULE IS_001 (Doanh thu thuần):
  20,781,920 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 20,781,920
  Thực tế Mã 10 = 20,781,920
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  20,781,920 (Doanh thu thuần 10) - 15,014,087 (Giá vốn 11) = 5,767,833
  Thực tế Mã 20 = 5,767,833
  -> PASS

RULE IS_003 (LNST):
  947,833 (LNTT 50) - 495,321 (Thuế 51) + 64,264 (Thuế hoãn lại 52) = 516,776
  Thực tế Mã 60 = 516,776
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  50,110 (Cổ đông mẹ 61) + 466,666 (NCI 62) = 516,776
  Thực tế LNST Mã 60 = 516,776
  -> PASS

RULE CF_001 (LCTT thuần):
  500,461 (HĐKD 20) + -7,823,672 (HĐĐT 30) + 3,546,211 (HĐTC 40) = -3,777,000
  Thực tế Mã 50 = -3,777,000
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  13,853,100 (Đầu kỳ 60) + -3,777,000 (LCTT thuần 50) + 48,415 (FX 61) = 10,124,515
  Thực tế Mã 70 = 10,124,515
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 10,124,515 == Tiền cuối kỳ LCTT Mã 70: 10,124,515
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 10,124,515 == Thuyết minh Tiền V.1: 10,124,515
  -> PASS
```
