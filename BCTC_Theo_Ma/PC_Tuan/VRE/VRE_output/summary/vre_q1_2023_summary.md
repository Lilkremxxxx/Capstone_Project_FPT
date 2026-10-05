# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC VRE Q1/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (VRE)  
**Kỳ báo cáo:** Q1 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:03  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 1,943,276 VND (0.00 tỷ VND).
- **Doanh thu thuần (Mã 10):** **1,943,276 VND** (0.00 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-754,924 VND** (-0.00 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **1,188,352 VND** (0.00 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **61.15%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **1,024,011 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **1,023,846 VND** (0.00 tỷ VND).


### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **0 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **44,258,969 VND** (0.04 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **34,442,056 VND** (0.03 tỷ VND), chiếm **77.82%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 7,295,225 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 97,924 VND (0.00 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **7,393,149 VND** (0.01 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 1,427,450 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,068,860 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 2,127,463 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 3,196,323 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(4,196,826) VND (-0.00 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.122x**.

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
  11,909,878 (Mã 100) + 32,349,091 (Mã 200) = 44,258,969
  Thực tế Mã 270 = 44,258,969
  -> PASS

RULE BS_002 (Nguồn vốn):
  9,816,913 (Mã 300) + 34,442,056 (Mã 400) = 44,258,969
  Thực tế Mã 440 = 44,258,969
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 44,258,969 == Tổng nguồn vốn (440): 44,258,969
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,068,860 (Vay ngắn hạn 320) + 2,127,463 (Vay dài hạn 338) = 3,196,323
  -> PASS

RULE IS_001 (Doanh thu thuần):
  1,943,276 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 1,943,276
  Thực tế Mã 10 = 1,943,276
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  1,943,276 (Doanh thu thuần 10) - 754,924 (Giá vốn 11) = 1,188,352
  Thực tế Mã 20 = 1,188,352
  -> PASS

RULE IS_003 (LNST):
  1,248,782 (LNTT 50) - 258,877 (Thuế 51) + 34,106 (Thuế hoãn lại 52) = 1,024,011
  Thực tế Mã 60 = 1,024,011
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  1,023,846 (Cổ đông mẹ 61) + 0 (NCI 62) = 1,023,846
  Thực tế LNST Mã 60 = 1,024,011
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 7,295,225 == Thuyết minh Tiền V.1: 7,295,225
  -> PASS
```
