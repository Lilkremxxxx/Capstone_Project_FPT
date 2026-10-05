# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PVD Q3/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (PVD)  
**Kỳ báo cáo:** Q3 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 06:39:39  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 54,824,302 VND (0.05 tỷ VND).
- **Doanh thu thuần (Mã 10):** **54,824,302 VND** (0.05 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **51,427,084 VND** (0.05 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,397,218 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **6.20%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,628,667 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,674,047 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-45,380 VND** (-0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **16,494,393 VND (0.02 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **908,269,827 VND** (0.91 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **608,252,826 VND** (0.61 tỷ VND), chiếm **66.97%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
giải trình khác:
* Nguyên giá TSCĐ cuối kỳ đã khấu hao hết nhưng vẫn còn sử dụng: 73,423,406,341


---

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 73,178,765 VND (0.07 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 43,337,396 VND (0.04 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **116,516,161 VND** (0.12 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 31,075,203 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 24,866,504 VND (0.02 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 137,704,748 VND (0.14 tỷ VND).
- **Tổng nợ vay:** 162,571,252 VND (0.16 tỷ VND).
- **Nợ vay ròng (Net Debt):** **46,055,091 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.076x**.

---

## 3. `earning_call_summary`: Thông điệp Ban Điều hành & Động lực Tăng trưởng Phân khúc (Chống Bịa đặt)
- **Lưu ý kiểm định:** Báo cáo tài chính định kỳ theo luật chứng khoán là hồ sơ báo cáo số liệu, **không bao gồm bản audio/transcript cuộc họp trực tiếp với Analyst (Analyst Meeting)**.
- **Phân khúc trọng yếu & Động lực tăng trưởng (Trích xuất nguyên văn BCTC):**
giải trình khác:
* Nguyên giá TSCĐ cuối kỳ đã khấu hao hết nhưng vẫn còn sử dụng: 73,423,406,341


---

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
  243,022,708 (Mã 100) + 665,247,119 (Mã 200) = 908,269,827
  Thực tế Mã 270 = 908,269,827
  -> PASS

RULE BS_002 (Nguồn vốn):
  300,017,001 (Mã 300) + 608,252,826 (Mã 400) = 908,269,827
  Thực tế Mã 440 = 908,269,827
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 908,269,827 == Tổng nguồn vốn (440): 908,269,827
  -> PASS

RULE DEBT_001 (Nợ vay):
  24,866,504 (Vay ngắn hạn 320) + 137,704,748 (Vay dài hạn 338) = 162,571,252
  -> PASS

RULE IS_001 (Doanh thu thuần):
  54,824,302 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 54,824,302
  Thực tế Mã 10 = 54,824,302
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  54,824,302 (Doanh thu thuần 10) - 51,427,084 (Giá vốn 11) = 3,397,218
  Thực tế Mã 20 = 3,397,218
  -> PASS

RULE IS_003 (LNST):
  2,323,885 (LNTT 50) - 708,784 (Thuế 51) + 13,566 (Thuế hoãn lại 52) = 1,628,667
  Thực tế Mã 60 = 1,628,667
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,674,047 (Cổ đông mẹ 61) + -45,380 (NCI 62) = 1,628,667
  Thực tế LNST Mã 60 = 1,628,667
  -> PASS

RULE CF_001 (LCTT thuần):
  16,494,393 (HĐKD 20) + -25,382,739 (HĐĐT 30) + 345,998 (HĐTC 40) = -8,542,348
  Thực tế Mã 50 = -8,542,348
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  81,748,666 (Đầu kỳ 60) + -8,542,348 (LCTT thuần 50) + -27,553 (FX 61) = 73,178,765
  Thực tế Mã 70 = 73,178,765
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 73,178,765 == Tiền cuối kỳ LCTT Mã 70: 73,178,765
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 73,178,765 == Thuyết minh Tiền V.1: 73,178,765
  -> PASS
```
