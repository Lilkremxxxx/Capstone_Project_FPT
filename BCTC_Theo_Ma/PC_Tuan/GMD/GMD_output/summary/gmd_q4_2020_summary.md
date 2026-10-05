# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC GMD Q4/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (GMD)  
**Kỳ báo cáo:** Q4 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 12:43:34  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,605,666,369,829 VND (2,605.67 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,605,666,369,829 VND** (2,605.67 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **1,656,081,835,186 VND** (1,656.08 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **949,584,534,643 VND** (949.58 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **36.44%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **440,475,754,374 VND** (440.48 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **370,931,984,470 VND** (370.93 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **69,543,769,904 VND** (69.54 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **655,364,412,679 VND (655.36 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **9,834,544,207,268 VND** (9,834.54 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **6,594,929,258,004 VND** (6,594.93 tỷ VND), chiếm **67.06%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 427,676,366,191 VND (427.68 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 23,437,445,943 VND (23.44 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **451,113,812,134 VND** (451.11 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 72,966,607,779 VND (72.97 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 762,887,887,093 VND (762.89 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,137,739,109,239 VND (1,137.74 tỷ VND).
- **Tổng nợ vay:** 1,900,626,996,332 VND (1,900.63 tỷ VND).
- **Nợ vay ròng (Net Debt):** **1,449,513,184,198 VND (1,449.51 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.220x**.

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
  1,356,400,253,202 (Mã 100) + 8,478,143,954,066 (Mã 200) = 9,834,544,207,268
  Thực tế Mã 270 = 9,834,544,207,268
  -> PASS

RULE BS_002 (Nguồn vốn):
  3,239,614,949,264 (Mã 300) + 6,594,929,258,004 (Mã 400) = 9,834,544,207,268
  Thực tế Mã 440 = 9,834,544,207,268
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 9,834,544,207,268 == Tổng nguồn vốn (440): 9,834,544,207,268
  -> PASS

RULE DEBT_001 (Nợ vay):
  762,887,887,093 (Vay ngắn hạn 320) + 1,137,739,109,239 (Vay dài hạn 338) = 1,900,626,996,332
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,605,666,369,829 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,605,666,369,829
  Thực tế Mã 10 = 2,605,666,369,829
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,605,666,369,829 (Doanh thu thuần 10) - 1,656,081,835,186 (Giá vốn 11) = 949,584,534,643
  Thực tế Mã 20 = 949,584,534,643
  -> PASS

RULE IS_003 (LNST):
  512,555,779,509 (LNTT 50) - 88,492,988,818 (Thuế 51) + 16,412,963,683 (Thuế hoãn lại 52) = 440,475,754,374
  Thực tế Mã 60 = 440,475,754,374
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  370,931,984,470 (Cổ đông mẹ 61) + 69,543,769,904 (NCI 62) = 440,475,754,374
  Thực tế LNST Mã 60 = 440,475,754,374
  -> PASS

RULE CF_001 (LCTT thuần):
  655,364,412,679 (HĐKD 20) + 73,081,956,314 (HĐĐT 30) + -486,185,411,353 (HĐTC 40) = 242,260,957,640
  Thực tế Mã 50 = 242,260,957,640
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  185,545,788,383 (Đầu kỳ 60) + 242,260,957,640 (LCTT thuần 50) + -130,379,832 (FX 61) = 427,676,366,191
  Thực tế Mã 70 = 427,676,366,191
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 427,676,366,191 == Tiền cuối kỳ LCTT Mã 70: 427,676,366,191
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 427,676,366,191 == Thuyết minh Tiền V.1: 427,676,366,191
  -> PASS
```
