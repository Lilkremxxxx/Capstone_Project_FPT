# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q2/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q2 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 03:35:58  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 20,134,396 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **20,134,396 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **14,216,646 VND** (0.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **5,917,750 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **29.39%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **945,962 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **502,577 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **443,385 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,514,284 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **157,465,855 VND** (0.16 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **46,206,110 VND** (0.05 tỷ VND), chiếm **29.34%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 18,158,242 VND (0.02 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 3,819,013 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **21,977,255 VND** (0.02 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,602,125 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 29,351,515 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 38,519,825 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 67,871,340 VND (0.07 tỷ VND).
- **Nợ vay ròng (Net Debt):** **45,894,085 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.993x**.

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
  48,982,369 (Mã 100) + 108,483,486 (Mã 200) = 157,465,855
  Thực tế Mã 270 = 157,465,855
  -> PASS

RULE BS_002 (Nguồn vốn):
  111,259,745 (Mã 300) + 46,206,110 (Mã 400) = 157,465,855
  Thực tế Mã 440 = 157,465,855
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 157,465,855 == Tổng nguồn vốn (440): 157,465,855
  -> PASS

RULE DEBT_001 (Nợ vay):
  29,351,515 (Vay ngắn hạn 320) + 38,519,825 (Vay dài hạn 338) = 67,871,340
  -> PASS

RULE IS_001 (Doanh thu thuần):
  20,134,396 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 20,134,396
  Thực tế Mã 10 = 20,134,396
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  20,134,396 (Doanh thu thuần 10) - 14,216,646 (Giá vốn 11) = 5,917,750
  Thực tế Mã 20 = 5,917,750
  -> PASS

RULE IS_003 (LNST):
  1,168,760 (LNTT 50) - 239,401 (Thuế 51) + 16,603 (Thuế hoãn lại 52) = 945,962
  Thực tế Mã 60 = 945,962
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  502,577 (Cổ đông mẹ 61) + 443,385 (NCI 62) = 945,962
  Thực tế LNST Mã 60 = 945,962
  -> PASS

RULE CF_001 (LCTT thuần):
  2,514,284 (HĐKD 20) + -3,179,688 (HĐĐT 30) + 8,701,580 (HĐTC 40) = 8,036,176
  Thực tế Mã 50 = 8,036,176
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  10,124,515 (Đầu kỳ 60) + 8,036,176 (LCTT thuần 50) + -2,449 (FX 61) = 18,158,242
  Thực tế Mã 70 = 18,158,242
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 18,158,242 == Tiền cuối kỳ LCTT Mã 70: 18,158,242
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 18,158,242 == Thuyết minh Tiền V.1: 18,158,242
  -> PASS
```
