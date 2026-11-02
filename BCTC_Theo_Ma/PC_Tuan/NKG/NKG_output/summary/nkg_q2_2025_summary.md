# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q2/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q2 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 13:36:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 3,827,079,691,427 VND (3,827.08 tỷ VND).
- **Doanh thu thuần (Mã 10):** **3,808,494,902,169 VND** (3,808.49 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **3,538,475,724,825 VND** (3,538.48 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **270,019,177,344 VND** (270.02 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **7.09%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **91,593,970,066 VND** (91.59 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **91,593,970,066 VND** (91.59 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **402,338,331,317 VND (402.34 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **16,479,389,196,761 VND** (16,479.39 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **7,580,619,689,494 VND** (7,580.62 tỷ VND), chiếm **46.00%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 5,468,042,930,320 VND (5,468.04 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,388,814,472,794 VND (1,388.81 tỷ VND).
- **Tổng nợ vay:** 6,856,857,403,114 VND (6,856.86 tỷ VND).
- **Nợ vay ròng (Net Debt):** **6,856,857,403,114 VND (6,856.86 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.905x**.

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
RULE BS_002 (Nguồn vốn):
  8,898,769,507,267 (Mã 300) + 7,580,619,689,494 (Mã 400) = 16,479,389,196,761
  Thực tế Mã 440 = 16,479,389,196,761
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 16,479,389,196,761 == Tổng nguồn vốn (440): 16,479,389,196,761
  -> PASS

RULE DEBT_001 (Nợ vay):
  5,468,042,930,320 (Vay ngắn hạn 320) + 1,388,814,472,794 (Vay dài hạn 338) = 6,856,857,403,114
  -> PASS

RULE IS_001 (Doanh thu thuần):
  3,827,079,691,427 (Doanh thu gộp 01) - 18,584,789,258 (Giảm trừ 02) = 3,808,494,902,169
  Thực tế Mã 10 = 3,808,494,902,169
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  3,808,494,902,169 (Doanh thu thuần 10) - 3,538,475,724,825 (Giá vốn 11) = 270,019,177,344
  Thực tế Mã 20 = 270,019,177,344
  -> PASS

RULE IS_003 (LNST):
  112,278,440,321 (LNTT 50) - 21,272,251,441 (Thuế 51) + 587,781,186 (Thuế hoãn lại 52) = 91,593,970,066
  Thực tế Mã 60 = 91,593,970,066
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  91,593,970,066 (Cổ đông mẹ 61) + 0 (NCI 62) = 91,593,970,066
  Thực tế LNST Mã 60 = 91,593,970,066
  -> PASS

RULE CF_001 (LCTT thuần):
  402,338,331,317 (HĐKD 20) + -2,387,547,106,782 (HĐĐT 30) + 2,115,784,169,601 (HĐTC 40) = 130,575,394,136
  Thực tế Mã 50 = 130,575,394,136
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  391,783,760,846 (Đầu kỳ 60) + 130,575,394,136 (LCTT thuần 50) + 193,995,597 (FX 61) = 522,553,150,579
  Thực tế Mã 70 = 522,553,150,579
  -> PASS
```
