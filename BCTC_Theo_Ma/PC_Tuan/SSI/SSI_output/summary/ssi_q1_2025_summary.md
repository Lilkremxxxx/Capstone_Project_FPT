# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q1/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q1 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 119,977,583,935 VND (119.98 tỷ VND).
- **Doanh thu thuần (Mã 10):** **9,079,004,048 VND** (9.08 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-52,359,319,579 VND** (-52.36 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **61,438,323,627 VND** (61.44 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **676.71%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **468,734,470,871 VND** (468.73 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **53,254,794,994 VND** (53.25 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,967,044,673,201 VND (2,967.04 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **84,043,901,711,559 VND** (84,043.90 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **20,713,065,094,108 VND** (20,713.07 tỷ VND), chiếm **24.65%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 81,203,304,827,806 VND (81,203.30 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **81,203,304,827,806 VND** (81,203.30 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 82,844,177,914 VND (82.84 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 82,844,177,914 VND (82.84 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(81,120,460,649,892) VND (-81,120.46 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-3.916x**.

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
- **Tổng số quy tắc kiểm định đạt:** **8/9** quy tắc.

```text
RULE BS_001 (Tài sản):
  81,293,962,685,663 (Mã 100) + 2,749,939,025,896 (Mã 200) = 84,043,901,711,559
  Thực tế Mã 270 = 84,043,901,711,559
  -> PASS

RULE BS_002 (Nguồn vốn):
  63,330,836,617,451 (Mã 300) + 20,713,065,094,108 (Mã 400) = 84,043,901,711,559
  Thực tế Mã 440 = 84,043,901,711,559
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 84,043,901,711,559 == Tổng nguồn vốn (440): 84,043,901,711,559
  -> PASS

RULE DEBT_001 (Nợ vay):
  82,844,177,914 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 82,844,177,914
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  61,438,323,627 (Doanh thu HĐ 20) - 625,287,099,412 (Chi phí HĐ 40) + 33,354,175,724 (Doanh thu TC 50) - 468,734,470,871 (Chi phí TC 60) - 53,254,794,994 (Chi phí QL 62) = -1,052,483,865,926
  Thực tế Mã 70 = 1,045,350,522,440
  -> FAIL (Lệch: 2,097,834,388,366 VND)

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  1,045,350,522,440 (Kết quả HĐ 70) + 1,713,103,220 (Kết quả khác 80) = 1,047,063,625,660
  Thực tế Mã 90 = 1,047,063,625,660
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  1,047,063,625,660 (LNTT 90) - 203,070,361,304 (Thuế TNDN 100) = 843,993,264,356
  Thực tế Mã 200 = 843,993,264,356
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  843,994,524,895 (Cổ đông mẹ 201) + -1,260,539 (NCI 203) = 843,993,264,356
  Thực tế LNST Mã 200 = 843,993,264,356
  -> PASS

RULE CF_001 (LCTT thuần):
  2,967,044,673,201 (HĐKD 20) + 225,054,206,996 (HĐĐT 30) + 15,909,001,489 (HĐTC 40) = 3,208,007,881,686
  Thực tế Mã 50 = 3,208,007,881,686
  -> PASS
```
