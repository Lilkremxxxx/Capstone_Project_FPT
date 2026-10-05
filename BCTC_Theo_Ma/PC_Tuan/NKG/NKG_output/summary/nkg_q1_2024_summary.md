# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q1/2024
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q1 năm 2024  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 12:25:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 5,316,244,691,378 VND (5,316.24 tỷ VND).
- **Doanh thu thuần (Mã 10):** **5,291,094,818,798 VND** (5,291.09 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **4,723,759,260,820 VND** (4,723.76 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **567,335,557,978 VND** (567.34 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **10.72%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **150,109,998,139 VND** (150.11 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **150,109,998,139 VND** (150.11 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(870,507,653,621) VND (-870.51 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **12,992,744,738,370 VND** (12,992.74 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **5,573,183,954,786 VND** (5,573.18 tỷ VND), chiếm **42.89%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 560,811,857,118 VND (560.81 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 216,502,030,107 VND (216.50 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **777,313,887,225 VND** (777.31 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 5,829,737,008,221 VND (5,829.74 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 5,450,878,507,683 VND (5,450.88 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 5,450,878,507,683 VND (5,450.88 tỷ VND).
- **Nợ vay ròng (Net Debt):** **4,673,564,620,458 VND (4,673.56 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.839x**.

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
  10,097,660,724,545 (Mã 100) + 2,895,084,013,825 (Mã 200) = 12,992,744,738,370
  Thực tế Mã 270 = 12,992,744,738,370
  -> PASS

RULE BS_002 (Nguồn vốn):
  7,419,560,783,584 (Mã 300) + 5,573,183,954,786 (Mã 400) = 12,992,744,738,370
  Thực tế Mã 440 = 12,992,744,738,370
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 12,992,744,738,370 == Tổng nguồn vốn (440): 12,992,744,738,370
  -> PASS

RULE DEBT_001 (Nợ vay):
  5,450,878,507,683 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 5,450,878,507,683
  -> PASS

RULE IS_001 (Doanh thu thuần):
  5,316,244,691,378 (Doanh thu gộp 01) - 25,149,872,580 (Giảm trừ 02) = 5,291,094,818,798
  Thực tế Mã 10 = 5,291,094,818,798
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  5,291,094,818,798 (Doanh thu thuần 10) - 4,723,759,260,820 (Giá vốn 11) = 567,335,557,978
  Thực tế Mã 20 = 567,335,557,978
  -> PASS

RULE IS_003 (LNST):
  187,813,611,805 (LNTT 50) - 37,916,997,701 (Thuế 51) + 213,384,035 (Thuế hoãn lại 52) = 150,109,998,139
  Thực tế Mã 60 = 150,109,998,139
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  150,109,998,139 (Cổ đông mẹ 61) + 0 (NCI 62) = 150,109,998,139
  Thực tế LNST Mã 60 = 150,109,998,139
  -> PASS

RULE CF_001 (LCTT thuần):
  -870,507,653,621 (HĐKD 20) + 962,794,121,611 (HĐĐT 30) + -316,485,755,158 (HĐTC 40) = -224,199,287,168
  Thực tế Mã 50 = -224,199,287,168
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  785,479,050,340 (Đầu kỳ 60) + -224,199,287,168 (LCTT thuần 50) + -467,906,054 (FX 61) = 560,811,857,118
  Thực tế Mã 70 = 560,811,857,118
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 560,811,857,118 == Tiền cuối kỳ LCTT Mã 70: 560,811,857,118
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 560,811,857,118 == Thuyết minh Tiền V.1: 560,811,857,118
  -> PASS
```
