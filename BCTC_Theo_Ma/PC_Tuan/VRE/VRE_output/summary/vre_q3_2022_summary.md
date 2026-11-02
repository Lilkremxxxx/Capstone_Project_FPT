# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q3/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q3 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 2,005,196 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,005,196 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-966,218 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,038,978 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **51.81%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **793,625 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **793,401 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,570,946 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **39,951,492 VND** (0.04 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **32,597,473 VND** (0.03 tỷ VND), chiếm **81.59%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 4,133,898 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 93,555 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **4,227,453 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 885,379 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,061,883 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,115,141 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 3,177,024 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(1,050,429) VND (-0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.032x**.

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
  7,165,237 (Mã 100) + 32,786,255 (Mã 200) = 39,951,492
  Thực tế Mã 270 = 39,951,492
  -> PASS

RULE BS_002 (Nguồn vốn):
  7,394,019 (Mã 300) + 32,597,473 (Mã 400) = 39,991,492
  Thực tế Mã 440 = 39,991,492
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 39,951,492 == Tổng nguồn vốn (440): 39,991,492
  -> FAIL (Lệch: 40,000 VND)

RULE DEBT_001 (Nợ vay):
  1,061,883 (Vay ngắn hạn 320) + 2,115,141 (Vay dài hạn 338) = 3,177,024
  -> PASS

RULE IS_001 (Doanh thu thuần):
  2,005,196 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 2,005,196
  Thực tế Mã 10 = 2,005,196
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  2,005,196 (Doanh thu thuần 10) - 966,218 (Giá vốn 11) = 1,038,978
  Thực tế Mã 20 = 1,038,978
  -> PASS

RULE IS_003 (LNST):
  989,990 (LNTT 50) - 230,615 (Thuế 51) + 34,250 (Thuế hoãn lại 52) = 793,625
  Thực tế Mã 60 = 793,625
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  793,401 (Cổ đông mẹ 61) + 0 (NCI 62) = 793,401
  Thực tế LNST Mã 60 = 793,625
  -> PASS

RULE CF_001 (LCTT thuần):
  2,570,946 (HĐKD 20) + -1,734,110 (HĐĐT 30) + -2,600,000 (HĐTC 40) = -1,763,164
  Thực tế Mã 50 = -1,763,164
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  3,297,060 (Đầu kỳ 60) + -1,763,164 (LCTT thuần 50) + 0 (FX 61) = 1,533,896
  Thực tế Mã 70 = 4,133,898
  -> FAIL (Lệch: 2,600,002 VND)

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 4,133,898 == Tiền cuối kỳ LCTT Mã 70: 4,133,898
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 4,133,898 == Thuyết minh Tiền V.1: 4,133,898
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
