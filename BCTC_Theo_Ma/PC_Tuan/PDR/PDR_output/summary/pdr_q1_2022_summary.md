# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q1/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q1 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 625,448,317,469 VND (625.45 tỷ VND).
- **Doanh thu thuần (Mã 10):** **625,448,317,469 VND** (625.45 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-99,330,115,222 VND** (-99.33 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **526,118,202,247 VND** (526.12 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **84.12%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **279,389,740,495 VND** (279.39 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **282,053,514,160 VND** (282.05 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-2,663,773,665 VND** (-2.66 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(994,018,047,513) VND (-994.02 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **21,535,524,703,884 VND** (21,535.52 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **8,388,470,947,612 VND** (8,388.47 tỷ VND), chiếm **38.95%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 349,982,710,349 VND (349.98 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 21,590,348,619 VND (21.59 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **371,573,058,968 VND** (371.57 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,225,032,598,521 VND (12,225.03 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,222,561,846,672 VND (1,222.56 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 3,593,409,583,335 VND (3,593.41 tỷ VND).
- **Tổng nợ vay:** 4,815,971,430,007 VND (4,815.97 tỷ VND).
- **Nợ vay ròng (Net Debt):** **4,444,398,371,039 VND (4,444.40 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.530x**.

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
  16,079,121,295,715 (Mã 100) + 5,456,403,408,169 (Mã 200) = 21,535,524,703,884
  Thực tế Mã 270 = 21,535,524,703,884
  -> PASS

RULE BS_002 (Nguồn vốn):
  13,147,053,756,272 (Mã 300) + 8,388,470,947,612 (Mã 400) = 21,535,524,703,884
  Thực tế Mã 440 = 21,535,524,703,884
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 21,535,524,703,884 == Tổng nguồn vốn (440): 21,535,524,703,884
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,222,561,846,672 (Vay ngắn hạn 320) + 3,593,409,583,335 (Vay dài hạn 338) = 4,815,971,430,007
  -> PASS

RULE IS_001 (Doanh thu thuần):
  625,448,317,469 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 625,448,317,469
  Thực tế Mã 10 = 625,448,317,469
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  625,448,317,469 (Doanh thu thuần 10) - 99,330,115,222 (Giá vốn 11) = 526,118,202,247
  Thực tế Mã 20 = 526,118,202,247
  -> PASS

RULE IS_003 (LNST):
  353,635,993,848 (LNTT 50) - 74,246,253,353 (Thuế 51) - 0 (Thuế hoãn lại 52) = 279,389,740,495
  Thực tế Mã 60 = 279,389,740,495
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  282,053,514,160 (Cổ đông mẹ 61) + -2,663,773,665 (NCI 62) = 279,389,740,495
  Thực tế LNST Mã 60 = 279,389,740,495
  -> PASS

RULE CF_001 (LCTT thuần):
  -994,018,047,513 (HĐKD 20) + -533,811,345,017 (HĐĐT 30) + 1,383,781,846,670 (HĐTC 40) = -144,047,545,860
  Thực tế Mã 50 = -144,047,545,860
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  494,030,256,209 (Đầu kỳ 60) + -144,047,545,860 (LCTT thuần 50) + 0 (FX 61) = 349,982,710,349
  Thực tế Mã 70 = 349,982,710,349
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 349,982,710,349 == Tiền cuối kỳ LCTT Mã 70: 349,982,710,349
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 349,982,710,349 == Thuyết minh Tiền V.1: 349,982,710,349
  -> PASS
```
