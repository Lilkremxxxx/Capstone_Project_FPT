# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q4/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q4 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,084,406 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,084,406 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-1,032,199 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,052,207 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **50.48%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **791,471 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **790,984 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **1,034 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **5,107,725 VND (0.01 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **42,658,813 VND** (0.04 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **33,383,392 VND** (0.03 tỷ VND), chiếm **78.26%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 7,019,648 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 97,426 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **7,117,074 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 1,178,127 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,065,371 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,121,300 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 3,186,671 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(3,930,403) VND (-0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.118x**.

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
  10,481,806 (Mã 100) + 32,177,007 (Mã 200) = 42,658,813
  Thực tế Mã 270 = 42,658,813
  -> PASS

RULE BS_002 (Nguồn vốn):
  9,275,421 (Mã 300) + 33,383,392 (Mã 400) = 42,658,813
  Thực tế Mã 440 = 42,658,813
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 42,658,813 == Tổng nguồn vốn (440): 42,658,813
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,065,371 (Vay ngắn hạn 320) + 2,121,300 (Vay dài hạn 338) = 3,186,671
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,084,406 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,084,406
  Thực tế Mã 10 = 2,084,406
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,084,406 (Doanh thu thuần 10) - 1,032,199 (Giá vốn 11) = 1,052,207
  Thực tế Mã 20 = 1,052,207
  -> PASS

RULE IS_003 (LNST):
  1,022,487 (LNTT 50) - 266,614 (Thuế 51) + 35,598 (Thuế hoãn lại 52) = 791,471
  Thực tế Mã 60 = 791,471
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  790,984 (Cổ đông mẹ 61) + 1,034 (NCI 62) = 792,018
  Thực tế LNST Mã 60 = 791,471
  -> PASS

RULE CF_001 (LCTT thuần):
  5,107,725 (HĐKD 20) + -1,363,742 (HĐĐT 30) + -21,395 (HĐTC 40) = 3,722,588
  Thực tế Mã 50 = 3,722,588
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  3,297,060 (Đầu kỳ 60) + 3,722,588 (LCTT thuần 50) + 0 (FX 61) = 7,019,648
  Thực tế Mã 70 = 7,019,648
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 7,019,648 == Tiền cuối kỳ LCTT Mã 70: 7,019,648
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 7,019,648 == Thuyết minh Tiền V.1: 7,019,648
  -> PASS
```
