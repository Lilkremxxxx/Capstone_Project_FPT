# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q2/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q2 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 537,718,943,994 VND (537.72 tỷ VND).
- **Doanh thu thuần (Mã 10):** **537,718,943,994 VND** (537.72 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-132,046,254,142 VND** (-132.05 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **405,672,689,852 VND** (405.67 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **75.44%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **250,981,725,724 VND** (250.98 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **251,550,326,876 VND** (251.55 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-568,601,152 VND** (-0.57 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,836,355,660,360 VND (1,836.36 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **18,717,461,238,765 VND** (18,717.46 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **7,070,124,481,473 VND** (7,070.12 tỷ VND), chiếm **37.77%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 296,823,592,596 VND (296.82 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 24,400,348,619 VND (24.40 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **321,223,941,215 VND** (321.22 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,016,853,848,696 VND (12,016.85 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 482,949,711,113 VND (482.95 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 5,547,433,656,616 VND (5,547.43 tỷ VND).
- **Tổng nợ vay:** 6,030,383,367,729 VND (6,030.38 tỷ VND).
- **Nợ vay ròng (Net Debt):** **5,709,159,426,514 VND (5,709.16 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.808x**.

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
  14,619,763,764,907 (Mã 100) + 4,097,697,473,858 (Mã 200) = 18,717,461,238,765
  Thực tế Mã 270 = 18,717,461,238,765
  -> PASS

RULE BS_002 (Nguồn vốn):
  11,647,336,757,292 (Mã 300) + 7,070,124,481,473 (Mã 400) = 18,717,461,238,765
  Thực tế Mã 440 = 18,717,461,238,765
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 18,717,461,238,765 == Tổng nguồn vốn (440): 18,717,461,238,765
  -> PASS

RULE DEBT_001 (Nợ vay):
  482,949,711,113 (Vay ngắn hạn 320) + 5,547,433,656,616 (Vay dài hạn 338) = 6,030,383,367,729
  -> PASS

RULE IS_001 (Doanh thu thuần):
  537,718,943,994 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 537,718,943,994
  Thực tế Mã 10 = 537,718,943,994
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  537,718,943,994 (Doanh thu thuần 10) - 132,046,254,142 (Giá vốn 11) = 405,672,689,852
  Thực tế Mã 20 = 405,672,689,852
  -> PASS

RULE IS_003 (LNST):
  322,201,708,663 (LNTT 50) - 71,219,982,939 (Thuế 51) - 0 (Thuế hoãn lại 52) = 250,981,725,724
  Thực tế Mã 60 = 250,981,725,724
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  251,550,326,876 (Cổ đông mẹ 61) + -568,601,152 (NCI 62) = 250,981,725,724
  Thực tế LNST Mã 60 = 250,981,725,724
  -> PASS

RULE CF_001 (LCTT thuần):
  1,836,355,660,360 (HĐKD 20) + -748,098,839,141 (HĐĐT 30) + -799,232,500,000 (HĐTC 40) = 289,024,321,219
  Thực tế Mã 50 = 289,024,321,219
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  7,799,271,377 (Đầu kỳ 60) + 289,024,321,219 (LCTT thuần 50) + 0 (FX 61) = 296,823,592,596
  Thực tế Mã 70 = 296,823,592,596
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 296,823,592,596 == Tiền cuối kỳ LCTT Mã 70: 296,823,592,596
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 296,823,592,596 == Thuyết minh Tiền V.1: 296,823,592,596
  -> PASS
```
