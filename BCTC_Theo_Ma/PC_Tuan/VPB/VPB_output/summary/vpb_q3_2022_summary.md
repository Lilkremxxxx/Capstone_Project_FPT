# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VPB Q3/2022
**Đơn vị:** CÔNG TY CỔ PHẦN (VPB)  
**Kỳ báo cáo:** Q3 năm 2022  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-05 16:56:16  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 15,858,353 VND (0.02 tỷ VND).
- **Doanh thu thuần (Mã 10):** **15,858,353 VND** (0.02 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **5,473,452 VND** (0.01 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **10,384,901 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **65.49%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **3,542,430 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **3,354,977 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **187,453 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(15,008,631) VND (-0.02 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **595,901,874 VND** (0.60 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **102,366,254 VND** (0.10 tỷ VND), chiếm **17.18%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 0 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **0 VND (0.00 tỷ VND)**.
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
- **Tổng số quy tắc kiểm định đạt:** **7/7** quy tắc.

```text
RULE BS_002 (Nguồn vốn):
  493,535,620 (Mã 300) + 102,366,254 (Mã 400) = 595,901,874
  Thực tế Mã 440 = 595,901,874
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 595,901,874 == Tổng nguồn vốn (440): 595,901,874
  -> PASS

RULE IS_001 (Doanh thu thuần):
  15,858,353 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 15,858,353
  Thực tế Mã 10 = 15,858,353
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  15,858,353 (Doanh thu thuần 10) - 5,473,452 (Giá vốn 11) = 10,384,901
  Thực tế Mã 20 = 10,384,901
  -> PASS

RULE IS_003 (LNST):
  4,514,000 (LNTT 50) - 971,570 (Thuế 51) - 0 (Thuế hoãn lại 52) = 3,542,430
  Thực tế Mã 60 = 3,542,430
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  3,354,977 (Cổ đông mẹ 61) + 187,453 (NCI 62) = 3,542,430
  Thực tế LNST Mã 60 = 3,542,430
  -> PASS

RULE CF_001 (LCTT thuần):
  -15,008,631 (HĐKD 20) + -172,078 (HĐĐT 30) + 300,000 (HĐTC 40) = -14,880,709
  Thực tế Mã 50 = -14,880,709
  -> PASS
```
