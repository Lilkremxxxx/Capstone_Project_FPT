# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q2/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q2 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 5,113,054,145 VND (5.11 tỷ VND).
- **Doanh thu thuần (Mã 10):** **5,113,054,145 VND** (5.11 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-3,379,780,453 VND** (-3.38 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,733,273,692 VND** (1.73 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **33.90%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **275,710,936,400 VND** (275.71 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **275,710,936,400 VND** (275.71 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(395,061,366,674) VND (-395.06 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **20,632,736,531,488 VND** (20,632.74 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **8,522,182,556,833 VND** (8,522.18 tỷ VND), chiếm **41.30%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 213,742,937,322 VND (213.74 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 15,370,299,200 VND (15.37 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **229,113,236,522 VND** (229.11 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,170,539,704,668 VND (12,170.54 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 2,132,402,278,454 VND (2,132.40 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,756,950,120,106 VND (1,756.95 tỷ VND).
- **Tổng nợ vay:** 3,889,352,398,560 VND (3,889.35 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,660,239,162,038 VND (3,660.24 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.429x**.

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
  16,553,998,920,687 (Mã 100) + 4,078,737,610,801 (Mã 200) = 20,632,736,531,488
  Thực tế Mã 270 = 20,632,736,531,488
  -> PASS

RULE BS_002 (Nguồn vốn):
  12,110,553,974,655 (Mã 300) + 8,522,182,556,833 (Mã 400) = 20,632,736,531,488
  Thực tế Mã 440 = 20,632,736,531,488
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 20,632,736,531,488 == Tổng nguồn vốn (440): 20,632,736,531,488
  -> PASS

RULE DEBT_001 (Nợ vay):
  2,132,402,278,454 (Vay ngắn hạn 320) + 1,756,950,120,106 (Vay dài hạn 338) = 3,889,352,398,560
  -> PASS

RULE IS_001 (Doanh thu thuần):
  5,113,054,145 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 5,113,054,145
  Thực tế Mã 10 = 5,113,054,145
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  5,113,054,145 (Doanh thu thuần 10) - 3,379,780,453 (Giá vốn 11) = 1,733,273,692
  Thực tế Mã 20 = 1,733,273,692
  -> PASS

RULE IS_003 (LNST):
  365,696,087,172 (LNTT 50) - 89,957,780,264 (Thuế 51) - 27,370,508 (Thuế hoãn lại 52) = 275,710,936,400
  Thực tế Mã 60 = 275,710,936,400
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  275,710,936,400 (Cổ đông mẹ 61) + 0 (NCI 62) = 275,710,936,400
  Thực tế LNST Mã 60 = 275,710,936,400
  -> PASS

RULE CF_001 (LCTT thuần):
  -395,061,366,674 (HĐKD 20) + -9,027,380,739 (HĐĐT 30) + 399,561,205,396 (HĐTC 40) = -4,527,542,017
  Thực tế Mã 50 = -4,527,542,017
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  218,270,479,339 (Đầu kỳ 60) + -4,527,542,017 (LCTT thuần 50) + 0 (FX 61) = 213,742,937,322
  Thực tế Mã 70 = 213,742,937,322
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 213,742,937,322 == Tiền cuối kỳ LCTT Mã 70: 213,742,937,322
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 213,742,937,322 == Thuyết minh Tiền V.1: 213,742,937,322
  -> PASS
```
