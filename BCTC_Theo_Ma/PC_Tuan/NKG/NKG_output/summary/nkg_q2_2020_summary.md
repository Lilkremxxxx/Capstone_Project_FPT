# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q2/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q2 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 12:57:57  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,314,354,142,100 VND (2,314.35 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,314,354,142,100 VND** (2,314.35 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **2,207,014,162,659 VND** (2,207.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **107,339,979,441 VND** (107.34 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **4.64%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **17,300,228,138 VND** (17.30 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **17,300,228,138 VND** (17.30 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(575,758,546,316) VND (-575.76 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **7,789,339,469,255 VND** (7,789.34 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **2,996,142,804,802 VND** (2,996.14 tỷ VND), chiếm **38.46%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 99,456,698,515 VND (99.46 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 406,016,248,471 VND (406.02 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **505,472,946,986 VND** (505.47 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 2,606,500,548,202 VND (2,606.50 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 2,808,971,337,498 VND (2,808.97 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 677,297,154,230 VND (677.30 tỷ VND).
- **Tổng nợ vay:** 3,486,268,491,728 VND (3,486.27 tỷ VND).
- **Nợ vay ròng (Net Debt):** **2,980,795,544,742 VND (2,980.80 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.995x**.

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
- **Trạng thái Gate:** ❌ CẢNH BÁO: Vi phạm cân đối kế toán cơ bản
- **Tổng số quy tắc kiểm định đạt:** **11/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  4,325,605,480,832 (Mã 100) + 3,463,733,988,423 (Mã 200) = 7,789,339,469,255
  Thực tế Mã 270 = 7,789,339,469,255
  -> PASS

RULE BS_002 (Nguồn vốn):
  4,793,196,664,453 (Mã 300) + 2,996,142,804,802 (Mã 400) = 7,789,339,469,255
  Thực tế Mã 440 = 7,789,339,469,255
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 7,789,339,469,255 == Tổng nguồn vốn (440): 7,789,339,469,255
  -> PASS

RULE DEBT_001 (Nợ vay):
  2,808,971,337,498 (Vay ngắn hạn 320) + 677,297,154,230 (Vay dài hạn 338) = 3,486,268,491,728
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,314,354,142,100 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,314,354,142,100
  Thực tế Mã 10 = 2,314,354,142,100
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,314,354,142,100 (Doanh thu thuần 10) - 2,207,014,162,659 (Giá vốn 11) = 107,339,979,441
  Thực tế Mã 20 = 107,339,979,441
  -> PASS

RULE IS_003 (LNST):
  10,901,168,580 (LNTT 50) - 6,426,706,330 (Thuế 51) - 27,646,772 (Thuế hoãn lại 52) = 4,446,815,478
  Thực tế Mã 60 = 17,300,228,138
  -> FAIL (Lệch: 12,853,412,660 VND)

RULE IS_004 (Cơ cấu LNST Cổ đông):
  17,300,228,138 (Cổ đông mẹ 61) + 0 (NCI 62) = 17,300,228,138
  Thực tế LNST Mã 60 = 17,300,228,138
  -> PASS

RULE CF_001 (LCTT thuần):
  -575,758,546,316 (HĐKD 20) + 295,836,312,404 (HĐĐT 30) + 303,332,393,324 (HĐTC 40) = 23,410,159,412
  Thực tế Mã 50 = 23,410,159,412
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  76,042,177,746 (Đầu kỳ 60) + 23,410,159,412 (LCTT thuần 50) + 4,361,357 (FX 61) = 99,456,698,515
  Thực tế Mã 70 = 99,456,698,515
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 99,456,698,515 == Tiền cuối kỳ LCTT Mã 70: 99,456,698,515
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 99,456,698,515 == Thuyết minh Tiền V.1: 99,456,698,515
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
