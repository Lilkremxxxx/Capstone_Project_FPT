# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q2/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q2 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 13:07:04  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 11,877,232,346,943 VND (11,877.23 tỷ VND).
- **Doanh thu thuần (Mã 10):** **11,862,394,627,388 VND** (11,862.39 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-9,946,314,917,108 VND** (-9,946.31 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,916,079,710,280 VND** (1,916.08 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **16.15%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,166,235,365,897 VND** (1,166.24 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,166,235,365,897 VND** (1,166.24 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **0 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **13,945,178,386,731 VND** (13,945.18 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **4,571,347,492,548 VND** (4,571.35 tỷ VND), chiếm **32.78%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 821,582,185,051 VND (821.58 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 438,574,774,966 VND (438.57 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,260,156,960,017 VND** (1,260.16 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 5,958,397,597,918 VND (5,958.40 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 3,741,269,118,031 VND (3,741.27 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 287,512,883,054 VND (287.51 tỷ VND).
- **Tổng nợ vay:** 4,028,782,001,085 VND (4,028.78 tỷ VND).
- **Nợ vay ròng (Net Debt):** **2,768,625,041,068 VND (2,768.63 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.606x**.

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
- **Tổng số quy tắc kiểm định đạt:** **9/11** quy tắc.

```text
RULE BS_001 (Tài sản):
  10,710,817,033,040 (Mã 100) + 3,234,361,353,691 (Mã 200) = 13,945,178,386,731
  Thực tế Mã 270 = 13,945,178,386,731
  -> PASS

RULE BS_002 (Nguồn vốn):
  9,373,830,894,183 (Mã 300) + 4,571,347,492,548 (Mã 400) = 13,945,178,386,731
  Thực tế Mã 440 = 13,945,178,386,731
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 13,945,178,386,731 == Tổng nguồn vốn (440): 13,945,178,386,731
  -> PASS

RULE DEBT_001 (Nợ vay):
  3,741,269,118,031 (Vay ngắn hạn 320) + 287,512,883,054 (Vay dài hạn 338) = 4,028,782,001,085
  -> PASS

RULE IS_001 (Doanh thu thuần):
  11,877,232,346,943 (Doanh thu gộp 01) - 14,837,719,555 (Giảm trừ 02) = 11,862,394,627,388
  Thực tế Mã 10 = 11,862,394,627,388
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  11,862,394,627,388 (Doanh thu thuần 10) - 9,946,314,917,108 (Giá vốn 11) = 1,916,079,710,280
  Thực tế Mã 20 = 1,916,079,710,280
  -> PASS

RULE IS_003 (LNST):
  1,342,543,393,764 (LNTT 50) - 182,226,065,344 (Thuế 51) + 5,918,037,477 (Thuế hoãn lại 52) = 1,166,235,365,897
  Thực tế Mã 60 = 1,166,235,365,897
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,166,235,365,897 (Cổ đông mẹ 61) + 0 (NCI 62) = 1,166,235,365,897
  Thực tế LNST Mã 60 = 1,166,235,365,897
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  219,161,716,845 (Đầu kỳ 60) + 602,414,162,049 (LCTT thuần 50) + 0 (FX 61) = 821,575,878,894
  Thực tế Mã 70 = 821,582,195,051
  -> FAIL (Lệch: 6,316,157 VND)

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 821,582,185,051 == Tiền cuối kỳ LCTT Mã 70: 821,582,195,051
  -> FAIL (Lệch: 10,000 VND)

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 821,582,185,051 == Thuyết minh Tiền V.1: 821,582,185,051
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
