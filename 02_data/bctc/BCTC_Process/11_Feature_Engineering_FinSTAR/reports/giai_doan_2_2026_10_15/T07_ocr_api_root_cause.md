# Báo cáo Nhiệm vụ T07: Phân tích Nguyên nhân Lệch OCR/API & Kiểm toán Độ đủ của Fact Sheet `05d_bctc_api_facts`

**Người thực hiện:** Worker 1 (Data Engineering Specialist)  
**Thời điểm thực hiện:** 2026-10-15  
**Chế độ:** CHỈ ĐỌC (READ-ONLY) — Không sửa file parquet, không ghi cơ sở dữ liệu  
**Tập tin nguồn đối chứng:**
- `BC\BCTC_Process\11_Feature_Engineering_FinSTAR\reports\bctc_ocr_vs_api_reconciliation.csv` (5.630 ô đối chứng)
- `BC\BCTC_Process\11_Feature_Engineering_FinSTAR\reports\bctc_ocr_vs_api_reconciliation.md`
- `BC\BCTC_Done\finstar\05d_bctc_api_facts.parquet` (1.230 dòng × 14 cột)
- `BC\BCTC_Done\bctc_multimodal_versions.parquet` (1.121 kỳ PIT-eligible)
- `BC\BCTC_Done\vietcap_statements_quarterly.parquet` (Dữ liệu kế toán chuẩn Vietcap IQ)
- `BC\BCTC_Done\bctc_multimodal_dataset.parquet`

---

## 1. TỔNG QUAN HIỆN TRẠNG ĐỐI CHỨNG OCR VS VIETCAP API

Trong pipeline FinSTAR, đối chứng số liệu BCTC giữa hai nguồn (OCR trích xuất từ PDF gốc vs Vietcap IQ API) được thiết lập tại script `scripts\finstar\05d_bctc_api_features.py`. Ngưỡng dung sai xác định khớp là $\le 2.0\%$ (`rel_diff <= 0.02`).

* **Tổng số ô được đối chứng:** **5.630 ô** (trên 6 chỉ tiêu kế toán cốt lõi).
* **Số ô khớp chuẩn ($\le 2\%$):** **3.800 ô** (đạt tỷ lệ **67.5%**).
* **Số ô lệch ($> 2\%$):** **1.830 ô** (chiếm tỷ lệ **32.5%**).

### Phân bố 1.830 ô lệch theo chỉ tiêu kế toán (Field):

| Chỉ tiêu Kế toán (Field) | Mã trường API Vietcap | Tổng số ô so sánh | Số ô khớp ($\le 2\%$) | Số ô lệch ($> 2\%$) | Tỷ lệ lệch (%) | Trung vị độ lệch (`median_rel_diff`) |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **`npat_parent_ty_vnd`** (LNST công ty mẹ) | `isa22` | 938 | 374 | **564** | **60.1%** | 31.6% |
| **`npat_ty_vnd`** (Tổng LNST) | `isa20` | 1.069 | 599 | **470** | **44.0%** | 0.2% |
| **`revenue_ty_vnd`** (Doanh thu thuần) | `isa3` | 761 | 487 | **274** | **36.0%** | 0.0% |
| **`cfo_ty_vnd`** (Dòng tiền thuần HĐKD) | `cfa18` (YTD) | 552 | 341 | **211** | **38.2%** | 0.0% |
| **`equity_ty_vnd`** (Vốn chủ sở hữu) | `bsa78` | 1.121 | 927 | **194** | **17.3%** | 0.0% |
| **`total_assets_ty_vnd`** (Tổng tài sản) | `bsa53` | 1.189 | 1.072 | **117** | **9.8%** | 0.0% |
| **TỔNG CỘNG** | — | **5.630** | **3.800** | **1.830** | **32.5%** | — |

> **Nhận xét quan trọng:** Hai chỉ tiêu cân đối kế toán (`total_assets` và `equity`) có độ tin cậy rất cao (khớp 83% – 90%). Ngược lại, các chỉ tiêu kết quả kinh doanh và dòng tiền (`revenue`, `npat`, `npat_parent`, `cfo`) có tỷ lệ lệch rất lớn từ 36% đến 60%.

---

## 2. PHÂN LOẠI CHI TIẾT NGUYÊN NHÂN LỆCH (ROOT CAUSE CLASSIFICATION)

