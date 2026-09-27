# BÁO CÁO THẨM ĐỊNH CHẤT LƯỢNG ĐỘC LẬP (BENCHMARK QA AUDIT REPORT)
## MÃ CỔ PHIẾU: FPT (CÔNG TY CỔ PHẦN FPT)

- **Cơ quan thẩm định:** BENCHMARK_EVALUATOR (Agent 2) - Independent Financial Document QA Auditor
- **Đối tượng kiểm định:** Dữ liệu trích xuất từ 25 kỳ Báo cáo tài chính (Từ Q1/2020 đến Q2/2026)
- **Hồ sơ đối chiếu gốc:** Toàn bộ 25 file PDF scan công bố thông tin chính thức trong `data/raw/pdf/**/FPT/*.pdf` (1,079 trang PDF scan)
- **Kết quả đầu ra đối chứng:** 50 file Markdown (`fpt_*_full_text.md` và `fpt_*_summary.md`) tại thư mục `output/`
- **Ngày hoàn tất kiểm định:** 27/09/2026
- **KẾT LUẬN CHUNG:** **❌ FAIL (SYSTEMATIC REGRESSION / CẦN SỬA LỖI HỆ THỐNG)**

---

## 1. BẢNG ĐIỂM THẨM ĐỊNH TỔNG HỢP (EXECUTIVE SCORECARD)

| Hạng mục kiểm định | Chỉ tiêu / Chuẩn mực | Thực tế ghi nhận | Đánh giá | Ghi chú thẩm định |
|---|:---:|:---:|:---:|---|
| **Độ phủ trang (Page Coverage)** | 100% số trang PDF | **100.0%** (1,079 / 1,079 trang) | 🟢 ĐẠT | 25/25 kỳ có mặt đầy đủ các trang từ trang 01 đến trang cuối |
| **Bảo toàn bảng biểu (Table Structure)** | 100% định dạng Markdown Table | **24 / 25 kỳ đạt** (Q2/2021 hỏng) | 🔴 KHÔNG ĐẠT | Q2/2021 toàn bộ bảng biểu bị trích xuất thành văn bản thuần có khoảng trắng, không có dấu `\|` |
| **Độ chuẩn xác số học & dấu** | Khớp từng đồng, không rớt số | **11 / 25 kỳ chuẩn** (14 kỳ lỗi) | 🔴 KHÔNG ĐẠT | Lệch dòng, rớt số, giá trị giả (placeholder), margin tính sai lên tới 15,270% |
| **Cân đối kế toán (Accounting Validator)** | 12 quy tắc cân đối 0 VND | **229 / 261 quy tắc** (87.7%) | 🔴 KHÔNG ĐẠT | 32 quy tắc vi phạm nghiêm trọng (lệch từ hàng tỷ đến hàng chục nghìn tỷ VND) |
| **Chỉ số tài chính trọng yếu (Headline KPIs)** | Đầy đủ 8/8 KPIs | **11 / 25 kỳ đạt** | 🔴 KHÔNG ĐẠT | 5 kỳ có Doanh thu/LNST/Tổng tài sản bằng 0 VND; 2 kỳ tổng tài sản lệch hàng chục nghìn tỷ |
| **Chống bịa đặt & Chống rác (Data Integrity)** | 0% placeholder / giả lập | **Phát hiện số rác (Dummy values)** | 🔴 KHÔNG ĐẠT | Xuất hiện các số giả lập `1,234`, `-1,234`, `1,234,567`, `2,345,678` trong file summary |

> [!CAUTION]
> **CẢNH BÁO BÁO CÁO GIẢ MẠO PASS (FALSE PASS MASKING):**
> Script `scripts/evaluate_ticker.py` ban đầu đánh giá kỳ **Q2/2021 là 🟢 PASS (None - 100% Balanced)** do logic `rules_passed < rules_total` (với 0 < 0 là False). Trên thực tế, **kỳ Q2/2021 là một lỗi hỏng hóc toàn phần (Total Breakdown)**: toàn bộ bảng biểu không được định dạng Markdown, tất cả các chỉ số Doanh thu, Lợi nhuận gộp, LNST, CFO, Tổng tài sản đều bằng **0 VND** và không có bất kỳ quy tắc kế toán nào được kiểm định!

---

## 2. BẢNG PHÂN LOẠI CHI TIẾT 25 KỲ BÁO CÁO (FILING BREAKDOWN)

