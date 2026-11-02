# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PVD Q2/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (PVD)  
**Kỳ báo cáo:** Q2 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 04:14:07  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 135,399,655 VND (0.14 tỷ VND).
- **Doanh thu thuần (Mã 10):** **135,399,655 VND** (0.14 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **126,172,461 VND** (0.13 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **9,227,194 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **6.81%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **3,108,966 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **3,712,516 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-603,550 VND** (-0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **8,199,524 VND (0.01 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **906,947,279 VND** (0.91 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **606,953,665 VND** (0.61 tỷ VND), chiếm **66.92%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 75,989,798 VND (0.08 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 38,826,054 VND (0.04 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **114,815,852 VND** (0.11 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 31,112,150 VND (0.03 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 23,831,479 VND (0.02 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 136,487,320 VND (0.14 tỷ VND).
- **Tổng nợ vay:** 160,318,799 VND (0.16 tỷ VND).
- **Nợ vay ròng (Net Debt):** **45,502,947 VND (0.05 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.075x**.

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
  250,143,528 (Mã 100) + 656,803,751 (Mã 200) = 906,947,279
  Thực tế Mã 270 = 906,947,279
  -> PASS

RULE BS_002 (Nguồn vốn):
  299,993,614 (Mã 300) + 606,953,665 (Mã 400) = 906,947,279
  Thực tế Mã 440 = 906,947,279
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 906,947,279 == Tổng nguồn vốn (440): 906,947,279
  -> PASS

RULE DEBT_001 (Nợ vay):
  23,831,479 (Vay ngắn hạn 320) + 136,487,320 (Vay dài hạn 338) = 160,318,799
  -> PASS

RULE IS_001 (Doanh thu thuần):
  135,399,655 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 135,399,655
  Thực tế Mã 10 = 135,399,655
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  135,399,655 (Doanh thu thuần 10) - 126,172,461 (Giá vốn 11) = 9,227,194
  Thực tế Mã 20 = 9,227,194
  -> PASS

RULE IS_003 (LNST):
  4,059,735 (LNTT 50) - 1,013,626 (Thuế 51) + 62,857 (Thuế hoãn lại 52) = 3,108,966
  Thực tế Mã 60 = 3,108,966
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  3,712,516 (Cổ đông mẹ 61) + -603,550 (NCI 62) = 3,108,966
  Thực tế LNST Mã 60 = 3,108,966
  -> PASS

RULE CF_001 (LCTT thuần):
  8,199,524 (HĐKD 20) + -11,891,919 (HĐĐT 30) + -1,922,189 (HĐTC 40) = -5,614,584
  Thực tế Mã 50 = -5,614,584
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  81,748,666 (Đầu kỳ 60) + -5,614,584 (LCTT thuần 50) + -144,284 (FX 61) = 75,989,798
  Thực tế Mã 70 = 75,989,798
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 75,989,798 == Tiền cuối kỳ LCTT Mã 70: 75,989,798
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 75,989,798 == Thuyết minh Tiền V.1: 75,989,798
  -> PASS
```
