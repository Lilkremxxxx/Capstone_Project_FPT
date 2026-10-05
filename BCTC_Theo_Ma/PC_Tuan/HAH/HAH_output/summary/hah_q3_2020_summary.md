# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC HAH Q3/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (HAH)  
**Kỳ báo cáo:** Q3 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 16:15:19  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 288,318,661,438 VND (288.32 tỷ VND).
- **Doanh thu thuần (Mã 10):** **288,318,661,438 VND** (288.32 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **243,615,955,568 VND** (243.62 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **44,702,705,870 VND** (44.70 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **15.50%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **21,562,361,347 VND** (21.56 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **23,095,163,154 VND** (23.10 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-1,532,801,807 VND** (-1.53 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **164,982,632,585 VND (164.98 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **2,034,113,556,209 VND** (2,034.11 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **1,281,057,376,031 VND** (1,281.06 tỷ VND), chiếm **62.98%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 117,238,278,908 VND (117.24 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 69,238,492,225 VND (69.24 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **186,476,771,133 VND** (186.48 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 44,173,658,801 VND (44.17 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 103,740,114,637 VND (103.74 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 374,336,020,930 VND (374.34 tỷ VND).
- **Tổng nợ vay:** 478,076,135,567 VND (478.08 tỷ VND).
- **Nợ vay ròng (Net Debt):** **291,599,364,434 VND (291.60 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.228x**.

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
  589,977,716,333 (Mã 100) + 1,444,135,839,876 (Mã 200) = 2,034,113,556,209
  Thực tế Mã 270 = 2,034,113,556,209
  -> PASS

RULE BS_002 (Nguồn vốn):
  753,056,180,178 (Mã 300) + 1,281,057,376,031 (Mã 400) = 2,034,113,556,209
  Thực tế Mã 440 = 2,034,113,556,209
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 2,034,113,556,209 == Tổng nguồn vốn (440): 2,034,113,556,209
  -> PASS

RULE DEBT_001 (Nợ vay):
  103,740,114,637 (Vay ngắn hạn 320) + 374,336,020,930 (Vay dài hạn 338) = 478,076,135,567
  -> PASS

RULE IS_001 (Doanh thu thuần):
  288,318,661,438 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 288,318,661,438
  Thực tế Mã 10 = 288,318,661,438
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  288,318,661,438 (Doanh thu thuần 10) - 243,615,955,568 (Giá vốn 11) = 44,702,705,870
  Thực tế Mã 20 = 44,702,705,870
  -> PASS

RULE IS_003 (LNST):
  24,556,955,493 (LNTT 50) - 2,994,594,146 (Thuế 51) - 0 (Thuế hoãn lại 52) = 21,562,361,347
  Thực tế Mã 60 = 21,562,361,347
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  23,095,163,154 (Cổ đông mẹ 61) + -1,532,801,807 (NCI 62) = 21,562,361,347
  Thực tế LNST Mã 60 = 21,562,361,347
  -> PASS

RULE CF_001 (LCTT thuần):
  164,982,632,585 (HĐKD 20) + -368,361,748,188 (HĐĐT 30) + 77,496,534,665 (HĐTC 40) = -125,882,580,938
  Thực tế Mã 50 = -125,882,580,938
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  243,326,890,100 (Đầu kỳ 60) + -125,882,580,938 (LCTT thuần 50) + -206,030,254 (FX 61) = 117,238,278,908
  Thực tế Mã 70 = 117,238,278,908
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 117,238,278,908 == Tiền cuối kỳ LCTT Mã 70: 117,238,278,908
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 117,238,278,908 == Thuyết minh Tiền V.1: 117,238,278,908
  -> PASS
```
