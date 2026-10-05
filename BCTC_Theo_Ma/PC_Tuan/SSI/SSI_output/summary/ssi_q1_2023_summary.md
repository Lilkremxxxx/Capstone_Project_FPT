# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q1/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q1 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 687,981,578,555 VND (687.98 tỷ VND).
- **Doanh thu thuần (Mã 10):** **574,376,363 VND** (0.57 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-1,488,841,090,329 VND** (-1,488.84 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,489,415,466,692 VND** (1,489.42 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **259310.02%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **421,642,183,449 VND** (421.64 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **76,603,200,362 VND** (76.60 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(134,387,675,241) VND (-134.39 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **52,708,904,888,210 VND** (52,708.90 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **22,972,753,148,755 VND** (22,972.75 tỷ VND), chiếm **43.58%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 49,047,177,677,037 VND (49,047.18 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **49,047,177,677,037 VND** (49,047.18 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 182,787,010,811 VND (182.79 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 182,787,010,811 VND (182.79 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(48,864,390,666,226) VND (-48,864.39 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-2.127x**.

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
- **Tổng số quy tắc kiểm định đạt:** **7/7** quy tắc.

```text
RULE BS_001 (Tài sản):
  49,184,621,082,401 (Mã 100) + 3,524,283,805,809 (Mã 200) = 52,708,904,888,210
  Thực tế Mã 270 = 52,708,904,888,210
  -> PASS

RULE BS_002 (Nguồn vốn):
  29,736,151,739,455 (Mã 300) + 22,972,753,148,755 (Mã 400) = 52,708,904,888,210
  Thực tế Mã 440 = 52,708,904,888,210
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 52,708,904,888,210 == Tổng nguồn vốn (440): 52,708,904,888,210
  -> PASS

RULE DEBT_001 (Nợ vay):
  182,787,010,811 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 182,787,010,811
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  617,651,693,361 (LNTT 90) - 114,854,964,224 (Thuế TNDN 100) = 502,796,729,137
  Thực tế Mã 200 = 502,796,729,137
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  503,177,426,481 (Cổ đông mẹ 201) + -380,697,344 (NCI 203) = 502,796,729,137
  Thực tế LNST Mã 200 = 502,796,729,137
  -> PASS

RULE CF_001 (LCTT thuần):
  -134,387,675,241 (HĐKD 20) + 222,210,099,835 (HĐĐT 30) + -42,884,650,742 (HĐTC 40) = 44,937,773,852
  Thực tế Mã 50 = 44,937,773,852
  -> PASS
```
