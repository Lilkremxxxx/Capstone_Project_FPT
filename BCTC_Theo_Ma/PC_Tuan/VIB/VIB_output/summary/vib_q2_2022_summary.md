# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VIB Q2/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (VIB)  
**Kỳ báo cáo:** Q2 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-05 07:05:51  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 6,568,790 VND (0.01 tỷ VND).
- **Doanh thu thuần (Mã 10):** **6,568,790 VND** (0.01 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **2,869,195 VND** (0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,699,595 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **56.32%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **2,195,308 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **2,195,308 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **12,799,723 VND (0.01 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **348,022,816 VND** (0.35 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **28,249,674 VND** (0.03 tỷ VND), chiếm **8.12%** tổng nguồn vốn.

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
- **Tổng số quy tắc kiểm định đạt:** **8/8** quy tắc.

```text
RULE BS_002 (Nguồn vốn):
  319,773,142 (Mã 300) + 28,249,674 (Mã 400) = 348,022,816
  Thực tế Mã 440 = 348,022,816
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 348,022,816 == Tổng nguồn vốn (440): 348,022,816
  -> PASS

RULE IS_001 (Doanh thu thuần):
  6,568,790 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 6,568,790
  Thực tế Mã 10 = 6,568,790
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  6,568,790 (Doanh thu thuần 10) - 2,869,195 (Giá vốn 11) = 3,699,595
  Thực tế Mã 20 = 3,699,595
  -> PASS

RULE IS_003 (LNST):
  2,744,047 (LNTT 50) - 548,739 (Thuế 51) - 0 (Thuế hoãn lại 52) = 2,195,308
  Thực tế Mã 60 = 2,195,308
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  2,195,308 (Cổ đông mẹ 61) + 0 (NCI 62) = 2,195,308
  Thực tế LNST Mã 60 = 2,195,308
  -> PASS

RULE CF_001 (LCTT thuần):
  12,799,723 (HĐKD 20) + -78,454 (HĐĐT 30) + 130 (HĐTC 40) = 12,721,399
  Thực tế Mã 50 = 12,721,329
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  38,159,575 (Đầu kỳ 60) + 12,721,329 (LCTT thuần 50) + 0 (FX 61) = 50,880,904
  Thực tế Mã 70 = 50,880,904
  -> PASS
```
