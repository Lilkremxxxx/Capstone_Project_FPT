# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q2/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q2 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,052,752,589,533 VND (1,052.75 tỷ VND).
- **Doanh thu thuần (Mã 10):** **31,636,711,576 VND** (31.64 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **142,004,085,908 VND** (142.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,636,645,690,250 VND** (3,636.65 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **11495.02%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **643,989,549,322 VND** (643.99 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **136,290,484,513 VND** (136.29 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(1,482,005,983,299) VND (-1,482.01 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **43,271,692,294,652 VND** (43,271.69 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **14,366,748,071,135 VND** (14,366.75 tỷ VND), chiếm **33.20%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 24,951,768,327 VND (24.95 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 24,951,768,327 VND (24.95 tỷ VND).
- **Nợ vay ròng (Net Debt):** **24,951,768,327 VND (24.95 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.002x**.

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
- **Tổng số quy tắc kiểm định đạt:** **9/10** quy tắc.

```text
RULE BS_001 (Tài sản):
  38,842,013,253,064 (Mã 100) + 4,429,679,041,588 (Mã 200) = 43,271,692,294,652
  Thực tế Mã 270 = 43,271,692,294,652
  -> PASS

RULE BS_002 (Nguồn vốn):
  28,904,944,223,517 (Mã 300) + 14,366,748,071,135 (Mã 400) = 43,271,692,294,652
  Thực tế Mã 440 = 43,271,692,294,652
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 43,271,692,294,652 == Tổng nguồn vốn (440): 43,271,692,294,652
  -> PASS

RULE DEBT_001 (Nợ vay):
  24,951,768,327 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 24,951,768,327
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  3,636,645,690,250 (Doanh thu HĐ 20) - 1,511,461,117,593 (Chi phí HĐ 40) + 58,666,705,486 (Doanh thu TC 50) - 643,989,549,322 (Chi phí TC 60) - 136,290,484,513 (Chi phí QL 62) = 1,403,571,244,308
  Thực tế Mã 70 = 1,403,571,244,308
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  1,403,571,244,308 (Kết quả HĐ 70) + 2,230,961,555 (Kết quả khác 80) = 1,405,802,205,863
  Thực tế Mã 90 = 1,405,802,205,863
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  1,405,802,205,863 (LNTT 90) - 278,372,914,583 (Thuế TNDN 100) = 1,127,429,291,280
  Thực tế Mã 200 = 1,127,429,291,280
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  1,128,641,659,175 (Cổ đông mẹ 201) + -1,212,367,895 (NCI 203) = 1,127,429,291,280
  Thực tế LNST Mã 200 = 1,127,429,291,280
  -> PASS

RULE CF_001 (LCTT thuần):
  -1,482,005,983,299 (HĐKD 20) + 632,499,895,268 (HĐĐT 30) + -55,488,279,059 (HĐTC 40) = -904,994,367,090
  Thực tế Mã 50 = -904,994,367,090
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  940,090,938,780 (Đầu kỳ 60) + -904,994,367,090 (LCTT thuần 50) + -89,760,056,592 (FX 61) = -54,663,484,902
  Thực tế Mã 70 = 3,369,817,101,947
  -> FAIL (Lệch: 3,424,480,586,849 VND)
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
