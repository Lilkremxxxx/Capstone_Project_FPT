# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC NKG Q4/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (NKG)  
**Kỳ báo cáo:** Q4 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-30 14:33:35  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 3,418,143,236,980 VND (3,418.14 tỷ VND).
- **Doanh thu thuần (Mã 10):** **3,418,143,236,980 VND** (3,418.14 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **3,110,685,264,116 VND** (3,110.69 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **307,457,972,864 VND** (307.46 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **8.99%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **153,983,317,637 VND** (153.98 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **153,983,317,637 VND** (153.98 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **52,068,530,865 VND (52.07 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **7,543,560,778,980 VND** (7,543.56 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **3,181,147,833,886 VND** (3,181.15 tỷ VND), chiếm **42.17%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 219,161,716,845 VND (219.16 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 369,526,402,595 VND (369.53 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **588,688,119,440 VND** (588.69 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 2,150,334,131,801 VND (2,150.33 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 2,520,048,120,256 VND (2,520.05 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 482,405,018,648 VND (482.41 tỷ VND).
- **Tổng nợ vay:** 3,002,453,138,904 VND (3,002.45 tỷ VND).
- **Nợ vay ròng (Net Debt):** **2,413,765,019,464 VND (2,413.77 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.759x**.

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
  4,272,731,990,700 (Mã 100) + 3,270,828,788,280 (Mã 200) = 7,543,560,778,980
  Thực tế Mã 270 = 7,543,560,778,980
  -> PASS

RULE BS_002 (Nguồn vốn):
  4,362,412,945,094 (Mã 300) + 3,181,147,833,886 (Mã 400) = 7,543,560,778,980
  Thực tế Mã 440 = 7,543,560,778,980
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 7,543,560,778,980 == Tổng nguồn vốn (440): 7,543,560,778,980
  -> PASS

RULE DEBT_001 (Nợ vay):
  2,520,048,120,256 (Vay ngắn hạn 320) + 482,405,018,648 (Vay dài hạn 338) = 3,002,453,138,904
  -> PASS

RULE IS_001 (Doanh thu thuần):
  3,418,143,236,980 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 3,418,143,236,980
  Thực tế Mã 10 = 3,418,143,236,980
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  3,418,143,236,980 (Doanh thu thuần 10) - 3,110,685,264,116 (Giá vốn 11) = 307,457,972,864
  Thực tế Mã 20 = 307,457,972,864
  -> PASS

RULE IS_003 (LNST):
  170,981,726,590 (LNTT 50) - 16,802,010,838 (Thuế 51) - 196,398,115 (Thuế hoãn lại 52) = 153,983,317,637
  Thực tế Mã 60 = 153,983,317,637
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  153,983,317,637 (Cổ đông mẹ 61) + 0 (NCI 62) = 153,983,317,637
  Thực tế LNST Mã 60 = 153,983,317,637
  -> PASS

RULE CF_001 (LCTT thuần):
  52,068,530,865 (HĐKD 20) + 334,226,318,852 (HĐĐT 30) + -243,808,406,664 (HĐTC 40) = 142,486,443,053
  Thực tế Mã 50 = 142,486,443,053
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  76,042,177,746 (Đầu kỳ 60) + 142,486,443,053 (LCTT thuần 50) + 633,096,046 (FX 61) = 219,161,716,845
  Thực tế Mã 70 = 219,161,716,845
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 219,161,716,845 == Tiền cuối kỳ LCTT Mã 70: 219,161,716,845
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 219,161,716,845 == Thuyết minh Tiền V.1: 219,161,716,845
  -> PASS
```
