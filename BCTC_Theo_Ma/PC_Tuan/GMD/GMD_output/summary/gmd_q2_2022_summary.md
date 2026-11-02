# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC GMD Q2/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (GMD)  
**Kỳ báo cáo:** Q2 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 11:06:17  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,857,787,983,695 VND (1,857.79 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,857,787,983,695 VND** (1,857.79 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **1,069,665,533,026 VND** (1,069.67 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **788,122,450,669 VND** (788.12 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **42.42%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **653,977,297,606 VND** (653.98 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **562,394,787,381 VND** (562.39 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **91,582,510,225 VND** (91.58 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **533,591,457,944 VND (533.59 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **11,379,934,121,126 VND** (11,379.93 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **7,752,151,021,166 VND** (7,752.15 tỷ VND), chiếm **68.12%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 682,356,270,219 VND (682.36 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 42,517,059,462 VND (42.52 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **724,873,329,681 VND** (724.87 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 87,976,641,417 VND (87.98 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 753,407,612,746 VND (753.41 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,227,405,719,789 VND (1,227.41 tỷ VND).
- **Tổng nợ vay:** 1,980,813,332,535 VND (1,980.81 tỷ VND).
- **Nợ vay ròng (Net Debt):** **1,255,940,002,854 VND (1,255.94 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.162x**.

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
  2,022,988,319,978 (Mã 100) + 9,356,945,801,148 (Mã 200) = 11,379,934,121,126
  Thực tế Mã 270 = 11,379,934,121,126
  -> PASS

RULE BS_002 (Nguồn vốn):
  3,627,783,099,960 (Mã 300) + 7,752,151,021,166 (Mã 400) = 11,379,934,121,126
  Thực tế Mã 440 = 11,379,934,121,126
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 11,379,934,121,126 == Tổng nguồn vốn (440): 11,379,934,121,126
  -> PASS

RULE DEBT_001 (Nợ vay):
  753,407,612,746 (Vay ngắn hạn 320) + 1,227,405,719,789 (Vay dài hạn 338) = 1,980,813,332,535
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,857,787,983,695 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 1,857,787,983,695
  Thực tế Mã 10 = 1,857,787,983,695
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,857,787,983,695 (Doanh thu thuần 10) - 1,069,665,533,026 (Giá vốn 11) = 788,122,450,669
  Thực tế Mã 20 = 788,122,450,669
  -> PASS

RULE IS_003 (LNST):
  720,365,907,656 (LNTT 50) - 67,941,383,697 (Thuế 51) + 1,552,773,647 (Thuế hoãn lại 52) = 653,977,297,606
  Thực tế Mã 60 = 653,977,297,606
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  562,394,787,381 (Cổ đông mẹ 61) + 91,582,510,225 (NCI 62) = 653,977,297,606
  Thực tế LNST Mã 60 = 653,977,297,606
  -> PASS

RULE CF_001 (LCTT thuần):
  533,591,457,944 (HĐKD 20) + -499,205,285,546 (HĐĐT 30) + 11,314,238,263 (HĐTC 40) = 45,700,410,661
  Thực tế Mã 50 = 45,700,410,661
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  637,348,731,809 (Đầu kỳ 60) + 45,700,410,661 (LCTT thuần 50) + -692,872,251 (FX 61) = 682,356,270,219
  Thực tế Mã 70 = 682,356,270,219
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 682,356,270,219 == Tiền cuối kỳ LCTT Mã 70: 682,356,270,219
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 682,356,270,219 == Thuyết minh Tiền V.1: 682,356,270,219
  -> PASS
```
