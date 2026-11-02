# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q4/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q4 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 15:04:50  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 4,498,919,760,119 VND (4,498.92 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,469,124,450,546 VND** (4,469.12 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **4,168,287,024,067 VND** (4,168.29 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **300,837,426,479 VND** (300.84 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **6.73%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **18,415,296,725 VND** (18.42 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **18,415,296,725 VND** (18.42 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(540,517,128,740) VND (-540.52 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **13,519,085,552,805 VND** (13,519.09 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,871,406,574,473 VND** (5,871.41 tỷ VND), chiếm **43.43%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 391,783,760,846 VND (391.78 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 247,130,402,390 VND (247.13 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **638,914,163,236 VND** (638.91 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 6,690,482,934,519 VND (6,690.48 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 6,311,656,122,900 VND (6,311.66 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 6,311,656,122,900 VND (6,311.66 tỷ VND).
- **Nợ vay ròng (Net Debt):** **5,672,741,959,664 VND (5,672.74 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.966x**.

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
  10,202,370,500,547 (Mã 100) + 3,316,715,052,258 (Mã 200) = 13,519,085,552,805
  Thực tế Mã 270 = 13,519,085,552,805
  -> PASS

RULE BS_002 (Nguồn vốn):
  7,647,678,978,332 (Mã 300) + 5,871,406,574,473 (Mã 400) = 13,519,085,552,805
  Thực tế Mã 440 = 13,519,085,552,805
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 13,519,085,552,805 == Tổng nguồn vốn (440): 13,519,085,552,805
  -> PASS

RULE DEBT_001 (Nợ vay):
  6,311,656,122,900 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 6,311,656,122,900
  -> PASS

RULE IS_001 (Doanh thu thuần):
  4,498,919,760,119 (Doanh thu gộp 01) - 29,795,309,573 (Giảm trừ 02) = 4,469,124,450,546
  Thực tế Mã 10 = 4,469,124,450,546
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  4,469,124,450,546 (Doanh thu thuần 10) - 4,168,287,024,067 (Giá vốn 11) = 300,837,426,479
  Thực tế Mã 20 = 300,837,426,479
  -> PASS

RULE IS_003 (LNST):
  15,626,340,070 (LNTT 50) - 2,196,897,825 (Thuế 51) - 592,058,830 (Thuế hoãn lại 52) = 12,837,383,415
  Thực tế Mã 60 = 18,415,296,725
  -> FAIL (Lệch: 5,577,913,310 VND)

RULE IS_004 (Cơ cấu LNST Cổ đông):
  18,415,296,725 (Cổ đông mẹ 61) + 0 (NCI 62) = 18,415,296,725
  Thực tế LNST Mã 60 = 18,415,296,725
  -> PASS

RULE CF_001 (LCTT thuần):
  -540,517,128,740 (HĐKD 20) + -1,359,559,959,069 (HĐĐT 30) + 1,507,091,082,318 (HĐTC 40) = -392,986,005,491
  Thực tế Mã 50 = -392,986,005,491
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  785,479,050,340 (Đầu kỳ 60) + -392,986,005,491 (LCTT thuần 50) + -709,284,003 (FX 61) = 391,783,760,846
  Thực tế Mã 70 = 391,783,760,846
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 391,783,760,846 == Tiền cuối kỳ LCTT Mã 70: 391,783,760,846
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 391,783,760,846 == Thuyết minh Tiền V.1: 391,783,760,846
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
