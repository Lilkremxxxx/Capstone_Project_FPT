# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC BVH Q3/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (BVH)  
**Kỳ báo cáo:** Q3 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-06 00:42:01  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 9,593,682,959,802 VND (9,593.68 tỷ VND).
- **Doanh thu thuần (Mã 10):** **-85,129,700,809 VND** (-85.13 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **0 VND** (0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **296,980,979 VND** (0.30 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.00%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **473,308,080,359 VND** (473.31 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **460,552,972,700 VND** (460.55 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **12,755,107,659 VND** (12.76 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(4,349,287,233,152) VND (-4,349.29 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **144,960,943,808,162 VND** (144,960.94 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **20,919,332,187,040 VND** (20,919.33 tỷ VND), chiếm **14.43%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 3,177,059,990,629 VND (3,177.06 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 85,414,622,801,452 VND (85,414.62 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **88,591,682,792,081 VND** (88,591.68 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 127,621,956,471 VND (127.62 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 397,376,463,715 VND (397.38 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 308,120,205,649 VND (308.12 tỷ VND).
- **Tổng nợ vay:** 705,496,669,364 VND (705.50 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(87,886,186,122,717) VND (-87,886.19 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-4.201x**.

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
  99,896,126,124,822 (Mã 100) + 45,064,817,683,340 (Mã 200) = 144,960,943,808,162
  Thực tế Mã 270 = 144,960,943,808,162
  -> PASS

RULE BS_002 (Nguồn vốn):
  124,041,611,621,122 (Mã 300) + 20,919,332,187,040 (Mã 400) = 144,960,943,808,162
  Thực tế Mã 440 = 144,960,943,808,162
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 144,960,943,808,162 == Tổng nguồn vốn (440): 144,960,943,808,162
  -> PASS

RULE DEBT_001 (Nợ vay):
  397,376,463,715 (Vay ngắn hạn 320) + 308,120,205,649 (Vay dài hạn 338) = 705,496,669,364
  -> PASS

RULE IS_003 (LNST):
  554,539,245,009 (LNTT 50) - 69,734,012,075 (Thuế 51) - 11,497,152,575 (Thuế hoãn lại 52) = 473,308,080,359
  Thực tế Mã 60 = 473,308,080,359
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  460,552,972,700 (Cổ đông mẹ 61) + 12,755,107,659 (NCI 62) = 473,308,080,359
  Thực tế LNST Mã 60 = 473,308,080,359
  -> PASS

RULE CF_001 (LCTT thuần):
  -4,349,287,233,152 (HĐKD 20) + -152,954,513,484 (HĐĐT 30) + 2,935,657,781,814 (HĐTC 40) = -1,566,583,964,822
  Thực tế Mã 50 = -1,566,583,964,822
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  4,742,602,123,821 (Đầu kỳ 60) + -1,566,583,964,822 (LCTT thuần 50) + 1,041,831,630 (FX 61) = 3,177,059,990,629
  Thực tế Mã 70 = 3,177,059,990,629
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 3,177,059,990,629 == Tiền cuối kỳ LCTT Mã 70: 3,177,059,990,629
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 3,177,059,990,629 == Thuyết minh Tiền V.1: 3,177,059,990,629
  -> PASS
```
