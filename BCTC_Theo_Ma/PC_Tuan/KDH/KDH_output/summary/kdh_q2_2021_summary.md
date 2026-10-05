# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC KDH Q2/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (KDH)  
**Kỳ báo cáo:** Q2 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:23  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,111,993,639 VND (1.11 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,111,993,639 VND** (1.11 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-685,703,473 VND** (-0.69 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **426,290,166 VND** (0.43 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **38.34%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **265,074,178 VND** (0.27 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **265,096,968 VND** (0.27 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-22,790 VND** (-0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(841,302,527) VND (-0.84 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **14,024,068,399 VND** (14.02 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **8,675,596,765 VND** (8.68 tỷ VND), chiếm **61.86%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 1,848,868,294 VND (1.85 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,848,868,294 VND** (1.85 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 7,341,338,003 VND (7.34 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,119,273,433 VND (1.12 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,470,692,693 VND (1.47 tỷ VND).
- **Tổng nợ vay:** 2,589,966,126 VND (2.59 tỷ VND).
- **Nợ vay ròng (Net Debt):** **741,097,832 VND (0.74 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.085x**.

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
  13,090,132,802 (Mã 100) + 933,935,597 (Mã 200) = 14,024,068,399
  Thực tế Mã 270 = 14,024,068,399
  -> PASS

RULE BS_002 (Nguồn vốn):
  5,348,471,634 (Mã 300) + 8,675,596,765 (Mã 400) = 14,024,068,399
  Thực tế Mã 440 = 14,024,068,399
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 14,024,068,399 == Tổng nguồn vốn (440): 14,024,068,399
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,119,273,433 (Vay ngắn hạn 320) + 1,470,692,693 (Vay dài hạn 338) = 2,589,966,126
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,111,993,639 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 1,111,993,639
  Thực tế Mã 10 = 1,111,993,639
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,111,993,639 (Doanh thu thuần 10) - 685,703,473 (Giá vốn 11) = 426,290,166
  Thực tế Mã 20 = 426,290,166
  -> PASS

RULE IS_003 (LNST):
  337,272,858 (LNTT 50) - 76,077,162 (Thuế 51) + 3,878,482 (Thuế hoãn lại 52) = 265,074,178
  Thực tế Mã 60 = 265,074,178
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  265,096,968 (Cổ đông mẹ 61) + -22,790 (NCI 62) = 265,074,178
  Thực tế LNST Mã 60 = 265,074,178
  -> PASS

RULE CF_001 (LCTT thuần):
  -841,302,527 (HĐKD 20) + -16,391,888 (HĐĐT 30) + 870,814,832 (HĐTC 40) = 13,120,417
  Thực tế Mã 50 = 13,120,417
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  1,835,747,877 (Đầu kỳ 60) + 13,120,417 (LCTT thuần 50) + 0 (FX 61) = 1,848,868,294
  Thực tế Mã 70 = 1,848,868,294
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 1,848,868,294 == Tiền cuối kỳ LCTT Mã 70: 1,848,868,294
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 1,848,868,294 == Thuyết minh Tiền V.1: 1,848,868,294
  -> PASS
```
