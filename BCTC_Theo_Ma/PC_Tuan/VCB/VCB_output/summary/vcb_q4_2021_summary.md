# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VCB Q4/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (VCB)  
**Kỳ báo cáo:** Q4 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-05 00:23:17  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 18,066,704 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **18,066,704 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **7,285,418 VND** (0.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **10,781,286 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **59.67%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **6,456,800 VND** (0.01 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **6,451,239 VND** (0.01 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **5,561 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **0 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **1,414,765,480 VND** (1.41 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **42,428,821 VND** (0.04 tỷ VND), chiếm **3.00%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 0 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **0 VND (0.00 tỷ VND)**.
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
- **Trạng thái Gate:** ✅ HỢP LỆ TOÀN PHẦN (100% Critical Identities Pass)
- **Tổng số quy tắc kiểm định đạt:** **6/6** quy tắc.

```text
RULE BS_002 (Nguồn vốn):
  1,372,336,659 (Mã 300) + 42,428,821 (Mã 400) = 1,414,765,480
  Thực tế Mã 440 = 1,414,765,480
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 1,414,765,480 == Tổng nguồn vốn (440): 1,414,765,480
  -> PASS

RULE IS_001 (Doanh thu thuần):
  18,066,704 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 18,066,704
  Thực tế Mã 10 = 18,066,704
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  18,066,704 (Doanh thu thuần 10) - 7,285,418 (Giá vốn 11) = 10,781,286
  Thực tế Mã 20 = 10,781,286
  -> PASS

RULE IS_003 (LNST):
  8,064,414 (LNTT 50) - 705,693 (Thuế 51) - 901,921 (Thuế hoãn lại 52) = 6,456,800
  Thực tế Mã 60 = 6,456,800
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  6,451,239 (Cổ đông mẹ 61) + 5,561 (NCI 62) = 6,456,800
  Thực tế LNST Mã 60 = 6,456,800
  -> PASS
```
