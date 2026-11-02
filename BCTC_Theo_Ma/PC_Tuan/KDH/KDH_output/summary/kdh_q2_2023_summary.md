# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC KDH Q2/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (KDH)  
**Kỳ báo cáo:** Q2 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:23  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,014,984,865 VND (1.01 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,007,608,725 VND** (1.01 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-159,347,642 VND** (-0.16 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **848,261,083 VND** (0.85 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **84.19%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **457,054,240 VND** (0.46 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **447,191,619 VND** (0.45 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **9,862,621 VND** (0.01 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(848,428,904) VND (-0.85 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **22,969,820,967 VND** (22.97 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **13,465,883,697 VND** (13.47 tỷ VND), chiếm **58.62%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 2,021,685,169 VND (2.02 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 3,815,000 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **2,025,500,169 VND** (2.03 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,952,891,216 VND (12.95 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 460,602,000 VND (0.46 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 5,342,527,614 VND (5.34 tỷ VND).
- **Tổng nợ vay:** 5,803,129,614 VND (5.80 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,777,629,445 VND (3.78 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.281x**.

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
  9,503,937,270 (Mã 300) + 13,465,883,697 (Mã 400) = 22,969,820,967
  Thực tế Mã 440 = 22,969,820,967
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 22,969,820,967 == Tổng nguồn vốn (440): 22,969,820,967
  -> PASS

RULE DEBT_001 (Nợ vay):
  460,602,000 (Vay ngắn hạn 320) + 5,342,527,614 (Vay dài hạn 338) = 5,803,129,614
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,014,984,865 (Doanh thu gộp 01) - 7,376,140 (Giảm trừ 02) = 1,007,608,725
  Thực tế Mã 10 = 1,007,608,725
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,007,608,725 (Doanh thu thuần 10) - 159,347,642 (Giá vốn 11) = 848,261,083
  Thực tế Mã 20 = 848,261,083
  -> PASS

RULE IS_003 (LNST):
  699,956,791 (LNTT 50) - 709,836,725 (Thuế 51) + 466,934,174 (Thuế hoãn lại 52) = 457,054,240
  Thực tế Mã 60 = 457,054,240
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  447,191,619 (Cổ đông mẹ 61) + 9,862,621 (NCI 62) = 457,054,240
  Thực tế LNST Mã 60 = 457,054,240
  -> PASS

RULE CF_001 (LCTT thuần):
  -848,428,904 (HĐKD 20) + 1,082,282,364 (HĐĐT 30) + -964,994,914 (HĐTC 40) = -731,141,454
  Thực tế Mã 50 = -731,141,454
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 2,021,685,169 == Thuyết minh Tiền V.1: 2,021,685,169
  -> PASS
```
