# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q3/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q3 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 22:43:49  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 104,729,290,610 VND (104.73 tỷ VND).
- **Doanh thu thuần (Mã 10):** **5,679,144,335 VND** (5.68 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-4,170,988,907,564 VND** (-4,170.99 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **4,176,668,051,899 VND** (4,176.67 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **73543.97%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **698,013,180,762 VND** (698.01 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **698,013,180,762 VND** (698.01 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(606,190,994,899) VND (-606.19 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **100,711,847,158,732 VND** (100,711.85 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **31,255,465,832,917 VND** (31,255.47 tỷ VND), chiếm **31.03%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 98,043,943,564,098 VND (98,043.94 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **98,043,943,564,098 VND** (98,043.94 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 46,469,846,936 VND (46.47 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 46,469,846,936 VND (46.47 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(97,997,473,717,162) VND (-97,997.47 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-3.135x**.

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
- **Tổng số quy tắc kiểm định đạt:** **7/7** quy tắc.

```text
RULE BS_001 (Tài sản):
  98,345,421,485,296 (Mã 100) + 2,366,425,673,436 (Mã 200) = 100,711,847,158,732
  Thực tế Mã 270 = 100,711,847,158,732
  -> PASS

RULE BS_002 (Nguồn vốn):
  69,456,381,325,815 (Mã 300) + 31,255,465,832,917 (Mã 400) = 100,711,847,158,732
  Thực tế Mã 440 = 100,711,847,158,732
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 100,711,847,158,732 == Tổng nguồn vốn (440): 100,711,847,158,732
  -> PASS

RULE DEBT_001 (Nợ vay):
  46,469,846,936 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 46,469,846,936
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  1,834,918,059,122 (LNTT 90) - 359,319,389,506 (Thuế TNDN 100) = 1,475,598,669,616
  Thực tế Mã 200 = 1,475,598,669,616
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  1,475,127,883,911 (Cổ đông mẹ 201) + 470,785,705 (NCI 203) = 1,475,598,669,616
  Thực tế LNST Mã 200 = 1,475,598,669,616
  -> PASS

RULE CF_001 (LCTT thuần):
  -606,190,994,899 (HĐKD 20) + -29,630,000,000 (HĐĐT 30) + -153,576,149,774 (HĐTC 40) = -789,397,144,673
  Thực tế Mã 50 = -789,397,144,673
  -> PASS
```
