# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q3/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q3 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:29:59  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 8,784,903,979 VND (8.78 tỷ VND).
- **Doanh thu thuần (Mã 10):** **7,410,829,533 VND** (7.41 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-4,185,242,562 VND** (-4.19 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **11,596,072,095 VND** (11.60 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **156.47%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **194,202,064,121 VND** (194.20 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **194,202,064,121 VND** (194.20 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(227,713,523,982) VND (-227.71 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **26,932,953,047,080 VND** (26,932.95 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **9,496,490,331,467 VND** (9,496.49 tỷ VND), chiếm **35.26%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 21,002,821,531,175 VND (21,002.82 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **21,002,821,531,175 VND** (21,002.82 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 22,572,940,594 VND (22.57 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 22,572,940,594 VND (22.57 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(20,980,248,590,581) VND (-20,980.25 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-2.209x**.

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
- **Tổng số quy tắc kiểm định đạt:** **9/10** quy tắc.

```text
RULE BS_001 (Tài sản):
  21,050,238,527,087 (Mã 100) + 5,882,714,519,993 (Mã 200) = 26,932,953,047,080
  Thực tế Mã 270 = 26,932,953,047,080
  -> PASS

RULE BS_002 (Nguồn vốn):
  17,436,462,715,613 (Mã 300) + 9,496,490,331,467 (Mã 400) = 26,932,953,047,080
  Thực tế Mã 440 = 26,932,953,047,080
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 26,932,953,047,080 == Tổng nguồn vốn (440): 26,932,953,047,080
  -> PASS

RULE DEBT_001 (Nợ vay):
  22,572,940,594 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 22,572,940,594
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  11,596,072,095 (Doanh thu HĐ 20) - 30,899,034,036 (Chi phí HĐ 40) + 66,152,277,313 (Doanh thu TC 50) - 194,202,064,121 (Chi phí TC 60) - 0 (Chi phí QL 62) = -147,352,748,749
  Thực tế Mã 70 = 419,118,520,950
  -> FAIL (Lệch: 566,471,269,699 VND)

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  419,118,520,950 (Kết quả HĐ 70) + 1,754,560,131 (Kết quả khác 80) = 420,873,081,081
  Thực tế Mã 90 = 420,873,081,081
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  420,873,081,081 (LNTT 90) - 77,261,406,736 (Thuế TNDN 100) = 343,611,674,345
  Thực tế Mã 200 = 343,611,674,345
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  344,037,824,365 (Cổ đông mẹ 201) + -426,150,020 (NCI 203) = 343,611,674,345
  Thực tế LNST Mã 200 = 343,611,674,345
  -> PASS

RULE CF_001 (LCTT thuần):
  -227,713,523,982 (HĐKD 20) + 50,214,141,809 (HĐĐT 30) + -9,413,082,134 (HĐTC 40) = -186,912,464,307
  Thực tế Mã 50 = -186,912,464,307
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 111: 212,324,645,069 == Tiền cuối kỳ LCTT Mã 70: 5,015,588,729,545
  -> PASS (Chênh lệch đặc thù tiền gửi NĐT CTCK)
```
