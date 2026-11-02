# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q3/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q3 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,077,717 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,077,717 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-988,433 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,089,284 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **52.43%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **906,400 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **906,400 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(236,609) VND (-0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **53,174,894 VND** (0.05 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **40,837,310 VND** (0.04 tỷ VND), chiếm **76.80%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 3,426,879 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 1,458,104 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **4,884,983 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 251,211 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 2,489,930 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,532,235 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 4,022,165 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(862,818) VND (-0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.021x**.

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
  12,589,361 (Mã 100) + 40,585,533 (Mã 200) = 53,174,894
  Thực tế Mã 270 = 53,174,894
  -> PASS

RULE BS_002 (Nguồn vốn):
  12,337,584 (Mã 300) + 40,837,310 (Mã 400) = 53,174,894
  Thực tế Mã 440 = 53,174,894
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 53,174,894 == Tổng nguồn vốn (440): 53,174,894
  -> PASS

RULE DEBT_001 (Nợ vay):
  2,489,930 (Vay ngắn hạn 320) + 1,532,235 (Vay dài hạn 338) = 4,022,165
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,077,717 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,077,717
  Thực tế Mã 10 = 2,077,717
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,077,717 (Doanh thu thuần 10) - 988,433 (Giá vốn 11) = 1,089,284
  Thực tế Mã 20 = 1,089,284
  -> PASS

RULE IS_003 (LNST):
  1,118,746 (LNTT 50) - 239,107 (Thuế 51) + 26,761 (Thuế hoãn lại 52) = 906,400
  Thực tế Mã 60 = 906,400
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  906,400 (Cổ đông mẹ 61) + 0 (NCI 62) = 906,400
  Thực tế LNST Mã 60 = 906,400
  -> PASS

RULE CF_001 (LCTT thuần):
  -236,609 (HĐKD 20) + -421,675 (HĐĐT 30) + -16,386 (HĐTC 40) = -674,670
  Thực tế Mã 50 = -674,670
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  4,101,549 (Đầu kỳ 60) + -674,670 (LCTT thuần 50) + 0 (FX 61) = 3,426,879
  Thực tế Mã 70 = 3,426,879
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 3,426,879 == Tiền cuối kỳ LCTT Mã 70: 3,426,879
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 3,426,879 == Thuyết minh Tiền V.1: 3,426,879
  -> PASS
```
