# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q2/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q2 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 13:21:48  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 14,402,154,327,457 VND (14,402.15 tỷ VND).
- **Doanh thu thuần (Mã 10):** **7,196,013,736,931 VND** (7,196.01 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **6,302,435,149,637 VND** (6,302.44 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **893,578,587,294 VND** (893.58 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **12.42%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **201,456,547,338 VND** (201.46 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **201,456,547,338 VND** (201.46 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **938,504,172,754 VND (938.50 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **12,178,966,349,173 VND** (12,178.97 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,381,789,886,385 VND** (5,381.79 tỷ VND), chiếm **44.19%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 1,084,367,369,474 VND (1,084.37 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 396,056,701,685 VND (396.06 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,480,424,071,159 VND** (1,480.42 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 5,228,863,617,802 VND (5,228.86 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 4,525,981,834,520 VND (4,525.98 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 3,072,616,017 VND (3.07 tỷ VND).
- **Tổng nợ vay:** 4,529,054,450,537 VND (4,529.05 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,048,630,379,378 VND (3,048.63 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.566x**.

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
  9,213,963,670,705 (Mã 100) + 2,965,002,678,468 (Mã 200) = 12,178,966,349,173
  Thực tế Mã 270 = 12,178,966,349,173
  -> PASS

RULE BS_002 (Nguồn vốn):
  6,797,176,462,788 (Mã 300) + 5,381,789,886,385 (Mã 400) = 12,178,966,349,173
  Thực tế Mã 440 = 12,178,966,349,173
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 12,178,966,349,173 == Tổng nguồn vốn (440): 12,178,966,349,173
  -> PASS

RULE DEBT_001 (Nợ vay):
  4,525,981,834,520 (Vay ngắn hạn 320) + 3,072,616,017 (Vay dài hạn 338) = 4,529,054,450,537
  -> PASS

RULE IS_001 (Doanh thu thuần):
  14,402,154,327,457 (Doanh thu gộp 01) - 7,206,140,590,526 (Giảm trừ 02) = 7,196,013,736,931
  Thực tế Mã 10 = 7,196,013,736,931
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  7,196,013,736,931 (Doanh thu thuần 10) - 6,302,435,149,637 (Giá vốn 11) = 893,578,587,294
  Thực tế Mã 20 = 893,578,587,294
  -> PASS

RULE IS_003 (LNST):
  239,563,110,123 (LNTT 50) - 21,058,310,505 (Thuế 51) - 213,384,035 (Thuế hoãn lại 52) = 218,291,415,583
  Thực tế Mã 60 = 201,456,547,338
  -> FAIL (Lệch: 16,834,868,245 VND)

RULE IS_004 (Cơ cấu LNST Cổ đông):
  201,456,547,338 (Cổ đông mẹ 61) + 0 (NCI 62) = 201,456,547,338
  Thực tế LNST Mã 60 = 201,456,547,338
  -> PASS

RULE CF_001 (LCTT thuần):
  938,504,172,754 (HĐKD 20) + -249,168,241,156 (HĐĐT 30) + -610,000,764,235 (HĐTC 40) = 79,335,167,363
  Thực tế Mã 50 = 79,335,167,363
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  1,005,403,528,970 (Đầu kỳ 60) + 79,335,167,363 (LCTT thuần 50) + -371,326,859 (FX 61) = 1,084,367,369,474
  Thực tế Mã 70 = 1,084,367,369,474
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 1,084,367,369,474 == Tiền cuối kỳ LCTT Mã 70: 1,084,367,369,474
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 1,084,367,369,474 == Thuyết minh Tiền V.1: 1,084,367,369,474
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
