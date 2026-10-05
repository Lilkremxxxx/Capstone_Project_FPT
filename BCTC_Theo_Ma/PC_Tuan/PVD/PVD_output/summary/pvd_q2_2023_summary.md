# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PVD Q2/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (PVD)  
**Kỳ báo cáo:** Q2 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 05:17:41  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,637,107,367,377 VND (2,637.11 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,637,107,367,377 VND** (2,637.11 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **2,040,966,135,894 VND** (2,040.97 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **596,141,231,483 VND** (596.14 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **22.61%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **209,837,634,440 VND** (209.84 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **229,424,599,761 VND** (229.42 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-19,586,965,321 VND** (-19.59 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **453,144,791,568 VND (453.14 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **20,816,602,907,870 VND** (20,816.60 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **610,116,828 VND** (0.61 tỷ VND), chiếm **0.00%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 75,130,432 VND (0.08 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 37,951,291 VND (0.04 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **113,081,723 VND** (0.11 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 38,734,817 VND (0.04 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 346,840,078,540 VND (346.84 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 473,286,033,190 VND (473.29 tỷ VND).
- **Tổng nợ vay:** 820,126,111,730 VND (820.13 tỷ VND).
- **Nợ vay ròng (Net Debt):** **820,013,030,007 VND (820.01 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1344.026x**.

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
  20,815,974,463,019 (Mã 100) + 628,444,851 (Mã 200) = 20,816,602,907,870
  Thực tế Mã 270 = 20,816,602,907,870
  -> PASS

RULE BS_002 (Nguồn vốn):
  20,815,992,791,042 (Mã 300) + 610,116,828 (Mã 400) = 20,816,602,907,870
  Thực tế Mã 440 = 20,816,602,907,870
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 20,816,602,907,870 == Tổng nguồn vốn (440): 20,816,602,907,870
  -> PASS

RULE DEBT_001 (Nợ vay):
  346,840,078,540 (Vay ngắn hạn 320) + 473,286,033,190 (Vay dài hạn 338) = 820,126,111,730
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,637,107,367,377 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,637,107,367,377
  Thực tế Mã 10 = 2,637,107,367,377
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,637,107,367,377 (Doanh thu thuần 10) - 2,040,966,135,894 (Giá vốn 11) = 596,141,231,483
  Thực tế Mã 20 = 596,141,231,483
  -> PASS

RULE IS_003 (LNST):
  278,290,950,350 (LNTT 50) - 67,292,840,790 (Thuế 51) - 1,160,475,120 (Thuế hoãn lại 52) = 209,837,634,440
  Thực tế Mã 60 = 209,837,634,440
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  229,424,599,761 (Cổ đông mẹ 61) + -19,586,965,321 (NCI 62) = 209,837,634,440
  Thực tế LNST Mã 60 = 209,837,634,440
  -> PASS

RULE CF_001 (LCTT thuần):
  453,144,791,568 (HĐKD 20) + -493,293,049,459 (HĐĐT 30) + -282,227,432,389 (HĐTC 40) = -322,375,690,280
  Thực tế Mã 50 = -322,375,690,280
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 75,130,432 == Thuyết minh Tiền V.1: 75,130,432
  -> PASS
```
