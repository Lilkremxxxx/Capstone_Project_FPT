# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q1/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q1 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 192,274,233,970 VND (192.27 tỷ VND).
- **Doanh thu thuần (Mã 10):** **192,274,233,970 VND** (192.27 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-20,374,104,018 VND** (-20.37 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **171,900,129,952 VND** (171.90 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **89.40%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **29,638,945,592 VND** (29.64 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **29,638,945,592 VND** (29.64 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **931,401,851,966 VND (931.40 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **21,758,850,402,469 VND** (21,758.85 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **8,247,716,620,433 VND** (8,247.72 tỷ VND), chiếm **37.91%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 218,270,479,339 VND (218.27 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 15,370,299,200 VND (15.37 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **233,640,778,539 VND** (233.64 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,131,632,973,454 VND (12,131.63 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 6,868,998,568,845 VND (6,869.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,129,621,601,311 VND (1,129.62 tỷ VND).
- **Tổng nợ vay:** 7,998,620,170,156 VND (7,998.62 tỷ VND).
- **Nợ vay ròng (Net Debt):** **7,764,979,391,617 VND (7,764.98 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.941x**.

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
  17,045,329,224,514 (Mã 100) + 4,713,521,177,955 (Mã 200) = 21,758,850,402,469
  Thực tế Mã 270 = 21,758,850,402,469
  -> PASS

RULE BS_002 (Nguồn vốn):
  13,511,133,782,036 (Mã 300) + 8,247,716,620,433 (Mã 400) = 21,758,850,402,469
  Thực tế Mã 440 = 21,758,850,402,469
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 21,758,850,402,469 == Tổng nguồn vốn (440): 21,758,850,402,469
  -> PASS

RULE DEBT_001 (Nợ vay):
  6,868,998,568,845 (Vay ngắn hạn 320) + 1,129,621,601,311 (Vay dài hạn 338) = 7,998,620,170,156
  -> PASS

RULE IS_001 (Doanh thu thuần):
  192,274,233,970 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 192,274,233,970
  Thực tế Mã 10 = 192,274,233,970
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  192,274,233,970 (Doanh thu thuần 10) - 20,374,104,018 (Giá vốn 11) = 171,900,129,952
  Thực tế Mã 20 = 171,900,129,952
  -> PASS

RULE IS_003 (LNST):
  31,007,517,230 (LNTT 50) - 8,568,571,638 (Thuế 51) + 7,200,000,000 (Thuế hoãn lại 52) = 29,638,945,592
  Thực tế Mã 60 = 29,638,945,592
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  29,638,945,592 (Cổ đông mẹ 61) + 0 (NCI 62) = 29,638,945,592
  Thực tế LNST Mã 60 = 29,638,945,592
  -> PASS

RULE CF_001 (LCTT thuần):
  931,401,851,966 (HĐKD 20) + -8,520,632,555 (HĐĐT 30) + -966,373,200,614 (HĐTC 40) = -43,491,981,203
  Thực tế Mã 50 = -43,491,981,203
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  261,762,460,542 (Đầu kỳ 60) + -43,491,981,203 (LCTT thuần 50) + 0 (FX 61) = 218,270,479,339
  Thực tế Mã 70 = 218,270,479,339
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 218,270,479,339 == Tiền cuối kỳ LCTT Mã 70: 218,270,479,339
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 218,270,479,339 == Thuyết minh Tiền V.1: 218,270,479,339
  -> PASS
```
