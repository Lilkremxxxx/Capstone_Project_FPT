# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PVD Q1/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (PVD)  
**Kỳ báo cáo:** Q1 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 02:48:48  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 72,212,694 VND (0.07 tỷ VND).
- **Doanh thu thuần (Mã 10):** **72,212,694 VND** (0.07 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **65,437,980 VND** (0.07 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **6,774,714 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **9.38%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **699,689 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,046,156 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-346,467 VND** (-0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(11,652,104) VND (-0.01 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **907,990,180 VND** (0.91 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **603,575,694 VND** (0.60 tỷ VND), chiếm **66.47%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 76,651,918 VND (0.08 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 34,794,665 VND (0.03 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **111,446,583 VND** (0.11 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 32,495,377 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 23,340,873 VND (0.02 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 137,607,338 VND (0.14 tỷ VND).
- **Tổng nợ vay:** 160,948,211 VND (0.16 tỷ VND).
- **Nợ vay ròng (Net Debt):** **49,501,628 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.082x**.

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
  256,791,154 (Mã 100) + 651,199,026 (Mã 200) = 907,990,180
  Thực tế Mã 270 = 907,990,180
  -> PASS

RULE BS_002 (Nguồn vốn):
  304,414,486 (Mã 300) + 603,575,694 (Mã 400) = 907,990,180
  Thực tế Mã 440 = 907,990,180
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 907,990,180 == Tổng nguồn vốn (440): 907,990,180
  -> PASS

RULE DEBT_001 (Nợ vay):
  23,340,873 (Vay ngắn hạn 320) + 137,607,338 (Vay dài hạn 338) = 160,948,211
  -> PASS

RULE IS_001 (Doanh thu thuần):
  72,212,694 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 72,212,694
  Thực tế Mã 10 = 72,212,694
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  72,212,694 (Doanh thu thuần 10) - 65,437,980 (Giá vốn 11) = 6,774,714
  Thực tế Mã 20 = 6,774,714
  -> PASS

RULE IS_003 (LNST):
  1,108,296 (LNTT 50) - 382,620 (Thuế 51) - 25,987 (Thuế hoãn lại 52) = 699,689
  Thực tế Mã 60 = 699,689
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,046,156 (Cổ đông mẹ 61) + -346,467 (NCI 62) = 699,689
  Thực tế LNST Mã 60 = 699,689
  -> PASS

RULE CF_001 (LCTT thuần):
  -11,652,104 (HĐKD 20) + 7,739,652 (HĐĐT 30) + -1,289,737 (HĐTC 40) = -5,202,189
  Thực tế Mã 50 = -5,202,189
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  81,748,666 (Đầu kỳ 60) + -5,202,189 (LCTT thuần 50) + 105,441 (FX 61) = 76,651,918
  Thực tế Mã 70 = 76,651,918
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 76,651,918 == Tiền cuối kỳ LCTT Mã 70: 76,651,918
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 76,651,918 == Thuyết minh Tiền V.1: 76,651,918
  -> PASS
```
