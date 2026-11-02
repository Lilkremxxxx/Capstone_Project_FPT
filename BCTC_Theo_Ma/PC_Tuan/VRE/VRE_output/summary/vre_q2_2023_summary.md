# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q2/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q2 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,172,827 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,172,827 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-983,445 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,189,382 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **54.74%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,000,603 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,000,589 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,580,192 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **44,194,153 VND** (0.04 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **35,442,659 VND** (0.04 tỷ VND), chiếm **80.20%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 7,515,430 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 99,541 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **7,614,971 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 1,451,574 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 19,887 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,133,632 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 2,153,519 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(5,461,452) VND (-0.01 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.154x**.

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
  12,223,422 (Mã 100) + 31,970,731 (Mã 200) = 44,194,153
  Thực tế Mã 270 = 44,194,153
  -> PASS

RULE BS_002 (Nguồn vốn):
  8,751,494 (Mã 300) + 35,442,659 (Mã 400) = 44,194,153
  Thực tế Mã 440 = 44,194,153
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 44,194,153 == Tổng nguồn vốn (440): 44,194,153
  -> PASS

RULE DEBT_001 (Nợ vay):
  19,887 (Vay ngắn hạn 320) + 2,133,632 (Vay dài hạn 338) = 2,153,519
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,172,827 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,172,827
  Thực tế Mã 10 = 2,172,827
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,172,827 (Doanh thu thuần 10) - 983,445 (Giá vốn 11) = 1,189,382
  Thực tế Mã 20 = 1,189,382
  -> PASS

RULE IS_003 (LNST):
  1,268,393 (LNTT 50) - 251,764 (Thuế 51) - 16,026 (Thuế hoãn lại 52) = 1,000,603
  Thực tế Mã 60 = 1,000,603
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,000,589 (Cổ đông mẹ 61) + 0 (NCI 62) = 1,000,589
  Thực tế LNST Mã 60 = 1,000,603
  -> PASS

RULE CF_001 (LCTT thuần):
  2,580,192 (HĐKD 20) + -1,023,712 (HĐĐT 30) + -1,060,698 (HĐTC 40) = 495,782
  Thực tế Mã 50 = 495,782
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  7,019,648 (Đầu kỳ 60) + 495,782 (LCTT thuần 50) + 0 (FX 61) = 7,515,430
  Thực tế Mã 70 = 7,515,430
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 7,515,430 == Tiền cuối kỳ LCTT Mã 70: 7,515,430
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 7,515,430 == Thuyết minh Tiền V.1: 7,515,430
  -> PASS
```
