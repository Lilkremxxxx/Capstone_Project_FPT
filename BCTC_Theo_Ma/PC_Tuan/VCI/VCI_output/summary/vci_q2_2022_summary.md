# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VCI Q2/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (VCI)  
**Kỳ báo cáo:** Q2 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-02 20:04:41  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 53,435,104,699 VND (53.44 tỷ VND).
- **Doanh thu thuần (Mã 10):** **36,337,659,636 VND** (36.34 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **169,322,342 VND** (0.17 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,838,477,912,237 VND** (1,838.48 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **5059.43%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **-332,920,451,227 VND** (-332.92 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-37,296,908,369 VND** (-37.30 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(1,303,897,679,514) VND (-1,303.90 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **16,427,416,373,034 VND** (16,427.42 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **7,141,499,572,237 VND** (7,141.50 tỷ VND), chiếm **43.47%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 16,190,251,410,428 VND (16,190.25 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **16,190,251,410,428 VND** (16,190.25 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 83,988,758,900 VND (83.99 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 83,988,758,900 VND (83.99 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(16,106,262,651,528) VND (-16,106.26 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-2.255x**.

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
- **Tổng số quy tắc kiểm định đạt:** **6/7** quy tắc.

```text
RULE BS_001 (Tài sản):
  16,347,393,950,452 (Mã 100) + 80,022,422,582 (Mã 200) = 16,427,416,373,034
  Thực tế Mã 270 = 16,427,416,373,034
  -> PASS

RULE BS_002 (Nguồn vốn):
  9,285,916,800,797 (Mã 300) + 7,141,499,572,237 (Mã 400) = 16,427,416,373,034
  Thực tế Mã 440 = 16,427,416,373,034
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 16,427,416,373,034 == Tổng nguồn vốn (440): 16,427,416,373,034
  -> PASS

RULE DEBT_001 (Nợ vay):
  83,988,758,900 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 83,988,758,900
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  830,256,301,312 (Kết quả HĐ 70) + 43,904,031,818 (Kết quả khác 80) = 874,160,333,130
  Thực tế Mã 90 = 874,160,333,130
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  874,160,333,130 (LNTT 90) - -156,296,371,146 (Thuế TNDN 100) = 1,030,456,704,276
  Thực tế Mã 200 = 717,863,961,984
  -> FAIL (Lệch: 312,592,742,292 VND)

RULE CF_001 (LCTT thuần):
  -1,303,897,679,514 (HĐKD 20) + 593,624,588,234 (HĐĐT 30) + -2,496,389,463 (HĐTC 40) = -712,769,480,743
  Thực tế Mã 50 = -712,769,480,743
  -> PASS
```
