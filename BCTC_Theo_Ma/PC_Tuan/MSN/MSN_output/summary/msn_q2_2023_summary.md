# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q2/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q2 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 03:14:39  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 18,608,561 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **18,608,561 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **13,281,084 VND** (0.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **5,327,477 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **28.63%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **429,187 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **105,294 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **323,893 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **574,968 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **140,858,359 VND** (0.14 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **37,524,303 VND** (0.04 tỷ VND), chiếm **26.64%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 8,829,035 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 4,623,340 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **13,452,375 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 13,902,175 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 31,045,015 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 37,024,147 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 68,069,162 VND (0.07 tỷ VND).
- **Nợ vay ròng (Net Debt):** **54,616,787 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.456x**.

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
  45,883,821 (Mã 100) + 94,974,538 (Mã 200) = 140,858,359
  Thực tế Mã 270 = 140,858,359
  -> PASS

RULE BS_002 (Nguồn vốn):
  103,334,056 (Mã 300) + 37,524,303 (Mã 400) = 140,858,359
  Thực tế Mã 440 = 140,858,359
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 140,858,359 == Tổng nguồn vốn (440): 140,858,359
  -> PASS

RULE DEBT_001 (Nợ vay):
  31,045,015 (Vay ngắn hạn 320) + 37,024,147 (Vay dài hạn 338) = 68,069,162
  -> PASS

RULE IS_001 (Doanh thu thuần):
  18,608,561 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 18,608,561
  Thực tế Mã 10 = 18,608,561
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  18,608,561 (Doanh thu thuần 10) - 13,281,084 (Giá vốn 11) = 5,327,477
  Thực tế Mã 20 = 5,327,477
  -> PASS

RULE IS_003 (LNST):
  450,891 (LNTT 50) - 256,119 (Thuế 51) + 234,415 (Thuế hoãn lại 52) = 429,187
  Thực tế Mã 60 = 429,187
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  105,294 (Cổ đông mẹ 61) + 323,893 (NCI 62) = 429,187
  Thực tế LNST Mã 60 = 429,187
  -> PASS

RULE CF_001 (LCTT thuần):
  574,968 (HĐKD 20) + -5,046,277 (HĐĐT 30) + -541,395 (HĐTC 40) = -5,012,704
  Thực tế Mã 50 = -5,012,704
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  13,853,100 (Đầu kỳ 60) + -5,012,704 (LCTT thuần 50) + -11,361 (FX 61) = 8,829,035
  Thực tế Mã 70 = 8,829,035
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 8,829,035 == Tiền cuối kỳ LCTT Mã 70: 8,829,035
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 8,829,035 == Thuyết minh Tiền V.1: 8,829,035
  -> PASS
```
