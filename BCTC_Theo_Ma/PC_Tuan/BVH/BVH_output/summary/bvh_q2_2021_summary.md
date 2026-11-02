# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC BVH Q2/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (BVH)  
**Kỳ báo cáo:** Q2 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-06 00:42:01  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 0 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **0 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **0 VND** (0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **0 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.00%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **442,956,121,247 VND** (442.96 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **419,707,965,789 VND** (419.71 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **23,248,155,458 VND** (23.25 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **6,988,883,076,687 VND (6,988.88 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **149,047,976,641,777 VND** (149,047.98 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **21,662,809,716,186 VND** (21,662.81 tỷ VND), chiếm **14.53%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 2,860,226,530,581 VND (2,860.23 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 75,004,286,394,220 VND (75,004.29 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **77,864,512,924,801 VND** (77,864.51 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 142,630,745,566 VND (142.63 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,868,568,406,344 VND (1,868.57 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 306,171,296,500 VND (306.17 tỷ VND).
- **Tổng nợ vay:** 2,174,739,702,844 VND (2,174.74 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(75,689,773,221,957) VND (-75,689.77 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-3.494x**.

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
  89,483,813,846,250 (Mã 100) + 59,564,162,795,527 (Mã 200) = 149,047,976,641,777
  Thực tế Mã 270 = 149,047,976,641,777
  -> PASS

RULE BS_002 (Nguồn vốn):
  127,385,166,925,591 (Mã 300) + 21,662,809,716,186 (Mã 400) = 149,047,976,641,777
  Thực tế Mã 440 = 149,047,976,641,777
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 149,047,976,641,777 == Tổng nguồn vốn (440): 149,047,976,641,777
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,868,568,406,344 (Vay ngắn hạn 320) + 306,171,296,500 (Vay dài hạn 338) = 2,174,739,702,844
  -> PASS

RULE IS_003 (LNST):
  510,239,766,119 (LNTT 50) - 67,532,567,541 (Thuế 51) + 248,922,669 (Thuế hoãn lại 52) = 442,956,121,247
  Thực tế Mã 60 = 442,956,121,247
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  419,707,965,789 (Cổ đông mẹ 61) + 23,248,155,458 (NCI 62) = 442,956,121,247
  Thực tế LNST Mã 60 = 442,956,121,247
  -> PASS

RULE CF_001 (LCTT thuần):
  6,988,883,076,687 (HĐKD 20) + -1,786,055,907,585 (HĐĐT 30) + -9,123,042,876,305 (HĐTC 40) = -3,920,215,707,203
  Thực tế Mã 50 = -3,920,215,707,203
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  6,780,610,816,944 (Đầu kỳ 60) + -3,920,215,707,203 (LCTT thuần 50) + -168,579,160 (FX 61) = 2,860,226,530,581
  Thực tế Mã 70 = 2,860,226,530,581
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 2,860,226,530,581 == Tiền cuối kỳ LCTT Mã 70: 2,860,226,530,581
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 2,860,226,530,581 == Thuyết minh Tiền V.1: 2,860,226,530,581
  -> PASS
```
