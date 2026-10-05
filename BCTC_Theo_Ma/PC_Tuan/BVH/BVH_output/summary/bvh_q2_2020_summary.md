# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC BVH Q2/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (BVH)  
**Kỳ báo cáo:** Q2 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-06 00:42:01  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 9,210,905,954,613 VND (9,210.91 tỷ VND).
- **Doanh thu thuần (Mã 10):** **391,950,803,234 VND** (391.95 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **391,577,536,597 VND** (391.58 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **373,266,637 VND** (0.37 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.10%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **552,923,130,206 VND** (552.92 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **519,268,127,597 VND** (519.27 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **33,655,002,609 VND** (33.66 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **4,741,959,187,581 VND (4,741.96 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **137,875,448,487,374 VND** (137,875.45 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **20,500,104,492,164 VND** (20,500.10 tỷ VND), chiếm **14.87%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 1,896,259,163,748 VND (1,896.26 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 81,829,066,493,515 VND (81,829.07 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **83,725,325,657,263 VND** (83,725.33 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 134,195,898,952 VND (134.20 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 810,094,096,372 VND (810.09 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 235,945,923,808 VND (235.95 tỷ VND).
- **Tổng nợ vay:** 1,046,040,020,180 VND (1,046.04 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(82,679,285,637,083) VND (-82,679.29 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-4.033x**.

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
  95,582,474,273,444 (Mã 100) + 42,292,974,213,930 (Mã 200) = 137,875,448,487,374
  Thực tế Mã 270 = 137,875,448,487,374
  -> PASS

RULE BS_002 (Nguồn vốn):
  117,375,343,995,210 (Mã 300) + 20,500,104,492,164 (Mã 400) = 137,875,448,487,374
  Thực tế Mã 440 = 137,875,448,487,374
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 137,875,448,487,374 == Tổng nguồn vốn (440): 137,875,448,487,374
  -> PASS

RULE DEBT_001 (Nợ vay):
  810,094,096,372 (Vay ngắn hạn 320) + 235,945,923,808 (Vay dài hạn 338) = 1,046,040,020,180
  -> PASS

RULE IS_001 (Doanh thu thuần):
  9,210,905,954,613 (Doanh thu gộp 01) - 8,818,955,151,379 (Giảm trừ 02) = 391,950,803,234
  Thực tế Mã 10 = 391,950,803,234
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  391,950,803,234 (Doanh thu thuần 10) - 391,577,536,597 (Giá vốn 11) = 373,266,637
  Thực tế Mã 20 = 373,266,637
  -> PASS

RULE IS_003 (LNST):
  628,033,256,157 (LNTT 50) - 68,440,349,180 (Thuế 51) - 6,669,776,771 (Thuế hoãn lại 52) = 552,923,130,206
  Thực tế Mã 60 = 552,923,130,206
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  519,268,127,597 (Cổ đông mẹ 61) + 33,655,002,609 (NCI 62) = 552,923,130,206
  Thực tế LNST Mã 60 = 552,923,130,206
  -> PASS

RULE CF_001 (LCTT thuần):
  4,741,959,187,581 (HĐKD 20) + -7,989,496,818,717 (HĐĐT 30) + 400,563,853,362 (HĐTC 40) = -2,846,973,777,774
  Thực tế Mã 50 = -2,846,973,777,774
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  4,742,602,123,821 (Đầu kỳ 60) + -2,846,973,777,774 (LCTT thuần 50) + 630,817,701 (FX 61) = 1,896,259,163,748
  Thực tế Mã 70 = 1,896,259,163,748
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 1,896,259,163,748 == Tiền cuối kỳ LCTT Mã 70: 1,896,259,163,748
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 1,896,259,163,748 == Thuyết minh Tiền V.1: 1,896,259,163,748
  -> PASS
```
