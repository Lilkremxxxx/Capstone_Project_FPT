# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PVD Q1/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (PVD)  
**Kỳ báo cáo:** Q1 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 03:10:30  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 50,624,415 VND (0.05 tỷ VND).
- **Doanh thu thuần (Mã 10):** **50,624,415 VND** (0.05 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **47,534,998 VND** (0.05 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,089,417 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **6.10%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **-3,316,384 VND** (-0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **-2,481,874 VND** (-0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-834,510 VND** (-0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(12,077,602) VND (-0.01 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **903,480,446 VND** (0.90 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **607,624,598 VND** (0.61 tỷ VND), chiếm **67.25%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 42,062,079 VND (0.04 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 60,027,997 VND (0.06 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **102,090,076 VND** (0.10 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 33,171,926 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 33,862,160 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 138,309,001 VND (0.14 tỷ VND).
- **Tổng nợ vay:** 172,171,161 VND (0.17 tỷ VND).
- **Nợ vay ròng (Net Debt):** **70,081,085 VND (0.07 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.115x**.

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
  234,638,847 (Mã 100) + 668,841,599 (Mã 200) = 903,480,446
  Thực tế Mã 270 = 903,480,446
  -> PASS

RULE BS_002 (Nguồn vốn):
  295,855,848 (Mã 300) + 607,624,598 (Mã 400) = 903,480,446
  Thực tế Mã 440 = 903,480,446
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 903,480,446 == Tổng nguồn vốn (440): 903,480,446
  -> PASS

RULE DEBT_001 (Nợ vay):
  33,862,160 (Vay ngắn hạn 320) + 138,309,001 (Vay dài hạn 338) = 172,171,161
  -> PASS

RULE IS_001 (Doanh thu thuần):
  50,624,415 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 50,624,415
  Thực tế Mã 10 = 50,624,415
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  50,624,415 (Doanh thu thuần 10) - 47,534,998 (Giá vốn 11) = 3,089,417
  Thực tế Mã 20 = 3,089,417
  -> PASS

RULE IS_003 (LNST):
  -2,874,493 (LNTT 50) - 383,394 (Thuế 51) - 58,497 (Thuế hoãn lại 52) = -3,316,384
  Thực tế Mã 60 = -3,316,384
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  -2,481,874 (Cổ đông mẹ 61) + -834,510 (NCI 62) = -3,316,384
  Thực tế LNST Mã 60 = -3,316,384
  -> PASS

RULE CF_001 (LCTT thuần):
  -12,077,602 (HĐKD 20) + 6,572,699 (HĐĐT 30) + -2,430,086 (HĐTC 40) = -7,934,989
  Thực tế Mã 50 = -7,934,989
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  49,942,716 (Đầu kỳ 60) + -7,934,989 (LCTT thuần 50) + 54,352 (FX 61) = 42,062,079
  Thực tế Mã 70 = 42,062,079
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 42,062,079 == Tiền cuối kỳ LCTT Mã 70: 42,062,079
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 42,062,079 == Thuyết minh Tiền V.1: 42,062,079
  -> PASS
```
