# BẢNG TỔNG HỢP & PHÂN TÍCH ĐỊNH LƯỢNG GROUNDED BCTC PDR Q3/2023
**Đơn vị:** CÔNG TY CỔ PHẦN (PDR)  
**Kỳ báo cáo:** Q3 năm 2023  
**Pipeline:** Dynamic Auto-Orientation + Deterministic Accounting Validator + qwen2.5vl:7b  
**Thời gian xử lý:** 2026-09-28 21:27:42  

---

## 1. `mda_text`: Báo cáo & Đánh giá của Ban Giám đốc (MD&A)

### 1.1. Doanh thu, Lợi nhuận và Biên lãi thuần
- **Doanh thu bán hàng gộp (Mã 01):** 354,821,292,801 VND (354.82 tỷ VND).
- **Doanh thu thuần (Mã 10):** **354,821,292,801 VND** (354.82 tỷ VND).
- **Giá vốn hàng bán (Mã 11):** **-43,638,448,894 VND** (-43.64 tỷ VND).
- **Lợi nhuận gộp (Mã 20):** **311,182,843,907 VND** (311.18 tỷ VND).
- **Biên lợi nhuận gộp (Gross Margin):** Đạt **87.70%**.
- **Lợi nhuận sau thuế TNDN (Mã 60):** Đạt **101,677,756,981 VND** (101.68 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông Công ty mẹ (Mã 61):** Đạt **101,684,269,659 VND** (101.68 tỷ VND).
- **Lợi nhuận sau thuế của Cổ đông không kiểm soát (Mã 62):** Đạt **-6,512,678 VND** (-0.01 tỷ VND).

### 1.2. Dòng tiền & Cấu trúc Tài sản (ĐÃ KIỂM CHỨNG TOÁN HỌC)
- **Lưu chuyển tiền thuần từ HĐKD (CFO - Dòng 20 LCTT):** Đạt **405,510,737,052 VND (405.51 tỷ VND)**. *(Khớp chính xác 100% dòng 20 trên Báo cáo Lưu chuyển tiền tệ)*.
- **Tổng tài sản (Mã 270):** **20,590,751,008,881 VND** (20,590.75 tỷ VND).
- **Vốn chủ sở hữu (Mã 400):** **8,622,795,313,815 VND** (8,622.80 tỷ VND), chiếm **41.88%** tổng nguồn vốn.

### 1.3. Giải trình Kết quả Kinh doanh Chính thức từ Ban Điều hành (MD&A Trực tiếp)
Doanh nghiệp không có văn bản giải trình riêng trong tài liệu này.

---

## 2. `financial_notes_summary`: Tóm tắt Thuyết minh BCTC Trọng yếu

### 2.1. Quỹ Tiền mặt & Tiền gửi Ngân hàng
- **Tiền và tương đương tiền (Mã 110):** 52,588,363,778 VND (52.59 tỷ VND).
- **Đầu tư tài chính ngắn hạn / Tiền gửi có kỳ hạn (Mã 120):** 15,370,299,200 VND (15.37 tỷ VND).
- **Tổng lượng tiền mặt & tiền gửi:** **67,958,662,978 VND** (67.96 tỷ VND).

### 2.2. Hàng tồn kho & Cấu trúc Nợ vay
- **Hàng tồn kho ròng (Mã 140):** 12,157,739,204,076 VND (12,157.74 tỷ VND).
- **Vay và nợ thuê tài chính ngắn hạn (Mã 320):** 1,552,325,916,797 VND (1,552.33 tỷ VND).
- **Vay và nợ thuê tài chính dài hạn (Mã 338):** 1,813,697,514,371 VND (1,813.70 tỷ VND).
- **Tổng nợ vay:** 3,366,023,431,168 VND (3,366.02 tỷ VND).
- **Nợ vay ròng (Net Debt):** **3,298,064,768,190 VND (3,298.06 tỷ VND)**.
- **Hệ số Nợ vay ròng trên Vốn CSH (Net Debt / Equity):** **0.382x**.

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
  16,504,257,982,540 (Mã 100) + 4,086,493,026,341 (Mã 200) = 20,590,751,008,881
  Thực tế Mã 270 = 20,590,751,008,881
  -> PASS

RULE BS_002 (Nguồn vốn):
  11,967,955,695,066 (Mã 300) + 8,622,795,313,815 (Mã 400) = 20,590,751,008,881
  Thực tế Mã 440 = 20,590,751,008,881
  -> PASS

RULE BS_003 (Cân đối tổng thể):
  Tổng tài sản (270): 20,590,751,008,881 == Tổng nguồn vốn (440): 20,590,751,008,881
  -> PASS

RULE DEBT_001 (Nợ vay):
  1,552,325,916,797 (Vay ngắn hạn 320) + 1,813,697,514,371 (Vay dài hạn 338) = 3,366,023,431,168
  -> PASS

RULE IS_001 (Doanh thu thuần):
  354,821,292,801 (Doanh thu gộp 01) - 0 (Giảm trừ 02) = 354,821,292,801
  Thực tế Mã 10 = 354,821,292,801
  -> PASS

RULE IS_002 (Lợi nhuận gộp):
  354,821,292,801 (Doanh thu thuần 10) - 43,638,448,894 (Giá vốn 11) = 311,182,843,907
  Thực tế Mã 20 = 311,182,843,907
  -> PASS

RULE IS_003 (LNST):
  -39,208,368,165 (LNTT 50) - 27,370,508 (Thuế 51) - 0 (Thuế hoãn lại 52) = -39,235,738,673
  Thực tế Mã 60 = 101,677,756,981
  -> FAIL (Lệch: 140,913,495,654 VND)

RULE IS_004 (Cơ cấu LNST Cổ đông):
  101,684,269,659 (Cổ đông mẹ 61) + -6,512,678 (NCI 62) = 101,677,756,981
  Thực tế LNST Mã 60 = 101,677,756,981
  -> PASS

RULE CF_001 (LCTT thuần):
  405,510,737,052 (HĐKD 20) + -12,905,616,436 (HĐĐT 30) + -553,759,694,160 (HĐTC 40) = -161,154,573,544
  Thực tế Mã 50 = -161,154,573,544
  -> PASS

RULE CF_002 (Tiền cuối kỳ):
  213,742,937,322 (Đầu kỳ 60) + -161,154,573,544 (LCTT thuần 50) + 0 (FX 61) = 52,588,363,778
  Thực tế Mã 70 = 52,588,363,778
  -> PASS

RULE XRECON_001 (Đối chiếu Tiền CĐKT & LCTT):
  Tiền CĐKT Mã 110: 52,588,363,778 == Tiền cuối kỳ LCTT Mã 70: 52,588,363,778
  -> PASS

RULE XRECON_002 (Đối chiếu Tiền CĐKT & Thuyết minh):
  Tiền CĐKT Mã 110: 52,588,363,778 == Thuyết minh Tiền V.1: 52,588,363,778
  -> PASS
```

> [!WARNING] CẢNH BÁO NGUY HIỂM: Một hoặc nhiều phương trình kế toán cơ bản bị lệch số. Dữ liệu chưa đủ tin cậy cho các phép tính tỷ số tài chính hạ tầng.