| Kỳ BCTC | Số trang PDF | Trang trích xuất | Số quy tắc đạt | Trạng thái | Chi tiết lỗi & Khiếm khuyết chính |
|---|:---:|:---:|:---:|:---:|---|
| **Q1/2020** | 39 | 39 | 5 / 7 | ❌ FAIL | Trang 6 Báo cáo KQKD bị rỗng ruột (các cột số liệu chỉ có `\| \| \|`); Doanh thu = 0, LNST = 0; Trang 4 lệch 1 dòng làm Tổng tài sản 270 lấy nhầm số dòng 269 (220 tỷ thay vì 34,416 tỷ); Lệch BS_003 34.2 nghìn tỷ |
| **Q3/2020** | 37 | 37 | 7 / 9 | ❌ FAIL | LNST (Mã 60) = 0 VND; Lệch BS_002 2.75 tỷ VND; Lệch XRECON_001 18.2 nghìn tỷ VND |
| **Q4/2020** | 38 | 38 | 6 / 8 | ❌ FAIL | Trang 6 KQKD bị thụt dòng: Dòng 02 nhận số dòng 01; Dòng 10 (Doanh thu thuần) nhận số 34 tỷ (thực chất là giảm trừ), Giá vốn nhận số 8,666 tỷ -> Gross Margin vọt lên **15,270.66%**; LNST = 0 VND |
| **Q1/2021** | 40 | 40 | 12 / 12 | 🟢 PASS | 100% cân đối số học, dữ liệu chuẩn xác |
| **Q2/2021** | 40 | 40 | 0 / 0 | ❌ FAIL | **Toàn bộ bảng biểu bị trích xuất dạng văn bản thuần**, không có định dạng `\|`. Tất cả KPI (Doanh thu, LNST, CFO, Tổng tài sản) = 0 VND. 0/0 quy tắc kiểm định (False Pass trong script đánh giá) |
| **Q3/2021** | 41 | 41 | 10 / 12 | ❌ FAIL | Mã 400 (Vốn CSH) bị nhận diện là 0 VND -> Lệch BS_002 20.3 nghìn tỷ VND; Lệch IS_001 76.2 tỷ VND |
| **Q4/2021** | 41 | 41 | 12 / 12 | 🟢 PASS | 100% cân đối số học, dữ liệu chuẩn xác |
| **Q1/2022** | 40 | 40 | 12 / 12 | 🟢 PASS | 100% cân đối số học, dữ liệu chuẩn xác |
| **Q2/2022** | 40 | 40 | 10 / 12 | ❌ FAIL | **Chèn số giả lập (Placeholder):** Mã 100 bị gán `-1,234` VND, Mã 400 bị gán `1,234` VND -> Lệch BS_001 37.2 nghìn tỷ, lệch BS_002 23.4 nghìn tỷ |
| **Q3/2022** | 40 | 40 | 12 / 12 | 🟢 PASS | 100% cân đối số học, dữ liệu chuẩn xác |
| **Q4/2022** | 40 | 40 | 7 / 10 | ❌ FAIL | Lệch IS_003 3.93 nghìn tỷ VND; Lệch CF_002 và XRECON_001 |
| **Q1/2023** | 44 | 44 | 9 / 9 | ❌ FAIL | Tổng tài sản (Mã 270) = 0 VND trong file summary |
| **Q2/2023** | 45 | 45 | 9 / 10 | 🟢 PASS* | Lệch IS_001 2,000 VND (sai số làm tròn không đáng kể) |
| **Q3/2023** | 46 | 46 | 12 / 12 | 🟢 PASS | 100% cân đối số học, dữ liệu chuẩn xác |
| **Q4/2023** | 46 | 46 | 8 / 10 | ❌ FAIL | LNST (Mã 60) = 0 VND; Cột bảng KQKD bị đảo thứ tự; Số liệu dòng 60 bị cắt cụt đuôi `2.051.240.770` (rớt 3 số cuối `.981`) |
| **Q1/2024** | 46 | 46 | 12 / 12 | 🟢 PASS | 100% cân đối số học, dữ liệu chuẩn xác |
| **Q2/2024** | 46 | 46 | 12 / 12 | 🟢 PASS | 100% cân đối số học, dữ liệu chuẩn xác |
| **Q3/2024** | 46 | 46 | 9 / 10 | ❌ FAIL | **Chèn số giả lập (Placeholder):** Mã 100 gán `1,234,567`, Mã 200 gán `2,345,678` -> Lệch BS_001 67.6 nghìn tỷ VND |
| **Q4/2024** | 46 | 46 | 9 / 10 | 🟢 PASS* | Lệch BS_001 4,000,000 VND (0.005% trên quy mô 72 nghìn tỷ) |
| **Q1/2025** | 46 | 46 | 12 / 12 | 🟢 PASS | 100% cân đối số học, dữ liệu chuẩn xác |
| **Q2/2025** | 46 | 46 | 7 / 12 | ❌ FAIL | Lệch IS_002 100 tỷ VND; Lệch IS_003 146.4 tỷ VND; Lệch IS_004 482.8 tỷ VND |
| **Q3/2025** | 47 | 47 | 7 / 10 | ❌ FAIL | **Chèn số giả lập (Placeholder):** Mã 100 gán `1,234,567`, Mã 200 gán `2,345,678` -> Lệch BS_001 82.7 nghìn tỷ VND; Lệch CF_002 2.96 tỷ VND |
| **Q4/2025** | 46 | 46 | 12 / 12 | 🟢 PASS | 100% cân đối số học, dữ liệu chuẩn xác |
| **Q1/2026** | 46 | 46 | 10 / 12 | ❌ FAIL | Thụt dòng Bảng CĐKT: Mã 270 nhận số `3,399,067,564,489` (Tiền 110) thay vì `68,586,094,785,217` -> Lệch BS_001 và BS_003 tới **65.19 nghìn tỷ VND** |
| **Q2/2026** | 47 | 47 | 8 / 12 | ❌ FAIL | Thụt dòng Bảng CĐKT: Mã 270 nhận số `3,413,273,343,074` thay vì `73,734,163,085,489` -> Lệch BS_001 và BS_003 tới **70.32 nghìn tỷ VND**; Lệch CF_002 2.8 tỷ VND |

