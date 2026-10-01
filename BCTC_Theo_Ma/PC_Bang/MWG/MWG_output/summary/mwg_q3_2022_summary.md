# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MWG Q3/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (MWG)  
**Kỳ báo cáo:** Q3 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 13:05:09  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 0 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **32,011,979,847,627 VND** (32,011.98 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-24,619,955,468,038 VND** (-24,619.96 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **7,392,024,379,589 VND** (7,392.02 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **23.09%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **906,779,169,373 VND** (906.78 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **906,245,995,691 VND** (906.25 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **533,173,682 VND** (0.53 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **815,864,112,433 VND (815.86 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **61,281,996,808,126 VND** (61,282.00 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **0 VND** (0.00 tỷ VND), chiếm **0.00%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 50,183,400,888,124 VND (50,183.40 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 8,846,233,086,123 VND (8,846.23 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **59,029,633,974,247 VND** (59,029.63 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 28,687,856,655,795 VND (28,687.86 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 0 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(59,029,633,974,247) VND (-59,029.63 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.000x**.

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
- **Tổng số quy tắc kiểm định đạt:** **6/8** quy tắc.

```text
RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 61,281,996,808,126 == Tổng nguồn vốn (440): 61,281,996,808,126
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  32,011,979,847,627 (Doanh thu thuần 10) - 24,619,955,468,038 (Giá vốn 11) = 7,392,024,379,589
  Thực tế Mã 20 = 7,392,024,379,589
  -> PASS

RULE IS_003 (LNST):
  1,417,840,145,809 (LNTT 50) - 496,121,675,738 (Thuế 51) - 14,939,300,698 (Thuế hoãn lại 52) = 906,779,169,373
  Thực tế Mã 60 = 906,779,169,373
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  906,245,995,691 (Cổ đông mẹ 61) + 533,173,682 (NCI 62) = 906,779,169,373
  Thực tế LNST Mã 60 = 906,779,169,373
  -> PASS

RULE CF_001 (LCTT thuần):
  815,864,112,433 (HĐKD 20) + 3,296,314,889,908 (HĐĐT 30) + -2,368,499,770,592 (HĐTC 40) = 1,743,679,231,749
  Thực tế Mã 50 = 2,922,783,552,996
  -> FAIL (Lệch: 1,179,104,321,247 VND)

RULE CF_002 (Tiền cuối kỳ):
  4,142,015,762,555 (Đầu kỳ 60) + 2,922,783,552,996 (LCTT thuần 50) + 443,529,314 (FX 61) = 7,065,242,844,865
  Thực tế Mã 70 = 7,065,242,844,865
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 50,183,400,888,124 == Tiền cuối kỳ LCTT Mã 70: 7,065,242,844,865
  -> FAIL (Lệch: 43,118,158,043,259 VND)

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 50,183,400,888,124 == Thuyết minh Tiền V.1: 50,183,400,888,124
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
