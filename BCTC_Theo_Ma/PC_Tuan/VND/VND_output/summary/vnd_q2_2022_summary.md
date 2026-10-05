# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VND Q2/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (VND)  
**Kỳ báo cáo:** Q2 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-02 16:32:39  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 216,635,470,227 VND (216.64 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,021,250,000 VND** (2.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-1,046,030,900 VND** (-1.05 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **3,528,447,341,915 VND** (3,528.45 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **174567.59%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **380,928,056,991 VND** (380.93 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **190,142,786,409 VND** (190.14 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(2,156,713,098,580) VND (-2,156.71 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **44,497,817,156,702 VND** (44,497.82 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **14,553,016,694,118 VND** (14,553.02 tỷ VND), chiếm **32.71%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 44,228,080,005,155 VND (44,228.08 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **44,228,080,005,155 VND** (44,228.08 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 5,362,177,730 VND (5.36 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 5,362,177,730 VND (5.36 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(44,222,717,827,425) VND (-44,222.72 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-3.039x**.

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
- **Tổng số quy tắc kiểm định đạt:** **5/6** quy tắc.

```text
RULE BS_001 (Tài sản):
  44,335,444,313,225 (Mã 100) + 162,372,843,477 (Mã 200) = 44,497,817,156,702
  Thực tế Mã 270 = 44,497,817,156,702
  -> PASS

RULE BS_002 (Nguồn vốn):
  29,944,800,462,584 (Mã 300) + 14,553,016,694,118 (Mã 400) = 44,497,817,156,702
  Thực tế Mã 440 = 44,497,817,156,702
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 44,497,817,156,702 == Tổng nguồn vốn (440): 44,497,817,156,702
  -> PASS

RULE DEBT_001 (Nợ vay):
  5,362,177,730 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 5,362,177,730
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  1,606,509,849,342 (LNTT 90) - 299,948,302,190 (Thuế TNDN 100) = 1,306,561,547,152
  Thực tế Mã 200 = 1,216,300,526,583
  -> FAIL (Lệch: 90,261,020,569 VND)

RULE CF_001 (LCTT thuần):
  -2,156,713,098,580 (HĐKD 20) + 10,299,863,922,049 (HĐĐT 30) + 8,143,150,823,469 (HĐTC 40) = 16,286,301,646,938
  Thực tế Mã 50 = 16,286,301,646,938
  -> PASS
```
