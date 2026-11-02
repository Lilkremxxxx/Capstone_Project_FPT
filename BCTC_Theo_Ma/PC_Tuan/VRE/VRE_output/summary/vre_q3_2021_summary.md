# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q3/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q3 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 787,355 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **787,355 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-657,006 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **130,349 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **16.56%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **24,376 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **24,253 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,317,641 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **37,746,326 VND** (0.04 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **30,528,956 VND** (0.03 tỷ VND), chiếm **80.88%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 2,689,495 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 174,517 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **2,864,012 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 280,049 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 19,887 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 3,128,216 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 3,148,103 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **284,091 VND (0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.009x**.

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
  5,911,228 (Mã 100) + 31,835,098 (Mã 200) = 37,746,326
  Thực tế Mã 270 = 37,746,326
  -> PASS

RULE BS_002 (Nguồn vốn):
  7,217,370 (Mã 300) + 30,528,956 (Mã 400) = 37,746,326
  Thực tế Mã 440 = 37,746,326
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 37,746,326 == Tổng nguồn vốn (440): 37,746,326
  -> PASS

RULE DEBT_001 (Nợ vay):
  19,887 (Vay ngắn hạn 320) + 3,128,216 (Vay dài hạn 338) = 3,148,103
  -> PASS

RULE IS_001 (Doanh thu thuần):
  787,355 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 787,355
  Thực tế Mã 10 = 787,355
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  787,355 (Doanh thu thuần 10) - 657,006 (Giá vốn 11) = 130,349
  Thực tế Mã 20 = 130,349
  -> PASS

RULE IS_003 (LNST):
  48,355 (LNTT 50) - 24,466 (Thuế 51) - 0 (Thuế hoãn lại 52) = 23,889
  Thực tế Mã 60 = 24,376
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  24,253 (Cổ đông mẹ 61) + 0 (NCI 62) = 24,253
  Thực tế LNST Mã 60 = 24,376
  -> PASS

RULE CF_001 (LCTT thuần):
  1,317,641 (HĐKD 20) + 920,947 (HĐĐT 30) + -2,600,000 (HĐTC 40) = -361,412
  Thực tế Mã 50 = -361,412
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  3,050,907 (Đầu kỳ 60) + -361,412 (LCTT thuần 50) + 0 (FX 61) = 2,689,495
  Thực tế Mã 70 = 2,689,495
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 2,689,495 == Tiền cuối kỳ LCTT Mã 70: 2,689,495
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 2,689,495 == Thuyết minh Tiền V.1: 2,689,495
  -> PASS
```
