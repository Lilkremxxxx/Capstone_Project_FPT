# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q4/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q4 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 14:42:35  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 8,779,964,796,071 VND (8,779.96 tỷ VND).
- **Doanh thu thuần (Mã 10):** **8,779,964,796,071 VND** (8,779.96 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **7,722,179,448,749 VND** (7,722.18 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,057,785,347,322 VND** (1,057.79 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **12.05%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **452,352,828,146 VND** (452.35 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **452,352,828,146 VND** (452.35 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(317,711,484,884) VND (-317.71 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **15,382,642,547,651 VND** (15,382.64 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,723,203,694,545 VND** (5,723.20 tỷ VND), chiếm **37.21%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 751,445,944,055 VND (751.45 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 447,713,546,612 VND (447.71 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,199,159,490,667 VND** (1,199.16 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 8,281,323,556,123 VND (8,281.32 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 3,773,154,733,117 VND (3,773.15 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 46,499,351,598 VND (46.50 tỷ VND).
- **Tổng nợ vay:** 3,819,654,084,715 VND (3,819.65 tỷ VND).
- **Nợ vay ròng (Net Debt):** **2,620,494,594,048 VND (2,620.49 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.458x**.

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
  12,218,952,058,183 (Mã 100) + 3,163,690,489,468 (Mã 200) = 15,382,642,547,651
  Thực tế Mã 270 = 15,382,642,547,651
  -> PASS

RULE BS_002 (Nguồn vốn):
  9,659,438,853,106 (Mã 300) + 5,723,203,694,545 (Mã 400) = 15,382,642,547,651
  Thực tế Mã 440 = 15,382,642,547,651
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 15,382,642,547,651 == Tổng nguồn vốn (440): 15,382,642,547,651
  -> PASS

RULE DEBT_001 (Nợ vay):
  3,773,154,733,117 (Vay ngắn hạn 320) + 46,499,351,598 (Vay dài hạn 338) = 3,819,654,084,715
  -> PASS

RULE IS_001 (Doanh thu thuần):
  8,779,964,796,071 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 8,779,964,796,071
  Thực tế Mã 10 = 8,779,964,796,071
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  8,779,964,796,071 (Doanh thu thuần 10) - 7,722,179,448,749 (Giá vốn 11) = 1,057,785,347,322
  Thực tế Mã 20 = 1,057,785,347,322
  -> PASS

RULE IS_003 (LNST):
  513,526,238,213 (LNTT 50) - 73,627,016,734 (Thuế 51) + 12,453,606,667 (Thuế hoãn lại 52) = 452,352,828,146
  Thực tế Mã 60 = 452,352,828,146
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  452,352,828,146 (Cổ đông mẹ 61) + 0 (NCI 62) = 452,352,828,146
  Thực tế LNST Mã 60 = 452,352,828,146
  -> PASS

RULE CF_001 (LCTT thuần):
  -317,711,484,884 (HĐKD 20) + -304,111,649,569 (HĐĐT 30) + 1,154,797,068,997 (HĐTC 40) = 532,973,934,544
  Thực tế Mã 50 = 532,973,934,544
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  219,162,009,746 (Đầu kỳ 60) + 532,973,934,544 (LCTT thuần 50) + -690,000,235 (FX 61) = 751,445,944,055
  Thực tế Mã 70 = 751,445,944,055
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 751,445,944,055 == Tiền cuối kỳ LCTT Mã 70: 751,445,944,055
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 751,445,944,055 == Thuyết minh Tiền V.1: 751,445,944,055
  -> PASS
```