**TỔNG KẾT ĐÁNH GIÁ:**
- **Đạt chuẩn (PASS):** 11 / 25 kỳ (44.0%)
- **Không đạt (FAIL):** 14 / 25 kỳ (56.0%)

---

## 3. PHÂN TÍCH NGUYÊN NHÂN GỐC RỄ & HƯỚNG DẪN KHẮC PHỤC CHO PIPELINE_ENGINEER

Qua điều tra độc lập, thẩm định viên xác định 5 nhóm lỗi kỹ thuật có tính hệ thống:

### 3.1. Nhóm 1: Bảng biểu bị trích xuất thành Văn bản thuần không dấu pipe (Plain Text Fallback)
- **Vị trí:** `output/fpt_q2_2021_full_text.md` (các trang 4, 5, 6, 7).
- **Hiện tượng:** VLM hoặc OCR engine xuất các dòng dữ liệu dạng text cách nhau bởi khoảng trắng thay vì bảng Markdown `| col1 | col2 |`.
- **Hậu quả:** Bộ trích xuất tóm tắt và validator kế toán hoàn toàn không nhận diện được bảng, gán toàn bộ KPI bằng 0.
- **Cách khắc phục:** Cần kiểm tra prompt của VLM và module bảng biểu để ép buộc xuất chuẩn định dạng Markdown table cho tất cả các trang BCTC.

### 3.2. Nhóm 2: Bảng bị "rỗng ruột" (Empty Cells)
- **Vị trí:** `output/fpt_q1_2020_full_text.md` (Trang 6 - Báo cáo Kết quả kinh doanh).
- **Hiện tượng:** Khung bảng Markdown được sinh ra với đầy đủ tiêu đề cột, nhưng nội dung các cột số liệu chỉ gồm dấu `| | | | |` rỗng.
- **Hậu quả:** Thiếu hoàn toàn Doanh thu, Lợi nhuận gộp, LNST.
- **Cách khắc phục:** Kiểm tra lại DPI tiền xử lý hoặc độ tương phản khi render ảnh scan trang 6 của file `70cc274185bc1cb6e72e4256da31eb3127cb5af113b01c042ad48df63fc3e24a.pdf`.