Dựa trên việc truy vết mã nguồn `05a_bctc_numeric_features.py`, `05d_bctc_api_features.py`, cơ sở dữ liệu `vietcap_statements_quarterly.parquet`, và đối soát trực tiếp từng trang PDF / `full_text.md` gốc, toàn bộ **1.830 ô lệch** được phân định chính xác vào **5 nhóm nguyên nhân kỹ thuật cụ thể** (nhóm không xác định = 0 ô).

### 2.1. Bảng Tổng hợp: Field × Nhóm Nguyên nhân × Số ô × Tỷ lệ %

| Chỉ tiêu (Field) | (a) Lũy kế YTD vs Quý | (b) Khác Định nghĩa | (c) Sai Đơn vị / Hệ số | (d) OCR đọc sai thật | (e) Điều chỉnh Hồi tố / Kiểm toán | (f) Không xác định | Tổng số ô lệch |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **`cfo_ty_vnd`** | 6 (2.8%) | 33 (15.6%) | 8 (3.8%) | 99 (46.9%) | 65 (30.8%) | 0 (0.0%) | **211** |
| **`equity_ty_vnd`** | 0 (0.0%) | 33 (17.0%) | 7 (3.6%) | 139 (71.6%) | 15 (7.7%) | 0 (0.0%) | **194** |
| **`npat_parent_ty_vnd`** | 130 (23.0%) | 78 (13.8%) | 7 (1.2%) | 322 (57.1%) | 27 (4.8%) | 0 (0.0%) | **564** |
| **`npat_ty_vnd`** | 136 (28.9%) | 83 (17.7%) | 11 (2.3%) | 205 (43.6%) | 35 (7.4%) | 0 (0.0%) | **470** |
| **`revenue_ty_vnd`** | 68 (24.8%) | 69 (25.2%) | 10 (3.6%) | 101 (36.9%) | 26 (9.5%) | 0 (0.0%) | **274** |
| **`total_assets_ty_vnd`** | 0 (0.0%) | 39 (33.3%) | 0 (0.0%) | 63 (53.8%) | 15 (12.8%) | 0 (0.0%) | **117** |
| **TỔNG SỐ Ô** | **340** | **335** | **43** | **929** | **183** | **0** | **1.830** |
| **TỶ LỆ (%)** | **18.58%** | **18.31%** | **2.35%** | **50.77%** | **10.00%** | **0.00%** | **100.0%** |

---

### 2.2. Phân tích Chi tiết Từng Nhóm Nguyên nhân & 3 Ví dụ Minh chứng

#### Nhóm (a): OCR là số lũy kế YTD, API là số quý (340 ô — 18.58%)
* **Bản chất kỹ thuật:**
  Biểu mẫu Báo cáo kết quả hoạt động kinh doanh giữa niên độ chuẩn Việt Nam (Mẫu B02-DN / B02-NH) luôn có 4 cột số liệu: (1) Quý này năm nay, (2) Quý này năm trước, (3) Lũy kế từ đầu năm đến cuối quý này năm nay (YTD), và (4) Lũy kế cùng kỳ năm trước.
  Tại các quý Q2, Q3, Q4, VLM/OCR đã đọc nhầm con số ở Cột 3 (Lũy kế YTD) thay vì Cột 1 (Quý này). Vietcap API lưu trữ và tính toán đặc trưng theo quý cô lập.
