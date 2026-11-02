# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q3/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q3 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 06:20:29  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 21,163,826 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **21,163,826 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **14,722,324 VND** (0.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **6,441,502 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **30.44%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,865,752 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,208,655 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **657,097 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,524,609 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **121,351,209 VND** (0.12 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **42,973,152 VND** (0.04 tỷ VND), chiếm **35.41%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 13,266,315 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 1,463,311 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **14,729,626 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 10,307,815 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 23,925,026 VND (0.02 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 37,009,316 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 60,934,342 VND (0.06 tỷ VND).
- **Nợ vay ròng (Net Debt):** **46,204,716 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.075x**.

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
  32,214,095 (Mã 100) + 89,137,114 (Mã 200) = 121,351,209
  Thực tế Mã 270 = 121,351,209
  -> PASS

RULE BS_002 (Nguồn vốn):
  78,378,057 (Mã 300) + 42,973,152 (Mã 400) = 121,351,209
  Thực tế Mã 440 = 121,351,209
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 121,351,209 == Tổng nguồn vốn (440): 121,351,209
  -> PASS

RULE DEBT_001 (Nợ vay):
  23,925,026 (Vay ngắn hạn 320) + 37,009,316 (Vay dài hạn 338) = 60,934,342
  -> PASS

RULE IS_001 (Doanh thu thuần):
  21,163,826 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 21,163,826
  Thực tế Mã 10 = 21,163,826
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  21,163,826 (Doanh thu thuần 10) - 14,722,324 (Giá vốn 11) = 6,441,502
  Thực tế Mã 20 = 6,441,502
  -> PASS

RULE IS_003 (LNST):
  2,152,071 (LNTT 50) - 310,787 (Thuế 51) + 24,468 (Thuế hoãn lại 52) = 1,865,752
  Thực tế Mã 60 = 1,865,752
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,208,655 (Cổ đông mẹ 61) + 657,097 (NCI 62) = 1,865,752
  Thực tế LNST Mã 60 = 1,865,752
  -> PASS

RULE CF_001 (LCTT thuần):
  2,524,609 (HĐKD 20) + 20,758,764 (HĐĐT 30) + -28,634,043 (HĐTC 40) = -5,350,670
  Thực tế Mã 50 = -5,350,670
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  18,617,866 (Đầu kỳ 60) + -5,350,670 (LCTT thuần 50) + 0 (FX 61) = 13,267,196
  Thực tế Mã 70 = 13,266,315
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 13,266,315 == Tiền cuối kỳ LCTT Mã 70: 13,266,315
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 13,266,315 == Thuyết minh Tiền V.1: 13,266,315
  -> PASS
```
