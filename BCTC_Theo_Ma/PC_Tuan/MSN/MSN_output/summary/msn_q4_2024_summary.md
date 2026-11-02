# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q4/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q4 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 07:55:10  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 22,701,531 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **22,701,531 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **15,638,991 VND** (0.02 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **7,062,540 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **31.11%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,546,558 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **691,055 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **855,503 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **9,525,462 VND (0.01 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **147,584,718 VND** (0.15 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **40,752,380 VND** (0.04 tỷ VND), chiếm **27.61%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 18,617,866 VND (0.02 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 607,993 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **19,225,859 VND** (0.02 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 10,787,396 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 26,724,166 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 38,825,185 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 65,549,351 VND (0.07 tỷ VND).
- **Nợ vay ròng (Net Debt):** **46,323,492 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.137x**.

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
  53,569,663 (Mã 100) + 94,015,055 (Mã 200) = 147,584,718
  Thực tế Mã 270 = 147,584,718
  -> PASS

RULE BS_002 (Nguồn vốn):
  106,832,338 (Mã 300) + 40,752,380 (Mã 400) = 147,584,718
  Thực tế Mã 440 = 147,584,718
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 147,584,718 == Tổng nguồn vốn (440): 147,584,718
  -> PASS

RULE DEBT_001 (Nợ vay):
  26,724,166 (Vay ngắn hạn 320) + 38,825,185 (Vay dài hạn 338) = 65,549,351
  -> PASS

RULE IS_001 (Doanh thu thuần):
  22,701,531 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 22,701,531
  Thực tế Mã 10 = 22,701,531
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  22,701,531 (Doanh thu thuần 10) - 15,638,991 (Giá vốn 11) = 7,062,540
  Thực tế Mã 20 = 7,062,540
  -> PASS

RULE IS_003 (LNST):
  2,656,630 (LNTT 50) - 605,522 (Thuế 51) - 504,550 (Thuế hoãn lại 52) = 1,546,558
  Thực tế Mã 60 = 1,546,558
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  691,055 (Cổ đông mẹ 61) + 855,503 (NCI 62) = 1,546,558
  Thực tế LNST Mã 60 = 1,546,558
  -> PASS

RULE CF_001 (LCTT thuần):
  9,525,462 (HĐKD 20) + -10,693,537 (HĐĐT 30) + 9,671,553 (HĐTC 40) = 8,503,478
  Thực tế Mã 50 = 8,503,478
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  10,124,515 (Đầu kỳ 60) + 8,503,478 (LCTT thuần 50) + -10,127 (FX 61) = 18,617,866
  Thực tế Mã 70 = 18,617,866
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 18,617,866 == Tiền cuối kỳ LCTT Mã 70: 18,617,866
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 18,617,866 == Thuyết minh Tiền V.1: 18,617,866
  -> PASS
```
