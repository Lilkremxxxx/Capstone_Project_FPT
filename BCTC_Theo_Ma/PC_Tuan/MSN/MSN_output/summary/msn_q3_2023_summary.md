# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q3/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q3 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 05:36:18  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 20,154,911 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **20,154,911 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **14,215,276 VND** (0.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **5,939,635 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **29.47%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **484,513 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **436,137 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,375,137 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **145,072,630 VND** (0.15 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **38,073,215 VND** (0.04 tỷ VND), chiếm **26.24%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 9,477,078 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 4,780,789 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **14,257,867 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 14,026,398 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 25,692,693 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 42,922,717 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 68,615,410 VND (0.07 tỷ VND).
- **Nợ vay ròng (Net Debt):** **54,357,543 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.428x**.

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
  47,845,660 (Mã 100) + 97,226,970 (Mã 200) = 145,072,630
  Thực tế Mã 270 = 145,072,630
  -> PASS

RULE BS_002 (Nguồn vốn):
  106,999,415 (Mã 300) + 38,073,215 (Mã 400) = 145,072,630
  Thực tế Mã 440 = 145,072,630
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 145,072,630 == Tổng nguồn vốn (440): 145,072,630
  -> PASS

RULE DEBT_001 (Nợ vay):
  25,692,693 (Vay ngắn hạn 320) + 42,922,717 (Vay dài hạn 338) = 68,615,410
  -> PASS

RULE IS_001 (Doanh thu thuần):
  20,154,911 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 20,154,911
  Thực tế Mã 10 = 20,154,911
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  20,154,911 (Doanh thu thuần 10) - 14,215,276 (Giá vốn 11) = 5,939,635
  Thực tế Mã 20 = 5,939,635
  -> PASS

RULE IS_003 (LNST):
  582,905 (LNTT 50) - 318,800 (Thuế 51) + 220,408 (Thuế hoãn lại 52) = 484,513
  Thực tế Mã 60 = 484,513
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  0 (Cổ đông mẹ 61) + 436,137 (NCI 62) = 436,137
  Thực tế LNST Mã 60 = 484,513
  -> FAIL (Lệch: 48,376 VND)

RULE CF_001 (LCTT thuần):
  2,375,137 (HĐKD 20) + -8,821,394 (HĐĐT 30) + 1,978,115 (HĐTC 40) = -4,468,142
  Thực tế Mã 50 = -4,468,142
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  13,853,100 (Đầu kỳ 60) + -4,468,142 (LCTT thuần 50) + 92,120 (FX 61) = 9,477,078
  Thực tế Mã 70 = 9,477,078
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 9,477,078 == Tiền cuối kỳ LCTT Mã 70: 9,477,078
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 9,477,078 == Thuyết minh Tiền V.1: 9,477,078
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
