# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q1/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q1 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 12:08:46  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 14,315,135,613,782 VND (14,315.14 tỷ VND).
- **Doanh thu thuần (Mã 10):** **7,151,366,846,945 VND** (7,151.37 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **6,194,495,760,219 VND** (6,194.50 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **956,871,086,726 VND** (956.87 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **13.38%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **506,871,703,908 VND** (506.87 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **506,871,703,908 VND** (506.87 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(1,206,989,032,298) VND (-1,206.99 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **16,437,262,324,382 VND** (16,437.26 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **6,237,363,076,453 VND** (6,237.36 tỷ VND), chiếm **37.95%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 843,732,062,261 VND (843.73 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 437,968,372,689 VND (437.97 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,281,700,434,950 VND** (1,281.70 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 8,501,932,148,771 VND (8,501.93 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 5,259,662,016,097 VND (5,259.66 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 17,899,351,598 VND (17.90 tỷ VND).
- **Tổng nợ vay:** 5,277,561,367,695 VND (5,277.56 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,995,860,932,745 VND (3,995.86 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.641x**.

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
  13,217,066,679,954 (Mã 100) + 3,220,195,644,428 (Mã 200) = 16,437,262,324,382
  Thực tế Mã 270 = 16,437,262,324,382
  -> PASS

RULE BS_002 (Nguồn vốn):
  10,199,899,247,929 (Mã 300) + 6,237,363,076,453 (Mã 400) = 16,437,262,324,382
  Thực tế Mã 440 = 16,437,262,324,382
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 16,437,262,324,382 == Tổng nguồn vốn (440): 16,437,262,324,382
  -> PASS

RULE DEBT_001 (Nợ vay):
  5,259,662,016,097 (Vay ngắn hạn 320) + 17,899,351,598 (Vay dài hạn 338) = 5,277,561,367,695
  -> PASS

RULE IS_001 (Doanh thu thuần):
  14,315,135,613,782 (Doanh thu gộp 01) - 7,163,768,766,837 (Giảm trừ 02) = 7,151,366,846,945
  Thực tế Mã 10 = 7,151,366,846,945
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  7,151,366,846,945 (Doanh thu thuần 10) - 6,194,495,760,219 (Giá vốn 11) = 956,871,086,726
  Thực tế Mã 20 = 956,871,086,726
  -> PASS

RULE IS_003 (LNST):
  590,652,848,213 (LNTT 50) - 79,609,551,305 (Thuế 51) - 4,171,593,000 (Thuế hoãn lại 52) = 506,871,703,908
  Thực tế Mã 60 = 506,871,703,908
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  506,871,703,908 (Cổ đông mẹ 61) + 0 (NCI 62) = 506,871,703,908
  Thực tế LNST Mã 60 = 506,871,703,908
  -> PASS

RULE CF_001 (LCTT thuần):
  -1,206,989,032,298 (HĐKD 20) + -167,937,582,386 (HĐĐT 30) + 1,467,907,282,980 (HĐTC 40) = 92,980,668,296
  Thực tế Mã 50 = 92,980,668,296
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  751,445,651,154 (Đầu kỳ 60) + 92,980,668,296 (LCTT thuần 50) + -694,550,090 (FX 61) = 843,731,769,360
  Thực tế Mã 70 = 843,732,062,261
  -> FAIL (Lệch: 292,901 VND)

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 843,732,062,261 == Tiền cuối kỳ LCTT Mã 70: 843,732,062,261
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 843,732,062,261 == Thuyết minh Tiền V.1: 843,732,062,261
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
