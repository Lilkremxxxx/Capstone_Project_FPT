# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MWG Q4/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (MWG)  
**Kỳ báo cáo:** Q4 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 13:05:09  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 0 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **0 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **0 VND** (0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **0 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.00%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,563,313,129,235 VND** (1,563.31 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,562,485,583,796 VND** (1,562.49 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **827,545,439 VND** (0.83 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **20,674,283,549 VND (20.67 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **62,983,196,653,787 VND** (62,983.20 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **0 VND** (0.00 tỷ VND), chiếm **0.00%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 0 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 13,434,708,637,069 VND (13,434.71 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **13,434,708,637,069 VND** (13,434.71 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 29,180,338,446,472 VND (29,180.34 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 0 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(13,434,708,637,069) VND (-13,434.71 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.000x**.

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
- **Tổng số quy tắc kiểm định đạt:** **6/6** quy tắc.

```text
RULE BS_001 (Tài sản):
  51,976,153,923,199 (Mã 100) + 11,007,042,730,588 (Mã 200) = 62,983,196,653,787
  Thực tế Mã 270 = 62,983,196,653,787
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 62,983,196,653,787 == Tổng nguồn vốn (440): 62,983,196,653,787
  -> PASS

RULE IS_003 (LNST):
  2,049,913,129,681 (LNTT 50) - 520,012,449,565 (Thuế 51) + 33,412,449,119 (Thuế hoãn lại 52) = 1,563,313,129,235
  Thực tế Mã 60 = 1,563,313,129,235
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,562,485,583,796 (Cổ đông mẹ 61) + 827,545,439 (NCI 62) = 1,563,313,129,235
  Thực tế LNST Mã 60 = 1,563,313,129,235
  -> PASS

RULE CF_001 (LCTT thuần):
  20,674,283,549 (HĐKD 20) + -10,302,235,754,425 (HĐĐT 30) + 7,877,490,879,150 (HĐTC 40) = -2,404,070,591,726
  Thực tế Mã 50 = -2,404,070,591,726
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  7,347,857,397,925 (Đầu kỳ 60) + -2,404,070,591,726 (LCTT thuần 50) + 146,653,994 (FX 61) = 4,943,933,460,193
  Thực tế Mã 70 = 4,943,933,460,193
  -> PASS
```
