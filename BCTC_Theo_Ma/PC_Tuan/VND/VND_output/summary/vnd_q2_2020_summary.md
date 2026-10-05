# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VND Q2/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (VND)  
**Kỳ báo cáo:** Q2 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-02 16:32:39  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 0 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **0 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **5,322,758,639 VND** (5.32 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **857,955,234,800 VND** (857.96 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.00%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **200,571,324,265 VND** (200.57 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **237,619,980 VND** (0.24 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,389,663,247,945 VND (1,389.66 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **12,104,944,559,501 VND** (12,104.94 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **3,441,040,762,756 VND** (3,441.04 tỷ VND), chiếm **28.43%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,401,798,463 VND (1.40 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 1,401,798,463 VND (1.40 tỷ VND).
- **Nợ vay ròng (Net Debt):** **1,401,798,463 VND (1.40 tỷ VND)**.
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
- **Tổng số quy tắc kiểm định đạt:** **6/6** quy tắc.

```text
RULE BS_001 (Tài sản):
  11,479,005,695,043 (Mã 100) + 625,938,864,458 (Mã 200) = 12,104,944,559,501
  Thực tế Mã 270 = 12,104,944,559,501
  -> PASS

RULE BS_002 (Nguồn vốn):
  8,663,903,796,745 (Mã 300) + 3,441,040,762,756 (Mã 400) = 12,104,944,559,501
  Thực tế Mã 440 = 12,104,944,559,501
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 12,104,944,559,501 == Tổng nguồn vốn (440): 12,104,944,559,501
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,401,798,463 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 1,401,798,463
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  240,094,694,301 (LNTT 90) - 47,040,658,408 (Thuế TNDN 100) = 193,054,035,893
  Thực tế Mã 200 = 193,054,035,893
  -> PASS

RULE CF_001 (LCTT thuần):
  1,389,663,247,945 (HĐKD 20) + 0 (HĐĐT 30) + 2,949,183,019,142 (HĐTC 40) = 4,338,846,267,087
  Thực tế Mã 50 = 4,338,846,267,087
  -> PASS
```
