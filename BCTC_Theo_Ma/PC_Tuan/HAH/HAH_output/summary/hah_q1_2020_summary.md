# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC HAH Q1/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (HAH)  
**Kỳ báo cáo:** Q1 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 16:15:19  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 279,682,554,642 VND (279.68 tỷ VND).
- **Doanh thu thuần (Mã 10):** **279,682,554,642 VND** (279.68 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **225,876,018,665 VND** (225.88 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **53,806,535,977 VND** (53.81 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **19.24%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **31,199,348,985 VND** (31.20 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **29,736,861,887 VND** (29.74 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **1,462,487,098 VND** (1.46 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **52,961,023,224 VND (52.96 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **1,944,072,069,536 VND** (1,944.07 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **1,285,881,575,865 VND** (1,285.88 tỷ VND), chiếm **66.14%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 304,281,972,395 VND (304.28 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 60,060,012,228 VND (60.06 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **364,341,984,623 VND** (364.34 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 48,779,496,830 VND (48.78 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 87,095,137,374 VND (87.10 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 348,551,399,758 VND (348.55 tỷ VND).
- **Tổng nợ vay:** 435,646,537,132 VND (435.65 tỷ VND).
- **Nợ vay ròng (Net Debt):** **71,304,552,509 VND (71.30 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.055x**.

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
  730,559,211,388 (Mã 100) + 1,213,512,858,148 (Mã 200) = 1,944,072,069,536
  Thực tế Mã 270 = 1,944,072,069,536
  -> PASS

RULE BS_002 (Nguồn vốn):
  658,190,493,671 (Mã 300) + 1,285,881,575,865 (Mã 400) = 1,944,072,069,536
  Thực tế Mã 440 = 1,944,072,069,536
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 1,944,072,069,536 == Tổng nguồn vốn (440): 1,944,072,069,536
  -> PASS

RULE DEBT_001 (Nợ vay):
  87,095,137,374 (Vay ngắn hạn 320) + 348,551,399,758 (Vay dài hạn 338) = 435,646,537,132
  -> PASS

RULE IS_001 (Doanh thu thuần):
  279,682,554,642 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 279,682,554,642
  Thực tế Mã 10 = 279,682,554,642
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  279,682,554,642 (Doanh thu thuần 10) - 225,876,018,665 (Giá vốn 11) = 53,806,535,977
  Thực tế Mã 20 = 53,806,535,977
  -> PASS

RULE IS_003 (LNST):
  36,012,520,678 (LNTT 50) - 4,813,171,693 (Thuế 51) - 0 (Thuế hoãn lại 52) = 31,199,348,985
  Thực tế Mã 60 = 31,199,348,985
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  29,736,861,887 (Cổ đông mẹ 61) + 1,462,487,098 (NCI 62) = 31,199,348,985
  Thực tế LNST Mã 60 = 31,199,348,985
  -> PASS

RULE CF_001 (LCTT thuần):
  52,961,023,224 (HĐKD 20) + -105,058,430,785 (HĐĐT 30) + 112,779,880,886 (HĐTC 40) = 60,682,473,325
  Thực tế Mã 50 = 60,682,473,325
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  243,326,890,100 (Đầu kỳ 60) + 60,682,473,325 (LCTT thuần 50) + 272,608,970 (FX 61) = 304,281,972,395
  Thực tế Mã 70 = 304,281,972,395
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 304,281,972,395 == Tiền cuối kỳ LCTT Mã 70: 304,281,972,395
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 304,281,972,395 == Thuyết minh Tiền V.1: 304,281,972,395
  -> PASS
```
