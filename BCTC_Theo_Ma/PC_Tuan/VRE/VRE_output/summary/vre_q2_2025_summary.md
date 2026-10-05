# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q2/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q2 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,142,630 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,142,630 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-960,319 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,182,311 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **55.18%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,233,261 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,233,261 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(1,076,603) VND (-0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **58,241,716 VND** (0.06 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **44,458,743 VND** (0.04 tỷ VND), chiếm **76.33%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 5,235,253 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 127,528 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **5,362,781 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 299,001 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 4,445,140 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 171,637 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 4,616,777 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(746,004) VND (-0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.017x**.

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
- **Tổng số quy tắc kiểm định đạt:** **11/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  14,764,329 (Mã 100) + 43,477,387 (Mã 200) = 58,241,716
  Thực tế Mã 270 = 58,241,716
  -> PASS

RULE BS_002 (Nguồn vốn):
  13,782,973 (Mã 300) + 44,458,743 (Mã 400) = 58,241,716
  Thực tế Mã 440 = 58,241,716
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 58,241,716 == Tổng nguồn vốn (440): 58,241,716
  -> PASS

RULE DEBT_001 (Nợ vay):
  4,445,140 (Vay ngắn hạn 320) + 171,637 (Vay dài hạn 338) = 4,616,777
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,142,630 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,142,630
  Thực tế Mã 10 = 2,142,630
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,142,630 (Doanh thu thuần 10) - 960,319 (Giá vốn 11) = 1,182,311
  Thực tế Mã 20 = 1,182,311
  -> PASS

RULE IS_003 (LNST):
  1,545,018 (LNTT 50) - 327,052 (Thuế 51) + 15,295 (Thuế hoãn lại 52) = 1,233,261
  Thực tế Mã 60 = 1,233,261
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,233,261 (Cổ đông mẹ 61) + 0 (NCI 62) = 1,233,261
  Thực tế LNST Mã 60 = 1,233,261
  -> PASS

RULE CF_001 (LCTT thuần):
  -1,076,603 (HĐKD 20) + 268,047 (HĐĐT 30) + -11,233 (HĐTC 40) = -819,789
  Thực tế Mã 50 = -819,789
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  2,884,680 (Đầu kỳ 60) + -819,789 (LCTT thuần 50) + 0 (FX 61) = 2,064,891
  Thực tế Mã 70 = 5,235,253
  -> FAIL (Lệch: 3,170,362 VND)

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 5,235,253 == Tiền cuối kỳ LCTT Mã 70: 5,235,253
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 5,235,253 == Thuyết minh Tiền V.1: 5,235,253
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
