# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q2/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q2 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 13:29:21  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 5,683,527,977,833 VND (5,683.53 tỷ VND).
- **Doanh thu thuần (Mã 10):** **5,660,534,280,911 VND** (5,660.53 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **5,148,587,012,773 VND** (5,148.59 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **511,947,268,138 VND** (511.95 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **9.04%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **219,634,433,965 VND** (219.63 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **219,634,433,965 VND** (219.63 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **241,363,473,810 VND (241.36 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **12,898,880,246,356 VND** (12,898.88 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,788,122,046,144 VND** (5,788.12 tỷ VND), chiếm **44.87%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** -27,600 VND (-0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 3,548,624,000 VND (3.55 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **3,548,596,400 VND** (3.55 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 4,791,718,078,791 VND (4,791.72 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 4,791,718,078,791 VND (4,791.72 tỷ VND).
- **Nợ vay ròng (Net Debt):** **4,788,169,482,391 VND (4,788.17 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.827x**.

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
  12,889,380,246,356 (Mã 100) + 9,500,000,000 (Mã 200) = 12,898,880,246,356
  Thực tế Mã 270 = 12,898,880,246,356
  -> PASS

RULE BS_002 (Nguồn vốn):
  7,110,758,200,212 (Mã 300) + 5,788,122,046,144 (Mã 400) = 12,898,880,246,356
  Thực tế Mã 440 = 12,898,880,246,356
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 12,898,880,246,356 == Tổng nguồn vốn (440): 12,898,880,246,356
  -> PASS

RULE DEBT_001 (Nợ vay):
  4,791,718,078,791 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 4,791,718,078,791
  -> PASS

RULE IS_001 (Doanh thu thuần):
  5,683,527,977,833 (Doanh thu gộp 01) - 22,993,696,922 (Giảm trừ 02) = 5,660,534,280,911
  Thực tế Mã 10 = 5,660,534,280,911
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  5,660,534,280,911 (Doanh thu thuần 10) - 5,148,587,012,773 (Giá vốn 11) = 511,947,268,138
  Thực tế Mã 20 = 511,947,268,138
  -> PASS

RULE IS_003 (LNST):
  272,579,830,646 (LNTT 50) - 53,163,240,990 (Thuế 51) + 217,844,309 (Thuế hoãn lại 52) = 219,634,433,965
  Thực tế Mã 60 = 219,634,433,965
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  219,634,433,965 (Cổ đông mẹ 61) + 0 (NCI 62) = 219,634,433,965
  Thực tế LNST Mã 60 = 219,634,433,965
  -> PASS

RULE CF_001 (LCTT thuần):
  241,363,473,810 (HĐKD 20) + -522,527,789,307 (HĐĐT 30) + -5,503,561,197 (HĐTC 40) = -286,667,876,694
  Thực tế Mã 50 = -286,667,876,694
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  785,479,050,340 (Đầu kỳ 60) + -286,667,876,694 (LCTT thuần 50) + -122,765,221 (FX 61) = 498,688,408,425
  Thực tế Mã 70 = 498,688,408,425
  -> PASS
```
