# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q2/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q2 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 0 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **0 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **0 VND** (0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **0 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.00%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **522,936,942,244 VND** (522.94 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **83,474,268,140 VND** (83.47 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(159,274,198,599) VND (-159.27 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **25,926,469,617,946 VND** (25,926.47 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **9,803,542,308,813 VND** (9,803.54 tỷ VND), chiếm **37.81%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 10,721,095,041 VND (10.72 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 10,721,095,041 VND (10.72 tỷ VND).
- **Nợ vay ròng (Net Debt):** **10,721,095,041 VND (10.72 tỷ VND)**.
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
- **Tổng số quy tắc kiểm định đạt:** **8/8** quy tắc.

```text
RULE BS_001 (Tài sản):
  20,041,285,391,379 (Mã 100) + 5,885,184,226,567 (Mã 200) = 25,926,469,617,946
  Thực tế Mã 270 = 25,926,469,617,946
  -> PASS

RULE BS_002 (Nguồn vốn):
  16,122,927,309,133 (Mã 300) + 9,803,542,308,813 (Mã 400) = 25,926,469,617,946
  Thực tế Mã 440 = 25,926,469,617,946
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 25,926,469,617,946 == Tổng nguồn vốn (440): 25,926,469,617,946
  -> PASS

RULE DEBT_001 (Nợ vay):
  10,721,095,041 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 10,721,095,041
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  656,863,613,751 (Kết quả HĐ 70) + 2,629,246,452 (Kết quả khác 80) = 659,492,860,203
  Thực tế Mã 90 = 659,492,860,203
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  659,492,860,203 (LNTT 90) - 128,121,239,192 (Thuế TNDN 100) = 531,371,621,011
  Thực tế Mã 200 = 531,371,621,011
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  532,505,404,513 (Cổ đông mẹ 201) + -1,133,783,502 (NCI 203) = 531,371,621,011
  Thực tế LNST Mã 200 = 531,371,621,011
  -> PASS

RULE CF_001 (LCTT thuần):
  -159,274,198,599 (HĐKD 20) + -31,620,137,737 (HĐĐT 30) + -8,578,007,055 (HĐTC 40) = -199,472,343,391
  Thực tế Mã 50 = -199,472,343,391
  -> PASS
```
