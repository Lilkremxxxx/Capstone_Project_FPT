# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC MSN Q2/2026
**Đơn vị:** CÔNG TY CỔ PHẦN (MSN)  
**Kỳ báo cáo:** Q2 năm 2026  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-29 04:21:20  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 28,117,678 VND (0.03 tỷ VND).
- **Doanh thu thuần (Mã 10):** **28,117,678 VND** (0.03 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **19,206,828 VND** (0.02 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **8,910,850 VND** (0.01 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **31.69%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **3,799,903 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **3,125,168 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **674,735 VND** (0.00 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **3,184,699 VND (0.00 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **142,957,455 VND** (0.14 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **49,567,025 VND** (0.05 tỷ VND), chiếm **34.67%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 12,128,845 VND (0.01 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 7,934,213 VND (0.01 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **20,063,058 VND** (0.02 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 10,781,573 VND (0.01 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 614,110 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 68,271 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 682,381 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(19,380,677) VND (-0.02 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.391x**.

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
- **Trạng thái Gate:** ❌ CẢNH BÁO: Vi phạm cân đối kế toán cơ bản
- **Tổng số quy tắc kiểm định đạt:** **11/12** quy tắc.

```text
RULE BS_001 (Tài sản):
  42,812,024 (Mã 100) + 100,145,431 (Mã 200) = 142,957,455
  Thực tế Mã 270 = 142,957,455
  -> PASS

RULE BS_002 (Nguồn vốn):
  93,390,430 (Mã 300) + 49,567,025 (Mã 400) = 142,957,455
  Thực tế Mã 440 = 142,957,455
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 142,957,455 == Tổng nguồn vốn (440): 142,957,455
  -> PASS

RULE DEBT_001 (Nợ vay):
  614,110 (Vay ngắn hạn 320) + 68,271 (Vay dài hạn 338) = 682,381
  -> PASS

RULE IS_001 (Doanh thu thuần):
  28,117,678 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 28,117,678
  Thực tế Mã 10 = 28,117,678
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  28,117,678 (Doanh thu thuần 10) - 19,206,828 (Giá vốn 11) = 8,910,850
  Thực tế Mã 20 = 8,910,850
  -> PASS

RULE IS_003 (LNST):
  4,162,770 (LNTT 50) - 365,680 (Thuế 51) + 2,813 (Thuế hoãn lại 52) = 3,799,903
  Thực tế Mã 60 = 3,799,903
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  3,125,168 (Cổ đông mẹ 61) + 674,735 (NCI 62) = 3,799,903
  Thực tế LNST Mã 60 = 3,799,903
  -> PASS

RULE CF_001 (LCTT thuần):
  3,184,699 (HĐKD 20) + -6,240,112 (HĐĐT 30) + 2,475,049 (HĐTC 40) = -580,364
  Thực tế Mã 50 = -580,364
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  12,128,845 (Đầu kỳ 60) + -580,364 (LCTT thuần 50) + 2,171 (FX 61) = 11,550,652
  Thực tế Mã 70 = 11,550,652
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 12,128,845 == Tiền cuối kỳ LCTT Mã 70: 11,550,652
  -> FAIL (Lệch: 578,193 VND)

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 12,128,845 == Thuyết minh Tiền V.1: 12,128,845
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
