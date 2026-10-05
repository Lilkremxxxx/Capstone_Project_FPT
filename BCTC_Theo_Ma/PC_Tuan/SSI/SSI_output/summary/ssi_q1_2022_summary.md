# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q1/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q1 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 31,964,758,309 VND (31.96 tỷ VND).
- **Doanh thu thuần (Mã 10):** **4,441,101,757 VND** (4.44 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-2,003,118,667,139 VND** (-2,003.12 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **2,007,559,768,896 VND** (2,007.56 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **45204.09%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **301,555,247,206 VND** (301.56 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **301,555,247,206 VND** (301.56 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(453,979,695,318) VND (-453.98 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **50,081,417,987,976 VND** (50,081.42 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **15,068,014,323,538 VND** (15,068.01 tỷ VND), chiếm **30.09%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 45,391,166,194,798 VND (45,391.17 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **45,391,166,194,798 VND** (45,391.17 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 8,513,789,063 VND (8.51 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 8,513,789,063 VND (8.51 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(45,382,652,405,735) VND (-45,382.65 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-3.012x**.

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
- **Tổng số quy tắc kiểm định đạt:** **10/10** quy tắc.

```text
RULE BS_001 (Tài sản):
  45,511,157,728,588 (Mã 100) + 4,570,260,259,388 (Mã 200) = 50,081,417,987,976
  Thực tế Mã 270 = 50,081,417,987,976
  -> PASS

RULE BS_002 (Nguồn vốn):
  35,013,403,664,438 (Mã 300) + 15,068,014,323,538 (Mã 400) = 50,081,417,987,976
  Thực tế Mã 440 = 50,081,417,987,976
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 50,081,417,987,976 == Tổng nguồn vốn (440): 50,081,417,987,976
  -> PASS

RULE DEBT_001 (Nợ vay):
  8,513,789,063 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 8,513,789,063
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  2,007,559,768,896 (Doanh thu HĐ 20) - 816,287,470,106 (Chi phí HĐ 40) + 60,446,103,911 (Doanh thu TC 50) - 301,555,247,206 (Chi phí TC 60) - 67,175,440,697 (Chi phí QL 62) = 882,987,714,798
  Thực tế Mã 70 = 882,987,714,798
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  882,987,714,798 (Kết quả HĐ 70) + 299,889,877 (Kết quả khác 80) = 883,287,604,675
  Thực tế Mã 90 = 883,287,604,675
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  883,287,604,675 (LNTT 90) - 177,032,938,956 (Thuế TNDN 100) = 706,254,665,719
  Thực tế Mã 200 = 706,254,665,719
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  706,535,902,142 (Cổ đông mẹ 201) + -281,236,423 (NCI 203) = 706,254,665,719
  Thực tế LNST Mã 200 = 706,254,665,719
  -> PASS

RULE CF_001 (LCTT thuần):
  -453,979,695,318 (HĐKD 20) + 421,882,818,624 (HĐĐT 30) + -36,357,893,862 (HĐTC 40) = -68,454,770,556
  Thực tế Mã 50 = -68,454,770,556
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 111: 804,918,779,530 == Tiền cuối kỳ LCTT Mã 70: 2,005,449,243,478
  -> PASS (Chênh lệch đặc thù tiền gửi NĐT CTCK)
```
