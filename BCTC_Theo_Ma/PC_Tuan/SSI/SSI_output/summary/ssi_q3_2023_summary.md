# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC SSI Q3/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (SSI)  
**Kỳ báo cáo:** Q3 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 22:13:16  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 121,705,147,943 VND (121.71 tỷ VND).
- **Doanh thu thuần (Mã 10):** **8,433,181,172 VND** (8.43 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-1,932,805,739,779 VND** (-1,932.81 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,941,238,920,951 VND** (1,941.24 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **23019.06%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **357,323,889,492 VND** (357.32 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **357,323,889,492 VND** (357.32 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **597,863,565,817 VND (597.86 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **55,282,453,823,045 VND** (55,282.45 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **22,707,754,444,259 VND** (22,707.75 tỷ VND), chiếm **41.08%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 51,715,358,215,514 VND (51,715.36 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **51,715,358,215,514 VND** (51,715.36 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 249,079,252,384 VND (249.08 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 249,079,252,384 VND (249.08 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(51,466,278,963,130) VND (-51,466.28 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-2.266x**.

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
  51,841,642,743,087 (Mã 100) + 3,440,811,079,958 (Mã 200) = 55,282,453,823,045
  Thực tế Mã 270 = 55,282,453,823,045
  -> PASS

RULE BS_002 (Nguồn vốn):
  32,574,699,378,786 (Mã 300) + 22,707,754,444,259 (Mã 400) = 55,282,453,823,045
  Thực tế Mã 440 = 55,282,453,823,045
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 55,282,453,823,045 == Tổng nguồn vốn (440): 55,282,453,823,045
  -> PASS

RULE DEBT_001 (Nợ vay):
  249,079,252,384 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 249,079,252,384
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  1,941,238,920,951 (Doanh thu HĐ 20) - 652,671,311,551 (Chi phí HĐ 40) + 29,898,662,962 (Doanh thu TC 50) - 357,323,889,492 (Chi phí TC 60) - 81,045,034,860 (Chi phí QL 62) = 880,097,348,010
  Thực tế Mã 70 = 880,097,348,010
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  880,097,348,010 (Kết quả HĐ 70) + 217,634,311 (Kết quả khác 80) = 880,314,982,321
  Thực tế Mã 90 = 880,314,982,321
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  880,314,982,321 (LNTT 90) - 170,191,177,164 (Thuế TNDN 100) = 710,123,805,157
  Thực tế Mã 200 = 710,123,805,157
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông CTCK):
  711,105,631,883 (Cổ đông mẹ 201) + -981,826,726 (NCI 203) = 710,123,805,157
  Thực tế LNST Mã 200 = 710,123,805,157
  -> PASS

RULE CF_001 (LCTT thuần):
  597,863,565,817 (HĐKD 20) + 824,632,343,477 (HĐĐT 30) + -14,590,908,918 (HĐTC 40) = 1,407,905,000,376
  Thực tế Mã 50 = 1,407,905,000,376
  -> PASS
```
