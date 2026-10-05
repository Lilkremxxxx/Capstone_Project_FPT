# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC HSG Q3/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (HSG)  
**Kỳ báo cáo:** Q3 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 16:59:07  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 8,825,360,498,716 VND (8,825.36 tỷ VND).
- **Doanh thu thuần (Mã 10):** **8,645,778,239,905 VND** (8,645.78 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **7,753,682,842,081 VND** (7,753.68 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **892,095,397,824 VND** (892.10 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **10.32%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **14,160,722,492 VND** (14.16 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **14,147,544,591 VND** (14.15 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **13,177,901 VND** (0.01 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **375,194,794,682 VND (375.19 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **16,526,632,361,451 VND** (16,526.63 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **10,367,077,669,762 VND** (10,367.08 tỷ VND), chiếm **62.73%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 713,056,792,906 VND (713.06 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 25,600,152,257 VND (25.60 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **738,656,945,163 VND** (738.66 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 6,248,833,938,384 VND (6,248.83 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 17,436,803,784 VND (17.44 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 17,436,803,784 VND (17.44 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(721,220,141,379) VND (-721.22 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.070x**.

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
  10,125,439,964,874 (Mã 100) + 6,401,192,396,577 (Mã 200) = 16,526,632,361,451
  Thực tế Mã 270 = 16,526,632,361,451
  -> PASS

RULE BS_002 (Nguồn vốn):
  6,159,554,691,689 (Mã 300) + 10,367,077,669,762 (Mã 400) = 16,526,632,361,451
  Thực tế Mã 440 = 16,526,632,361,451
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 16,526,632,361,451 == Tổng nguồn vốn (440): 16,526,632,361,451
  -> PASS

RULE DEBT_001 (Nợ vay):
  17,436,803,784 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 17,436,803,784
  -> PASS

RULE IS_001 (Doanh thu thuần):
  8,825,360,498,716 (Doanh thu gộp 01) - 179,582,258,811 (Giảm trừ 02) = 8,645,778,239,905
  Thực tế Mã 10 = 8,645,778,239,905
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  8,645,778,239,905 (Doanh thu thuần 10) - 7,753,682,842,081 (Giá vốn 11) = 892,095,397,824
  Thực tế Mã 20 = 892,095,397,824
  -> PASS

RULE IS_003 (LNST):
  12,206,399,840 (LNTT 50) - 22,887,270,833 (Thuế 51) + 24,841,593,485 (Thuế hoãn lại 52) = 14,160,722,492
  Thực tế Mã 60 = 14,160,722,492
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  14,147,544,591 (Cổ đông mẹ 61) + 13,177,901 (NCI 62) = 14,160,722,492
  Thực tế LNST Mã 60 = 14,160,722,492
  -> PASS

RULE CF_001 (LCTT thuần):
  375,194,794,682 (HĐKD 20) + -175,302,596,145 (HĐĐT 30) + 183,029,636,650 (HĐTC 40) = 382,921,835,187
  Thực tế Mã 50 = 382,921,835,187
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  330,134,957,719 (Đầu kỳ 60) + 382,921,835,187 (LCTT thuần 50) + 0 (FX 61) = 713,056,792,906
  Thực tế Mã 70 = 713,056,792,906
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 713,056,792,906 == Tiền cuối kỳ LCTT Mã 70: 713,056,792,906
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 713,056,792,906 == Thuyết minh Tiền V.1: 713,056,792,906
  -> PASS
```
