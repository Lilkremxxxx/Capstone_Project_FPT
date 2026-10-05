# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q1/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q1 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 629,456,243,885 VND (629.46 tỷ VND).
- **Doanh thu thuần (Mã 10):** **629,456,243,885 VND** (629.46 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-380,167,894,530 VND** (-380.17 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **249,288,349,355 VND** (249.29 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **39.60%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **158,082,080,680 VND** (158.08 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **158,065,619,593 VND** (158.07 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **16,461,087 VND** (0.02 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(104,380,240,226) VND (-104.38 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **13,445,336,179,195 VND** (13,445.34 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **4,133,527,652,641 VND** (4,133.53 tỷ VND), chiếm **30.74%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 39,490,020,698 VND (39.49 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **39,490,020,698 VND** (39.49 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 7,768,686,072,540 VND (7,768.69 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,187,555,726,867 VND (1,187.56 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 965,678,591,089 VND (965.68 tỷ VND).
- **Tổng nợ vay:** 2,153,234,317,956 VND (2,153.23 tỷ VND).
- **Nợ vay ròng (Net Debt):** **2,113,744,297,258 VND (2,113.74 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.511x**.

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
  9,886,330,819,120 (Mã 100) + 3,559,005,360,075 (Mã 200) = 13,445,336,179,195
  Thực tế Mã 270 = 13,445,336,179,195
  -> PASS

RULE BS_002 (Nguồn vốn):
  9,311,808,526,554 (Mã 300) + 4,133,527,652,641 (Mã 400) = 13,445,336,179,195
  Thực tế Mã 440 = 13,445,336,179,195
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 13,445,336,179,195 == Tổng nguồn vốn (440): 13,445,336,179,195
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,187,555,726,867 (Vay ngắn hạn 320) + 965,678,591,089 (Vay dài hạn 338) = 2,153,234,317,956
  -> PASS

RULE IS_001 (Doanh thu thuần):
  629,456,243,885 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 629,456,243,885
  Thực tế Mã 10 = 629,456,243,885
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  629,456,243,885 (Doanh thu thuần 10) - 380,167,894,530 (Giá vốn 11) = 249,288,349,355
  Thực tế Mã 20 = 249,288,349,355
  -> PASS

RULE IS_003 (LNST):
  197,925,219,782 (LNTT 50) - 39,843,139,102 (Thuế 51) - 0 (Thuế hoãn lại 52) = 158,082,080,680
  Thực tế Mã 60 = 158,082,080,680
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  158,065,619,593 (Cổ đông mẹ 61) + 16,461,087 (NCI 62) = 158,082,080,680
  Thực tế LNST Mã 60 = 158,082,080,680
  -> PASS

RULE CF_001 (LCTT thuần):
  -104,380,240,226 (HĐKD 20) + -84,217,430,972 (HĐĐT 30) + -418,246,717,550 (HĐTC 40) = -606,844,388,748
  Thực tế Mã 50 = -606,844,388,748
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  646,334,409,446 (Đầu kỳ 60) + -606,844,388,748 (LCTT thuần 50) + 0 (FX 61) = 39,490,020,698
  Thực tế Mã 70 = 39,490,020,698
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 39,490,020,698 == Tiền cuối kỳ LCTT Mã 70: 39,490,020,698
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 39,490,020,698 == Thuyết minh Tiền V.1: 39,490,020,698
  -> PASS
```