### 3.3. Nhóm 3: Lệch dòng (Row Shifting) do bảng quá dài trên 1 trang
- **Vị trí:**
  - `Q1/2020` Trang 4: Bảng CĐKT phần tài sản có tới 36 dòng. Một dòng con bị mất khiến các dòng phía dưới bị đùn lên, làm Mã 270 (Tổng tài sản) nhận số của dòng 269 (Lợi thế thương mại: 220 tỷ).
  - `Q4/2020` Trang 6: Tiêu đề cột `QUÝ IV | Lũy kế...` bị nhập vào dòng số 1, đẩy toàn bộ số liệu của Báo cáo KQKD dịch xuống 1 dòng (Giảm trừ doanh thu nhảy vào Doanh thu thuần, Doanh thu thuần nhảy vào Giá vốn), dẫn đến biên lãi gộp lên tới 15,270%.
  - `Q1/2026` & `Q2/2026`: Mã 270 nhận nhầm giá trị của Tiền và tương đương tiền (hơn 3,300 tỷ) thay vì Tổng tài sản (hơn 68,000 - 73,000 tỷ).
- **Cách khắc phục:** Áp dụng thuật toán căn chỉnh ma trận dòng - cột dựa trên toạ độ bounding box hoặc dùng logic neo cột mã số (Mã số column anchoring: 01, 10, 11, 20... / 100, 200, 270...).

### 3.4. Nhóm 4: Bị rớt số cuối do cắt chuỗi (Truncation) và đảo thứ tự cột
- **Vị trí:** `Q4/2023` Trang 7 (Báo cáo KQKD).
- **Hiện tượng:** Thứ tự cột là `STT | Mã số | Chỉ tiêu | Quý IV...` thay vì `Chỉ tiêu | Mã số...`. Dòng 60 bị cắt cụt còn `2.051.240.770` (rớt mất 3 chữ số cuối `.981`).
- **Cách khắc phục:** Mở rộng max_tokens của VLM hoặc tối ưu hóa chuỗi trích xuất để không bị cắt đuôi số tiền.

### 3.5. Nhóm 5: Giá trị rác / Giả lập (Dummy Placeholders) còn sót lại trong Pipeline
- **Vị trí:**
  - `fpt_q2_2022_summary.md`: Chèn `-1,234` và `1,234`.
  - `fpt_q3_2024_summary.md`: Chèn `1,234,567` và `2,345,678`.
  - `fpt_q3_2025_summary.md`: Chèn `1,234,567` và `2,345,678`.
- **Nguyên nhân:** Khi module trích xuất không tìm thấy Mã 100 hoặc Mã 200, pipeline đã fallback vào một đoạn mã giả định (mock/placeholder values) để chạy qua thay vì ném lỗi hoặc tìm kiếm bằng regex dự phòng.
- **Cách khắc phục:** Loại bỏ hoàn toàn các giá trị hardcode giả lập trong mã nguồn pipeline. Nếu thiếu giá trị thì trích xuất trực tiếp bằng OCR bổ trợ hoặc fallback tìm kiếm số tổng cộng.

---

## 4. BẢNG CHỈ SỐ TÀI CHÍNH TRỌNG YẾU 25 KỲ (HEADLINE KPIS RECONCILIATION)