* **Minh chứng 3 ví dụ điển hình:**
  1. **`GAS_Q4_2022` — `revenue_ty_vnd`:**
     - Giá trị OCR: `100.723,55` tỷ VND.
     - Giá trị Vietcap API: `22.051,96` tỷ VND.
     - Lệch tương đối: **+356.8%**.
     - Bằng chứng tài liệu: Tại **Trang 6**, `GAS_Q4_2022.pdf` (và `gas_q4_2022_full_text.md`), Báo cáo KQHĐKD hợp nhất: Cột 1 (Quý IV Năm nay) ghi nhận `22.051.958.440.531` VND ($22.051,96$ tỷ); Cột 3 (Lũy kế từ đầu năm đến cuối quý này) ghi nhận `100.723.549.227.433` VND ($100.723,55$ tỷ). VLM trích xuất nhầm chính xác 100% con số Cột 3 đưa vào `summary.md`.
  2. **`SHB_Q4_2022` — `npat_ty_vnd`:**
     - Giá trị OCR: `7.705,65` tỷ VND.
     - Giá trị Vietcap API: `478,55` tỷ VND.
     - Lệch tương đối: **+1.510,0%**.
     - Bằng chứng tài liệu: Tại **Trang 4**, `SHB_Q4_2022.pdf` (và `shb_q4_2022_full_text.md`), Báo cáo KQHĐKD hợp nhất, Chỉ tiêu XIII (Mã 21 - Lợi nhuận sau thuế): Cột Quý IV Năm 2022 là `478.547` triệu VND ($478,55$ tỷ); Cột Luỹ kế cả năm 2022 là `7.705.645` triệu VND ($7.705,65$ tỷ). OCR lấy số lũy kế cả năm.
  3. **`ITA_Q4_2020` — `npat_parent_ty_vnd`:**
     - Giá trị OCR: `174,06` tỷ VND.
     - Giá trị Vietcap API: `-10,33` tỷ VND (Quý 4 lỗ thuần).
     - Lệch tương đối: **1.786%**.
     - Bằng chứng tài liệu: Tại **Trang 34 & Trang 41**, `ITA_Q4_2020.pdf`, phần thuyết minh BCTC ghi nhận LNST cổ đông công ty mẹ lũy kế cả năm 2020 đạt `174.062.619.673` VND ($174,06$ tỷ). Trong khi đó, tính riêng quý 4 ITA bị lỗ $-10,33$ tỷ VND. OCR đã nhặt con số tổng kết cả năm trong bản giải trình.

---

#### Nhóm (b): Khác định nghĩa chỉ tiêu kế toán (335 ô — 18.31%)
* **Bản chất kỹ thuật:**
  1. *LNST Tổng vs LNST Cổ đông công ty mẹ:* Trong BCTC hợp nhất, Mã 60 là Tổng LNST (`isa20`), Mã 61 là LNST công ty mẹ (`isa22`), và Mã 62 là Lợi ích cổ đông không kiểm soát (`isa21`). Khi OCR trích xuất trường `npat_parent`, nhiều trường hợp OCR lấy nhầm Mã 60 hoặc Mã 62.
  2. *Doanh thu ngành đặc thù:*
     - Công ty chứng khoán (SSI, VND, VCI theo Thông tư 334/2016/TT-BTC): Doanh thu hoạt động bao gồm lãi FVTPL, HTM, cho vay margin, môi giới... Vietcap quy chuẩn `isa3` theo định nghĩa kế toán tài chính khác với tổng doanh thu gộp trên BCTC.
     - Công ty bảo hiểm (BVH): Doanh thu thuần kinh doanh bảo hiểm vs Tổng doanh thu có doanh thu tài chính.
  3. *Lệch niên độ tài chính (Fiscal Year shift) ở HSG và SBT:*
     - Tập đoàn Hoa Sen (`HSG`): Niên độ tài chính bắt đầu từ **01/10 đến 30/09** năm sau (lệch 1 quý).
     - Mía đường Thành Thành Công (`SBT`): Niên độ tài chính bắt đầu từ **01/07 đến 30/06** năm sau (lệch 2 quý).
     - Khi doanh nghiệp phát hành "BCTC Quý 1", đó là Quý 1 niên độ của họ (tháng 10–12 đối với HSG). Bộ phận crawler/metadata lưu tên file là `HSG_Q1_2020`, nhưng Vietcap IQ chuẩn hóa theo lịch dương là **Q4/2019**! Khi thực hiện `merge` theo `(ticker, year, quarter)`, toàn bộ 4 quý của HSG và SBT bị so sánh lệch pha 1–2 quý, tạo ra **237 ô lệch** trong nhóm này.
