# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q3/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q3 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 506,525,735,876 VND (506.53 tỷ VND).
- **Doanh thu thuần (Mã 10):** **506,525,735,876 VND** (506.53 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-256,367,712,711 VND** (-256.37 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **250,158,023,165 VND** (250.16 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **49.39%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **85,848,258,243 VND** (85.85 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **85,848,258,243 VND** (85.85 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(131,806,105,422) VND (-131.81 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **24,245,517,055,370 VND** (24,245.52 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **11,940,734,107,448 VND** (11,940.73 tỷ VND), chiếm **49.25%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 115,998,896,970 VND (116.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 115,370,299,200 VND (115.37 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **231,369,196,170 VND** (231.37 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 14,977,294,134,859 VND (14,977.29 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,189,139,122,094 VND (1,189.14 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 4,703,050,213,209 VND (4,703.05 tỷ VND).
- **Tổng nợ vay:** 5,892,189,335,303 VND (5,892.19 tỷ VND).
- **Nợ vay ròng (Net Debt):** **5,660,820,139,133 VND (5,660.82 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.474x**.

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
- **Tổng số quy tắc kiểm định đạt:** **12/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  21,281,715,194,792 (Mã 100) + 2,963,801,860,578 (Mã 200) = 24,245,517,055,370
  Thực tế Mã 270 = 24,245,517,055,370
  -> PASS

RULE BS_002 (Nguồn vốn):
  12,304,782,947,922 (Mã 300) + 11,940,734,107,448 (Mã 400) = 24,245,517,055,370
  Thực tế Mã 440 = 24,245,517,055,370
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 24,245,517,055,370 == Tổng nguồn vốn (440): 24,245,517,055,370
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,189,139,122,094 (Vay ngắn hạn 320) + 4,703,050,213,209 (Vay dài hạn 338) = 5,892,189,335,303
  -> PASS

RULE IS_001 (Doanh thu thuần):
  506,525,735,876 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 506,525,735,876
  Thực tế Mã 10 = 506,525,735,876
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  506,525,735,876 (Doanh thu thuần 10) - 256,367,712,711 (Giá vốn 11) = 250,158,023,165
  Thực tế Mã 20 = 250,158,023,165
  -> PASS

RULE IS_003 (LNST):
  117,275,479,142 (LNTT 50) - 33,399,289,877 (Thuế 51) + 1,972,068,978 (Thuế hoãn lại 52) = 85,848,258,243
  Thực tế Mã 60 = 85,848,258,243
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  85,848,258,243 (Cổ đông mẹ 61) + 0 (NCI 62) = 85,848,258,243
  Thực tế LNST Mã 60 = 85,848,258,243
  -> PASS

RULE CF_001 (LCTT thuần):
  -131,806,105,422 (HĐKD 20) + 57,795,136,721 (HĐĐT 30) + 164,809,581,844 (HĐTC 40) = 90,798,613,143
  Thực tế Mã 50 = 90,798,613,143
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  25,200,283,827 (Đầu kỳ 60) + 90,798,613,143 (LCTT thuần 50) + 0 (FX 61) = 115,998,896,970
  Thực tế Mã 70 = 115,998,896,970
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 115,998,896,970 == Tiền cuối kỳ LCTT Mã 70: 115,998,896,970
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 115,998,896,970 == Thuyết minh Tiền V.1: 115,998,896,970
  -> PASS
```
