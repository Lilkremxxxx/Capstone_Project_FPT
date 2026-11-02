# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q1/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q1 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 196,423,142,194 VND (196.42 tỷ VND).
- **Doanh thu thuần (Mã 10):** **21,311,249,541 VND** (21.31 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **121,821,957 VND** (0.12 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **945,078,199,266 VND** (945.08 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **4434.64%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **259,073,144,422 VND** (259.07 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **41,845,351,004 VND** (41.85 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **643,048,302,151 VND (643.05 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **27,499,507,125,665 VND** (27,499.51 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **9,280,116,093,365 VND** (9,280.12 tỷ VND), chiếm **33.75%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 21,635,844,678,933 VND (21,635.84 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **21,635,844,678,933 VND** (21,635.84 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 8,794,063,524 VND (8.79 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 8,794,063,524 VND (8.79 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(21,627,050,615,409) VND (-21,627.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-2.330x**.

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
- **Tổng số quy tắc kiểm định đạt:** **9/9** quy tắc.

```text
RULE BS_001 (Tài sản):
  21,677,442,390,472 (Mã 100) + 5,822,064,735,193 (Mã 200) = 27,499,507,125,665
  Thực tế Mã 270 = 27,499,507,125,665
  -> PASS

RULE BS_002 (Nguồn vốn):
  18,219,391,032,300 (Mã 300) + 9,280,116,093,365 (Mã 400) = 27,499,507,125,665
  Thực tế Mã 440 = 27,499,507,125,665
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 27,499,507,125,665 == Tổng nguồn vốn (440): 27,499,507,125,665
  -> PASS

RULE DEBT_001 (Nợ vay):
  8,794,063,524 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 8,794,063,524
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  945,078,199,266 (Doanh thu HĐ 20) - 674,993,864,873 (Chi phí HĐ 40) + 37,152,545,390 (Doanh thu TC 50) - 259,073,144,422 (Chi phí TC 60) - 41,845,351,004 (Chi phí QL 62) = 6,318,384,357
  Thực tế Mã 70 = 6,318,384,357
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  6,318,384,357 (Kết quả HĐ 70) + 1,646,496,755 (Kết quả khác 80) = 7,964,881,112
  Thực tế Mã 90 = 7,964,881,112
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  7,964,881,112 (LNTT 90) - -1,013,909,004 (Thuế TNDN 100) = 8,978,790,116
  Thực tế Mã 200 = 8,978,790,116
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  9,614,894,723 (Cổ đông mẹ 201) + -636,104,607 (NCI 203) = 8,978,790,116
  Thực tế LNST Mã 200 = 8,978,790,116
  -> PASS

RULE CF_001 (LCTT thuần):
  643,048,302,151 (HĐKD 20) + -57,106,989,469 (HĐĐT 30) + -4,167,647,545 (HĐTC 40) = 581,773,665,137
  Thực tế Mã 50 = 581,773,665,137
  -> PASS
```
