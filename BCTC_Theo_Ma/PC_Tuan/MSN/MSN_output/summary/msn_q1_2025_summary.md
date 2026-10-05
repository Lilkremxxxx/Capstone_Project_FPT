# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q1/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q1 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 01:35:21  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 0 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **0 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **12,679,595 VND** (0.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,367,366 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.00%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **983,040 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **393,500 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **589,540 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(75,907) VND (-0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **143,152,163 VND** (0.14 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **43,328,435 VND** (0.04 tỷ VND), chiếm **30.27%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 12,769,105 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 404,193 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **13,173,298 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 9,798,127 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 24,205,929 VND (0.02 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 37,107,493 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 61,313,422 VND (0.06 tỷ VND).
- **Nợ vay ròng (Net Debt):** **48,140,124 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.111x**.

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
RULE BS_001 (Tài sản):
  48,551,323 (Mã 100) + 94,600,840 (Mã 200) = 143,152,163
  Thực tế Mã 270 = 143,152,163
  -> PASS

RULE BS_002 (Nguồn vốn):
  99,823,728 (Mã 300) + 43,328,435 (Mã 400) = 143,152,163
  Thực tế Mã 440 = 143,152,163
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 143,152,163 == Tổng nguồn vốn (440): 143,152,163
  -> PASS

RULE DEBT_001 (Nợ vay):
  24,205,929 (Vay ngắn hạn 320) + 37,107,493 (Vay dài hạn 338) = 61,313,422
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  393,500 (Cổ đông mẹ 61) + 589,540 (NCI 62) = 983,040
  Thực tế LNST Mã 60 = 983,040
  -> PASS

RULE CF_001 (LCTT thuần):
  -75,907 (HĐKD 20) + -3,107,860 (HĐĐT 30) + -2,666,541 (HĐTC 40) = -5,850,308
  Thực tế Mã 50 = -5,850,308
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  18,617,866 (Đầu kỳ 60) + -5,850,308 (LCTT thuần 50) + 1,547 (FX 61) = 12,769,105
  Thực tế Mã 70 = 12,769,105
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 12,769,105 == Tiền cuối kỳ LCTT Mã 70: 12,769,105
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 12,769,105 == Thuyết minh Tiền V.1: 12,769,105
  -> PASS
```
