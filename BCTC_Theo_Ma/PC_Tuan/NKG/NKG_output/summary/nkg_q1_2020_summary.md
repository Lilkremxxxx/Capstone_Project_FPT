# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q1/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q1 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 11:55:50  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,451,562,107,811 VND (2,451.56 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,451,562,107,811 VND** (2,451.56 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **2,239,550,898,773 VND** (2,239.55 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **212,011,209,038 VND** (212.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **8.65%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **41,491,986,301 VND** (41.49 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **41,491,986,301 VND** (41.49 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(872,979,348,761) VND (-872.98 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **7,958,491,890,339 VND** (7,958.49 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **3,058,306,165,819 VND** (3,058.31 tỷ VND), chiếm **38.43%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 40,518,926,223 VND (40.52 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 362,101,857,701 VND (362.10 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **402,620,783,924 VND** (402.62 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 2,756,081,273,061 VND (2,756.08 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 2,895,029,979,938 VND (2,895.03 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 702,989,289,824 VND (702.99 tỷ VND).
- **Tổng nợ vay:** 3,598,019,269,762 VND (3,598.02 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,195,398,485,838 VND (3,195.40 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.045x**.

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
  4,443,396,533,529 (Mã 100) + 3,515,095,356,810 (Mã 200) = 7,958,491,890,339
  Thực tế Mã 270 = 7,958,491,890,339
  -> PASS

RULE BS_002 (Nguồn vốn):
  4,900,185,724,520 (Mã 300) + 3,058,306,165,819 (Mã 400) = 7,958,491,890,339
  Thực tế Mã 440 = 7,958,491,890,339
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 7,958,491,890,339 == Tổng nguồn vốn (440): 7,958,491,890,339
  -> PASS

RULE DEBT_001 (Nợ vay):
  2,895,029,979,938 (Vay ngắn hạn 320) + 702,989,289,824 (Vay dài hạn 338) = 3,598,019,269,762
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,451,562,107,811 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,451,562,107,811
  Thực tế Mã 10 = 2,451,562,107,811
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,451,562,107,811 (Doanh thu thuần 10) - 2,239,550,898,773 (Giá vốn 11) = 212,011,209,038
  Thực tế Mã 20 = 212,011,209,038
  -> PASS

RULE IS_003 (LNST):
  47,270,299,731 (LNTT 50) - 6,561,338,628 (Thuế 51) + 783,025,198 (Thuế hoãn lại 52) = 41,491,986,301
  Thực tế Mã 60 = 41,491,986,301
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  41,491,986,301 (Cổ đông mẹ 61) + 0 (NCI 62) = 41,491,986,301
  Thực tế LNST Mã 60 = 41,491,986,301
  -> PASS

RULE CF_001 (LCTT thuần):
  -872,979,348,761 (HĐKD 20) + 349,114,026,141 (HĐĐT 30) + 488,337,781,247 (HĐTC 40) = -35,527,541,373
  Thực tế Mã 50 = -35,527,541,373
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  76,042,177,746 (Đầu kỳ 60) + -35,527,541,373 (LCTT thuần 50) + 4,289,850 (FX 61) = 40,518,926,223
  Thực tế Mã 70 = 40,518,926,223
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 40,518,926,223 == Tiền cuối kỳ LCTT Mã 70: 40,518,926,223
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 40,518,926,223 == Thuyết minh Tiền V.1: 40,518,926,223
  -> PASS
```
