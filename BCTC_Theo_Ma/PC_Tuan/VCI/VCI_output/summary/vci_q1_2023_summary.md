# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VCI Q1/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (VCI)  
**Kỳ báo cáo:** Q1 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-02 20:02:45  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 155,440,016,143 VND (155.44 tỷ VND).
- **Doanh thu thuần (Mã 10):** **17,015,000,000 VND** (17.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **829,464,381 VND** (0.83 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **499,209,829,318 VND** (499.21 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **2933.94%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **160,673,524,813 VND** (160.67 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **26,746,006,629 VND** (26.75 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(217,506,782,415) VND (-217.51 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **14,998,472,092,947 VND** (14,998.47 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **6,867,904,966,439 VND** (6,867.90 tỷ VND), chiếm **45.79%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 14,766,756,734,486 VND (14,766.76 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **14,766,756,734,486 VND** (14,766.76 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 191,652,317,000 VND (191.65 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 191,652,317,000 VND (191.65 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(14,575,104,417,486) VND (-14,575.10 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-2.122x**.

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
  14,917,464,338,668 (Mã 100) + 81,007,754,279 (Mã 200) = 14,998,472,092,947
  Thực tế Mã 270 = 14,998,472,092,947
  -> PASS

RULE BS_002 (Nguồn vốn):
  8,130,567,126,508 (Mã 300) + 6,867,904,966,439 (Mã 400) = 14,998,472,092,947
  Thực tế Mã 440 = 14,998,472,092,947
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 14,998,472,092,947 == Tổng nguồn vốn (440): 14,998,472,092,947
  -> PASS

RULE DEBT_001 (Nợ vay):
  191,652,317,000 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 191,652,317,000
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  499,209,829,318 (Doanh thu HĐ 20) - 234,875,083,269 (Chi phí HĐ 40) + 3,860,601,388 (Doanh thu TC 50) - 160,673,524,813 (Chi phí TC 60) - 26,746,006,629 (Chi phí QL 62) = 80,775,815,995
  Thực tế Mã 70 = 80,775,815,995
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  80,775,815,995 (Kết quả HĐ 70) + 14,758,785 (Kết quả khác 80) = 80,790,574,780
  Thực tế Mã 90 = 80,790,574,780
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  80,790,574,780 (LNTT 90) - 7,736,212,067 (Thuế TNDN 100) = 73,054,362,713
  Thực tế Mã 200 = 73,054,362,713
  -> PASS

RULE CF_001 (LCTT thuần):
  -217,506,782,415 (HĐKD 20) + -702,822,461,914 (HĐĐT 30) + -99,120,310,678 (HĐTC 40) = -1,019,449,555,007
  Thực tế Mã 50 = -1,019,449,555,007
  -> PASS
```
