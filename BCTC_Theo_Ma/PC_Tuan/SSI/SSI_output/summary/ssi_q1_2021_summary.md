# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q1/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q1 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 21:15:40  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 172,452,022,085 VND (172.45 tỷ VND).
- **Doanh thu thuần (Mã 10):** **952,900,000 VND** (0.95 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-1,504,626,782,065 VND** (-1,504.63 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,505,579,682,065 VND** (1,505.58 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **157999.76%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **242,936,528,992 VND** (242.94 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **242,936,528,992 VND** (242.94 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **1,053,101,396,822 VND (1,053.10 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **37,623,298,592,745 VND** (37,623.30 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **11,447,215,220,302 VND** (11,447.22 tỷ VND), chiếm **30.43%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 32,807,599,286,482 VND (32,807.60 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **32,807,599,286,482 VND** (32,807.60 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 350,258,024,010 VND (350.26 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 350,258,024,010 VND (350.26 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(32,457,341,262,472) VND (-32,457.34 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-2.835x**.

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
- **Tổng số quy tắc kiểm định đạt:** **9/9** quy tắc.

```text
RULE BS_001 (Tài sản):
  32,861,922,385,458 (Mã 100) + 4,761,376,207,287 (Mã 200) = 37,623,298,592,745
  Thực tế Mã 270 = 37,623,298,592,745
  -> PASS

RULE BS_002 (Nguồn vốn):
  26,176,083,372,443 (Mã 300) + 11,447,215,220,302 (Mã 400) = 37,623,298,592,745
  Thực tế Mã 440 = 37,623,298,592,745
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 37,623,298,592,745 == Tổng nguồn vốn (440): 37,623,298,592,745
  -> PASS

RULE DEBT_001 (Nợ vay):
  350,258,024,010 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 350,258,024,010
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  1,505,579,682,065 (Doanh thu HĐ 20) - 695,599,943,723 (Chi phí HĐ 40) + 11,974,837,543 (Doanh thu TC 50) - 242,936,528,992 (Chi phí TC 60) - 49,827,368,285 (Chi phí QL 62) = 529,190,678,608
  Thực tế Mã 70 = 529,190,678,608
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  529,190,678,608 (Kết quả HĐ 70) + 877,125,851 (Kết quả khác 80) = 530,067,804,459
  Thực tế Mã 90 = 530,067,804,459
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  530,067,804,459 (LNTT 90) - 106,329,041,095 (Thuế TNDN 100) = 423,738,763,364
  Thực tế Mã 200 = 423,738,763,364
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  424,126,623,892 (Cổ đông mẹ 201) + -387,860,528 (NCI 203) = 423,738,763,364
  Thực tế LNST Mã 200 = 423,738,763,364
  -> PASS

RULE CF_001 (LCTT thuần):
  1,053,101,396,822 (HĐKD 20) + 4,812,384,222,934 (HĐĐT 30) + 0 (HĐTC 40) = 5,865,485,619,756
  Thực tế Mã 50 = 5,865,485,619,756
  -> PASS
```
