# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC POW Q3/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (POW)  
**Kỳ báo cáo:** Q3 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 02:37:11  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 4,491,325,816,902 VND (4,491.33 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,491,325,816,902 VND** (4,491.33 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **4,196,124,640,576 VND** (4,196.12 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **295,201,176,326 VND** (295.20 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **6.57%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **221,397,255,761 VND** (221.40 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **221,397,255,761 VND** (221.40 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,839,913,944,368 VND (2,839.91 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **45,949,434,664,316 VND** (45,949.43 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **27,066,039,031,731 VND** (27,066.04 tỷ VND), chiếm **58.90%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 6,668,490,214,143 VND (6,668.49 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 466,997,000,000 VND (467.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **7,135,487,214,143 VND** (7,135.49 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 1,710,176,278,563 VND (1,710.18 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 7,731,370,127,800 VND (7,731.37 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,845,546,006,619 VND (2,845.55 tỷ VND).
- **Tổng nợ vay:** 10,576,916,134,419 VND (10,576.92 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,441,428,920,276 VND (3,441.43 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.127x**.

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
- **Tổng số quy tắc kiểm định đạt:** **10/10** quy tắc.

```text
RULE BS_001 (Tài sản):
  16,059,512,850,408 (Mã 100) + 29,889,921,813,908 (Mã 200) = 45,949,434,664,316
  Thực tế Mã 270 = 45,949,434,664,316
  -> PASS

RULE BS_002 (Nguồn vốn):
  18,883,395,632,585 (Mã 300) + 27,066,039,031,731 (Mã 400) = 45,949,434,664,316
  Thực tế Mã 440 = 45,949,434,664,316
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 45,949,434,664,316 == Tổng nguồn vốn (440): 45,949,434,664,316
  -> PASS

RULE DEBT_001 (Nợ vay):
  7,731,370,127,800 (Vay ngắn hạn 320) + 2,845,546,006,619 (Vay dài hạn 338) = 10,576,916,134,419
  -> PASS

RULE IS_001 (Doanh thu thuần):
  4,491,325,816,902 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 4,491,325,816,902
  Thực tế Mã 10 = 4,491,325,816,902
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  4,491,325,816,902 (Doanh thu thuần 10) - 4,196,124,640,576 (Giá vốn 11) = 295,201,176,326
  Thực tế Mã 20 = 295,201,176,326
  -> PASS

RULE IS_003 (LNST):
  285,353,551,917 (LNTT 50) - 63,956,296,156 (Thuế 51) - 0 (Thuế hoãn lại 52) = 221,397,255,761
  Thực tế Mã 60 = 221,397,255,761
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  221,397,255,761 (Cổ đông mẹ 61) + 0 (NCI 62) = 221,397,255,761
  Thực tế LNST Mã 60 = 221,397,255,761
  -> PASS

RULE CF_001 (LCTT thuần):
  2,839,913,944,368 (HĐKD 20) + 237,865,625,596 (HĐĐT 30) + -836,609,543,880 (HĐTC 40) = 2,241,170,026,084
  Thực tế Mã 50 = 2,241,170,026,084
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 6,668,490,214,143 == Thuyết minh Tiền V.1: 6,668,490,214,143
  -> PASS
```
