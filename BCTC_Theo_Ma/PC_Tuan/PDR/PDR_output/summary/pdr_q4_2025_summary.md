# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q4/2025
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q4 năm 2025  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 360,578,573,688 VND (360.58 tỷ VND).
- **Doanh thu thuần (Mã 10):** **360,578,573,688 VND** (360.58 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-70,498,026,992 VND** (-70.50 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **290,080,546,696 VND** (290.08 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **80.45%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **313,327,136,627 VND** (313.33 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **0 VND** (0.00 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-415,439,836 VND** (-0.42 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **(460,473,471,379) VND (-460.47 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **27,271,280,094,447 VND** (27,271.28 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **12,423,938,520,507 VND** (12,423.94 tỷ VND), chiếm **45.56%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 375,924,179,668 VND (375.92 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 115,370,299,200 VND (115.37 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **491,294,478,868 VND** (491.29 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 16,714,675,448,271 VND (16,714.68 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 0 VND (0.00 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 0 VND (0.00 tỷ VND).
- **Tổng nợ vay:** 0 VND (0.00 tỷ VND).
- **Nợ vay ròng (Net Debt):** **(491,294,478,868) VND (-491.29 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **-0.040x**.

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
- **Tổng số quy tắc kiểm định đạt:** **10/11** quy tắc.

```text
RULE BS_001 (Tài sản):
  24,175,702,852,037 (Mã 100) + 3,095,577,242,410 (Mã 200) = 27,271,280,094,447
  Thực tế Mã 270 = 27,271,280,094,447
  -> PASS

RULE BS_002 (Nguồn vốn):
  14,847,341,573,940 (Mã 300) + 12,423,938,520,507 (Mã 400) = 27,271,280,094,447
  Thực tế Mã 440 = 27,271,280,094,447
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 27,271,280,094,447 == Tổng nguồn vốn (440): 27,271,280,094,447
  -> PASS

RULE IS_001 (Doanh thu thuần):
  360,578,573,688 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 360,578,573,688
  Thực tế Mã 10 = 360,578,573,688
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  360,578,573,688 (Doanh thu thuần 10) - 70,498,026,992 (Giá vốn 11) = 290,080,546,696
  Thực tế Mã 20 = 290,080,546,696
  -> PASS

RULE IS_003 (LNST):
  368,573,645,629 (LNTT 50) - 53,270,434,849 (Thuế 51) - 1,976,074,153 (Thuế hoãn lại 52) = 313,327,136,627
  Thực tế Mã 60 = 313,327,136,627
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  0 (Cổ đông mẹ 61) + -415,439,836 (NCI 62) = -415,439,836
  Thực tế LNST Mã 60 = 313,327,136,627
  -> FAIL (Lệch: 313,742,576,463 VND)

RULE CF_001 (LCTT thuần):
  -460,473,471,379 (HĐKD 20) + -409,413,296,050 (HĐĐT 30) + 1,129,812,050,127 (HĐTC 40) = 259,925,282,698
  Thực tế Mã 50 = 259,925,282,698
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  115,998,896,970 (Đầu kỳ 60) + 259,925,282,698 (LCTT thuần 50) + 0 (FX 61) = 375,924,179,668
  Thực tế Mã 70 = 375,924,179,668
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 375,924,179,668 == Tiền cuối kỳ LCTT Mã 70: 375,924,179,668
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 375,924,179,668 == Thuyết minh Tiền V.1: 375,924,179,668
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
