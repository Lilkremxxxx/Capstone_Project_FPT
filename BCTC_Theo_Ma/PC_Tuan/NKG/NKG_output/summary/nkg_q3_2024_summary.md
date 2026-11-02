# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q3/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q3 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 14:19:07  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 5,208,824,762,566 VND (5,208.82 tỷ VND).
- **Doanh thu thuần (Mã 10):** **5,188,268,639,822 VND** (5,188.27 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **4,736,614,937,487 VND** (4,736.61 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **451,653,702,335 VND** (451.65 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **8.71%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **64,848,415,611 VND** (64.85 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **64,848,415,611 VND** (64.85 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(739,167,942,567) VND (-739.17 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **13,782,079,718,867 VND** (13,782.08 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,852,970,461,755 VND** (5,852.97 tỷ VND), chiếm **42.47%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 0 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **0 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 6,044,364,503,552 VND (6,044.36 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 6,044,364,503,552 VND (6,044.36 tỷ VND).
- **Nợ vay ròng (Net Debt):** **6,044,364,503,552 VND (6,044.36 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.033x**.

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
- **Tổng số quy tắc kiểm định đạt:** **9/9** quy tắc.

```text
RULE BS_002 (Nguồn vốn):
  7,929,109,257,112 (Mã 300) + 5,852,970,461,755 (Mã 400) = 13,782,079,718,867
  Thực tế Mã 440 = 13,782,079,718,867
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 13,782,079,718,867 == Tổng nguồn vốn (440): 13,782,079,718,867
  -> PASS

RULE DEBT_001 (Nợ vay):
  6,044,364,503,552 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 6,044,364,503,552
  -> PASS

RULE IS_001 (Doanh thu thuần):
  5,208,824,762,566 (Doanh thu gộp 01) - 20,556,122,744 (Giảm trừ 02) = 5,188,268,639,822
  Thực tế Mã 10 = 5,188,268,639,822
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  5,188,268,639,822 (Doanh thu thuần 10) - 4,736,614,937,487 (Giá vốn 11) = 451,653,702,335
  Thực tế Mã 20 = 451,653,702,335
  -> PASS

RULE IS_003 (LNST):
  82,150,202,974 (LNTT 50) - 17,798,988,932 (Thuế 51) + 497,201,569 (Thuế hoãn lại 52) = 64,848,415,611
  Thực tế Mã 60 = 64,848,415,611
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  64,848,415,611 (Cổ đông mẹ 61) + 0 (NCI 62) = 64,848,415,611
  Thực tế LNST Mã 60 = 64,848,415,611
  -> PASS

RULE CF_001 (LCTT thuần):
  -739,167,942,567 (HĐKD 20) + -796,862,186,412 (HĐĐT 30) + 1,290,686,781,221 (HĐTC 40) = -245,343,347,758
  Thực tế Mã 50 = -245,343,347,758
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  785,479,050,340 (Đầu kỳ 60) + -245,343,347,758 (LCTT thuần 50) + -167,637,462 (FX 61) = 539,968,065,120
  Thực tế Mã 70 = 539,968,065,120
  -> PASS
```
