# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q4/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q4 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 14:57:08  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 4,465,986,967,155 VND (4,465.99 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,459,216,992,181 VND** (4,459.22 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **4,185,988,991,032 VND** (4,185.99 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **273,228,001,149 VND** (273.23 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **6.13%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **22,449,600,592 VND** (22.45 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **22,449,600,592 VND** (22.45 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **277,888,303,011 VND (277.89 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **12,235,219,095,865 VND** (12,235.22 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,423,073,956,647 VND** (5,423.07 tỷ VND), chiếm **44.32%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 785,479,050,340 VND (785.48 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 289,613,600,644 VND (289.61 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,075,092,650,984 VND** (1,075.09 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 5,718,699,385,156 VND (5,718.70 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 4,767,655,010,639 VND (4,767.66 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 3,072,616,017 VND (3.07 tỷ VND).
- **Tổng nợ vay:** 4,770,727,626,656 VND (4,770.73 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,695,634,975,672 VND (3,695.63 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.681x**.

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
  9,428,500,663,254 (Mã 100) + 2,806,718,432,611 (Mã 200) = 12,235,219,095,865
  Thực tế Mã 270 = 12,235,219,095,865
  -> PASS

RULE BS_002 (Nguồn vốn):
  6,812,145,139,218 (Mã 300) + 5,423,073,956,647 (Mã 400) = 12,235,219,095,865
  Thực tế Mã 440 = 12,235,219,095,865
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 12,235,219,095,865 == Tổng nguồn vốn (440): 12,235,219,095,865
  -> PASS

RULE DEBT_001 (Nợ vay):
  4,767,655,010,639 (Vay ngắn hạn 320) + 3,072,616,017 (Vay dài hạn 338) = 4,770,727,626,656
  -> PASS

RULE IS_001 (Doanh thu thuần):
  4,465,986,967,155 (Doanh thu gộp 01) - 6,769,974,974 (Giảm trừ 02) = 4,459,216,992,181
  Thực tế Mã 10 = 4,459,216,992,181
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  4,459,216,992,181 (Doanh thu thuần 10) - 4,185,988,991,032 (Giá vốn 11) = 273,228,001,149
  Thực tế Mã 20 = 273,228,001,149
  -> PASS

RULE IS_003 (LNST):
  30,336,939,105 (LNTT 50) - 8,100,722,548 (Thuế 51) + 213,384,035 (Thuế hoãn lại 52) = 22,449,600,592
  Thực tế Mã 60 = 22,449,600,592
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  22,449,600,592 (Cổ đông mẹ 61) + 0 (NCI 62) = 22,449,600,592
  Thực tế LNST Mã 60 = 22,449,600,592
  -> PASS

RULE CF_001 (LCTT thuần):
  277,888,303,011 (HĐKD 20) + -150,708,679,562 (HĐĐT 30) + -346,717,654,892 (HĐTC 40) = -219,538,031,443
  Thực tế Mã 50 = -219,538,031,443
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  1,005,403,528,970 (Đầu kỳ 60) + -219,538,031,443 (LCTT thuần 50) + -386,447,187 (FX 61) = 785,479,050,340
  Thực tế Mã 70 = 785,479,050,340
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 785,479,050,340 == Tiền cuối kỳ LCTT Mã 70: 785,479,050,340
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 785,479,050,340 == Thuyết minh Tiền V.1: 785,479,050,340
  -> PASS
```
