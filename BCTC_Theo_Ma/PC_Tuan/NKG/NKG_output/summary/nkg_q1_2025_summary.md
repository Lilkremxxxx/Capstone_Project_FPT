# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q1/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q1 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 12:40:50  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 8,198,449,532,617 VND (8,198.45 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,090,149,514,144 VND** (4,090.15 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **3,826,891,735,729 VND** (3,826.89 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **263,257,778,415 VND** (263.26 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **6.44%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **65,404,797,621 VND** (65.40 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **65,404,797,621 VND** (65.40 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **433,551,523,676 VND (433.55 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **14,216,025,686,966 VND** (14,216.03 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **7,516,206,208,094 VND** (7,516.21 tỷ VND), chiếm **52.87%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 1,287,370,363,219 VND (1,287.37 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 253,915,476,363 VND (253.92 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **1,541,285,839,582 VND** (1,541.29 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 5,869,298,911,208 VND (5,869.30 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 5,594,062,703,856 VND (5,594.06 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 156,194,525,770 VND (156.19 tỷ VND).
- **Tổng nợ vay:** 5,750,257,229,626 VND (5,750.26 tỷ VND).
- **Nợ vay ròng (Net Debt):** **4,208,971,390,044 VND (4,208.97 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.560x**.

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
  10,190,697,991,923 (Mã 100) + 4,025,327,695,043 (Mã 200) = 14,216,025,686,966
  Thực tế Mã 270 = 14,216,025,686,966
  -> PASS

RULE BS_002 (Nguồn vốn):
  6,699,819,478,872 (Mã 300) + 7,516,206,208,094 (Mã 400) = 14,216,025,686,966
  Thực tế Mã 440 = 14,216,025,686,966
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 14,216,025,686,966 == Tổng nguồn vốn (440): 14,216,025,686,966
  -> PASS

RULE DEBT_001 (Nợ vay):
  5,594,062,703,856 (Vay ngắn hạn 320) + 156,194,525,770 (Vay dài hạn 338) = 5,750,257,229,626
  -> PASS

RULE IS_001 (Doanh thu thuần):
  8,198,449,532,617 (Doanh thu gộp 01) - 4,108,300,018,473 (Giảm trừ 02) = 4,090,149,514,144
  Thực tế Mã 10 = 4,090,149,514,144
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  4,090,149,514,144 (Doanh thu thuần 10) - 3,826,891,735,729 (Giá vốn 11) = 263,257,778,415
  Thực tế Mã 20 = 263,257,778,415
  -> PASS

RULE IS_003 (LNST):
  81,071,141,398 (LNTT 50) - 16,843,541,511 (Thuế 51) + 1,177,197,734 (Thuế hoãn lại 52) = 65,404,797,621
  Thực tế Mã 60 = 65,404,797,621
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  65,404,797,621 (Cổ đông mẹ 61) + 0 (NCI 62) = 65,404,797,621
  Thực tế LNST Mã 60 = 65,404,797,621
  -> PASS

RULE CF_001 (LCTT thuần):
  433,551,523,676 (HĐKD 20) + -534,941,931,007 (HĐĐT 30) + 997,005,093,197 (HĐTC 40) = 895,614,685,866
  Thực tế Mã 50 = 895,614,685,866
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  391,783,760,846 (Đầu kỳ 60) + 895,614,685,866 (LCTT thuần 50) + -28,083,493 (FX 61) = 1,287,370,363,219
  Thực tế Mã 70 = 1,287,370,363,219
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 1,287,370,363,219 == Tiền cuối kỳ LCTT Mã 70: 1,287,370,363,219
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 1,287,370,363,219 == Thuyết minh Tiền V.1: 1,287,370,363,219
  -> PASS
```
