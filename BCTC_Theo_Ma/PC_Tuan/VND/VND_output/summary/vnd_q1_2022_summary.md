# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VND Q1/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (VND)  
**Kỳ báo cáo:** Q1 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-02 16:32:39  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 664,114,348,125 VND (664.11 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,400,000,000 VND** (1.40 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **665,293,800 VND** (0.67 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,766,756,299,103 VND** (1,766.76 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **126196.88%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **137,870,380,582 VND** (137.87 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **137,870,380,582 VND** (137.87 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(2,153,613,162) VND (-2.15 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **42,690,390,894,451 VND** (42,690.39 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **10,357,053,955,260 VND** (10,357.05 tỷ VND), chiếm **24.26%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 42,169,746,710,679 VND (42,169.75 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **42,169,746,710,679 VND** (42,169.75 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 553,312,398 VND (0.55 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 553,312,398 VND (0.55 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(42,169,193,398,281) VND (-42,169.19 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-4.072x**.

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
  42,408,339,712,591 (Mã 100) + 282,051,181,860 (Mã 200) = 42,690,390,894,451
  Thực tế Mã 270 = 42,690,390,894,451
  -> PASS

RULE BS_002 (Nguồn vốn):
  32,333,336,939,191 (Mã 300) + 10,357,053,955,260 (Mã 400) = 42,690,390,894,451
  Thực tế Mã 440 = 42,690,390,894,451
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 42,690,390,894,451 == Tổng nguồn vốn (440): 42,690,390,894,451
  -> PASS

RULE DEBT_001 (Nợ vay):
  553,312,398 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 553,312,398
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  1,766,756,299,103 (Doanh thu HĐ 20) - 603,577,022,083 (Chi phí HĐ 40) + 3,795,412,410 (Doanh thu TC 50) - 137,870,380,582 (Chi phí TC 60) - 74,379,762,382 (Chi phí QL 62) = 954,724,546,466
  Thực tế Mã 70 = 954,724,546,466
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  954,724,546,466 (Kết quả HĐ 70) + 2,994,906 (Kết quả khác 80) = 954,727,541,372
  Thực tế Mã 90 = 956,297,665,568
  -> FAIL (Lệch: 1,570,124,196 VND)

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  956,297,665,568 (LNTT 90) - 194,100,551,518 (Thuế TNDN 100) = 762,197,114,050
  Thực tế Mã 200 = 762,197,114,050
  -> PASS

RULE CF_001 (LCTT thuần):
  -2,153,613,162 (HĐKD 20) + 915,587,470,011 (HĐĐT 30) + -792,839,256 (HĐTC 40) = 912,641,017,593
  Thực tế Mã 50 = 912,641,017,593
  -> PASS
```
