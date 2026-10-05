# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q4/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q4 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 14,634,556,042 VND (14.63 tỷ VND).
- **Doanh thu thuần (Mã 10):** **14,634,556,042 VND** (14.63 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-28,625,743,434 VND** (-28.63 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **-13,991,187,392 VND** (-13.99 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **-95.60%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **-229,481,815,815 VND** (-229.48 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **-266,857,334,655 VND** (-266.86 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **37,375,518,840 VND** (37.38 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **490,192,337,271 VND (490.19 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **22,845,290,599,481 VND** (22,845.29 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **9,269,544,337,123 VND** (9,269.54 tỷ VND), chiếm **40.58%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 261,762,460,542 VND (261.76 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 9,370,299,200 VND (9.37 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **271,132,759,742 VND** (271.13 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,131,479,447,130 VND (12,131.48 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 5,796,465,047,119 VND (5,796.47 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 782,059,100,000 VND (782.06 tỷ VND).
- **Tổng nợ vay:** 6,578,524,147,119 VND (6,578.52 tỷ VND).
- **Nợ vay ròng (Net Debt):** **6,307,391,387,377 VND (6,307.39 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.680x**.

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
- **Tổng số quy tắc kiểm định đạt:** **11/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  18,218,441,715,864 (Mã 100) + 4,626,848,883,617 (Mã 200) = 22,845,290,599,481
  Thực tế Mã 270 = 22,845,290,599,481
  -> PASS

RULE BS_002 (Nguồn vốn):
  13,575,746,262,358 (Mã 300) + 9,269,544,337,123 (Mã 400) = 22,845,290,599,481
  Thực tế Mã 440 = 22,845,290,599,481
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 22,845,290,599,481 == Tổng nguồn vốn (440): 22,845,290,599,481
  -> PASS

RULE DEBT_001 (Nợ vay):
  5,796,465,047,119 (Vay ngắn hạn 320) + 782,059,100,000 (Vay dài hạn 338) = 6,578,524,147,119
  -> PASS

RULE IS_001 (Doanh thu thuần):
  14,634,556,042 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 14,634,556,042
  Thực tế Mã 10 = 14,634,556,042
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  14,634,556,042 (Doanh thu thuần 10) - 28,625,743,434 (Giá vốn 11) = -13,991,187,392
  Thực tế Mã 20 = -13,991,187,392
  -> PASS

RULE IS_003 (LNST):
  -296,577,226,810 (LNTT 50) - 64,779,030,097 (Thuế 51) - 2,316,380,898 (Thuế hoãn lại 52) = -363,672,637,805
  Thực tế Mã 60 = -229,481,815,815
  -> FAIL (Lệch: 134,190,821,990 VND)

RULE IS_004 (Cơ cấu LNST Cổ đông):
  -266,857,334,655 (Cổ đông mẹ 61) + 37,375,518,840 (NCI 62) = -229,481,815,815
  Thực tế LNST Mã 60 = -229,481,815,815
  -> PASS

RULE CF_001 (LCTT thuần):
  490,192,337,271 (HĐKD 20) + 546,584,984,710 (HĐĐT 30) + -825,739,318,201 (HĐTC 40) = 211,038,003,780
  Thực tế Mã 50 = 211,038,003,780
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  50,724,456,762 (Đầu kỳ 60) + 211,038,003,780 (LCTT thuần 50) + 0 (FX 61) = 261,762,460,542
  Thực tế Mã 70 = 261,762,460,542
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 261,762,460,542 == Tiền cuối kỳ LCTT Mã 70: 261,762,460,542
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 261,762,460,542 == Thuyết minh Tiền V.1: 261,762,460,542
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
