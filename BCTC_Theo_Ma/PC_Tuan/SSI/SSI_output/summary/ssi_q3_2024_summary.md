# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q3/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q3 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 22:27:54  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 997,349,622,528 VND (997.35 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,645,980,831 VND** (2.65 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-2,025,490,767,161 VND** (-2,025.49 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **2,028,136,747,992 VND** (2,028.14 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **76649.71%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **385,367,497,653 VND** (385.37 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **61,147,529,764 VND** (61.15 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,068,499,829,914 VND (1,068.50 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **25,601,858,201 VND** (25.60 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **24,114,807,061,899 VND** (24,114.81 tỷ VND), chiếm **94191.63%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 0 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **0 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 122,095,657,254 VND (122.10 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 122,095,657,254 VND (122.10 tỷ VND).
- **Nợ vay ròng (Net Debt):** **122,095,657,254 VND (122.10 tỷ VND)**.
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
- **Trạng thái Gate:** ❌ CẢNH BÁO: Vi phạm cân đối kế toán cơ bản
- **Tổng số quy tắc kiểm định đạt:** **8/10** quy tắc.

```text
RULE BS_001 (Tài sản):
  -1,871,940,903,457 (Mã 100) + 1,897,542,761,658 (Mã 200) = 25,601,858,201
  Thực tế Mã 270 = 25,601,858,201
  -> PASS

RULE BS_002 (Nguồn vốn):
  42,066,410,395,026 (Mã 300) + 24,114,807,061,899 (Mã 400) = 66,181,217,456,925
  Thực tế Mã 440 = 66,181,217,456,925
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 25,601,858,201 == Tổng nguồn vốn (440): 66,181,217,456,925
  -> FAIL (Lệch: 66,155,615,598,724 VND)

RULE DEBT_001 (Nợ vay):
  122,095,657,254 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 122,095,657,254
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  2,028,136,747,992 (Doanh thu HĐ 20) - 635,837,627,608 (Chi phí HĐ 40) + 40,360,463,873 (Doanh thu TC 50) - 385,367,497,653 (Chi phí TC 60) - 61,147,529,764 (Chi phí QL 62) = 986,144,556,840
  Thực tế Mã 70 = 986,144,556,840
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  986,144,556,840 (Kết quả HĐ 70) + 472,258,550 (Kết quả khác 80) = 986,616,815,390
  Thực tế Mã 90 = 986,616,815,390
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  986,616,815,390 (LNTT 90) - 192,620,637,974 (Thuế TNDN 100) = 793,996,177,416
  Thực tế Mã 200 = 793,996,177,416
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  794,515,584,118 (Cổ đông mẹ 201) + -519,406,702 (NCI 203) = 793,996,177,416
  Thực tế LNST Mã 200 = 793,996,177,416
  -> PASS

RULE CF_001 (LCTT thuần):
  1,068,499,829,914 (HĐKD 20) + 722,102,411,761 (HĐĐT 30) + -130,115,462,663 (HĐTC 40) = 1,660,486,779,012
  Thực tế Mã 50 = 1,660,486,779,012
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  2,105,409,261,827 (Đầu kỳ 60) + 1,660,486,779,012 (LCTT thuần 50) + -146,404,586,318 (FX 61) = 3,619,491,454,521
  Thực tế Mã 70 = 1,828,210,877,181
  -> FAIL (Lệch: 1,791,280,577,340 VND)
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
