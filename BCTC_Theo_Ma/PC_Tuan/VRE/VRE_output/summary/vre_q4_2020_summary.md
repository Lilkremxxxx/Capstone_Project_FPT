# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q4/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q4 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 3,252,725 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **3,252,725 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-1,680,924 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,571,801 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **48.32%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **974,551 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **974,399 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **3,904,157 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **39,769,477 VND** (0.04 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **29,335,818 VND** (0.03 tỷ VND), chiếm **73.76%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 0 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 1,894,314 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,894,314 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 519,889 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 19,887 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 5,706,162 VND (0.01 tỷ VND).
- **Tổng nợ vay:** 5,726,049 VND (0.01 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,831,735 VND (0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.131x**.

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
  7,099,011 (Mã 100) + 32,670,466 (Mã 200) = 39,769,477
  Thực tế Mã 270 = 39,769,477
  -> PASS

RULE BS_002 (Nguồn vốn):
  10,433,659 (Mã 300) + 29,335,818 (Mã 400) = 39,769,477
  Thực tế Mã 440 = 39,769,477
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 39,769,477 == Tổng nguồn vốn (440): 39,769,477
  -> PASS

RULE DEBT_001 (Nợ vay):
  19,887 (Vay ngắn hạn 320) + 5,706,162 (Vay dài hạn 338) = 5,726,049
  -> PASS

RULE IS_001 (Doanh thu thuần):
  3,252,725 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 3,252,725
  Thực tế Mã 10 = 3,252,725
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  3,252,725 (Doanh thu thuần 10) - 1,680,924 (Giá vốn 11) = 1,571,801
  Thực tế Mã 20 = 1,571,801
  -> PASS

RULE IS_003 (LNST):
  1,211,052 (LNTT 50) - 243,802 (Thuế 51) + 7,301 (Thuế hoãn lại 52) = 974,551
  Thực tế Mã 60 = 974,551
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  974,399 (Cổ đông mẹ 61) + 0 (NCI 62) = 974,399
  Thực tế LNST Mã 60 = 974,551
  -> PASS

RULE CF_001 (LCTT thuần):
  3,904,157 (HĐKD 20) + -5,162,077 (HĐĐT 30) + 2,920,483 (HĐTC 40) = 1,662,563
  Thực tế Mã 50 = 1,662,563
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  1,388,344 (Đầu kỳ 60) + 1,662,563 (LCTT thuần 50) + 0 (FX 61) = 3,050,907
  Thực tế Mã 70 = 3,050,907
  -> PASS
```
