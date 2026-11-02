# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PLX Q4/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (PLX)  
**Kỳ báo cáo:** Q4 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 11:01:46  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 31,303,530,844,633 VND (31,303.53 tỷ VND).
- **Doanh thu thuần (Mã 10):** **31,276,771,675,485 VND** (31,276.77 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **27,560,242,500,530 VND** (27,560.24 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,716,529,174,955 VND** (3,716.53 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **11.88%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **6,805,206,806,282 VND** (6,805.21 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **933,328,903,356 VND** (933.33 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **4,212,083,774,658 VND (4,212.08 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **61,143,211,793,128 VND** (61,143.21 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **24,136,121,948,156 VND** (24,136.12 tỷ VND), chiếm **39.47%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 10,623,961,350,697 VND (10,623.96 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 8,553,715,967,218 VND (8,553.72 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **19,177,677,317,915 VND** (19,177.68 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 9,420,844,435,377 VND (9,420.84 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 14,721,066,779,651 VND (14,721.07 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,316,930,389,148 VND (1,316.93 tỷ VND).
- **Tổng nợ vay:** 16,037,997,168,799 VND (16,038.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(3,139,680,149,116) VND (-3,139.68 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.130x**.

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
- **Trạng thái Gate:** ❌ CẢNH BÁO: Vi phạm cân đối kế toán cơ bản
- **Tổng số quy tắc kiểm định đạt:** **10/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  37,815,910,259,509 (Mã 100) + 23,327,301,533,619 (Mã 200) = 61,143,211,793,128
  Thực tế Mã 270 = 61,143,211,793,128
  -> PASS

RULE BS_002 (Nguồn vốn):
  37,007,089,844,972 (Mã 300) + 24,136,121,948,156 (Mã 400) = 61,143,211,793,128
  Thực tế Mã 440 = 61,143,211,793,128
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 61,143,211,793,128 == Tổng nguồn vốn (440): 61,143,211,793,128
  -> PASS

RULE DEBT_001 (Nợ vay):
  14,721,066,779,651 (Vay ngắn hạn 320) + 1,316,930,389,148 (Vay dài hạn 338) = 16,037,997,168,799
  -> PASS

RULE IS_001 (Doanh thu thuần):
  31,303,530,844,633 (Doanh thu gộp 01) - 26,759,169,148 (Giảm trừ 02) = 31,276,771,675,485
  Thực tế Mã 10 = 31,276,771,675,485
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  31,276,771,675,485 (Doanh thu thuần 10) - 27,560,242,500,530 (Giá vốn 11) = 3,716,529,174,955
  Thực tế Mã 20 = 3,716,529,174,955
  -> PASS

RULE IS_003 (LNST):
  6,545,698,696,857 (LNTT 50) - 39,620,329,214 (Thuế 51) - 237,810,599,331 (Thuế hoãn lại 52) = 6,268,267,768,312
  Thực tế Mã 60 = 6,805,206,806,282
  -> FAIL (Lệch: 536,939,037,970 VND)

RULE IS_004 (Cơ cấu LNST Cổ đông):
  933,328,903,356 (Cổ đông mẹ 61) + 0 (NCI 62) = 933,328,903,356
  Thực tế LNST Mã 60 = 6,805,206,806,282
  -> FAIL (Lệch: 5,871,877,902,926 VND)

RULE CF_001 (LCTT thuần):
  4,212,083,774,658 (HĐKD 20) + -4,443,732,607,418 (HĐĐT 30) + -413,443,912,835 (HĐTC 40) = -645,092,745,595
  Thực tế Mã 50 = -645,092,745,595
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  11,275,206,410,674 (Đầu kỳ 60) + -645,092,745,595 (LCTT thuần 50) + -6,152,314,382 (FX 61) = 10,623,961,350,697
  Thực tế Mã 70 = 10,623,961,350,697
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 10,623,961,350,697 == Tiền cuối kỳ LCTT Mã 70: 10,623,961,350,697
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 10,623,961,350,697 == Thuyết minh Tiền V.1: 10,623,961,350,697
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
