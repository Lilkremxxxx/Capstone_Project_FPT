# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q2/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q2 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 18,221,337,071 VND (18.22 tỷ VND).
- **Doanh thu thuần (Mã 10):** **9,472,376,363 VND** (9.47 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **176,819,159,622 VND** (176.82 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,169,397,572,244 VND** (3,169.40 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **33459.37%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **869,792,314,227 VND** (869.79 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **166,293,920,148 VND** (166.29 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(94,696,502,835) VND (-94.70 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **50,136,082,889,820 VND** (50,136.08 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **21,993,567,260,758 VND** (21,993.57 tỷ VND), chiếm **43.87%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 28,914,518,255 VND (28.91 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 28,914,518,255 VND (28.91 tỷ VND).
- **Nợ vay ròng (Net Debt):** **28,914,518,255 VND (28.91 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.001x**.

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
- **Tổng số quy tắc kiểm định đạt:** **9/9** quy tắc.

```text
RULE BS_001 (Tài sản):
  46,622,415,575,454 (Mã 100) + 3,513,667,314,366 (Mã 200) = 50,136,082,889,820
  Thực tế Mã 270 = 50,136,082,889,820
  -> PASS

RULE BS_002 (Nguồn vốn):
  28,142,515,629,062 (Mã 300) + 21,993,567,260,758 (Mã 400) = 50,136,082,889,820
  Thực tế Mã 440 = 50,136,082,889,820
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 50,136,082,889,820 == Tổng nguồn vốn (440): 50,136,082,889,820
  -> PASS

RULE DEBT_001 (Nợ vay):
  28,914,518,255 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 28,914,518,255
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  3,169,397,572,244 (Doanh thu HĐ 20) - 855,674,748,788 (Chi phí HĐ 40) + 45,787,785,643 (Doanh thu TC 50) - 869,792,314,227 (Chi phí TC 60) - 166,293,920,148 (Chi phí QL 62) = 1,323,424,374,724
  Thực tế Mã 70 = 1,323,424,374,724
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  1,323,424,374,724 (Kết quả HĐ 70) + 744,490,980 (Kết quả khác 80) = 1,324,168,865,704
  Thực tế Mã 90 = 1,324,168,865,704
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  1,324,168,865,704 (LNTT 90) - 254,151,702,441 (Thuế TNDN 100) = 1,070,017,163,263
  Thực tế Mã 200 = 1,070,017,163,263
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  1,066,166,877,889 (Cổ đông mẹ 201) + 3,850,285,374 (NCI 203) = 1,070,017,163,263
  Thực tế LNST Mã 200 = 1,070,017,163,263
  -> PASS

RULE CF_001 (LCTT thuần):
  -94,696,502,835 (HĐKD 20) + 507,721,292,186 (HĐĐT 30) + -50,525,276,251 (HĐTC 40) = 362,499,513,100
  Thực tế Mã 50 = 362,499,513,100
  -> PASS
```
