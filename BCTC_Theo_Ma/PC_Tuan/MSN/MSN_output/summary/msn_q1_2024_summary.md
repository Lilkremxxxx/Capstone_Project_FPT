# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q1/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q1 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 01:51:39  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 18,854,898 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **18,854,898 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **13,600,060 VND** (0.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **5,254,838 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **27.87%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **478,851 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **104,356 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **374,495 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **0 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **146,522,417 VND** (0.15 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **38,833,493 VND** (0.04 tỷ VND), chiếm **26.50%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 8,492,733 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 5,329,176 VND (0.01 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **13,821,909 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,766,285 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 28,205,405 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 41,447,608 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 69,653,013 VND (0.07 tỷ VND).
- **Nợ vay ròng (Net Debt):** **55,831,104 VND (0.06 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.438x**.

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
  42,629,110 (Mã 100) + 103,893,307 (Mã 200) = 146,522,417
  Thực tế Mã 270 = 146,522,417
  -> PASS

RULE BS_002 (Nguồn vốn):
  107,688,924 (Mã 300) + 38,833,493 (Mã 400) = 146,522,417
  Thực tế Mã 440 = 146,522,417
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 146,522,417 == Tổng nguồn vốn (440): 146,522,417
  -> PASS

RULE DEBT_001 (Nợ vay):
  28,205,405 (Vay ngắn hạn 320) + 41,447,608 (Vay dài hạn 338) = 69,653,013
  -> PASS

RULE IS_001 (Doanh thu thuần):
  18,854,898 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 18,854,898
  Thực tế Mã 10 = 18,854,898
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  18,854,898 (Doanh thu thuần 10) - 13,600,060 (Giá vốn 11) = 5,254,838
  Thực tế Mã 20 = 5,254,838
  -> PASS

RULE IS_003 (LNST):
  633,663 (LNTT 50) - 294,738 (Thuế 51) + 139,926 (Thuế hoãn lại 52) = 478,851
  Thực tế Mã 60 = 478,851
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  104,356 (Cổ đông mẹ 61) + 374,495 (NCI 62) = 478,851
  Thực tế LNST Mã 60 = 478,851
  -> PASS

RULE CF_001 (LCTT thuần):
  0 (HĐKD 20) + 0 (HĐĐT 30) + -56,044 (HĐTC 40) = -56,044
  Thực tế Mã 50 = -56,044
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  10,124,515 (Đầu kỳ 60) + -56,044 (LCTT thuần 50) + -4,813 (FX 61) = 10,063,658
  Thực tế Mã 70 = 8,492,733
  -> FAIL (Lệch: 1,570,925 VND)

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 8,492,733 == Tiền cuối kỳ LCTT Mã 70: 8,492,733
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 8,492,733 == Thuyết minh Tiền V.1: 8,492,733
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
