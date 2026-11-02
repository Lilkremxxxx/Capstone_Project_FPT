# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q3/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q3 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 13:56:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 7,531,042,812,767 VND (7,531.04 tỷ VND).
- **Doanh thu thuần (Mã 10):** **7,531,042,812,767 VND** (7,531.04 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **6,235,050,946,121 VND** (6,235.05 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,295,991,866,646 VND** (1,295.99 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **17.21%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **606,672,864,178 VND** (606.67 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **606,672,864,178 VND** (606.67 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(1,130,802,321,913) VND (-1,130.80 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **15,792,507,151,479 VND** (15,792.51 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,277,791,222,726 VND** (5,277.79 tỷ VND), chiếm **33.42%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 691,803,323,322 VND (691.80 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 505,089,038,675 VND (505.09 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,196,892,361,997 VND** (1,196.89 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 7,138,337,162,954 VND (7,138.34 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 4,382,600,692,936 VND (4,382.60 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 178,598,127,416 VND (178.60 tỷ VND).
- **Tổng nợ vay:** 4,561,198,820,352 VND (4,561.20 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,364,306,458,355 VND (3,364.31 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.637x**.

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
  12,660,255,391,586 (Mã 100) + 3,132,251,759,893 (Mã 200) = 15,792,507,151,479
  Thực tế Mã 270 = 15,792,507,151,479
  -> PASS

RULE BS_002 (Nguồn vốn):
  10,514,715,928,753 (Mã 300) + 5,277,791,222,726 (Mã 400) = 15,792,507,151,479
  Thực tế Mã 440 = 15,792,507,151,479
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 15,792,507,151,479 == Tổng nguồn vốn (440): 15,792,507,151,479
  -> PASS

RULE DEBT_001 (Nợ vay):
  4,382,600,692,936 (Vay ngắn hạn 320) + 178,598,127,416 (Vay dài hạn 338) = 4,561,198,820,352
  -> PASS

RULE IS_001 (Doanh thu thuần):
  7,531,042,812,767 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 7,531,042,812,767
  Thực tế Mã 10 = 7,531,042,812,767
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  7,531,042,812,767 (Doanh thu thuần 10) - 6,235,050,946,121 (Giá vốn 11) = 1,295,991,866,646
  Thực tế Mã 20 = 1,295,991,866,646
  -> PASS

RULE IS_003 (LNST):
  705,959,348,578 (LNTT 50) - 100,829,853,488 (Thuế 51) + 1,543,369,088 (Thuế hoãn lại 52) = 606,672,864,178
  Thực tế Mã 60 = 606,672,864,178
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  606,672,864,178 (Cổ đông mẹ 61) + 0 (NCI 62) = 606,672,864,178
  Thực tế LNST Mã 60 = 606,672,864,178
  -> PASS

RULE CF_001 (LCTT thuần):
  -1,130,802,321,913 (HĐKD 20) + -291,921,247,931 (HĐĐT 30) + 1,895,365,176,321 (HĐTC 40) = 472,641,606,477
  Thực tế Mã 50 = 472,641,606,477
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  219,161,716,845 (Đầu kỳ 60) + 472,641,606,477 (LCTT thuần 50) + 632,863,926 (FX 61) = 692,436,187,248
  Thực tế Mã 70 = 691,803,323,322
  -> FAIL (Lệch: 632,863,926 VND)

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 691,803,323,322 == Tiền cuối kỳ LCTT Mã 70: 691,803,323,322
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 691,803,323,322 == Thuyết minh Tiền V.1: 691,803,323,322
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