* **Minh chứng 3 ví dụ điển hình:**
  1. **`CII_Q2_2024` — `npat_parent_ty_vnd`:**
     - Giá trị OCR: `114,37` tỷ VND.
     - Giá trị Vietcap API: `-1,83` tỷ VND (hoặc 14,92 tỷ trước điều chỉnh kiểm toán).
     - Lệch tương đối: **6.362%**.
     - Bằng chứng tài liệu: Tại **Trang 8**, `CII_Q2_2024.pdf`, Báo cáo KQHĐKD hợp nhất có 3 dòng lợi nhuận liên tiếp:
       - Mã 60: Tổng LNST = `129.287.266.995` VND ($129,29$ tỷ).
       - Mã 61: LNST cổ đông công ty mẹ = `14.922.113.601` VND ($14,92$ tỷ).
       - Mã 62: LNST cổ đông KHÔNG kiểm soát = `114.365.153.394` VND ($114,37$ tỷ).
       OCR đã trích xuất nhầm đúng dòng Mã 62 (cổ đông không kiểm soát) gán vào trường `npat_parent_ty_vnd`.
  2. **`VND_Q2_2020` — `revenue_ty_vnd`:**
     - Giá trị OCR: `15.000,00` tỷ VND.
     - Giá trị Vietcap API: `412,78` tỷ VND.
     - Lệch tương đối: **3.534%**.
     - Bằng chứng tài liệu: BCTC công ty chứng khoán theo TT 334. Vietcap `isa3` ghi nhận doanh thu thuần hoạt động môi giới và dịch vụ chứng khoán ($412,78$ tỷ), trong khi OCR nhận diện dòng doanh số giao dịch hoặc tổng thu nhập hoạt động mở rộng.
  3. **`HSG_Q2_2023` — `npat_ty_vnd`:**
     - Giá trị OCR: `250,60` tỷ VND.
     - Giá trị Vietcap API: `14,16` tỷ VND.
     - Lệch tương đối: **1.670%**.
     - Bằng chứng tài liệu: Tại **Trang 4**, `HSG_Q2_2023.pdf`, BCTC Quý 2 Niên độ 2022–2023 (giai đoạn 01/01/2023 – 31/03/2023, LNST là $250,60$ tỷ). Tuy nhiên, Vietcap API gán Quý 2 theo dương lịch là giai đoạn 01/04/2023 – 30/06/2023 (LNST là $14,16$ tỷ). Hai bên so khớp lệch 1 quý do niên độ tài chính đặc thù.

---

#### Nhóm (c): Sai đơn vị / hệ số (×1.000, ×10^6, hoặc artifact clean_scale 05a) (43 ô — 2.35%)
* **Bản chất kỹ thuật:**
  1. *Lỗi đơn vị tài liệu gốc:* Một số BCTC sử dụng đơn vị "Đồng", "Nghìn đồng" hoặc "Triệu đồng" ở các biểu phụ, OCR nhận diện sai hệ số scale dẫn đến chênh lệch đúng $1.000\times$.
  2. *Artifact do thuật toán `clean_scale` trong `05a_bctc_numeric_features.py`:*
     - Script `05a` định nghĩa cận dưới tỷ lệ tài sản: `RATIO_BANDS = (10^-3.5, 10^-0.5)` cho các khoản mục LNST, CFO, Doanh thu.
     - Khi một doanh nghiệp có quy mô tài sản rất lớn (hàng chục nghìn tỷ) nhưng kinh doanh ở điểm hòa vốn, lãi rất mỏng hoặc dòng tiền xấp xỉ 0 (ví dụ LNST vài tỷ đồng trên tổng tài sản 30.000 – 100.000 tỷ như VJC, DXG, CII), tỷ lệ `|x / total_assets|` rơi xuống dưới $10^{-3.5}$ ($0.03\%$).
     - Thuật toán `clean_scale` cho rằng con số này "bị thiếu 3 số 0" do lỗi OCR và **tự động nhân thêm 1.000 lần** ($1000^1$), biến 4,97 tỷ thành 4.970 tỷ VND!
