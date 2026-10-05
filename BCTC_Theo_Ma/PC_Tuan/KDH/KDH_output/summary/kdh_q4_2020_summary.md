# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC KDH Q4/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (KDH)  
**Kỳ báo cáo:** Q4 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:23  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,310,133,627 VND (1.31 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,291,032,502 VND** (1.29 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-623,176,763 VND** (-0.62 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **667,855,739 VND** (0.67 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **51.73%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **383,099,733 VND** (0.38 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **382,576,223 VND** (0.38 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **523,510 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **165,052,967 VND (0.17 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **13,888,015,067 VND** (13.89 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **8,157,756,674 VND** (8.16 tỷ VND), chiếm **58.74%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 1,826,215,294 VND (1.83 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 9,532,583 VND (0.01 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,835,747,877 VND** (1.84 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 7,338,047,180 VND (7.34 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 786,915,760 VND (0.79 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,058,235,534 VND (1.06 tỷ VND).
- **Tổng nợ vay:** 1,845,151,294 VND (1.85 tỷ VND).
- **Nợ vay ròng (Net Debt):** **9,403,417 VND (0.01 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.001x**.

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
  12,976,226,155 (Mã 100) + 911,788,912 (Mã 200) = 13,888,015,067
  Thực tế Mã 270 = 13,888,015,067
  -> PASS

RULE BS_002 (Nguồn vốn):
  5,731,258,393 (Mã 300) + 8,157,756,674 (Mã 400) = 13,889,015,067
  Thực tế Mã 440 = 13,889,015,067
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 13,888,015,067 == Tổng nguồn vốn (440): 13,889,015,067
  -> FAIL (Lệch: 1,000,000 VND)

RULE DEBT_001 (Nợ vay):
  786,915,760 (Vay ngắn hạn 320) + 1,058,235,534 (Vay dài hạn 338) = 1,845,151,294
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,310,133,627 (Doanh thu gộp 01) - 19,101,125 (Giảm trừ 02) = 1,291,032,502
  Thực tế Mã 10 = 1,291,032,502
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,291,032,502 (Doanh thu thuần 10) - 623,176,763 (Giá vốn 11) = 667,855,739
  Thực tế Mã 20 = 667,855,739
  -> PASS

RULE IS_003 (LNST):
  460,211,064 (LNTT 50) - 89,086,117 (Thuế 51) + 11,974,786 (Thuế hoãn lại 52) = 383,099,733
  Thực tế Mã 60 = 383,099,733
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  382,576,223 (Cổ đông mẹ 61) + 523,510 (NCI 62) = 383,099,733
  Thực tế LNST Mã 60 = 383,099,733
  -> PASS

RULE CF_001 (LCTT thuần):
  165,052,967 (HĐKD 20) + -157,911 (HĐĐT 30) + 486,325,822 (HĐTC 40) = 651,220,878
  Thực tế Mã 50 = 651,220,878
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  1,174,994,416 (Đầu kỳ 60) + 651,220,878 (LCTT thuần 50) + 0 (FX 61) = 1,826,215,294
  Thực tế Mã 70 = 1,826,215,294
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 1,826,215,294 == Tiền cuối kỳ LCTT Mã 70: 1,826,215,294
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 1,826,215,294 == Thuyết minh Tiền V.1: 1,826,215,294
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
