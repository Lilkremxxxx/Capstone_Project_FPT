# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC HAH Q4/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (HAH)  
**Kỳ báo cáo:** Q4 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 16:57:15  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,191,667,202,379 VND (1,191.67 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,191,667,202,379 VND** (1,191.67 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **952,285,475,767 VND** (952.29 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **239,381,726,612 VND** (239.38 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **20.09%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **146,597,749,796 VND** (146.60 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **138,296,287,136 VND** (138.30 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **8,301,462,660 VND** (8.30 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **276,893,705,171 VND (276.89 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **2,094,551,278,545 VND** (2,094.55 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **1,335,796,613,176 VND** (1,335.80 tỷ VND), chiếm **63.77%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 221,024,298,549 VND (221.02 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 79,993,231,056 VND (79.99 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **301,017,529,605 VND** (301.02 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 45,700,049,216 VND (45.70 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 111,326,082,508 VND (111.33 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 348,392,350,155 VND (348.39 tỷ VND).
- **Tổng nợ vay:** 459,718,432,663 VND (459.72 tỷ VND).
- **Nợ vay ròng (Net Debt):** **158,700,903,058 VND (158.70 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.119x**.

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
  694,951,524,534 (Mã 100) + 1,399,599,754,011 (Mã 200) = 2,094,551,278,545
  Thực tế Mã 270 = 2,094,551,278,545
  -> PASS

RULE BS_002 (Nguồn vốn):
  758,754,665,369 (Mã 300) + 1,335,796,613,176 (Mã 400) = 2,094,551,278,545
  Thực tế Mã 440 = 2,094,551,278,545
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 2,094,551,278,545 == Tổng nguồn vốn (440): 2,094,551,278,545
  -> PASS

RULE DEBT_001 (Nợ vay):
  111,326,082,508 (Vay ngắn hạn 320) + 348,392,350,155 (Vay dài hạn 338) = 459,718,432,663
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,191,667,202,379 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 1,191,667,202,379
  Thực tế Mã 10 = 1,191,667,202,379
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,191,667,202,379 (Doanh thu thuần 10) - 952,285,475,767 (Giá vốn 11) = 239,381,726,612
  Thực tế Mã 20 = 239,381,726,612
  -> PASS

RULE IS_003 (LNST):
  170,159,494,702 (LNTT 50) - 23,561,744,906 (Thuế 51) - 0 (Thuế hoãn lại 52) = 146,597,749,796
  Thực tế Mã 60 = 146,597,749,796
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  138,296,287,136 (Cổ đông mẹ 61) + 8,301,462,660 (NCI 62) = 146,597,749,796
  Thực tế LNST Mã 60 = 146,597,749,796
  -> PASS

RULE CF_001 (LCTT thuần):
  276,893,705,171 (HĐKD 20) + -383,447,373,080 (HĐĐT 30) + 84,502,369,199 (HĐTC 40) = -22,051,298,710
  Thực tế Mã 50 = -22,051,298,710
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  243,326,890,100 (Đầu kỳ 60) + -22,051,298,710 (LCTT thuần 50) + -251,292,841 (FX 61) = 221,024,298,549
  Thực tế Mã 70 = 221,024,298,549
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 221,024,298,549 == Tiền cuối kỳ LCTT Mã 70: 221,024,298,549
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 221,024,298,549 == Thuyết minh Tiền V.1: 221,024,298,549
  -> PASS
```