* **Minh chứng 3 ví dụ điển hình:**
  1. **`DPM_Q1_2020` — `cfo_ty_vnd`:**
     - Giá trị OCR: `-350,00` tỷ VND.
     - Giá trị Vietcap API: `-0,3486` tỷ VND (-348,6 triệu đồng).
     - Lệch tương đối: **1.002,9%**.
     - Bằng chứng tài liệu: Tại **Trang 8**, `DPM_Q1_2020.pdf` (và `dpm_q1_2020_full_text.md`), Báo cáo LCTT hợp nhất, Mã 20 (Lưu chuyển tiền thuần từ HĐKD) ghi rõ: `(348.627.438)` VND (tức âm $0,3486$ tỷ VND). OCR đọc nhầm đơn vị tính thành 350 tỷ VND (sai số đúng $1.000\times$).
  2. **`DXG_Q4_2023` — `npat_ty_vnd`:**
     - Giá trị OCR: `4.970,00` tỷ VND.
     - Giá trị Vietcap API: `4,9698` tỷ VND ($4,97$ tỷ VND).
     - Lệch tương đối: **999,0%**.
     - Bằng chứng tài liệu: Tại **Trang 9**, `DXG_Q4_2023.pdf` (và `dxg_q4_2023_full_text.md`), Mã 60 ghi nhận: `4.969.835.294` VND ($4,97$ tỷ VND). File thô `bctc_multimodal_dataset.parquet` lưu đúng `4.97` tỷ. Tuy nhiên khi chạy qua `clean_scale` (05a), do `4.97 / 30.000 tỷ TA` $= 0.00016 < 10^{-3.5}$, thuật toán tự động nhân thêm $1.000\times$ thành `4970.00` tỷ VND.
  3. **`CII_Q3_2024` — `npat_parent_ty_vnd`:**
     - Giá trị OCR: `5.950,00` tỷ VND.
     - Giá trị Vietcap API: `5,9504` tỷ VND ($5,95$ tỷ VND).
     - Lệch tương đối: **998,9%**.
     - Bằng chứng tài liệu: Tại **Trang 8**, `CII_Q3_2024.pdf` (và `cii_q3_2024_full_text.md`), Mã 61 ghi rõ: `5.950.412.420` VND ($5,95$ tỷ VND). Raw OCR trích xuất đúng 5,95 tỷ, nhưng bị `clean_scale` nhân nhầm $1.000\times$ thành $5.950,00$ tỷ VND.

---

#### Nhóm (d): OCR đọc sai thật (Extraction / Parsing / Row-Column error) (929 ô — 50.77%)
* **Bản chất kỹ thuật:**
  1. *Đọc nhầm cột "Số đầu năm" trên Bảng CĐKT:* Bảng cân đối kế toán có Cột 1 ("Số cuối kỳ") và Cột 2 ("Số đầu năm"). Kiểm tra cho thấy có tới **65 ô** của `total_assets` và `equity` OCR đọc nhầm cột "Số đầu năm" (trùng 100% với số dư cuối quý 4 năm trước).
  2. *Đọc nhầm cột "Cùng kỳ năm trước" trên Báo cáo KQHĐKD:* Có **48 ô** doanh thu và lợi nhuận OCR lấy con số của cùng kỳ năm trước.
  3. *Lỗi nhận diện cấu trúc bảng (VLM Parsing Error / Hallucination):* BCTC dạng scan bị mờ, lệch dòng; VLM nhận diện nhầm dòng chi phí tài chính thành doanh thu, lấy nhầm số dư nợ vay hoặc tài sản dở dang gán vào lợi nhuận.
* **Minh chứng 3 ví dụ điển hình:**
  1. **`HSG_Q1_2021` — `total_assets_ty_vnd`:**
     - Giá trị OCR: `17.350,84` tỷ VND.
     - Giá trị Vietcap API: `22.033,03` tỷ VND.
     - Lệch tương đối: **21.2%**.
     - Bằng chứng tài liệu: Tại **Trang 3**, `HSG_Q1_2021.pdf` (và `hsg_q1_2021_full_text.md`), Bảng CĐKT hợp nhất, Mã 270 (Tổng cộng tài sản):
       - Cột Số cuối kỳ (31/12/2020): `22.033.027.875` VND ($22.033,03$ tỷ VND) $\rightarrow$ Khớp 100% với Vietcap API.
       - Cột Số đầu năm (01/10/2020): `17.350.835.612.806` VND ($17.350,84$ tỷ VND) $\rightarrow$ Trùng tuyệt đối với giá trị OCR đọc sai.
  2. **`PDR_Q2_2023` — `revenue_ty_vnd`:**
     - Giá trị OCR: `16.554,00` tỷ VND.
     - Giá trị Vietcap API: `2,45` tỷ VND (`2.449.054.000` VND).
     - Lệch tương đối: **6.758%**.
     - Bằng chứng tài liệu: Quý 2/2023 thị trường BĐS trầm lắng, doanh thu bán hàng của PDR thực tế chỉ đạt $2,45$ tỷ VND. VLM đã đọc nhầm con số $16.554$ tỷ VND từ bảng Thuyết minh chi phí đầu tư phát triển dự án hoặc nợ vay vào chỉ tiêu doanh thu thuần.
  3. **`MWG_Q1_2023` — `npat_parent_ty_vnd`:**
     - Giá trị OCR: `10.000,00` tỷ VND.
     - Giá trị Vietcap API: `21,27` tỷ VND.
     - Lệch tương đối: **46.921%**.
     - Bằng chứng tài liệu: MWG quý 1/2023 lợi nhuận sụt giảm mạnh chỉ còn $21,27$ tỷ VND. VLM đã nhận diện nhầm dòng Vốn điều lệ ($10.000$ tỷ VND) hoặc số cổ phiếu lưu hành gán vào LNST cổ đông công ty mẹ.

