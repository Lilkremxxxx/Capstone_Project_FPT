# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q4/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q4 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 08:20:12  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 23,245,825 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **23,245,825 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **15,990,388 VND** (0.02 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **7,255,437 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **31.21%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **2,295,343 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,473,959 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **821,384 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,369,570 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **128,963,171 VND** (0.13 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **45,078,644 VND** (0.05 tỷ VND), chiếm **34.95%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 12,101,850 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 5,379,753 VND (0.01 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **17,481,603 VND** (0.02 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 11,262,216 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 24,330,984 VND (0.02 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 40,546,194 VND (0.04 tỷ VND).
- **Tổng nợ vay:** 64,877,178 VND (0.06 tỷ VND).
- **Nợ vay ròng (Net Debt):** **47,395,575 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **1.051x**.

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
  36,234,495 (Mã 100) + 92,728,676 (Mã 200) = 128,963,171
  Thực tế Mã 270 = 128,963,171
  -> PASS

RULE BS_002 (Nguồn vốn):
  83,884,527 (Mã 300) + 45,078,644 (Mã 400) = 128,963,171
  Thực tế Mã 440 = 128,963,171
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 128,963,171 == Tổng nguồn vốn (440): 128,963,171
  -> PASS

RULE DEBT_001 (Nợ vay):
  24,330,984 (Vay ngắn hạn 320) + 40,546,194 (Vay dài hạn 338) = 64,877,178
  -> PASS

RULE IS_001 (Doanh thu thuần):
  23,245,825 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 23,245,825
  Thực tế Mã 10 = 23,245,825
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  23,245,825 (Doanh thu thuần 10) - 15,990,388 (Giá vốn 11) = 7,255,437
  Thực tế Mã 20 = 7,255,437
  -> PASS

RULE IS_003 (LNST):
  2,667,377 (LNTT 50) - 324,815 (Thuế 51) - 47,219 (Thuế hoãn lại 52) = 2,295,343
  Thực tế Mã 60 = 2,295,343
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,473,959 (Cổ đông mẹ 61) + 821,384 (NCI 62) = 2,295,343
  Thực tế LNST Mã 60 = 2,295,343
  -> PASS

RULE CF_001 (LCTT thuần):
  1,369,570 (HĐKD 20) + 16,898,880 (HĐĐT 30) + -24,783,812 (HĐTC 40) = -6,515,362
  Thực tế Mã 50 = -6,515,362
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  18,617,866 (Đầu kỳ 60) + -6,515,362 (LCTT thuần 50) + -10,127 (FX 61) = 12,092,377
  Thực tế Mã 70 = 12,101,850
  -> FAIL (Lệch: 9,473 VND)

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 12,101,850 == Tiền cuối kỳ LCTT Mã 70: 12,101,850
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 12,101,850 == Thuyết minh Tiền V.1: 12,101,850
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
