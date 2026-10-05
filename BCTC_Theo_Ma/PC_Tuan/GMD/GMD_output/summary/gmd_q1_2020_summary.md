# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC GMD Q1/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (GMD)  
**Kỳ báo cáo:** Q1 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 09:47:34  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 601,014,630,997 VND (601.01 tỷ VND).
- **Doanh thu thuần (Mã 10):** **601,014,630,997 VND** (601.01 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **363,485,340,013 VND** (363.49 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **237,529,290,984 VND** (237.53 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **39.52%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **122,547,893,833 VND** (122.55 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **113,759,289,561 VND** (113.76 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **8,788,604,271 VND** (8.79 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **124,652,283,845 VND (124.65 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **10,290,581,994,425 VND** (10,290.58 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **6,683,632,362,100 VND** (6,683.63 tỷ VND), chiếm **64.95%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 208,126,275,873 VND (208.13 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 39,680,299,211 VND (39.68 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **247,806,575,084 VND** (247.81 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 85,482,453,565 VND (85.48 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 722,336,663,150 VND (722.34 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,368,540,851,301 VND (1,368.54 tỷ VND).
- **Tổng nợ vay:** 2,090,877,514,451 VND (2,090.88 tỷ VND).
- **Nợ vay ròng (Net Debt):** **1,843,070,939,367 VND (1,843.07 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.276x**.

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
  1,314,562,394,286 (Mã 100) + 8,976,019,600,139 (Mã 200) = 10,290,581,994,425
  Thực tế Mã 270 = 10,290,581,994,425
  -> PASS

RULE BS_002 (Nguồn vốn):
  3,606,949,632,325 (Mã 300) + 6,683,632,362,100 (Mã 400) = 10,290,581,994,425
  Thực tế Mã 440 = 10,290,581,994,425
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 10,290,581,994,425 == Tổng nguồn vốn (440): 10,290,581,994,425
  -> PASS

RULE DEBT_001 (Nợ vay):
  722,336,663,150 (Vay ngắn hạn 320) + 1,368,540,851,301 (Vay dài hạn 338) = 2,090,877,514,451
  -> PASS

RULE IS_001 (Doanh thu thuần):
  601,014,630,997 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 601,014,630,997
  Thực tế Mã 10 = 601,014,630,997
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  601,014,630,997 (Doanh thu thuần 10) - 363,485,340,013 (Giá vốn 11) = 237,529,290,984
  Thực tế Mã 20 = 237,529,290,984
  -> PASS

RULE IS_003 (LNST):
  140,870,594,652 (LNTT 50) - 27,224,437,783 (Thuế 51) + 8,901,736,964 (Thuế hoãn lại 52) = 122,547,893,833
  Thực tế Mã 60 = 122,547,893,833
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  113,759,289,561 (Cổ đông mẹ 61) + 8,788,604,271 (NCI 62) = 122,547,893,832
  Thực tế LNST Mã 60 = 122,547,893,833
  -> PASS

RULE CF_001 (LCTT thuần):
  124,652,283,845 (HĐKD 20) + -102,917,649,226 (HĐĐT 30) + 696,441,595 (HĐTC 40) = 22,431,076,214
  Thực tế Mã 50 = 22,431,076,214
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  185,545,788,383 (Đầu kỳ 60) + 22,431,076,214 (LCTT thuần 50) + 149,411,276 (FX 61) = 208,126,275,873
  Thực tế Mã 70 = 208,126,275,873
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 208,126,275,873 == Tiền cuối kỳ LCTT Mã 70: 208,126,275,873
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 208,126,275,873 == Thuyết minh Tiền V.1: 208,126,275,873
  -> PASS
```
