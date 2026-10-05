# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q2/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q2 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 13:13:59  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 14,402,154,327,457 VND (14,402.15 tỷ VND).
- **Doanh thu thuần (Mã 10):** **7,196,013,736,931 VND** (7,196.01 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **6,302,435,149,637 VND** (6,302.44 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **893,578,587,294 VND** (893.58 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **12.42%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **201,458,609,618 VND** (201.46 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **201,458,609,618 VND** (201.46 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(764,711,322,624) VND (-764.71 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **16,259,287,483,200 VND** (16,259.29 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **6,152,665,286,324 VND** (6,152.67 tỷ VND), chiếm **37.84%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 781,327,381,434 VND (781.33 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 486,659,731,941 VND (486.66 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,267,987,113,375 VND** (1,267.99 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 8,439,114,492,077 VND (8,439.11 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 4,843,073,332,820 VND (4,843.07 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 46,499,351,598 VND (46.50 tỷ VND).
- **Tổng nợ vay:** 4,889,572,684,418 VND (4,889.57 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,621,585,571,043 VND (3,621.59 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.589x**.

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
  13,076,017,586,935 (Mã 100) + 3,183,269,896,265 (Mã 200) = 16,259,287,483,200
  Thực tế Mã 270 = 16,259,287,483,200
  -> PASS

RULE BS_002 (Nguồn vốn):
  10,106,622,196,876 (Mã 300) + 6,152,665,286,324 (Mã 400) = 16,259,287,483,200
  Thực tế Mã 440 = 16,259,287,483,200
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 16,259,287,483,200 == Tổng nguồn vốn (440): 16,259,287,483,200
  -> PASS

RULE DEBT_001 (Nợ vay):
  4,843,073,332,820 (Vay ngắn hạn 320) + 46,499,351,598 (Vay dài hạn 338) = 4,889,572,684,418
  -> PASS

RULE IS_001 (Doanh thu thuần):
  14,402,154,327,457 (Doanh thu gộp 01) - 7,206,140,590,526 (Giảm trừ 02) = 7,196,013,736,931
  Thực tế Mã 10 = 7,196,013,736,931
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  7,196,013,736,931 (Doanh thu thuần 10) - 6,302,435,149,637 (Giá vốn 11) = 893,578,587,294
  Thực tế Mã 20 = 893,578,587,294
  -> PASS

RULE IS_003 (LNST):
  239,565,510,123 (LNTT 50) - 21,058,648,225 (Thuế 51) - 17,048,252,280 (Thuế hoãn lại 52) = 201,458,609,618
  Thực tế Mã 60 = 201,458,609,618
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  201,458,609,618 (Cổ đông mẹ 61) + 0 (NCI 62) = 201,458,609,618
  Thực tế LNST Mã 60 = 201,458,609,618
  -> PASS

RULE CF_001 (LCTT thuần):
  -764,711,322,624 (HĐKD 20) + -207,261,018,235 (HĐĐT 30) + 1,002,142,713,559 (HĐTC 40) = 30,170,372,700
  Thực tế Mã 50 = 30,170,372,700
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  751,445,944,055 (Đầu kỳ 60) + 30,170,372,700 (LCTT thuần 50) + -288,935,321 (FX 61) = 781,327,381,434
  Thực tế Mã 70 = 781,327,381,434
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 781,327,381,434 == Tiền cuối kỳ LCTT Mã 70: 781,327,381,434
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 781,327,381,434 == Thuyết minh Tiền V.1: 781,327,381,434
  -> PASS
```
