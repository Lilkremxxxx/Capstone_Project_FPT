# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q1/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q1 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,131,424 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,131,424 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-929,204 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,202,220 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **56.40%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,177,398 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,177,398 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **152,387 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **55,946,806 VND** (0.06 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **43,100,039 VND** (0.04 tỷ VND), chiếm **77.04%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 2,916,158 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 126,098 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **3,042,256 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 273,913 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 2,014,332 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,549,207 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 4,563,539 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **1,521,283 VND (0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.035x**.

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
  12,922,667 (Mã 100) + 43,024,139 (Mã 200) = 55,946,806
  Thực tế Mã 270 = 55,946,806
  -> PASS

RULE BS_002 (Nguồn vốn):
  12,846,767 (Mã 300) + 43,100,039 (Mã 400) = 55,946,806
  Thực tế Mã 440 = 55,946,806
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 55,946,806 == Tổng nguồn vốn (440): 55,946,806
  -> PASS

RULE DEBT_001 (Nợ vay):
  2,014,332 (Vay ngắn hạn 320) + 2,549,207 (Vay dài hạn 338) = 4,563,539
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,131,424 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,131,424
  Thực tế Mã 10 = 2,131,424
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,131,424 (Doanh thu thuần 10) - 929,204 (Giá vốn 11) = 1,202,220
  Thực tế Mã 20 = 1,202,220
  -> PASS

RULE IS_003 (LNST):
  1,475,999 (LNTT 50) - 683,247 (Thuế 51) + 384,646 (Thuế hoãn lại 52) = 1,177,398
  Thực tế Mã 60 = 1,177,398
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,177,398 (Cổ đông mẹ 61) + 0 (NCI 62) = 1,177,398
  Thực tế LNST Mã 60 = 1,177,398
  -> PASS

RULE CF_001 (LCTT thuần):
  152,387 (HĐKD 20) + -115,560 (HĐĐT 30) + -5,349 (HĐTC 40) = 31,478
  Thực tế Mã 50 = 31,478
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  2,884,680 (Đầu kỳ 60) + 31,478 (LCTT thuần 50) + 0 (FX 61) = 2,916,158
  Thực tế Mã 70 = 2,916,158
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 2,916,158 == Tiền cuối kỳ LCTT Mã 70: 2,916,158
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 2,916,158 == Thuyết minh Tiền V.1: 2,916,158
  -> PASS
```
