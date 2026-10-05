# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VCI Q2/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (VCI)  
**Kỳ báo cáo:** Q2 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-02 20:52:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 933,818,033,832 VND (933.82 tỷ VND).
- **Doanh thu thuần (Mã 10):** **20,206,900,000 VND** (20.21 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **370,996,821 VND** (0.37 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **2,010,603,829,672 VND** (2,010.60 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **9950.09%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **-336,880,726,978 VND** (-336.88 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-49,438,143,503 VND** (-49.44 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **289,651,745,170 VND (289.65 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **21,897,761,800,316 VND** (21,897.76 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **12,439,055,746,396 VND** (12,439.06 tỷ VND), chiếm **56.81%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 21,609,697,765,825 VND (21,609.70 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **21,609,697,765,825 VND** (21,609.70 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 132,244,082,300 VND (132.24 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 132,244,082,300 VND (132.24 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(21,477,453,683,525) VND (-21,477.45 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-1.727x**.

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
RULE BS_001 (Tài sản):
  21,777,317,137,834 (Mã 100) + 120,444,662,482 (Mã 200) = 21,897,761,800,316
  Thực tế Mã 270 = 21,897,761,800,316
  -> PASS

RULE BS_002 (Nguồn vốn):
  9,458,706,053,920 (Mã 300) + 12,439,055,746,396 (Mã 400) = 21,897,761,800,316
  Thực tế Mã 440 = 21,897,761,800,316
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 21,897,761,800,316 == Tổng nguồn vốn (440): 21,897,761,800,316
  -> PASS

RULE DEBT_001 (Nợ vay):
  132,244,082,300 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 132,244,082,300
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  551,335,673,233 (Kết quả HĐ 70) + 15,261,898,505 (Kết quả khác 80) = 566,597,571,738
  Thực tế Mã 90 = 566,597,571,738
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  566,597,571,738 (LNTT 90) - 87,827,952,442 (Thuế TNDN 100) = 478,769,619,296
  Thực tế Mã 200 = 478,769,619,296
  -> PASS

RULE CF_001 (LCTT thuần):
  289,651,745,170 (HĐKD 20) + -869,304,338,129 (HĐĐT 30) + -14,800,428,142 (HĐTC 40) = -594,453,021,101
  Thực tế Mã 50 = -594,453,021,101
  -> PASS
```
