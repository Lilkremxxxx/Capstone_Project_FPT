# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PVD Q1/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (PVD)  
**Kỳ báo cáo:** Q1 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 03:21:44  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,226,637,702,366 VND (1,226.64 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,226,637,702,366 VND** (1,226.64 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **988,522,387,591 VND** (988.52 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **238,115,314,775 VND** (238.12 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **19.41%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **52,250,907,739 VND** (52.25 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **65,837,547,703 VND** (65.84 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-13,586,639,964 VND** (-13.59 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **69,621,654,635 VND (69.62 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **20,510,846,082,260 VND** (20,510.85 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **14,101,876,423,350 VND** (14,101.88 tỷ VND), chiếm **68.75%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 63,417,090 VND (0.06 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 922,948,650,020 VND (922.95 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **923,012,067,110 VND** (923.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 849,832,792,590 VND (849.83 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 317,121,065,100 VND (317.12 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,920,355,458,400 VND (2,920.36 tỷ VND).
- **Tổng nợ vay:** 3,237,476,523,500 VND (3,237.48 tỷ VND).
- **Nợ vay ròng (Net Debt):** **2,314,464,456,390 VND (2,314.46 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.164x**.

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
- **Tổng số quy tắc kiểm định đạt:** **10/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  5,755,848,514,970 (Mã 100) + 14,754,997,567,290 (Mã 200) = 20,510,846,082,260
  Thực tế Mã 270 = 20,510,846,082,260
  -> PASS

RULE BS_002 (Nguồn vốn):
  6,408,969,658,910 (Mã 300) + 14,101,876,423,350 (Mã 400) = 20,510,846,082,260
  Thực tế Mã 440 = 20,510,846,082,260
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 20,510,846,082,260 == Tổng nguồn vốn (440): 20,510,846,082,260
  -> PASS

RULE DEBT_001 (Nợ vay):
  317,121,065,100 (Vay ngắn hạn 320) + 2,920,355,458,400 (Vay dài hạn 338) = 3,237,476,523,500
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,226,637,702,366 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 1,226,637,702,366
  Thực tế Mã 10 = 1,226,637,702,366
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,226,637,702,366 (Doanh thu thuần 10) - 988,522,387,591 (Giá vốn 11) = 238,115,314,775
  Thực tế Mã 20 = 238,115,314,775
  -> PASS

RULE IS_003 (LNST):
  62,888,827,471 (LNTT 50) - 10,825,105,511 (Thuế 51) + 187,185,779 (Thuế hoãn lại 52) = 52,250,907,739
  Thực tế Mã 60 = 52,250,907,739
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  65,837,547,703 (Cổ đông mẹ 61) + -13,586,639,964 (NCI 62) = 52,250,907,739
  Thực tế LNST Mã 60 = 52,250,907,739
  -> PASS

RULE CF_001 (LCTT thuần):
  69,621,654,635 (HĐKD 20) + -522,945,375,369 (HĐĐT 30) + -131,355,683,484 (HĐTC 40) = -584,679,404,218
  Thực tế Mã 50 = -584,679,404,218
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  2,078,586,541,400 (Đầu kỳ 60) + -584,679,404,218 (LCTT thuần 50) + -601,653,528 (FX 61) = 1,493,305,483,654
  Thực tế Mã 70 = 1,476,984,026,100
  -> FAIL (Lệch: 16,321,457,554 VND)

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 63,417,090 == Tiền cuối kỳ LCTT Mã 70: 1,476,984,026,100
  -> FAIL (Lệch: 1,476,920,609,010 VND)

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 63,417,090 == Thuyết minh Tiền V.1: 63,417,090
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
