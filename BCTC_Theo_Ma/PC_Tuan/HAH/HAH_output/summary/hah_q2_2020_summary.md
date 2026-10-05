# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC HAH Q2/2020
**Đơn vị:** CÔNG TY CỔ PHẦN (HAH)  
**Kỳ báo cáo:** Q2 năm 2020  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-10-01 16:15:19  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 541,626,543,443 VND (541.63 tỷ VND).
- **Doanh thu thuần (Mã 10):** **541,626,543,443 VND** (541.63 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **427,557,470,666 VND** (427.56 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **114,069,072,777 VND** (114.07 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **21.06%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **70,296,151,304 VND** (70.30 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **65,615,163,069 VND** (65.62 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **4,680,988,235 VND** (4.68 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **132,951,092,923 VND (132.95 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **1,954,057,576,246 VND** (1,954.06 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **1,259,495,014,684 VND** (1,259.50 tỷ VND), chiếm **64.46%** tổng nguồn vốn.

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
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 84,920,789,274 VND (84.92 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 327,030,985,817 VND (327.03 tỷ VND).
- **Tổng nợ vay:** 411,951,775,091 VND (411.95 tỷ VND).
- **Nợ vay ròng (Net Debt):** **411,951,775,091 VND (411.95 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.327x**.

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
  681,383,770,477 (Mã 100) + 1,272,673,805,769 (Mã 200) = 1,954,057,576,246
  Thực tế Mã 270 = 1,954,057,576,246
  -> PASS

RULE BS_002 (Nguồn vốn):
  694,562,561,562 (Mã 300) + 1,259,495,014,684 (Mã 400) = 1,954,057,576,246
  Thực tế Mã 440 = 1,954,057,576,246
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 1,954,057,576,246 == Tổng nguồn vốn (440): 1,954,057,576,246
  -> PASS

RULE DEBT_001 (Nợ vay):
  84,920,789,274 (Vay ngắn hạn 320) + 327,030,985,817 (Vay dài hạn 338) = 411,951,775,091
  -> PASS

RULE IS_001 (Doanh thu thuần):
  541,626,543,443 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 541,626,543,443
  Thực tế Mã 10 = 541,626,543,443
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  541,626,543,443 (Doanh thu thuần 10) - 427,557,470,666 (Giá vốn 11) = 114,069,072,777
  Thực tế Mã 20 = 114,069,072,777
  -> PASS

RULE IS_003 (LNST):
  81,909,533,265 (LNTT 50) - 11,613,381,961 (Thuế 51) - 0 (Thuế hoãn lại 52) = 70,296,151,304
  Thực tế Mã 60 = 70,296,151,304
  -> PASS

RULE IS_004 (Cơ cấu LNST Cổ đông):
  65,615,163,069 (Cổ đông mẹ 61) + 4,680,988,235 (NCI 62) = 70,296,151,304
  Thực tế LNST Mã 60 = 70,296,151,304
  -> PASS

RULE CF_001 (LCTT thuần):
  132,951,092,923 (HĐKD 20) + -229,855,178,831 (HĐĐT 30) + 58,249,749,120 (HĐTC 40) = -38,654,336,788
  Thực tế Mã 50 = -38,654,336,788
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  243,326,890,100 (Đầu kỳ 60) + -38,654,336,788 (LCTT thuần 50) + -189,402,932 (FX 61) = 204,483,150,380
  Thực tế Mã 70 = 204,483,150,380
  -> PASS
```
