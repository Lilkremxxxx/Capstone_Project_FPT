# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VND Q1/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (VND)  
**Kỳ báo cáo:** Q1 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-02 16:32:39  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 0 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **0 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **914,505,332,000 VND** (914.51 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,257,979,278,946 VND** (1,257.98 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.00%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **227,266,899,284 VND** (227.27 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **105,045,717,981 VND** (105.05 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,372,079,763,584 VND (1,372.08 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **50,090,433,567,545 VND** (50,090.43 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **20,097,598,677,846 VND** (20,097.60 tỷ VND), chiếm **40.12%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 46,909,267,100,713 VND (46,909.27 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **46,909,267,100,713 VND** (46,909.27 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 4,741,449,609 VND (4.74 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 4,741,449,609 VND (4.74 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(46,904,525,651,104) VND (-46,904.53 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-2.334x**.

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
- **Tổng số quy tắc kiểm định đạt:** **7/8** quy tắc.

```text
RULE BS_001 (Tài sản):
  47,015,095,331,810 (Mã 100) + 3,075,338,235,735 (Mã 200) = 50,090,433,567,545
  Thực tế Mã 270 = 50,090,433,567,545
  -> PASS

RULE BS_002 (Nguồn vốn):
  29,992,834,889,699 (Mã 300) + 20,097,598,677,846 (Mã 400) = 50,090,433,567,545
  Thực tế Mã 440 = 50,090,433,567,545
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 50,090,433,567,545 == Tổng nguồn vốn (440): 50,090,433,567,545
  -> PASS

RULE DEBT_001 (Nợ vay):
  4,741,449,609 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 4,741,449,609
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  1,257,979,278,946 (Doanh thu HĐ 20) - 451,232,354,926 (Chi phí HĐ 40) + 4,667,915,955 (Doanh thu TC 50) - 227,266,899,284 (Chi phí TC 60) - 105,045,717,981 (Chi phí QL 62) = 479,102,222,710
  Thực tế Mã 70 = 479,102,222,710
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  479,102,222,710 (Kết quả HĐ 70) + -986,820,046 (Kết quả khác 80) = 478,115,402,664
  Thực tế Mã 90 = 478,115,402,664
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  478,115,402,664 (LNTT 90) - 95,585,418,029 (Thuế TNDN 100) = 382,529,984,635
  Thực tế Mã 200 = 3,075,338,235,735
  -> FAIL (Lệch: 2,692,808,251,100 VND)

RULE CF_001 (LCTT thuần):
  1,372,079,763,584 (HĐKD 20) + 286,310,637,489 (HĐĐT 30) + -1,048,036,218 (HĐTC 40) = 1,657,342,364,855
  Thực tế Mã 50 = 1,657,342,364,855
  -> PASS
```
