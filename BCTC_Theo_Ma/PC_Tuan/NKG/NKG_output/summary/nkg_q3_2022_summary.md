# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q3/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q3 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 14:03:37  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 4,437,556,406,446 VND (4,437.56 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,424,042,022,293 VND** (4,424.04 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **4,583,215,267,445 VND** (4,583.22 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **-159,173,245,152 VND** (-159.17 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **-3.60%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **-418,686,140,385 VND** (-418.69 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **-418,686,140,385 VND** (-418.69 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(1,262,213,494,888) VND (-1,262.21 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **15,860,205,016,561 VND** (15,860.21 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,733,977,083,659 VND** (5,733.98 tỷ VND), chiếm **36.15%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 1,054,089,926,902 VND (1,054.09 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 420,052,122,161 VND (420.05 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,474,142,049,063 VND** (1,474.14 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 8,837,812,973,538 VND (8,837.81 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 5,761,016,801,394 VND (5,761.02 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 46,499,351,598 VND (46.50 tỷ VND).
- **Tổng nợ vay:** 5,807,516,152,992 VND (5,807.52 tỷ VND).
- **Nợ vay ròng (Net Debt):** **4,333,374,103,929 VND (4,333.37 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.756x**.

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
  12,738,165,300,013 (Mã 100) + 3,122,039,716,548 (Mã 200) = 15,860,205,016,561
  Thực tế Mã 270 = 15,860,205,016,561
  -> PASS

RULE BS_002 (Nguồn vốn):
  10,126,227,932,902 (Mã 300) + 5,733,977,083,659 (Mã 400) = 15,860,205,016,561
  Thực tế Mã 440 = 15,860,205,016,561
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 15,860,205,016,561 == Tổng nguồn vốn (440): 15,860,205,016,561
  -> PASS

RULE DEBT_001 (Nợ vay):
  5,761,016,801,394 (Vay ngắn hạn 320) + 46,499,351,598 (Vay dài hạn 338) = 5,807,516,152,992
  -> PASS

RULE IS_001 (Doanh thu thuần):
  4,437,556,406,446 (Doanh thu gộp 01) - 13,514,384,153 (Giảm trừ 02) = 4,424,042,022,293
  Thực tế Mã 10 = 4,424,042,022,293
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  4,424,042,022,293 (Doanh thu thuần 10) - 4,583,215,267,445 (Giá vốn 11) = -159,173,245,152
  Thực tế Mã 20 = -159,173,245,152
  -> PASS

RULE IS_003 (LNST):
  -475,990,807,262 (LNTT 50) - 57,280,353,021 (Thuế 51) - 24,313,856 (Thuế hoãn lại 52) = -533,295,474,139
  Thực tế Mã 60 = -418,686,140,385
  -> FAIL (Lệch: 114,609,333,754 VND)

RULE IS_004 (Cơ cấu LNST Cổ đông):
  -418,686,140,385 (Cổ đông mẹ 61) + 0 (NCI 62) = -418,686,140,385
  Thực tế LNST Mã 60 = -418,686,140,385
  -> PASS

RULE CF_001 (LCTT thuần):
  -1,262,213,494,888 (HĐKD 20) + -164,262,726,375 (HĐĐT 30) + 1,729,251,826,679 (HĐTC 40) = 302,775,605,416
  Thực tế Mã 50 = 302,775,605,416
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  751,445,944,055 (Đầu kỳ 60) + 302,775,605,416 (LCTT thuần 50) + -131,622,569 (FX 61) = 1,054,089,926,902
  Thực tế Mã 70 = 1,054,089,926,902
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 1,054,089,926,902 == Tiền cuối kỳ LCTT Mã 70: 1,054,089,926,902
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 1,054,089,926,902 == Thuyết minh Tiền V.1: 1,054,089,926,902
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
