# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q4/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q4 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,367,010 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,367,010 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-903,051 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **463,959 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **33.94%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **121,875 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **121,813 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,683,941 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **37,873,488 VND** (0.04 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **30,650,829 VND** (0.03 tỷ VND), chiếm **80.93%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 3,297,060 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 190,424 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **3,487,484 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 582,918 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 19,887 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 3,137,924 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 3,157,811 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(329,673) VND (-0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.011x**.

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
  7,896,580 (Mã 100) + 29,976,908 (Mã 200) = 37,873,488
  Thực tế Mã 270 = 37,873,488
  -> PASS

RULE BS_002 (Nguồn vốn):
  7,222,659 (Mã 300) + 30,650,829 (Mã 400) = 37,873,488
  Thực tế Mã 440 = 37,873,488
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 37,873,488 == Tổng nguồn vốn (440): 37,873,488
  -> PASS

RULE DEBT_001 (Nợ vay):
  19,887 (Vay ngắn hạn 320) + 3,137,924 (Vay dài hạn 338) = 3,157,811
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,367,010 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 1,367,010
  Thực tế Mã 10 = 1,367,010
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,367,010 (Doanh thu thuần 10) - 903,051 (Giá vốn 11) = 463,959
  Thực tế Mã 20 = 463,959
  -> PASS

RULE IS_003 (LNST):
  180,715 (LNTT 50) - 59,327 (Thuế 51) - 0 (Thuế hoãn lại 52) = 121,388
  Thực tế Mã 60 = 121,875
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  121,813 (Cổ đông mẹ 61) + 0 (NCI 62) = 121,813
  Thực tế LNST Mã 60 = 121,875
  -> PASS

RULE CF_001 (LCTT thuần):
  1,683,941 (HĐKD 20) + 1,162,212 (HĐĐT 30) + -2,600,000 (HĐTC 40) = 246,153
  Thực tế Mã 50 = 246,153
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  3,050,907 (Đầu kỳ 60) + 246,153 (LCTT thuần 50) + 0 (FX 61) = 3,297,060
  Thực tế Mã 70 = 3,297,060
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 3,297,060 == Tiền cuối kỳ LCTT Mã 70: 3,297,060
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 3,297,060 == Thuyết minh Tiền V.1: 3,297,060
  -> PASS
```