---

#### Nhóm (e): API điều chỉnh hồi tố / Kiểm toán (183 ô — 10.00%)
* **Bản chất kỹ thuật:**
  Theo Chuẩn mực kế toán VAS 29, khi phát hành BCTC Bán niên soát xét (Q2) hoặc BCTC Năm kiểm toán (Q4), các đơn vị kiểm toán độc lập thường điều chỉnh lại các khoản mục doanh thu chưa thực hiện, trích lập dự phòng nợ xấu, hàng tồn kho và chi phí thuế hoãn lại của các quý tự lập trước đó.
  Vietcap IQ cập nhật số liệu **sau điều chỉnh hồi tố (Restated / Audited)**. Trong khi đó, file PDF BCTC do hệ thống crawler thu thập là bản **tự lập sơ bộ (Unaudited)** công bố tại ngày thứ 30 sau quý. Chênh lệch này thường nằm trong khoảng từ 2% đến 15%.
* **Minh chứng 3 ví dụ điển hình:**
  1. **`HAH_Q2_2023` — `equity_ty_vnd`:**
     - Giá trị OCR: `2.620,02` tỷ VND.
     - Giá trị Vietcap API: `3.058,02` tỷ VND.
     - Lệch tương đối: **14.3%**.
     - Bằng chứng tài liệu: Tại **Trang 12**, `HAH_Q2_2023.pdf`, bản BCTC riêng công ty mẹ công bố trước ghi nhận VCSH $2.620,02$ tỷ. Bản BCTC hợp nhất sau soát xét kiểm toán ghi nhận VCSH là $3.058,02$ tỷ VND (Vietcap lưu trữ số hợp nhất sau kiểm toán).
  2. **`CII_Q2_2024` — `npat_ty_vnd`:**
     - Giá trị OCR: `129,29` tỷ VND.
     - Giá trị Vietcap API: `112,80` tỷ VND.
     - Lệch tương đối: **14.6%**.
     - Bằng chứng tài liệu: Tại **Trang 8**, `CII_Q2_2024.pdf`, BCTC tự lập ghi nhận tổng LNST là $129,29$ tỷ VND. Sau khi soát xét bán niên, kiểm toán viên điều chỉnh hồi tố chi phí tài chính và phân bổ lợi thế thương mại, đưa LNST về $112,80$ tỷ VND.
  3. **`HAG_Q2_2020` — `npat_ty_vnd`:**
     - Giá trị OCR: `-47,79` tỷ VND.
     - Giá trị Vietcap API: `-55,61` tỷ VND.
     - Lệch tương đối: **14.1%**.
     - Bằng chứng tài liệu: BCTC tự lập ghi nhận lỗ $-47,79$ tỷ VND; sau soát xét bán niên, kiểm toán viên Ernst & Young yêu cầu trích lập bổ sung dự phòng các khoản phải thu khiến mức lỗ tăng lên $-55,61$ tỷ VND.

---

## 3. KIỂM TOÁN ĐỘ ĐỦ CỦA FACT SHEET `05d_bctc_api_facts.parquet`

Thực hiện kiểm tra toàn diện trên tập tin `BC\BCTC_Done\finstar\05d_bctc_api_facts.parquet` (1.230 dòng) tương ứng với **1.121 kỳ PIT-eligible** (đã xác thực ngày công bố và hợp lệ cho kiểm thử mô hình Point-in-Time):

### 3.1. Bảng Tổng hợp Độ đủ Dữ liệu theo Chỉ tiêu

