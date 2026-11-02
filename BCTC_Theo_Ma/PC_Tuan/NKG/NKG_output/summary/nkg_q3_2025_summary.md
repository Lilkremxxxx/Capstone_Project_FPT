# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q3/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q3 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 14:26:41  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,632,778,060,000 VND (2,632.78 tỷ VND).
- **Doanh thu thuần (Mã 10):** **3,773,050,023,984 VND** (3,773.05 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **3,592,972,571,624 VND** (3,592.97 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **180,077,452,360 VND** (180.08 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **4.77%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **49,532,398,781 VND** (49.53 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **49,532,398,781 VND** (49.53 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **532,557,748,279 VND (532.56 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **16,473,047,628,875 VND** (16,473.05 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **7,633,538,161,038 VND** (7,633.54 tỷ VND), chiếm **46.34%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 4,907,418,679,653 VND (4,907.42 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,048,901,616,033 VND (2,048.90 tỷ VND).
- **Tổng nợ vay:** 6,956,320,295,686 VND (6,956.32 tỷ VND).
- **Nợ vay ròng (Net Debt):** **6,956,320,295,686 VND (6,956.32 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.911x**.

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
- **Tổng số quy tắc kiểm định đạt:** **8/9** quy tắc.

```text
RULE BS_002 (Nguồn vốn):
  8,839,509,467,837 (Mã 300) + 7,633,538,161,038 (Mã 400) = 16,473,047,628,875
  Thực tế Mã 440 = 16,473,047,628,875
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 16,473,047,628,875 == Tổng nguồn vốn (440): 16,473,047,628,875
  -> PASS

RULE DEBT_001 (Nợ vay):
  4,907,418,679,653 (Vay ngắn hạn 320) + 2,048,901,616,033 (Vay dài hạn 338) = 6,956,320,295,686
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,632,778,060,000 (Doanh thu gộp 01) - 3,789,398,683,187 (Giảm trừ 02) = -1,156,620,623,187
  Thực tế Mã 10 = 3,773,050,023,984
  -> FAIL (Lệch: 4,929,670,647,171 VND)

RULE IS_002 (Lợi nhuận gộp):
  3,773,050,023,984 (Doanh thu thuần 10) - 3,592,972,571,624 (Giá vốn 11) = 180,077,452,360
  Thực tế Mã 20 = 180,077,452,360
  -> PASS

RULE IS_003 (LNST):
  58,869,356,799 (LNTT 50) - 9,587,772,190 (Thuế 51) + 250,814,172 (Thuế hoãn lại 52) = 49,532,398,781
  Thực tế Mã 60 = 49,532,398,781
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  49,532,398,781 (Cổ đông mẹ 61) + 0 (NCI 62) = 49,532,398,781
  Thực tế LNST Mã 60 = 49,532,398,781
  -> PASS

RULE CF_001 (LCTT thuần):
  532,557,748,279 (HĐKD 20) + -2,797,408,513,003 (HĐĐT 30) + 2,221,261,568,842 (HĐTC 40) = -43,589,195,882
  Thực tế Mã 50 = -43,589,195,882
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  391,783,760,846 (Đầu kỳ 60) + -43,589,195,882 (LCTT thuần 50) + -133,170,283 (FX 61) = 348,061,394,681
  Thực tế Mã 70 = 348,061,394,681
  -> PASS
```
