# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q1/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q1 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,342,651 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,342,651 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **58,094 VND** (0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,255,224 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **93.49%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,082,577 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,082,577 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,540,983 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **49,016,195 VND** (0.05 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **2,921,399 VND** (0.00 tỷ VND), chiếm **5.96%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 2,921,399 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 1,017,357 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **3,938,756 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 510,806 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,807,989 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,148,375 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 3,956,364 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **17,608 VND (0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.006x**.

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
  11,393,460 (Mã 100) + 37,622,735 (Mã 200) = 49,016,195
  Thực tế Mã 270 = 49,016,195
  -> PASS

RULE BS_002 (Nguồn vốn):
  46,094,796 (Mã 300) + 2,921,399 (Mã 400) = 49,016,195
  Thực tế Mã 440 = 49,016,195
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 49,016,195 == Tổng nguồn vốn (440): 49,016,195
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,807,989 (Vay ngắn hạn 320) + 2,148,375 (Vay dài hạn 338) = 3,956,364
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,342,651 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 1,342,651
  Thực tế Mã 10 = 1,342,651
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,342,651 (Doanh thu thuần 10) - 58,094 (Giá vốn 11) = 1,284,557
  Thực tế Mã 20 = 1,255,224
  -> FAIL (Lệch: 29,333 VND)

RULE IS_003 (LNST):
  1,367,432 (LNTT 50) - 299,915 (Thuế 51) + 15,060 (Thuế hoãn lại 52) = 1,082,577
  Thực tế Mã 60 = 1,082,577
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,082,577 (Cổ đông mẹ 61) + 0 (NCI 62) = 1,082,577
  Thực tế LNST Mã 60 = 1,082,577
  -> PASS

RULE CF_001 (LCTT thuần):
  1,540,983 (HĐKD 20) + -2,715,784 (HĐĐT 30) + -5,349 (HĐTC 40) = -1,180,150
  Thực tế Mã 50 = -1,180,150
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  4,101,549 (Đầu kỳ 60) + -1,180,150 (LCTT thuần 50) + 0 (FX 61) = 2,921,399
  Thực tế Mã 70 = 2,921,399
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 2,921,399 == Tiền cuối kỳ LCTT Mã 70: 2,921,399
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 2,921,399 == Thuyết minh Tiền V.1: 2,921,399
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
