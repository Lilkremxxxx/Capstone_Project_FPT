# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC GAS Q3/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (GAS)  
**Kỳ báo cáo:** Q3 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 20:28:20  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 23,900,021,972,362 VND (23,900.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **23,900,021,972,362 VND** (23,900.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **20,119,126,786,288 VND** (20,119.13 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,780,895,186,074 VND** (3,780.90 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **15.82%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **2,439,101,922,193 VND** (2,439.10 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **2,439,101,922,193 VND** (2,439.10 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **6,670,551,701,336 VND (6,670.55 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **88,792,349,063,726 VND** (88,792.35 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **58,048,192,058,942 VND** (58,048.19 tỷ VND), chiếm **65.38%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 9,699,776,279,209 VND (9,699.78 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 31,581,047,224,416 VND (31,581.05 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **41,280,823,503,625 VND** (41,280.82 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 2,027,776,937,354 VND (2,027.78 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 779,051,532,366 VND (779.05 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,641,783,248,119 VND (2,641.78 tỷ VND).
- **Tổng nợ vay:** 3,420,834,780,485 VND (3,420.83 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(37,859,988,723,140) VND (-37,859.99 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.652x**.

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
  63,946,625,903,057 (Mã 100) + 24,845,723,160,669 (Mã 200) = 88,792,349,063,726
  Thực tế Mã 270 = 88,792,349,063,726
  -> PASS

RULE BS_002 (Nguồn vốn):
  30,744,157,004,784 (Mã 300) + 58,048,192,058,942 (Mã 400) = 88,792,349,063,726
  Thực tế Mã 440 = 88,792,349,063,726
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 88,792,349,063,726 == Tổng nguồn vốn (440): 88,792,349,063,726
  -> PASS

RULE DEBT_001 (Nợ vay):
  779,051,532,366 (Vay ngắn hạn 320) + 2,641,783,248,119 (Vay dài hạn 338) = 3,420,834,780,485
  -> PASS

RULE IS_001 (Doanh thu thuần):
  23,900,021,972,362 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 23,900,021,972,362
  Thực tế Mã 10 = 23,900,021,972,362
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  23,900,021,972,362 (Doanh thu thuần 10) - 20,119,126,786,288 (Giá vốn 11) = 3,780,895,186,074
  Thực tế Mã 20 = 3,780,895,186,074
  -> PASS

RULE IS_003 (LNST):
  3,032,079,226,656 (LNTT 50) - 592,977,304,463 (Thuế 51) - 0 (Thuế hoãn lại 52) = 2,439,101,922,193
  Thực tế Mã 60 = 2,439,101,922,193
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  2,439,101,922,193 (Cổ đông mẹ 61) + 0 (NCI 62) = 2,439,101,922,193
  Thực tế LNST Mã 60 = 2,439,101,922,193
  -> PASS

RULE CF_001 (LCTT thuần):
  6,670,551,701,336 (HĐKD 20) + 2,757,883,154,246 (HĐĐT 30) + -3,378,348,337,279 (HĐTC 40) = 6,050,086,518,303
  Thực tế Mã 50 = 6,050,086,518,303
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  3,649,309,062,679 (Đầu kỳ 60) + 6,050,086,518,303 (LCTT thuần 50) + 380,698,227 (FX 61) = 9,699,776,279,209
  Thực tế Mã 70 = 9,699,776,279,209
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 9,699,776,279,209 == Tiền cuối kỳ LCTT Mã 70: 9,699,776,279,209
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 9,699,776,279,209 == Thuyết minh Tiền V.1: 9,699,776,279,209
  -> PASS
```
