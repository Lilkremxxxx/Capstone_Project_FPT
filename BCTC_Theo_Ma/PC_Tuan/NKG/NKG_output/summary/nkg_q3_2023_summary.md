# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q3/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q3 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 14:11:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 4,268,428,310,383 VND (4,268.43 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,262,061,665,399 VND** (4,262.06 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **4,057,096,024,272 VND** (4,057.10 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **204,965,641,127 VND** (204.97 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **4.81%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **23,659,490,682 VND** (23.66 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **23,659,490,682 VND** (23.66 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **483,525,101,115 VND (483.53 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **12,163,040,882,520 VND** (12,163.04 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,415,409,296,555 VND** (5,415.41 tỷ VND), chiếm **44.52%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 820,161,782,211 VND (820.16 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 269,413,600,644 VND (269.41 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,089,575,382,855 VND** (1,089.58 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 5,640,254,987,170 VND (5,640.25 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 4,575,328,612,010 VND (4,575.33 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 3,072,616,017 VND (3.07 tỷ VND).
- **Tổng nợ vay:** 4,578,401,228,027 VND (4,578.40 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,488,825,845,172 VND (3,488.83 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.644x**.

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
  9,278,789,436,585 (Mã 100) + 2,884,251,445,935 (Mã 200) = 12,163,040,882,520
  Thực tế Mã 270 = 12,163,040,882,520
  -> PASS

RULE BS_002 (Nguồn vốn):
  6,747,631,585,965 (Mã 300) + 5,415,409,296,555 (Mã 400) = 12,163,040,882,520
  Thực tế Mã 440 = 12,163,040,882,520
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 12,163,040,882,520 == Tổng nguồn vốn (440): 12,163,040,882,520
  -> PASS

RULE DEBT_001 (Nợ vay):
  4,575,328,612,010 (Vay ngắn hạn 320) + 3,072,616,017 (Vay dài hạn 338) = 4,578,401,228,027
  -> PASS

RULE IS_001 (Doanh thu thuần):
  4,268,428,310,383 (Doanh thu gộp 01) - 6,366,644,984 (Giảm trừ 02) = 4,262,061,665,399
  Thực tế Mã 10 = 4,262,061,665,399
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  4,262,061,665,399 (Doanh thu thuần 10) - 4,057,096,024,272 (Giá vốn 11) = 204,965,641,127
  Thực tế Mã 20 = 204,965,641,127
  -> PASS

RULE IS_003 (LNST):
  29,773,418,873 (LNTT 50) - 11,152,333,238 (Thuế 51) + 5,038,405,047 (Thuế hoãn lại 52) = 23,659,490,682
  Thực tế Mã 60 = 23,659,490,682
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  23,659,490,682 (Cổ đông mẹ 61) + 0 (NCI 62) = 23,659,490,682
  Thực tế LNST Mã 60 = 23,659,490,682
  -> PASS

RULE CF_001 (LCTT thuần):
  483,525,101,115 (HĐKD 20) + -129,817,993,106 (HĐĐT 30) + -539,044,053,521 (HĐTC 40) = -185,336,945,512
  Thực tế Mã 50 = -185,336,945,512
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  1,005,403,528,970 (Đầu kỳ 60) + -185,336,945,512 (LCTT thuần 50) + 95,198,753 (FX 61) = 820,161,782,211
  Thực tế Mã 70 = 820,161,782,211
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 820,161,782,211 == Tiền cuối kỳ LCTT Mã 70: 820,161,782,211
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 820,161,782,211 == Thuyết minh Tiền V.1: 820,161,782,211
  -> PASS
```