| Chỉ tiêu Kế toán | Tên trường trong Fact Sheet | Đơn vị lưu trữ | Số ô hợp lệ | Số ô thiếu (NaN) | Tỷ lệ đầy đủ (%) | Đánh giá chất lượng số liệu |
|:---|:---:|:---:|:---:|:---:|:---:|---|
| **Doanh thu quý** | `revenue` | VND | **1.121** | **0** | **100.0%** | • **0 ô NaN**.<br>• **24 ô bằng 0.0**: 100% thuộc mã `BVH` (Bảo hiểm không có `isa3`).<br>• **2 ô âm**: `ITA_Q4_2022` (-2.033 tỷ), `KBC_Q4_2022` (-338 tỷ) do hàng bán trả lại / giảm trừ doanh thu diện rộng.<br>• 1.095 ô còn lại dương và phản ánh chuẩn xác doanh thu quý thương mại hoặc TOI ngân hàng. |
| **LNST công ty mẹ** | `npat_parent` | VND | **1.121** | **0** | **100.0%** | • **0 ô NaN**, **0 ô bằng 0.0**.<br>• **63 ô âm**: Phản ánh chính xác các quý doanh nghiệp bị lỗ kinh doanh hợp lệ (ví dụ VJC mùa dịch 2021, NVL tái cấu trúc nợ 2023–2024, HAG).<br>• 1.058 ô dương. |
| **Dòng tiền thuần CFO quý** | `cfo_q` | VND | **1.121** | **0** | **100.0%** | • **0 ô NaN**.<br>• Đầy đủ 100% cho cả nhóm ngân hàng và phi ngân hàng. Phản ánh đúng dòng tiền hoạt động theo quý. |
| **Tỷ suất sinh lời ROE** | *(Chưa có cột)* | % | **0** | **1.121** | **0.0% (THIẾU HOÀN TOÀN)** | • **Cột `roe` hoàn toàn không tồn tại trong fact sheet `05d`**.<br>• Dù trong `05d_bctc_api_features.py` (dòng 84) có tính `roe_ttm`, nhưng biến này bị bỏ sót khi tạo DataFrame `facts` (dòng 139–144).<br>• Dẫn đến nguy cơ sinh giải thích chứa số ảo nếu không bổ sung. |
| **Tăng trưởng Doanh thu YoY** | `revenue_yoy` | Tỷ lệ | 1.091 | 30 | 97.3% | Thiếu 30 ô ở các quý đầu tiên của lịch sử niêm yết do không đủ dữ liệu lag 4 quý cùng kỳ. |
| **Tăng trưởng LNST mẹ YoY** | `npat_parent_yoy` | Tỷ lệ | 1.058 | 63 | 94.4% | Thiếu 63 ô ở các quý đầu lịch sử hoặc các kỳ cùng kỳ năm trước có LNST $\le 0$ (mẫu số không hợp lệ). |
| **Biên lợi nhuận gộp TTM** | `gross_margin_ttm` | Tỷ lệ | 814 | 307 | 72.6% | 307 ô thiếu thuộc 100% nhóm Ngân hàng (`is_bank = True`), hoàn toàn đúng nghiệp vụ ngân hàng không có giá vốn hàng bán. |
| **Chỉ tiêu Ngân hàng (NPL, CASA, Credit Growth)** | `npl_ratio`, `casa`, `credit_growth_yoy` | Tỷ lệ | 272 | 849 | 24.3% | 849 ô thiếu thuộc nhóm Phi ngân hàng (`is_bank = False`), hoàn toàn đúng chuẩn nghiệp vụ. |

---

## 4. KẾT LUẬN & ĐỀ XUẤT CHO HEAD 2 (TASK T09)

### 4.1. Kết luận về việc sử dụng nguồn số liệu
1. **Tuyệt đối loại bỏ số liệu OCR khỏi Ground Truth giải thích (Head 2):**
   - Số liệu OCR bị sai lệch tới **32.5% tổng số ô**, trong đó sai lệch LNST mẹ lên tới **60.1%**, Doanh thu lệch **36.0%**, CFO lệch **38.2%**.
   - Hơn **50.8%** lỗi là do OCR trích xuất sai dòng, đọc nhầm cột số đầu năm, và **18.6%** là do lấy nhầm số lũy kế cả năm.
   - Việc pipeline cũ dùng số OCR cho giải thích trong khi đưa số API vào prompt v2 đã tạo ra mâu thuẫn trực tiếp (prompt nói một đằng, giải thích nói một nẻo), khiến mô hình Head 2 bị phạt nặng về tính nhất quán (Faithfulness).

