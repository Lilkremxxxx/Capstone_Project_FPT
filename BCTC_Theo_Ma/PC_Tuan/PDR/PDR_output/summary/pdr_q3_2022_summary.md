# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q3/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q3 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 11,114,896,003 VND (11.11 tỷ VND).
- **Doanh thu thuần (Mã 10):** **11,114,896,003 VND** (11.11 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-4,948,067,546 VND** (-4.95 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **6,166,828,457 VND** (6.17 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **55.48%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **711,204,620,275 VND** (711.20 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **717,749,736,759 VND** (717.75 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-6,545,116,484 VND** (-6.55 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(1,758,458,055,571) VND (-1,758.46 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **25,797,477,027,867 VND** (25,797.48 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **10,401,875,575,688 VND** (10,401.88 tỷ VND), chiếm **40.32%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 0 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 21,590,348,619 VND (21.59 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **21,590,348,619 VND** (21.59 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 13,377,931,584,700 VND (13,377.93 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 2,080,978,986,495 VND (2,080.98 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 3,184,097,916,663 VND (3,184.10 tỷ VND).
- **Tổng nợ vay:** 5,265,076,903,158 VND (5,265.08 tỷ VND).
- **Nợ vay ròng (Net Debt):** **5,243,486,554,539 VND (5,243.49 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.504x**.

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
- **Tổng số quy tắc kiểm định đạt:** **10/10** quy tắc.

```text
RULE BS_001 (Tài sản):
  21,298,511,150,098 (Mã 100) + 4,498,965,877,769 (Mã 200) = 25,797,477,027,867
  Thực tế Mã 270 = 25,797,477,027,867
  -> PASS

RULE BS_002 (Nguồn vốn):
  15,395,601,452,179 (Mã 300) + 10,401,875,575,688 (Mã 400) = 25,797,477,027,867
  Thực tế Mã 440 = 25,797,477,027,867
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 25,797,477,027,867 == Tổng nguồn vốn (440): 25,797,477,027,867
  -> PASS

RULE DEBT_001 (Nợ vay):
  2,080,978,986,495 (Vay ngắn hạn 320) + 3,184,097,916,663 (Vay dài hạn 338) = 5,265,076,903,158
  -> PASS

RULE IS_001 (Doanh thu thuần):
  11,114,896,003 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 11,114,896,003
  Thực tế Mã 10 = 11,114,896,003
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  11,114,896,003 (Doanh thu thuần 10) - 4,948,067,546 (Giá vốn 11) = 6,166,828,457
  Thực tế Mã 20 = 6,166,828,457
  -> PASS

RULE IS_003 (LNST):
  920,794,487,106 (LNTT 50) - 209,589,866,831 (Thuế 51) - 0 (Thuế hoãn lại 52) = 711,204,620,275
  Thực tế Mã 60 = 711,204,620,275
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  717,749,736,759 (Cổ đông mẹ 61) + -6,545,116,484 (NCI 62) = 711,204,620,275
  Thực tế LNST Mã 60 = 711,204,620,275
  -> PASS

RULE CF_001 (LCTT thuần):
  -1,758,458,055,571 (HĐKD 20) + 811,989,998,006 (HĐĐT 30) + 398,116,074,795 (HĐTC 40) = -548,351,982,770
  Thực tế Mã 50 = -548,351,982,770
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  599,076,439,532 (Đầu kỳ 60) + -548,351,982,770 (LCTT thuần 50) + 0 (FX 61) = 50,724,456,762
  Thực tế Mã 70 = 50,724,456,762
  -> PASS
```
