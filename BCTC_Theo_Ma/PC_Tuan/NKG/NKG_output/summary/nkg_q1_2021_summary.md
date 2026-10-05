# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q1/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q1 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 12:02:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 4,852,538,198,312 VND (4,852.54 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,852,538,198,312 VND** (4,852.54 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **4,242,450,570,695 VND** (4,242.45 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **610,087,627,617 VND** (610.09 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **12.57%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **318,787,624,220 VND** (318.79 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **318,787,624,220 VND** (318.79 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(39,049,734,915) VND (-39.05 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **10,100,906,288,847 VND** (10,100.91 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **3,499,807,786,851 VND** (3,499.81 tỷ VND), chiếm **34.65%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 737,011,697,576 VND (737.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 387,749,095,014 VND (387.75 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,124,760,792,590 VND** (1,124.76 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 3,500,261,674,250 VND (3,500.26 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 3,081,423,508,118 VND (3,081.42 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 482,405,018,648 VND (482.41 tỷ VND).
- **Tổng nợ vay:** 3,563,828,526,766 VND (3,563.83 tỷ VND).
- **Nợ vay ròng (Net Debt):** **2,439,067,734,176 VND (2,439.07 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.697x**.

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
  6,944,738,420,103 (Mã 100) + 3,156,167,868,744 (Mã 200) = 10,100,906,288,847
  Thực tế Mã 270 = 10,100,906,288,847
  -> PASS

RULE BS_002 (Nguồn vốn):
  6,601,098,501,996 (Mã 300) + 3,499,807,786,851 (Mã 400) = 10,100,906,288,847
  Thực tế Mã 440 = 10,100,906,288,847
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 10,100,906,288,847 == Tổng nguồn vốn (440): 10,100,906,288,847
  -> PASS

RULE DEBT_001 (Nợ vay):
  3,081,423,508,118 (Vay ngắn hạn 320) + 482,405,018,648 (Vay dài hạn 338) = 3,563,828,526,766
  -> PASS

RULE IS_001 (Doanh thu thuần):
  4,852,538,198,312 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 4,852,538,198,312
  Thực tế Mã 10 = 4,852,538,198,312
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  4,852,538,198,312 (Doanh thu thuần 10) - 4,242,450,570,695 (Giá vốn 11) = 610,087,627,617
  Thực tế Mã 20 = 610,087,627,617
  -> PASS

RULE IS_003 (LNST):
  365,837,983,511 (LNTT 50) - 46,212,388,847 (Thuế 51) - 837,970,444 (Thuế hoãn lại 52) = 318,787,624,220
  Thực tế Mã 60 = 318,787,624,220
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  318,787,624,220 (Cổ đông mẹ 61) + 0 (NCI 62) = 318,787,624,220
  Thực tế LNST Mã 60 = 318,787,624,220
  -> PASS

RULE CF_001 (LCTT thuần):
  -39,049,734,915 (HĐKD 20) + -1,434,977,058 (HĐĐT 30) + 558,299,480,548 (HĐTC 40) = 517,814,768,575
  Thực tế Mã 50 = 517,814,768,575
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  219,161,716,845 (Đầu kỳ 60) + 517,814,768,575 (LCTT thuần 50) + 35,212,156 (FX 61) = 737,011,697,576
  Thực tế Mã 70 = 737,011,697,576
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 737,011,697,576 == Tiền cuối kỳ LCTT Mã 70: 737,011,697,576
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 737,011,697,576 == Thuyết minh Tiền V.1: 737,011,697,576
  -> PASS
```
