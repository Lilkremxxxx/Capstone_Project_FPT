# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q2/2026
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q2 năm 2026  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 13:42:24  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 4,169,538,457,573 VND (4,169.54 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,150,210,734,697 VND** (4,150.21 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **3,713,135,824,692 VND** (3,713.14 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **437,074,910,005 VND** (437.07 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **10.53%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **102,676,496,196 VND** (102.68 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **104,125,637,749 VND** (104.13 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-1,449,141,553 VND** (-1.45 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,550,585,650,016 VND (1,550.59 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **18,454,451,104,797 VND** (18,454.45 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **7,651,158,879,375 VND** (7,651.16 tỷ VND), chiếm **41.46%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 0 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **0 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 65,095,933,691 VND (65.10 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 900,000,000 VND (0.90 tỷ VND).
- **Tổng nợ vay:** 65,995,933,691 VND (66.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **65,995,933,691 VND (66.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.009x**.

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
- **Tổng số quy tắc kiểm định đạt:** **9/9** quy tắc.

```text
RULE BS_002 (Nguồn vốn):
  10,803,292,225,422 (Mã 300) + 7,651,158,879,375 (Mã 400) = 18,454,451,104,797
  Thực tế Mã 440 = 18,454,451,104,797
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 18,454,451,104,797 == Tổng nguồn vốn (440): 18,454,451,104,797
  -> PASS

RULE DEBT_001 (Nợ vay):
  65,095,933,691 (Vay ngắn hạn 320) + 900,000,000 (Vay dài hạn 338) = 65,995,933,691
  -> PASS

RULE IS_001 (Doanh thu thuần):
  4,169,538,457,573 (Doanh thu gộp 01) - 19,327,722,876 (Giảm trừ 02) = 4,150,210,734,697
  Thực tế Mã 10 = 4,150,210,734,697
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  4,150,210,734,697 (Doanh thu thuần 10) - 3,713,135,824,692 (Giá vốn 11) = 437,074,910,005
  Thực tế Mã 20 = 437,074,910,005
  -> PASS

RULE IS_003 (LNST):
  162,945,281,472 (LNTT 50) - 56,975,401,814 (Thuế 51) - 3,293,383,462 (Thuế hoãn lại 52) = 102,676,496,196
  Thực tế Mã 60 = 102,676,496,196
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  104,125,637,749 (Cổ đông mẹ 61) + -1,449,141,553 (NCI 62) = 102,676,496,196
  Thực tế LNST Mã 60 = 102,676,496,196
  -> PASS

RULE CF_001 (LCTT thuần):
  1,550,585,650,016 (HĐKD 20) + -3,957,869,901,402 (HĐĐT 30) + 1,685,907,710,346 (HĐTC 40) = -721,376,541,040
  Thực tế Mã 50 = -721,376,541,040
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  838,864,110,479 (Đầu kỳ 60) + -721,376,541,040 (LCTT thuần 50) + 6,960,268 (FX 61) = 117,494,529,707
  Thực tế Mã 70 = 117,494,529,707
  -> PASS
```
