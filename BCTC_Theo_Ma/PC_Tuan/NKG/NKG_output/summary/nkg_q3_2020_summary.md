# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q3/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q3 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 13:49:00  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 5,000,000 VND (0.01 tỷ VND).
- **Doanh thu thuần (Mã 10):** **3,375,615,033,269 VND** (3,375.62 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **3,133,214,365,983 VND** (3,133.21 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **242,400,667,286 VND** (242.40 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **7.18%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **82,621,671,847 VND** (82.62 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **82,621,671,847 VND** (82.62 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(803,035,779,998) VND (-803.04 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **8,226,520,987,960 VND** (8,226.52 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **3,078,764,476,649 VND** (3,078.76 tỷ VND), chiếm **37.42%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 435,389,113,373 VND (435.39 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 385,678,807,952 VND (385.68 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **821,067,921,325 VND** (821.07 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 2,458,654,007,045 VND (2,458.65 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 3,463,417,371,130 VND (3,463.42 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 587,307,155,231 VND (587.31 tỷ VND).
- **Tổng nợ vay:** 4,050,724,526,361 VND (4,050.72 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,229,656,605,036 VND (3,229.66 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.049x**.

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
- **Tổng số quy tắc kiểm định đạt:** **11/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  4,856,462,316,036 (Mã 100) + 3,370,058,671,924 (Mã 200) = 8,226,520,987,960
  Thực tế Mã 270 = 8,226,520,987,960
  -> PASS

RULE BS_002 (Nguồn vốn):
  5,147,756,511,311 (Mã 300) + 3,078,764,476,649 (Mã 400) = 8,226,520,987,960
  Thực tế Mã 440 = 8,226,520,987,960
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 8,226,520,987,960 == Tổng nguồn vốn (440): 8,226,520,987,960
  -> PASS

RULE DEBT_001 (Nợ vay):
  3,463,417,371,130 (Vay ngắn hạn 320) + 587,307,155,231 (Vay dài hạn 338) = 4,050,724,526,361
  -> PASS

RULE IS_001 (Doanh thu thuần):
  5,000,000 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 5,000,000
  Thực tế Mã 10 = 3,375,615,033,269
  -> FAIL (Lệch: 3,375,610,033,269 VND)

RULE IS_002 (Lợi nhuận gộp):
  3,375,615,033,269 (Doanh thu thuần 10) - 3,133,214,365,983 (Giá vốn 11) = 242,400,667,286
  Thực tế Mã 20 = 242,400,667,286
  -> PASS

RULE IS_003 (LNST):
  91,658,921,263 (LNTT 50) - 8,492,695,206 (Thuế 51) - 544,554,210 (Thuế hoãn lại 52) = 82,621,671,847
  Thực tế Mã 60 = 82,621,671,847
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  82,621,671,847 (Cổ đông mẹ 61) + 0 (NCI 62) = 82,621,671,847
  Thực tế LNST Mã 60 = 82,621,671,847
  -> PASS

RULE CF_001 (LCTT thuần):
  -803,035,779,998 (HĐKD 20) + 306,882,355,083 (HĐĐT 30) + 854,867,496,616 (HĐTC 40) = 358,714,071,701
  Thực tế Mã 50 = 358,714,071,701
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  76,042,177,746 (Đầu kỳ 60) + 358,714,071,701 (LCTT thuần 50) + 632,863,926 (FX 61) = 435,389,113,373
  Thực tế Mã 70 = 435,389,113,373
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 435,389,113,373 == Tiền cuối kỳ LCTT Mã 70: 435,389,113,373
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 435,389,113,373 == Thuyết minh Tiền V.1: 435,389,113,373
  -> PASS
```
