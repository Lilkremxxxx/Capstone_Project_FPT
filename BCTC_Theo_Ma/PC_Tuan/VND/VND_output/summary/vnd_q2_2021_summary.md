# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VND Q2/2021
**Đơn vị:** CÔNG TY CỔ PHẦN (VND)  
**Kỳ báo cáo:** Q2 năm 2021  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-02 16:32:39  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 213,328,678,821 VND (213.33 tỷ VND).
- **Doanh thu thuần (Mã 10):** **2,054,365,091 VND** (2.05 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **8,879,800,802 VND** (8.88 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **2,217,689,907,715 VND** (2,217.69 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **107950.14%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **183,411,112,929 VND** (183.41 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **237,619,980 VND** (0.24 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **134,474,643,613 VND** (134.47 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **2,830,798,207,959 VND (2,830.80 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **22,522,563,238,696 VND** (22,522.56 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **4,834,339,673,488 VND** (4,834.34 tỷ VND), chiếm **21.46%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 0 VND (0.00 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 0 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **0 VND** (0.00 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,928,089,655 VND (1.93 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 1,928,089,655 VND (1.93 tỷ VND).
- **Nợ vay ròng (Net Debt):** **1,928,089,655 VND (1.93 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.000x**.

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
- **Tổng số quy tắc kiểm định đạt:** **8/8** quy tắc.

```text
RULE BS_001 (Tài sản):
  21,351,443,737,628 (Mã 100) + 1,171,119,501,068 (Mã 200) = 22,522,563,238,696
  Thực tế Mã 270 = 22,522,563,238,696
  -> PASS

RULE BS_002 (Nguồn vốn):
  17,688,223,565,208 (Mã 300) + 4,834,339,673,488 (Mã 400) = 22,522,563,238,696
  Thực tế Mã 440 = 22,522,563,238,696
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 22,522,563,238,696 == Tổng nguồn vốn (440): 22,522,563,238,696
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,928,089,655 (Vay ngắn hạn 320) + 0 (Vay dài hạn 338) = 1,928,089,655
  -> PASS

RULE IS_001 (Kết quả hoạt động kinh doanh CTCK):
  2,217,689,907,715 (Doanh thu HĐ 20) - 716,139,317,558 (Chi phí HĐ 40) + 8,458,515,940 (Doanh thu TC 50) - 183,411,112,929 (Chi phí TC 60) - 134,474,643,613 (Chi phí QL 62) = 1,192,123,349,555
  Thực tế Mã 70 = 1,192,123,349,555
  -> PASS

RULE IS_002 (Lợi nhuận trước thuế CTCK):
  1,192,123,349,555 (Kết quả HĐ 70) + -177,690,212 (Kết quả khác 80) = 1,191,945,659,343
  Thực tế Mã 90 = 1,191,945,659,343
  -> PASS

RULE IS_003 (Lợi nhuận sau thuế CTCK):
  1,191,945,659,343 (LNTT 90) - 242,188,260,265 (Thuế TNDN 100) = 949,757,399,078
  Thực tế Mã 200 = 949,757,399,078
  -> PASS

RULE CF_001 (LCTT thuần):
  2,830,798,207,959 (HĐKD 20) + 1,091,688,481,742 (HĐĐT 30) + 2,778,735,353 (HĐTC 40) = 3,925,265,425,054
  Thực tế Mã 50 = 3,925,265,425,054
  -> PASS
```
