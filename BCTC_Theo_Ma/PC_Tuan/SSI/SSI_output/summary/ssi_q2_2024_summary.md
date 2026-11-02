# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q2/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q2 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 208,421,402,810 VND (208.42 tỷ VND).
- **Doanh thu thuần (Mã 10):** **12,187,824,074 VND** (12.19 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-4,267,680,015,724 VND** (-4,267.68 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **4,279,867,839,798 VND** (4,279.87 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **35115.93%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **778,620,075,840 VND** (778.62 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **147,852,895,857 VND** (147.85 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,134,140,550,348 VND (2,134.14 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **71,107,553,198,713 VND** (71,107.55 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **24,839,741,896,321 VND** (24,839.74 tỷ VND), chiếm **34.93%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 61,542,308,618 VND (61.54 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 61,542,308,618 VND (61.54 tỷ VND).
- **Nợ vay ròng (Net Debt):** **61,542,308,618 VND (61.54 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.002x**.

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
- **Tổng số quy tắc kiểm định đạt:** **5/5** quy tắc.

```text
RULE BS_001 (Tài sản):
  67,557,580,592,301 (Mã 100) + 3,549,972,606,412 (Mã 200) = 71,107,553,198,713
  Thực tế Mã 270 = 71,107,553,198,713
  -> PASS

RULE BS_002 (Nguồn vốn):
  46,267,811,302,392 (Mã 300) + 24,839,741,896,321 (Mã 400) = 71,107,553,198,713
  Thực tế Mã 440 = 71,107,553,198,713
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 71,107,553,198,713 == Tổng nguồn vốn (440): 71,107,553,198,713
  -> PASS

RULE DEBT_001 (Nợ vay):
  61,542,308,618 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 61,542,308,618
  -> PASS

RULE CF_001 (LCTT thuần):
  2,134,140,550,348 (HĐKD 20) + 643,100,024,527 (HĐĐT 30) + -16,750,064,695 (HĐTC 40) = 2,760,490,510,180
  Thực tế Mã 50 = 2,760,490,510,180
  -> PASS
```
