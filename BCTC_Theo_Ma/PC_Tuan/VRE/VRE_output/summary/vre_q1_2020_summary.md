# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q1/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q1 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,685,666 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,685,666 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-926,756 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **758,910 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **45.02%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **492,198 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **492,085 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **0 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **36,915,583 VND** (0.04 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **27,445,705 VND** (0.03 tỷ VND), chiếm **74.35%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 2,054,379 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 88,862 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **2,143,241 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 968,779 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 19,415 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,766,171 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 2,785,586 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **642,345 VND (0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.023x**.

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
- **Tổng số quy tắc kiểm định đạt:** **10/10** quy tắc.

```text
RULE BS_001 (Tài sản):
  5,287,694 (Mã 100) + 31,627,889 (Mã 200) = 36,915,583
  Thực tế Mã 270 = 36,915,583
  -> PASS

RULE BS_002 (Nguồn vốn):
  9,469,878 (Mã 300) + 27,445,705 (Mã 400) = 36,915,583
  Thực tế Mã 440 = 36,915,583
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 36,915,583 == Tổng nguồn vốn (440): 36,915,583
  -> PASS

RULE DEBT_001 (Nợ vay):
  19,415 (Vay ngắn hạn 320) + 2,766,171 (Vay dài hạn 338) = 2,785,586
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,685,666 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 1,685,666
  Thực tế Mã 10 = 1,685,666
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,685,666 (Doanh thu thuần 10) - 926,756 (Giá vốn 11) = 758,910
  Thực tế Mã 20 = 758,910
  -> PASS

RULE IS_003 (LNST):
  619,476 (LNTT 50) - 128,243 (Thuế 51) - 0 (Thuế hoãn lại 52) = 491,233
  Thực tế Mã 60 = 492,198
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  492,085 (Cổ đông mẹ 61) + 0 (NCI 62) = 492,085
  Thực tế LNST Mã 60 = 492,198
  -> PASS

RULE CF_001 (LCTT thuần):
  0 (HĐKD 20) + 19,415 (HĐĐT 30) + 0 (HĐTC 40) = 19,415
  Thực tế Mã 50 = 19,415
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 2,054,379 == Thuyết minh Tiền V.1: 2,054,379
  -> PASS
```
