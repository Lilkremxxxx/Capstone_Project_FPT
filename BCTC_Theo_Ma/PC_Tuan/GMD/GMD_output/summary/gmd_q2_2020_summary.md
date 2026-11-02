# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC GMD Q2/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (GMD)  
**Kỳ báo cáo:** Q2 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 10:42:14  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,415,932,445,329 VND (1,415.93 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,415,932,445,329 VND** (1,415.93 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **832,942,120,869 VND** (832.94 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **582,990,324,460 VND** (582.99 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **41.17%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **304,288,723,077 VND** (304.29 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **260,304,133,535 VND** (260.30 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **43,984,589,542 VND** (43.98 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **233,246,684,018 VND (233.25 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **10,030,616,058,493 VND** (10,030.62 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **6,739,155,068,133 VND** (6,739.16 tỷ VND), chiếm **67.19%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 246,887,172,106 VND (246.89 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 38,401,530,277 VND (38.40 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **285,288,702,383 VND** (285.29 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 110,913,344,935 VND (110.91 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 715,311,184,812 VND (715.31 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,264,812,831,954 VND (1,264.81 tỷ VND).
- **Tổng nợ vay:** 1,980,124,016,766 VND (1,980.12 tỷ VND).
- **Nợ vay ròng (Net Debt):** **1,694,835,314,383 VND (1,694.84 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.251x**.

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
  1,373,382,694,316 (Mã 100) + 8,657,233,364,177 (Mã 200) = 10,030,616,058,493
  Thực tế Mã 270 = 10,030,616,058,493
  -> PASS

RULE BS_002 (Nguồn vốn):
  3,291,460,990,360 (Mã 300) + 6,739,155,068,133 (Mã 400) = 10,030,616,058,493
  Thực tế Mã 440 = 10,030,616,058,493
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 10,030,616,058,493 == Tổng nguồn vốn (440): 10,030,616,058,493
  -> PASS

RULE DEBT_001 (Nợ vay):
  715,311,184,812 (Vay ngắn hạn 320) + 1,264,812,831,954 (Vay dài hạn 338) = 1,980,124,016,766
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,415,932,445,329 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 1,415,932,445,329
  Thực tế Mã 10 = 1,415,932,445,329
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,415,932,445,329 (Doanh thu thuần 10) - 832,942,120,869 (Giá vốn 11) = 582,990,324,460
  Thực tế Mã 20 = 582,990,324,460
  -> PASS

RULE IS_003 (LNST):
  348,419,490,323 (LNTT 50) - 50,018,164,431 (Thuế 51) + 5,887,397,185 (Thuế hoãn lại 52) = 304,288,723,077
  Thực tế Mã 60 = 304,288,723,077
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  260,304,133,535 (Cổ đông mẹ 61) + 43,984,589,542 (NCI 62) = 304,288,723,077
  Thực tế LNST Mã 60 = 304,288,723,077
  -> PASS

RULE CF_001 (LCTT thuần):
  233,246,684,018 (HĐKD 20) + -52,545,719,995 (HĐĐT 30) + -119,218,447,888 (HĐTC 40) = 61,482,516,135
  Thực tế Mã 50 = 61,482,516,136
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  185,545,788,383 (Đầu kỳ 60) + 61,482,516,136 (LCTT thuần 50) + -141,132,413 (FX 61) = 246,887,172,106
  Thực tế Mã 70 = 246,887,172,106
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 246,887,172,106 == Tiền cuối kỳ LCTT Mã 70: 246,887,172,106
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 246,887,172,106 == Thuyết minh Tiền V.1: 246,887,172,106
  -> PASS
```
