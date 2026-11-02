# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q1/2026
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q1 năm 2026  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 01:59:24  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 24,019,754 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **24,019,754 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **16,113,727 VND** (0.02 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **7,906,027 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **32.91%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,973,577 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,245,794 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **727,783 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **3,473,727 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **130,717,940 VND** (0.13 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **46,262,607 VND** (0.05 tỷ VND), chiếm **35.39%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 7,081,065 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 6,924,137 VND (0.01 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **14,005,202 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 11,329,909 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 377,392 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 80,573 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 457,965 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(13,547,237) VND (-0.01 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.293x**.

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
  31,419,317 (Mã 100) + 99,298,623 (Mã 200) = 130,717,940
  Thực tế Mã 270 = 130,717,940
  -> PASS

RULE BS_002 (Nguồn vốn):
  84,455,333 (Mã 300) + 46,262,607 (Mã 400) = 130,717,940
  Thực tế Mã 440 = 130,717,940
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 130,717,940 == Tổng nguồn vốn (440): 130,717,940
  -> PASS

RULE DEBT_001 (Nợ vay):
  377,392 (Vay ngắn hạn 320) + 80,573 (Vay dài hạn 338) = 457,965
  -> PASS

RULE IS_001 (Doanh thu thuần):
  24,019,754 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 24,019,754
  Thực tế Mã 10 = 24,019,754
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  24,019,754 (Doanh thu thuần 10) - 16,113,727 (Giá vốn 11) = 7,906,027
  Thực tế Mã 20 = 7,906,027
  -> PASS

RULE IS_003 (LNST):
  2,320,177 (LNTT 50) - 398,848 (Thuế 51) + 52,248 (Thuế hoãn lại 52) = 1,973,577
  Thực tế Mã 60 = 1,973,577
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,245,794 (Cổ đông mẹ 61) + 727,783 (NCI 62) = 1,973,577
  Thực tế LNST Mã 60 = 1,973,577
  -> PASS

RULE CF_001 (LCTT thuần):
  3,473,727 (HĐKD 20) + -7,520,256 (HĐĐT 30) + -1,003,422 (HĐTC 40) = -5,049,951
  Thực tế Mã 50 = -5,049,951
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  12,128,845 (Đầu kỳ 60) + -5,049,951 (LCTT thuần 50) + 2,171 (FX 61) = 7,081,065
  Thực tế Mã 70 = 7,081,065
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 7,081,065 == Tiền cuối kỳ LCTT Mã 70: 7,081,065
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 7,081,065 == Thuyết minh Tiền V.1: 7,081,065
  -> PASS
```
