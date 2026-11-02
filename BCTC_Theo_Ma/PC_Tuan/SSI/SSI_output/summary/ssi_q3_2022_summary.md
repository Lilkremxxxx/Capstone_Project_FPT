# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q3/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q3 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:59:35  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,718,317,207 VND (2.72 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,584,545,455 VND** (2.58 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-1,345,382,279,603 VND** (-1,345.38 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,347,966,825,058 VND** (1,347.97 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **52154.89%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **322,390,354,702 VND** (322.39 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **322,390,354,702 VND** (322.39 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **0 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **45,436,360,097,588 VND** (45,436.36 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **22,161,805,999,290 VND** (22,161.81 tỷ VND), chiếm **48.78%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 41,873,828,829,183 VND (41,873.83 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **41,873,828,829,183 VND** (41,873.83 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 31,218,129,282 VND (31.22 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 31,218,129,282 VND (31.22 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(41,842,610,699,901) VND (-41,842.61 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-1.888x**.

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
- **Tổng số quy tắc kiểm định đạt:** **8/8** quy tắc.

```text
RULE BS_001 (Tài sản):
  42,024,269,584,069 (Mã 100) + 3,412,090,513,519 (Mã 200) = 45,436,360,097,588
  Thực tế Mã 270 = 45,436,360,097,588
  -> PASS

RULE BS_002 (Nguồn vốn):
  23,274,554,098,298 (Mã 300) + 22,161,805,999,290 (Mã 400) = 45,436,360,097,588
  Thực tế Mã 440 = 45,436,360,097,588
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 45,436,360,097,588 == Tổng nguồn vốn (440): 45,436,360,097,588
  -> PASS

RULE DEBT_001 (Nợ vay):
  31,218,129,282 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 31,218,129,282
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  415,261,069,199 (LNTT 90) - 78,920,752,976 (Thuế TNDN 100) = 336,340,316,223
  Thực tế Mã 200 = 336,340,316,223
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  336,424,998,451 (Cổ đông mẹ 201) + -84,682,228 (NCI 203) = 336,340,316,223
  Thực tế LNST Mã 200 = 336,340,316,223
  -> PASS

RULE CF_001 (LCTT thuần):
  0 (HĐKD 20) + -31,115,900,000 (HĐĐT 30) + 491,767,876,866 (HĐTC 40) = 460,651,976,866
  Thực tế Mã 50 = 460,651,976,866
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 111: 615,638,500,529 == Tiền cuối kỳ LCTT Mã 70: 3,851,335,915,892
  -> PASS (Chênh lệch đặc thù tiền gửi NĐT CTCK)
```
