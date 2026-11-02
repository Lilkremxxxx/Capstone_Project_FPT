# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PVD Q2/2026
**Đơn vị:** CÔNG TY CỔ PHẦN (PVD)  
**Kỳ báo cáo:** Q2 năm 2026  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 06:28:53  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 245,736,302 VND (0.25 tỷ VND).
- **Doanh thu thuần (Mã 10):** **245,730,824 VND** (0.25 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **200,543,656 VND** (0.20 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **45,187,168 VND** (0.05 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **18.39%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **18,272,708 VND** (0.02 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **17,920,760 VND** (0.02 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **351,948 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **3,166,777 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **1,133,747,701 VND** (1.13 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **669,252,098 VND** (0.67 tỷ VND), chiếm **59.03%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 50,115,525 VND (0.05 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 56,301,033 VND (0.06 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **106,416,558 VND** (0.11 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 66,659,768 VND (0.07 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 12,090,692 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 18,266,754 VND (0.02 tỷ VND).
- **Tổng nợ vay:** 30,357,446 VND (0.03 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(76,059,112) VND (-0.08 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.114x**.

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
  409,025,266 (Mã 100) + 724,722,435 (Mã 200) = 1,133,747,701
  Thực tế Mã 270 = 1,133,747,701
  -> PASS

RULE BS_002 (Nguồn vốn):
  464,495,603 (Mã 300) + 669,252,098 (Mã 400) = 1,133,747,701
  Thực tế Mã 440 = 1,133,747,701
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 1,133,747,701 == Tổng nguồn vốn (440): 1,133,747,701
  -> PASS

RULE DEBT_001 (Nợ vay):
  12,090,692 (Vay ngắn hạn 320) + 18,266,754 (Vay dài hạn 338) = 30,357,446
  -> PASS

RULE IS_001 (Doanh thu thuần):
  245,736,302 (Doanh thu gộp 01) - 5,478 (Giảm trừ 02) = 245,730,824
  Thực tế Mã 10 = 245,730,824
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  245,730,824 (Doanh thu thuần 10) - 200,543,656 (Giá vốn 11) = 45,187,168
  Thực tế Mã 20 = 45,187,168
  -> PASS

RULE IS_003 (LNST):
  25,125,007 (LNTT 50) - 7,078,799 (Thuế 51) + 226,500 (Thuế hoãn lại 52) = 18,272,708
  Thực tế Mã 60 = 18,272,708
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  17,920,760 (Cổ đông mẹ 61) + 351,948 (NCI 62) = 18,272,708
  Thực tế LNST Mã 60 = 18,272,708
  -> PASS

RULE CF_001 (LCTT thuần):
  3,166,777 (HĐKD 20) + -61,655,083 (HĐĐT 30) + 38,905,952 (HĐTC 40) = -19,582,354
  Thực tế Mã 50 = -19,582,354
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  69,842,159 (Đầu kỳ 60) + -19,582,354 (LCTT thuần 50) + -144,280 (FX 61) = 50,115,525
  Thực tế Mã 70 = 50,115,525
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 50,115,525 == Tiền cuối kỳ LCTT Mã 70: 50,115,525
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 50,115,525 == Thuyết minh Tiền V.1: 50,115,525
  -> PASS
```
