# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q3/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q3 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 05:57:54  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 21,486,895 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **21,486,895 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **15,066,285 VND** (0.02 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **6,420,610 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **29.88%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,301,013 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **701,071 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **599,942 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **5,092,282 VND (0.01 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **154,291,445 VND** (0.15 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **41,180,303 VND** (0.04 tỷ VND), chiếm **26.69%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 13,225,024 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 3,107,611 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **16,332,635 VND** (0.02 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,858,904 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 29,466,890 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 36,272,353 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 65,739,243 VND (0.07 tỷ VND).
- **Nợ vay ròng (Net Debt):** **49,406,608 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.200x**.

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
  43,529,968 (Mã 100) + 110,761,477 (Mã 200) = 154,291,445
  Thực tế Mã 270 = 154,291,445
  -> PASS

RULE BS_002 (Nguồn vốn):
  113,111,142 (Mã 300) + 41,180,303 (Mã 400) = 154,291,445
  Thực tế Mã 440 = 154,291,445
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 154,291,445 == Tổng nguồn vốn (440): 154,291,445
  -> PASS

RULE DEBT_001 (Nợ vay):
  29,466,890 (Vay ngắn hạn 320) + 36,272,353 (Vay dài hạn 338) = 65,739,243
  -> PASS

RULE IS_001 (Doanh thu thuần):
  21,486,895 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 21,486,895
  Thực tế Mã 10 = 21,486,895
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  21,486,895 (Doanh thu thuần 10) - 15,066,285 (Giá vốn 11) = 6,420,610
  Thực tế Mã 20 = 6,420,610
  -> PASS

RULE IS_003 (LNST):
  1,565,750 (LNTT 50) - 371,275 (Thuế 51) + 106,538 (Thuế hoãn lại 52) = 1,301,013
  Thực tế Mã 60 = 1,301,013
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  701,071 (Cổ đông mẹ 61) + 599,942 (NCI 62) = 1,301,013
  Thực tế LNST Mã 60 = 1,301,013
  -> PASS

RULE CF_001 (LCTT thuần):
  5,092,282 (HĐKD 20) + -8,300,991 (HĐĐT 30) + 6,309,665 (HĐTC 40) = 3,100,956
  Thực tế Mã 50 = 3,100,956
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  10,124,515 (Đầu kỳ 60) + 3,100,956 (LCTT thuần 50) + 92,120 (FX 61) = 13,317,591
  Thực tế Mã 70 = 13,225,024
  -> FAIL (Lệch: 92,567 VND)

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 13,225,024 == Tiền cuối kỳ LCTT Mã 70: 13,225,024
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 13,225,024 == Thuyết minh Tiền V.1: 13,225,024
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
