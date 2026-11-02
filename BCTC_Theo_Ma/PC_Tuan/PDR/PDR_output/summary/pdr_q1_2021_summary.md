# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q1/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q1 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 586,111,954,007 VND (586.11 tỷ VND).
- **Doanh thu thuần (Mã 10):** **586,111,954,007 VND** (586.11 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-201,143,044,114 VND** (-201.14 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **384,968,909,893 VND** (384.97 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **65.68%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **251,072,175,109 VND** (251.07 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **251,740,525,907 VND** (251.74 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-668,350,798 VND** (-0.67 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(81,943,753,077) VND (-81.94 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **17,363,410,969,091 VND** (17,363.41 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **6,867,628,972,286 VND** (6,867.63 tỷ VND), chiếm **39.55%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 7,799,271,377 VND (7.80 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 12,180,299,200 VND (12.18 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **19,979,570,577 VND** (19.98 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 10,632,120,431,952 VND (10,632.12 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,303,672,211,118 VND (1,303.67 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 874,942,612,956 VND (874.94 tỷ VND).
- **Tổng nợ vay:** 2,178,614,824,074 VND (2,178.61 tỷ VND).
- **Nợ vay ròng (Net Debt):** **2,158,635,253,497 VND (2,158.64 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.314x**.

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
- **Tổng số quy tắc kiểm định đạt:** **12/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  13,243,061,406,548 (Mã 100) + 4,120,349,562,543 (Mã 200) = 17,363,410,969,091
  Thực tế Mã 270 = 17,363,410,969,091
  -> PASS

RULE BS_002 (Nguồn vốn):
  10,495,781,996,805 (Mã 300) + 6,867,628,972,286 (Mã 400) = 17,363,410,969,091
  Thực tế Mã 440 = 17,363,410,969,091
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 17,363,410,969,091 == Tổng nguồn vốn (440): 17,363,410,969,091
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,303,672,211,118 (Vay ngắn hạn 320) + 874,942,612,956 (Vay dài hạn 338) = 2,178,614,824,074
  -> PASS

RULE IS_001 (Doanh thu thuần):
  586,111,954,007 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 586,111,954,007
  Thực tế Mã 10 = 586,111,954,007
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  586,111,954,007 (Doanh thu thuần 10) - 201,143,044,114 (Giá vốn 11) = 384,968,909,893
  Thực tế Mã 20 = 384,968,909,893
  -> PASS

RULE IS_003 (LNST):
  314,928,151,956 (LNTT 50) - 63,855,976,847 (Thuế 51) - 0 (Thuế hoãn lại 52) = 251,072,175,109
  Thực tế Mã 60 = 251,072,175,109
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  251,740,525,907 (Cổ đông mẹ 61) + -668,350,798 (NCI 62) = 251,072,175,109
  Thực tế LNST Mã 60 = 251,072,175,109
  -> PASS

RULE CF_001 (LCTT thuần):
  -81,943,753,077 (HĐKD 20) + -241,219,067,670 (HĐĐT 30) + 277,795,738,400 (HĐTC 40) = -45,367,082,347
  Thực tế Mã 50 = -45,367,082,347
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  53,166,353,724 (Đầu kỳ 60) + -45,367,082,347 (LCTT thuần 50) + 0 (FX 61) = 7,799,271,377
  Thực tế Mã 70 = 7,799,271,377
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 7,799,271,377 == Tiền cuối kỳ LCTT Mã 70: 7,799,271,377
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 7,799,271,377 == Thuyết minh Tiền V.1: 7,799,271,377
  -> PASS
```
