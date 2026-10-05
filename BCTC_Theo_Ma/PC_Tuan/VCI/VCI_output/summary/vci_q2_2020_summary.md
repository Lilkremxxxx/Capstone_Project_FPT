# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VCI Q2/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (VCI)  
**Kỳ báo cáo:** Q2 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-02 20:02:45  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 11,262,154,423 VND (11.26 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,808,181,818 VND** (1.81 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **10,612,667,586 VND** (10.61 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **785,919,093,940 VND** (785.92 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **43464.61%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **-116,757,317,477 VND** (-116.76 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **-32,022,442,307 VND** (-32.02 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-27,022,077,137 VND** (-27.02 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **0 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **6,723,779,778,299 VND** (6,723.78 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **3,731,501,944,727 VND** (3,731.50 tỷ VND), chiếm **55.50%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 6,416,196,594,511 VND (6,416.20 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **6,416,196,594,511 VND** (6,416.20 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 36,409,496,000 VND (36.41 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 36,409,496,000 VND (36.41 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(6,379,787,098,511) VND (-6,379.79 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-1.710x**.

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
- **Tổng số quy tắc kiểm định đạt:** **7/7** quy tắc.

```text
RULE BS_001 (Tài sản):
  6,623,086,372,521 (Mã 100) + 100,693,405,778 (Mã 200) = 6,723,779,778,299
  Thực tế Mã 270 = 6,723,779,778,299
  -> PASS

RULE BS_002 (Nguồn vốn):
  2,992,277,833,572 (Mã 300) + 3,731,501,944,727 (Mã 400) = 6,723,779,778,299
  Thực tế Mã 440 = 6,723,779,778,299
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 6,723,779,778,299 == Tổng nguồn vốn (440): 6,723,779,778,299
  -> PASS

RULE DEBT_001 (Nợ vay):
  36,409,496,000 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 36,409,496,000
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  399,735,097,178 (Kết quả HĐ 70) + 519,145,454 (Kết quả khác 80) = 400,254,242,632
  Thực tế Mã 90 = 400,254,242,632
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  400,254,242,632 (LNTT 90) - 76,620,648,331 (Thuế TNDN 100) = 323,633,594,301
  Thực tế Mã 200 = 323,633,594,301
  -> PASS

RULE CF_001 (LCTT thuần):
  0 (HĐKD 20) + 554,376,152,485 (HĐĐT 30) + -40,001,972,458 (HĐTC 40) = 514,374,180,027
  Thực tế Mã 50 = 514,374,180,027
  -> PASS
```
