# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PVD Q4/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (PVD)  
**Kỳ báo cáo:** Q4 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 09:16:56  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 373,672,487 VND (0.37 tỷ VND).
- **Doanh thu thuần (Mã 10):** **373,599,586 VND** (0.37 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **303,040,204 VND** (0.30 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **70,559,382 VND** (0.07 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **18.89%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **28,074,925 VND** (0.03 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **28,070,143 VND** (0.03 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **4,782 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **41,707,698 VND (0.04 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **935,192,973 VND** (0.94 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **635,711,153 VND** (0.64 tỷ VND), chiếm **67.98%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 87,254,694 VND (0.09 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 30,503,638 VND (0.03 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **117,758,332 VND** (0.12 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 48,154,417 VND (0.05 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 20,090,244 VND (0.02 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 100,645,129 VND (0.10 tỷ VND).
- **Tổng nợ vay:** 120,735,373 VND (0.12 tỷ VND).
- **Nợ vay ròng (Net Debt):** **2,977,041 VND (0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.005x**.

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
  308,200,917 (Mã 100) + 626,992,056 (Mã 200) = 935,192,973
  Thực tế Mã 270 = 935,192,973
  -> PASS

RULE BS_002 (Nguồn vốn):
  299,481,820 (Mã 300) + 635,711,153 (Mã 400) = 935,192,973
  Thực tế Mã 440 = 935,192,973
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 935,192,973 == Tổng nguồn vốn (440): 935,192,973
  -> PASS

RULE DEBT_001 (Nợ vay):
  20,090,244 (Vay ngắn hạn 320) + 100,645,129 (Vay dài hạn 338) = 120,735,373
  -> PASS

RULE IS_001 (Doanh thu thuần):
  373,672,487 (Doanh thu gộp 01) - 72,901 (Giảm trừ 02) = 373,599,586
  Thực tế Mã 10 = 373,599,586
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  373,599,586 (Doanh thu thuần 10) - 303,040,204 (Giá vốn 11) = 70,559,382
  Thực tế Mã 20 = 70,559,382
  -> PASS

RULE IS_003 (LNST):
  37,698,009 (LNTT 50) - 10,853,317 (Thuế 51) + 1,230,233 (Thuế hoãn lại 52) = 28,074,925
  Thực tế Mã 60 = 28,074,925
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  28,070,143 (Cổ đông mẹ 61) + 4,782 (NCI 62) = 28,074,925
  Thực tế LNST Mã 60 = 28,074,925
  -> PASS

RULE CF_001 (LCTT thuần):
  41,707,698 (HĐKD 20) + -30,483,103 (HĐĐT 30) + -17,640,581 (HĐTC 40) = -6,415,986
  Thực tế Mã 50 = -6,415,986
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  93,689,666 (Đầu kỳ 60) + -6,415,986 (LCTT thuần 50) + -18,986 (FX 61) = 87,254,694
  Thực tế Mã 70 = 87,254,694
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 87,254,694 == Tiền cuối kỳ LCTT Mã 70: 87,254,694
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 87,254,694 == Thuyết minh Tiền V.1: 87,254,694
  -> PASS
```
