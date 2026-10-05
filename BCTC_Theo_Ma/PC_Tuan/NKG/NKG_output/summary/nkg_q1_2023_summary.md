# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q1/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q1 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 12:33:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 4,380,101,973,620 VND (4,380.10 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,374,728,442,320 VND** (4,374.73 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **4,237,000,626,557 VND** (4,237.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **137,727,815,763 VND** (137.73 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **3.15%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **-49,270,317,110 VND** (-49.27 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **-49,270,317,110 VND** (-49.27 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(720,584,052,073) VND (-720.58 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **12,751,898,326,258 VND** (12,751.90 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,261,089,896,291 VND** (5,261.09 tỷ VND), chiếm **41.26%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 660,243,301,839 VND (660.24 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 272,892,771,005 VND (272.89 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **933,136,072,844 VND** (933.14 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 6,478,278,679,247 VND (6,478.28 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 5,608,267,517,884 VND (5,608.27 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 3,072,616,017 VND (3.07 tỷ VND).
- **Tổng nợ vay:** 5,611,340,133,901 VND (5,611.34 tỷ VND).
- **Nợ vay ròng (Net Debt):** **4,678,204,061,057 VND (4,678.20 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.889x**.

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
  9,693,724,627,166 (Mã 100) + 3,058,173,699,092 (Mã 200) = 12,751,898,326,258
  Thực tế Mã 270 = 12,751,898,326,258
  -> PASS

RULE BS_002 (Nguồn vốn):
  7,490,808,429,967 (Mã 300) + 5,261,089,896,291 (Mã 400) = 12,751,898,326,258
  Thực tế Mã 440 = 12,751,898,326,258
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 12,751,898,326,258 == Tổng nguồn vốn (440): 12,751,898,326,258
  -> PASS

RULE DEBT_001 (Nợ vay):
  5,608,267,517,884 (Vay ngắn hạn 320) + 3,072,616,017 (Vay dài hạn 338) = 5,611,340,133,901
  -> PASS

RULE IS_001 (Doanh thu thuần):
  4,380,101,973,620 (Doanh thu gộp 01) - 5,373,531,300 (Giảm trừ 02) = 4,374,728,442,320
  Thực tế Mã 10 = 4,374,728,442,320
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  4,374,728,442,320 (Doanh thu thuần 10) - 4,237,000,626,557 (Giá vốn 11) = 137,727,815,763
  Thực tế Mã 20 = 137,727,815,763
  -> PASS

RULE IS_003 (LNST):
  -49,483,701,145 (LNTT 50) - 79,609,551,305 (Thuế 51) - 213,384,035 (Thuế hoãn lại 52) = -129,306,636,485
  Thực tế Mã 60 = -49,270,317,110
  -> FAIL (Lệch: 80,036,319,375 VND)

RULE IS_004 (Cơ cấu LNST Cổ đông):
  -49,270,317,110 (Cổ đông mẹ 61) + 0 (NCI 62) = -49,270,317,110
  Thực tế LNST Mã 60 = -49,270,317,110
  -> PASS

RULE CF_001 (LCTT thuần):
  -720,584,052,073 (HĐKD 20) + -118,209,854,167 (HĐĐT 30) + 493,894,852,353 (HĐTC 40) = -344,899,053,887
  Thực tế Mã 50 = -344,899,053,887
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  1,005,403,528,970 (Đầu kỳ 60) + -344,899,053,887 (LCTT thuần 50) + -261,173,244 (FX 61) = 660,243,301,839
  Thực tế Mã 70 = 660,243,301,839
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 660,243,301,839 == Tiền cuối kỳ LCTT Mã 70: 660,243,301,839
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 660,243,301,839 == Thuyết minh Tiền V.1: 660,243,301,839
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