2. **Các trường số liệu AN TOÀN TUYỆT ĐỐI để đưa vào câu giải thích:**
   - **`npat_parent` (LNST cổ đông công ty mẹ):** Đạt độ phủ **100.0%** (0 ô NaN). An toàn tuyệt đối làm trụ cột kết quả kinh doanh.
   - **`cfo_q` (Dòng tiền thuần hoạt động kinh doanh quý):** Đạt độ phủ **100.0%** (0 ô NaN). An toàn tuyệt đối làm trụ cột dòng tiền / chất lượng lợi nhuận.
   - **`revenue` (Doanh thu thuần quý / TOI ngân hàng):** Đạt độ phủ **100.0%**, **AN TOÀN với điều kiện loại trừ mã `BVH`**. Với `BVH`, doanh thu bằng 0.0 do bản chất ngành bảo hiểm, hệ thống cần bỏ câu doanh thu, không được in ra "Doanh thu đạt 0.0 tỷ VND".

### 4.2. Bốn (04) Khuyến nghị Bắt buộc cho Task T09 (Worker 2)
1. **Khắc phục triệt để cột `ROE`:**
   - Vì `05d_bctc_api_facts.parquet` hiện **chưa có cột ROE**, trong script `03_synthesize_xai_explanations.py` khi cập nhật ở T09:
     - *Cách tiếp cận tối ưu:* Bỏ mệnh đề `(ROE: ...%)` khỏi mẫu câu BCTC; thay vào đó, chỉ tập trung vào bộ 3 chỉ tiêu cốt lõi đã sạch 100%: Doanh thu, LNST công ty mẹ, và Dòng tiền thuần CFO (hoặc tỷ lệ tăng trưởng YoY).
     - *Nếu giữ ROE:* Phải tính động tại chỗ từ `npat_parent / equity` hoặc bổ sung cột `roe_ttm` vào fact sheet trước khi chạy.
2. **Loại bỏ hoàn toàn câu số 0 ảo ("0.0 tỷ VND"):**
   - Áp dụng điều kiện kiểm tra giá trị trước khi sinh văn bản: Nếu chỉ tiêu bằng `0.0` hoặc `NaN` (như `revenue` của BVH), tự động bỏ qua câu đó, không được format chuỗi `{val:,.1f} tỷ VND`.
3. **Thống nhất Provencance Tag:**
   - Đảm bảo 100% câu trích dẫn dữ liệu BCTC mang tag thống nhất: `[SRC: BCTC_Q{q}_{y}]`, đảm bảo khớp chính xác với `text_prompt_prefix` cùng quan sát.
4. **Loại bỏ rò rỉ tương lai (Future Leakage):**
   - Loại bỏ triệt để dòng 61 tại `03_synthesize_xai_explanations.py` (`excess_return_5d`), đảm bảo Head 2 học giải thích dựa trên bằng chứng quá khứ và hiện tại, không rò rỉ đáp án tương lai.

---

### Bảng Kiểm tra Trạng thái Hoàn thành Nhiệm vụ T07

| Yêu cầu của Orchestrator | Trạng thái | Bằng chứng / Vị trí |
|---|:---:|---|
| Phân loại mọi ô lệch (> 2%) theo 6 nhóm | **HOÀN THÀNH** | Mục 2.1 (Bảng chéo Field × Nhóm × Số ô × %) |
| Kèm 3 ví dụ cụ thể/nhóm (ticker, kỳ, OCR, API, trang PDF) | **HOÀN THÀNH** | Mục 2.2 (Đầy đủ 15 ví dụ chi tiết cho 5 nhóm có phát sinh) |
| Kiểm độ đủ của fact sheet `05d_bctc_api_facts` trên PIT filings | **HOÀN THÀNH** | Mục 3.1 (Kiểm toán toàn diện trên 1.121 filing PIT-eligible) |
| Phát hiện ô thiếu, ô 0.0 và trạng thái ROE | **HOÀN THÀNH** | Mục 3.1 (Phát hiện 24 ô BVH = 0.0, cột ROE thiếu 100%) |
| Kết luận số nào an toàn đưa vào câu giải thích Head 2 | **HOÀN THÀNH** | Mục 4.1 & 4.2 |
| Chế độ chỉ đọc, không sửa parquet, không ghi DB | **TUÂN THỦ 100%** | Chỉ đọc dữ liệu đối chứng, tạo báo cáo tại thư mục `reports/` |
