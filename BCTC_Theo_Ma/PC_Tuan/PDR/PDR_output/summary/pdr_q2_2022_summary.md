# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q2/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q2 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 853,376,979,457 VND (853.38 tỷ VND).
- **Doanh thu thuần (Mã 10):** **853,376,979,457 VND** (853.38 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-95,225,567,040 VND** (-95.23 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **758,151,412,417 VND** (758.15 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **88.84%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **408,534,155,208 VND** (408.53 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **412,586,517,564 VND** (412.59 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-4,052,362,356 VND** (-4.05 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **396,728,214,677 VND (396.73 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **23,518,317,312,612 VND** (23,518.32 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **8,796,865,102,820 VND** (8,796.87 tỷ VND), chiếm **37.40%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 599,076,439,532 VND (599.08 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 21,590,348,619 VND (21.59 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **620,666,788,151 VND** (620.67 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 13,106,516,317,809 VND (13,106.52 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,497,115,578,365 VND (1,497.12 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 3,344,680,208,335 VND (3,344.68 tỷ VND).
- **Tổng nợ vay:** 4,841,795,786,700 VND (4,841.80 tỷ VND).
- **Nợ vay ròng (Net Debt):** **4,221,128,998,549 VND (4,221.13 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.480x**.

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
  19,287,450,586,917 (Mã 100) + 4,230,866,725,695 (Mã 200) = 23,518,317,312,612
  Thực tế Mã 270 = 23,518,317,312,612
  -> PASS

RULE BS_002 (Nguồn vốn):
  14,721,452,209,792 (Mã 300) + 8,796,865,102,820 (Mã 400) = 23,518,317,312,612
  Thực tế Mã 440 = 23,518,317,312,612
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 23,518,317,312,612 == Tổng nguồn vốn (440): 23,518,317,312,612
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,497,115,578,365 (Vay ngắn hạn 320) + 3,344,680,208,335 (Vay dài hạn 338) = 4,841,795,786,700
  -> PASS

RULE IS_001 (Doanh thu thuần):
  853,376,979,457 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 853,376,979,457
  Thực tế Mã 10 = 853,376,979,457
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  853,376,979,457 (Doanh thu thuần 10) - 95,225,567,040 (Giá vốn 11) = 758,151,412,417
  Thực tế Mã 20 = 758,151,412,417
  -> PASS

RULE IS_003 (LNST):
  515,759,087,561 (LNTT 50) - 107,224,932,353 (Thuế 51) - 0 (Thuế hoãn lại 52) = 408,534,155,208
  Thực tế Mã 60 = 408,534,155,208
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  412,586,517,564 (Cổ đông mẹ 61) + -4,052,362,356 (NCI 62) = 408,534,155,208
  Thực tế LNST Mã 60 = 408,534,155,208
  -> PASS

RULE CF_001 (LCTT thuần):
  396,728,214,677 (HĐKD 20) + -153,039,717,190 (HĐĐT 30) + 5,405,231,696 (HĐTC 40) = 249,093,729,183
  Thực tế Mã 50 = 249,093,729,183
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  349,982,710,349 (Đầu kỳ 60) + 249,093,729,183 (LCTT thuần 50) + 0 (FX 61) = 599,076,439,532
  Thực tế Mã 70 = 599,076,439,532
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 599,076,439,532 == Tiền cuối kỳ LCTT Mã 70: 599,076,439,532
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 599,076,439,532 == Thuyết minh Tiền V.1: 599,076,439,532
  -> PASS
```
