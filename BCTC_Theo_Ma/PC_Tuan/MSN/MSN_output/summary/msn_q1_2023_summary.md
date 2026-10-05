# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q1/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q1 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 00:52:47  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 18,706,227 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **18,706,227 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **13,620,060 VND** (0.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **5,086,167 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **27.19%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **439,451 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **214,915 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **224,536 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(341,592) VND (-0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **145,783,619 VND** (0.15 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **37,106,108 VND** (0.04 tỷ VND), chiếm **25.45%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 16,203,728 VND (0.02 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 4,790,093 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **20,993,821 VND** (0.02 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 13,657,155 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 31,148 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 31,148 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(20,962,673) VND (-0.02 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.565x**.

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
  51,583,262 (Mã 100) + 94,200,357 (Mã 200) = 145,783,619
  Thực tế Mã 270 = 145,783,619
  -> PASS

RULE BS_002 (Nguồn vốn):
  108,677,511 (Mã 300) + 37,106,108 (Mã 400) = 145,783,619
  Thực tế Mã 440 = 145,783,619
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 145,783,619 == Tổng nguồn vốn (440): 145,783,619
  -> PASS

RULE DEBT_001 (Nợ vay):
  31,148 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 31,148
  -> PASS

RULE IS_001 (Doanh thu thuần):
  18,706,227 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 18,706,227
  Thực tế Mã 10 = 18,706,227
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  18,706,227 (Doanh thu thuần 10) - 13,620,060 (Giá vốn 11) = 5,086,167
  Thực tế Mã 20 = 5,086,167
  -> PASS

RULE IS_003 (LNST):
  581,345 (LNTT 50) - 218,546 (Thuế 51) + 76,652 (Thuế hoãn lại 52) = 439,451
  Thực tế Mã 60 = 439,451
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  214,915 (Cổ đông mẹ 61) + 224,536 (NCI 62) = 439,451
  Thực tế LNST Mã 60 = 439,451
  -> PASS

RULE CF_001 (LCTT thuần):
  -341,592 (HĐKD 20) + -2,582,347 (HĐĐT 30) + 5,279,380 (HĐTC 40) = 2,355,441
  Thực tế Mã 50 = 2,355,441
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  13,853,100 (Đầu kỳ 60) + 2,355,441 (LCTT thuần 50) + -4,813 (FX 61) = 16,203,728
  Thực tế Mã 70 = 16,203,728
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 16,203,728 == Tiền cuối kỳ LCTT Mã 70: 16,203,728
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 16,203,728 == Thuyết minh Tiền V.1: 16,203,728
  -> PASS
```
