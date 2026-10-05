# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q3/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q3 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 3,332,560 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **3,332,560 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-1,632,491 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,700,069 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **51.01%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,316,685 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,316,671 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **3,631,949 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **6,000,000,000 VND** (6.00 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **6,000,000,000 VND** (6.00 tỷ VND), chiếm **100.00%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 6,766,117 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 2,039,803 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **8,805,920 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 782,114 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 19,887 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,139,190 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 2,159,077 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(6,646,843) VND (-0.01 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.001x**.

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
- **Trạng thái Gate:** ❌ CẢNH BÁO: Vi phạm cân đối kế toán cơ bản
- **Tổng số quy tắc kiểm định đạt:** **10/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  1,000,000,000 (Mã 100) + 5,000,000,000 (Mã 200) = 6,000,000,000
  Thực tế Mã 270 = 6,000,000,000
  -> PASS

RULE BS_002 (Nguồn vốn):
  -2,000,000,000 (Mã 300) + 6,000,000,000 (Mã 400) = 4,000,000,000
  Thực tế Mã 440 = 44,706,330
  -> FAIL (Lệch: 3,955,293,670 VND)

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 6,000,000,000 == Tổng nguồn vốn (440): 44,706,330
  -> FAIL (Lệch: 5,955,293,670 VND)

RULE DEBT_001 (Nợ vay):
  19,887 (Vay ngắn hạn 320) + 2,139,190 (Vay dài hạn 338) = 2,159,077
  -> PASS

RULE IS_001 (Doanh thu thuần):
  3,332,560 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 3,332,560
  Thực tế Mã 10 = 3,332,560
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  3,332,560 (Doanh thu thuần 10) - 1,632,491 (Giá vốn 11) = 1,700,069
  Thực tế Mã 20 = 1,700,069
  -> PASS

RULE IS_003 (LNST):
  1,655,772 (LNTT 50) - 330,143 (Thuế 51) - 8,944 (Thuế hoãn lại 52) = 1,316,685
  Thực tế Mã 60 = 1,316,685
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,316,671 (Cổ đông mẹ 61) + 0 (NCI 62) = 1,316,671
  Thực tế LNST Mã 60 = 1,316,685
  -> PASS

RULE CF_001 (LCTT thuần):
  3,631,949 (HĐKD 20) + -2,819,432 (HĐĐT 30) + -1,066,048 (HĐTC 40) = -253,531
  Thực tế Mã 50 = -253,531
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  7,019,648 (Đầu kỳ 60) + -253,531 (LCTT thuần 50) + 0 (FX 61) = 6,766,117
  Thực tế Mã 70 = 6,766,117
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 6,766,117 == Tiền cuối kỳ LCTT Mã 70: 6,766,117
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 6,766,117 == Thuyết minh Tiền V.1: 6,766,117
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
