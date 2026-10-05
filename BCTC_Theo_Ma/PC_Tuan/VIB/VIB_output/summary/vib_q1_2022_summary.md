# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VIB Q1/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (VIB)  
**Kỳ báo cáo:** Q1 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-05 07:05:51  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 6,052,866 VND (0.01 tỷ VND).
- **Doanh thu thuần (Mã 10):** **6,052,866 VND** (0.01 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **2,536,975 VND** (0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,515,891 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **58.09%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,823,136 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,823,136 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **3,112,709 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **333,850,243 VND** (0.33 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **26,011,471 VND** (0.03 tỷ VND), chiếm **7.79%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 0 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **0 VND (0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.000x**.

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
- **Tổng số quy tắc kiểm định đạt:** **7/7** quy tắc.

```text
RULE BS_002 (Nguồn vốn):
  307,838,772 (Mã 300) + 26,011,471 (Mã 400) = 333,850,243
  Thực tế Mã 440 = 333,850,243
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 333,850,243 == Tổng nguồn vốn (440): 333,850,243
  -> PASS

RULE IS_001 (Doanh thu thuần):
  6,052,866 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 6,052,866
  Thực tế Mã 10 = 6,052,866
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  6,052,866 (Doanh thu thuần 10) - 2,536,975 (Giá vốn 11) = 3,515,891
  Thực tế Mã 20 = 3,515,891
  -> PASS

RULE IS_003 (LNST):
  2,278,915 (LNTT 50) - 455,779 (Thuế 51) - 0 (Thuế hoãn lại 52) = 1,823,136
  Thực tế Mã 60 = 1,823,136
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,823,136 (Cổ đông mẹ 61) + 0 (NCI 62) = 1,823,136
  Thực tế LNST Mã 60 = 1,823,136
  -> PASS

RULE CF_001 (LCTT thuần):
  3,112,709 (HĐKD 20) + -24,890 (HĐĐT 30) + 0 (HĐTC 40) = 3,087,819
  Thực tế Mã 50 = 3,087,819
  -> PASS
```
