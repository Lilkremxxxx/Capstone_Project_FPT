# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC BVH Q3/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (BVH)  
**Kỳ báo cáo:** Q3 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-06 00:42:01  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 9,625,017,779,148 VND (9,625.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **346,140,078,125 VND** (346.14 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **346,112,224,715 VND** (346.11 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **27,853,410 VND** (0.03 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **0.01%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **441,445,705,672 VND** (441.45 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **423,207,588,307 VND** (423.21 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **18,238,117,365 VND** (18.24 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **9,178,976,017,462 VND (9,178.98 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **165,122,099,838,582 VND** (165,122.10 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **22,124,900,322,637 VND** (22,124.90 tỷ VND), chiếm **13.40%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 15,871,856,776,929 VND (15,871.86 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 70,966,355,064,392 VND (70,966.36 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **86,838,211,841,321 VND** (86,838.21 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 144,779,855,079 VND (144.78 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 2,221,632,348,174 VND (2,221.63 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 280,294,173,864 VND (280.29 tỷ VND).
- **Tổng nợ vay:** 2,501,926,522,038 VND (2,501.93 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(84,336,285,319,283) VND (-84,336.29 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-3.812x**.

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
- **Tổng số quy tắc kiểm định đạt:** **11/11** quy tắc.

```text
RULE BS_002 (Nguồn vốn):
  142,997,199,515,945 (Mã 300) + 22,124,900,322,637 (Mã 400) = 165,122,099,838,582
  Thực tế Mã 440 = 165,122,099,838,582
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 165,122,099,838,582 == Tổng nguồn vốn (440): 165,122,099,838,582
  -> PASS

RULE DEBT_001 (Nợ vay):
  2,221,632,348,174 (Vay ngắn hạn 320) + 280,294,173,864 (Vay dài hạn 338) = 2,501,926,522,038
  -> PASS

RULE IS_001 (Doanh thu thuần):
  9,625,017,779,148 (Doanh thu gộp 01) - 9,278,877,701,023 (Giảm trừ 02) = 346,140,078,125
  Thực tế Mã 10 = 346,140,078,125
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  346,140,078,125 (Doanh thu thuần 10) - 346,112,224,715 (Giá vốn 11) = 27,853,410
  Thực tế Mã 20 = 27,853,410
  -> PASS

RULE IS_003 (LNST):
  542,928,567,617 (LNTT 50) - 102,154,060,006 (Thuế 51) + 671,198,061 (Thuế hoãn lại 52) = 441,445,705,672
  Thực tế Mã 60 = 441,445,705,672
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  423,207,588,307 (Cổ đông mẹ 61) + 18,238,117,365 (NCI 62) = 441,445,705,672
  Thực tế LNST Mã 60 = 441,445,705,672
  -> PASS

RULE CF_001 (LCTT thuần):
  9,178,976,017,462 (HĐKD 20) + -154,381,932,981 (HĐĐT 30) + 69,476,037,000 (HĐTC 40) = 9,094,070,121,481
  Thực tế Mã 50 = 9,094,070,121,481
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  6,780,742,363,756 (Đầu kỳ 60) + 9,094,070,121,481 (LCTT thuần 50) + -2,955,708,308 (FX 61) = 15,871,856,776,929
  Thực tế Mã 70 = 15,871,856,776,929
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 15,871,856,776,929 == Tiền cuối kỳ LCTT Mã 70: 15,871,856,776,929
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 15,871,856,776,929 == Thuyết minh Tiền V.1: 15,871,856,776,929
  -> PASS
```
