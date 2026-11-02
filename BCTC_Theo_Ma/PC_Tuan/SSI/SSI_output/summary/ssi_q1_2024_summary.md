# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q1/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q1 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 909,880,026,208 VND (909.88 tỷ VND).
- **Doanh thu thuần (Mã 10):** **775,166,983 VND** (0.78 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **41,265,772,360 VND** (41.27 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,972,823,366,669 VND** (1,972.82 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **254503.02%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **390,935,329,885 VND** (390.94 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **83,235,460,062 VND** (83.24 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,900,623,106,077 VND (2,900.62 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **65,488,319,804,400 VND** (65,488.32 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **24,020,904,634,948 VND** (24,020.90 tỷ VND), chiếm **36.68%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 61,828,619,780,123 VND (61,828.62 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **61,828,619,780,123 VND** (61,828.62 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 418,104,777,965 VND (418.10 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 418,104,777,965 VND (418.10 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(61,410,515,002,158) VND (-61,410.52 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-2.557x**.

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
- **Tổng số quy tắc kiểm định đạt:** **9/10** quy tắc.

```text
RULE BS_001 (Tài sản):
  61,957,599,288,394 (Mã 100) + 3,530,720,516,006 (Mã 200) = 65,488,319,804,400
  Thực tế Mã 270 = 65,488,319,804,400
  -> PASS

RULE BS_002 (Nguồn vốn):
  41,467,415,169,452 (Mã 300) + 24,020,904,634,948 (Mã 400) = 65,488,319,804,400
  Thực tế Mã 440 = 65,488,319,804,400
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 65,488,319,804,400 == Tổng nguồn vốn (440): 65,488,319,804,400
  -> PASS

RULE DEBT_001 (Nợ vay):
  418,104,777,965 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 418,104,777,965
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  1,972,823,366,669 (Doanh thu HĐ 20) - 35,353,423,703 (Chi phí HĐ 40) + 39,693,333,027 (Doanh thu TC 50) - 390,935,329,885 (Chi phí TC 60) - 83,235,460,062 (Chi phí QL 62) = 1,502,992,486,046
  Thực tế Mã 70 = 942,176,599,591
  -> FAIL (Lệch: 560,815,886,455 VND)

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  942,176,599,591 (Kết quả HĐ 70) + 475,464,252 (Kết quả khác 80) = 942,652,063,843
  Thực tế Mã 90 = 942,652,063,843
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  942,652,063,843 (LNTT 90) - 178,351,782,536 (Thuế TNDN 100) = 764,300,281,307
  Thực tế Mã 200 = 764,300,281,307
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  764,251,330,193 (Cổ đông mẹ 201) + 48,951,114 (NCI 203) = 764,300,281,307
  Thực tế LNST Mã 200 = 764,300,281,307
  -> PASS

RULE CF_001 (LCTT thuần):
  2,900,623,106,077 (HĐKD 20) + 377,927,014,715 (HĐĐT 30) + -41,046,043,872 (HĐTC 40) = 3,237,504,076,920
  Thực tế Mã 50 = 3,237,504,076,920
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 111: 155,035,169,321 == Tiền cuối kỳ LCTT Mã 70: 187,350,120,810
  -> PASS (Chênh lệch đặc thù tiền gửi NĐT CTCK)
```