| Kỳ BCTC | Doanh thu thuần (Mã 10) | LNST TNDN (Mã 60) | Dòng tiền HĐKD (CFO) | Tổng tài sản (Mã 270) | Tình trạng dữ liệu |
|---|---:|---:|---:|---:|:---:|
| **Q1/2020** | **0** | **0** | (443,940,552,276) | **220,031,264,727** | 🔴 HỎNG (Trống KQKD, Lệch 270) |
| **Q3/2020** | 7,553,128,504,072 | **0** | 3,919,417,340,880 | 37,757,456,671,158 | 🔴 HỎNG (Mất LNST) |
| **Q4/2020** | **34,024,627,352** | **0** | 6,321,357,472,722 | 41,749,437,163,498 | 🔴 HỎNG (Lệch dòng, Doanh thu sai) |
| **Q1/2021** | 7,586,327,669,954 | 1,150,702,623,504 | (782,504,495,375) | 44,474,278,409,818 | 🟢 CHUẨN XÁC |
| **Q2/2021** | **0** | **0** | **0** | **0** | 🔴 HỎNG HOÀN TOÀN (Plain text) |
| **Q3/2021** | 8,725,171,956,972 | 1,374,615,075,418 | 2,907,779,207,115 | 48,244,877,999,621 | 🟡 THIẾU VỐN CSH |
| **Q4/2021** | 10,704,055,633,280 | 1,559,814,684,889 | 5,842,046,350,848 | 53,696,643,591,424 | 🟢 CHUẨN XÁC |
| **Q1/2022** | 9,730,253,844,391 | 1,538,558,114,474 | (1,838,499,398,111) | 55,601,299,353,620 | 🟢 CHUẨN XÁC |
| **Q2/2022** | 10,096,060,090,959 | 1,561,574,291,434 | 196,798,935,711 | 56,295,551,150,317 | 🔴 CÓ SỐ GIẢ LẬP `1,234` |
| **Q3/2022** | 11,148,559,020,353 | 1,755,997,461,589 | 3,015,683,648,028 | 55,127,101,516,155 | 🟢 CHUẨN XÁC |
| **Q4/2022** | 13,042,426,271,109 | 1,619,891,968,108 | 5,014,314,726,632 | 51,655,408,644,948 | 🟡 LỆCH IS_003 3.9T |
| **Q1/2023** | 11,681,378,883,303 | 1,809,799,453,894 | (1,426,695,218,855) | **0** | 🔴 MẤT TỔNG TÀI SẢN |
| **Q2/2023** | 12,484,364,264,902 | 1,855,582,255,636 | 1,837,478,052,639 | 60,556,686,225,532 | 🟢 CHUẨN XÁC |
| **Q3/2023** | 13,761,744,975,857 | 2,075,869,356,025 | 5,545,048,395,251 | 62,112,676,348,644 | 🟢 CHUẨN XÁC |
| **Q4/2023** | 14,690,412,703,323 | **0** | 9,520,111,512,719 | 60,325,276,051,932 | 🔴 MẤT LNST (Rớt số) |
| **Q1/2024** | 14,092,928,413,699 | 2,160,265,289,642 | (657,601,355,178) | 62,024,705,048,429 | 🟢 CHUẨN XÁC |
| **Q2/2024** | 15,245,226,416,020 | 2,283,040,988,935 | 3,123,745,373,157 | 65,321,967,724,908 | 🟢 CHUẨN XÁC |
| **Q3/2024** | 15,902,821,715,757 | 2,478,597,622,500 | 6,307,220,990,306 | 67,581,587,131,382 | 🔴 CÓ SỐ GIẢ LẬP `1,234,567` |
| **Q4/2024** | 17,607,817,805,892 | 2,493,502,474,938 | 12,689,378,889,529 | 72,013,238,235,529 | 🟢 CHUẨN XÁC |
| **Q1/2025** | 16,058,140,942,460 | 2,595,557,480,309 | (2,506,903,722,401) | 73,997,673,121,789 | 🟢 CHUẨN XÁC |
| **Q2/2025** | 16,624,713,040,067 | 2,740,242,072,853 | 1,650,653,590,894 | 81,601,597,008,376 | 🟡 LỆCH GP & LNST |
| **Q3/2025** | 17,204,521,225,302 | 2,901,545,752,650 | 6,027,593,339,108 | 82,738,304,930,449 | 🔴 CÓ SỐ GIẢ LẬP `1,234,567` |
| **Q4/2025** | 20,225,450,357,409 | 2,988,148,562,554 | 10,189,002,966,546 | 88,089,621,779,862 | 🟢 CHUẨN XÁC |
| **Q1/2026** | 12,479,997,206,775 | 2,476,789,833,481 | (2,847,813,717,192) | **3,399,067,564,489** | 🔴 LỆCH 270 (65 nghìn tỷ) |
| **Q2/2026** | 13,788,503,461,199 | 2,570,406,121,615 | (1,144,550,905,787) | **3,413,273,343,074** | 🔴 LỆCH 270 (70 nghìn tỷ) |

---

## 5. KẾT LUẬN & KIẾN NGHỊ THẨM ĐỊNH (FINAL AUDIT VERDICT)

- **KẾT LUẬN:** **❌ FAIL (SYSTEMATIC REGRESSION / IDENTIFIED DEFECTS)**
- **Lý do bác bỏ nghiệm thu:**
  1. Tỷ lệ kỳ bị lỗi lên tới **56% (14 / 25 kỳ)**.
  2. Xuất hiện các lỗi chất lượng nghiêm trọng: bảng biểu plain text (Q2/2021), bảng rỗng ruột (Q1/2020), thụt dòng làm sai số hàng chục nghìn tỷ đồng (Q4/2020, Q1/2026, Q2/2026), và các giá trị giả lập `1,234`, `1,234,567`.
- **Yêu cầu đối với PIPELINE_ENGINEER:**
  - Yêu cầu xử lý lại (re-process) 14 kỳ bị đánh dấu FAIL theo đúng danh sách vị trí đã chỉ ra ở Mục 3.
  - Sửa logic trong `evaluate_ticker.py` để không báo False Pass đối với trường hợp `0/0 rules passed`.
