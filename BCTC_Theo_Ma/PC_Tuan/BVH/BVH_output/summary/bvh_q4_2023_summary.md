# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC BVH Q4/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (BVH)  
**Kỳ báo cáo:** Q4 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-06 00:42:02  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 11,114,691,927,996 VND (11,114.69 tỷ VND).
- **Doanh thu thuần (Mã 10):** **-160,187,440,565 VND** (-160.19 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **0 VND** (0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **333,356,278 VND** (0.33 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.00%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **369,712,889,499 VND** (369.71 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **358,606,041,112 VND** (358.61 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **11,106,848,387 VND** (11.11 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **8,130,583,658,175 VND (8,130.58 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **221,205,664,916,985 VND** (221,205.66 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **22,196,978,561,863 VND** (22,196.98 tỷ VND), chiếm **10.03%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 4,789,210,029,975 VND (4,789.21 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 101,565,789,666,730 VND (101,565.79 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **106,354,999,696,705 VND** (106,355.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 113,865,625,531 VND (113.87 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 3,372,603,852,643 VND (3,372.60 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,386,080,000 VND (1.39 tỷ VND).
- **Tổng nợ vay:** 3,373,989,932,643 VND (3,373.99 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(102,981,009,764,062) VND (-102,981.01 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-4.639x**.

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
  122,497,125,632,228 (Mã 100) + 98,708,539,284,757 (Mã 200) = 221,205,664,916,985
  Thực tế Mã 270 = 221,205,664,916,985
  -> PASS

RULE BS_002 (Nguồn vốn):
  199,008,686,355,122 (Mã 300) + 22,196,978,561,863 (Mã 400) = 221,205,664,916,985
  Thực tế Mã 440 = 221,205,664,916,985
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 221,205,664,916,985 == Tổng nguồn vốn (440): 221,205,664,916,985
  -> PASS

RULE DEBT_001 (Nợ vay):
  3,372,603,852,643 (Vay ngắn hạn 320) + 1,386,080,000 (Vay dài hạn 338) = 3,373,989,932,643
  -> PASS

RULE IS_003 (LNST):
  447,565,861,396 (LNTT 50) - 76,999,864,640 (Thuế 51) - 853,107,257 (Thuế hoãn lại 52) = 369,712,889,499
  Thực tế Mã 60 = 369,712,889,499
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  358,606,041,112 (Cổ đông mẹ 61) + 11,106,848,387 (NCI 62) = 369,712,889,499
  Thực tế LNST Mã 60 = 369,712,889,499
  -> PASS

RULE CF_001 (LCTT thuần):
  8,130,583,658,175 (HĐKD 20) + -4,211,417,748,566 (HĐĐT 30) + -1,337,621,827,516 (HĐTC 40) = 2,581,544,082,093
  Thực tế Mã 50 = 2,581,544,082,093
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  2,206,497,560,116 (Đầu kỳ 60) + 2,581,544,082,093 (LCTT thuần 50) + 1,168,387,766 (FX 61) = 4,789,210,029,975
  Thực tế Mã 70 = 4,789,210,029,975
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 4,789,210,029,975 == Tiền cuối kỳ LCTT Mã 70: 4,789,210,029,975
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 4,789,210,029,975 == Thuyết minh Tiền V.1: 4,789,210,029,975
  -> PASS
```
