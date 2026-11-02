# Hồ sơ dữ kiện BCTC cho báo cáo capstone FinSTAR

Trạng thái: hoàn tất bản đầy đủ 10 mục. Mọi việc chỉ đọc, không sửa gì trong dự án hay minipc.

## Cách đọc hồ sơ

- **[đã kiểm lại]**: tôi tự đo hoặc tự đọc lại từ dữ liệu, code, ảnh gốc. Có ghi cách đo.
- **[chỉ theo tài liệu]**: chép từ tài liệu, chưa đo lại.
- Tài liệu mâu thuẫn thì ghi cả hai, không tự chọn.
- Đường dẫn viết tắt:
  - `BP/` = PC1 `BCTC_Crawler/BCTC_Process/`
  - `P11/` = `BP/11_Feature_Engineering_FinSTAR/`
  - `BD/` = minipc `~/FPT_Capstone/pc1_upload_20261026/BCTC_Crawler/BCTC_Done/` (dữ liệu BCTC đã rời khỏi PC1 ngày 26/10)
- Tài liệu giai đoạn trên minipc `Data_Folder/Data_BCTC/docs_phases/` trùng với PC1: đã so md5 7 file chính, khớp cả 7 [đã kiểm lại].
- Số ở dạng Việt Nam: dấu chấm ngăn nghìn, dấu phẩy thập phân.

---

## 0. Những điểm làm đổi nội dung báo cáo

1. **"100% cân đối kế toán" trên bộ dữ liệu là kết quả hiển nhiên, không phải phép kiểm.** Cột `liabilities_ty_vnd` được tính bằng `Tổng tài sản − Vốn chủ` (`scripts/etl_build_multimodal_dataset.py` dòng 263–267). Vì vậy 1.208/1.208 dòng luôn đúng, kể cả dòng sai đơn vị [đã kiểm lại: code + tính trên `BD/bctc_multimodal_dataset.parquet`]. Con số "101/101 dòng sai đơn vị vẫn cân" cũng do lý do này. Tương tự, "0 dòng nợ âm" được bảo đảm bằng code: khi vốn chủ lớn hơn tổng tài sản, ETL đổi đơn vị hoặc xóa số vốn chủ (dòng 240–253) [đã kiểm lại: code]. Phép kiểm thật là luật BS_001–003 chạy trên số gốc đọc từ PDF (mục 3.4).
2. **Cột OCR `npat_parent_ty_vnd` sai do lỗi code, không chỉ do OCR.** Với 220 kỳ dạng Phase 4/6, `etl_build_multimodal_dataset.py` dòng 215 đọc "Mã 62" (phần của cổ đông không kiểm soát) thay vì "Mã 61". Đo lại: 189/213 dòng có Mã 62 bằng đúng Mã 62, chỉ 3 dòng bằng Mã 61 [đã kiểm lại]. T07 lại quy lỗi này cho OCR (ví dụ CII Q2/2024). Không ảnh hưởng đầu vào model vì model dùng số Vietcap.
3. **Số HPG 49,95 tỷ trong nhật ký và file Word bị sai.** Tài liệu ghi 194.270 tỷ và 194.320 tỷ. Số đúng là Mã 270 = 224.439.754.917.009 VND và Mã 440 = 224.489.704.917.009 VND, kỳ Q4/2024 [đã kiểm lại: ảnh gốc `q4_p3.png` + full_text + Vietcap 224.489,7 tỷ]. README còn ghi nhầm kỳ thành "Q3/2024".
4. **Bảng tiến độ 22–26 mã trong nhật ký không khớp dữ liệu thật** (mã, ngày, "5/5 Checkpoint Pass"). Danh sách máy thật lấy từ `pdf_path` trong file đánh giá, xem mục 1.5.
5. **"110/110 lượt đạt" và "5/5 Pass" trái với file đánh giá còn lưu.** Trong 130 file checkpoint còn lại có 116 file `NEEDS_IMPROVEMENT`, 14 file `PASSED_PRODUCTION_READY`. Gộp mọi file đánh giá: 1.215 kỳ, 725 PASS, 490 FLAGGED, 9.988/10.514 luật đạt (95,0%) [đã kiểm lại, mục 3.5]. Ngân hàng gần như không được chấm luật: HDB 0 luật, LPB 1, CTG 3, BID 7.
6. **Lỗi đơn vị: 281 và 173 đều có nguồn, đo khác cách.** Ví dụ VCB Q1/2020 trong file ghi lỗi không tái lập được trên bản dữ liệu hiện có (mục 5.4).
7. **Tín hiệu `c_sue` 0,081 (t = 3,79) rất mong manh.** Đúng số khi lấy mẫu kiểu T08, nhưng t rơi còn 1,06–2,38 khi đổi cách lấy mẫu; trung vị chỉ 3 mã mỗi ngày trong cửa sổ (mục 6.6).
8. **95,2% dòng có BCTC dựa vào ngày công bố PROVIDER_CONSENSUS chưa kiểm bằng PDF** (mục 4).

---

## 1. Thu thập

### 1.1. Nguồn

| Nguồn | Vai trò | Trạng thái kiểm |
|---|---|---|
| CDN Vietstock `static2.vietstock.vn` | Nguồn tải PDF chính trong `scripts/download_universe_bctc.py`: 9 mẫu tên file × 3 sàn HOSE/HNX/UPCOM | đã kiểm lại: code |
| CDN CafeF `cafef1.mediacdn.vn` | 2 mẫu tên file. Cộng lại 29 URL mỗi kỳ, khớp "29 URL tĩnh" trong nhật ký §8 mục 13 | đã kiểm lại: code |
| Vietcap IQ API `iq.vietcap.com.vn` | Lấp 18 kỳ không có PDF (`fill_missing_15_filings.py`, `fill_missing_lap_nam.py`); sau đó là nguồn số chính (phase 10–11) | đã kiểm lại: code |
| HOSE (hsx.vn), HNX, website doanh nghiệp | Nằm trong `financial_pipeline/` (ưu tiên 1, 2) | code có; không có số liệu mỗi PDF đến từ đâu |
| Website doanh nghiệp, CafeF, Vietcap | Dùng lại ở phase 08–09 để tìm ngày công bố, không phải để tải dữ liệu chính | chỉ theo tài liệu: `08.../WEB_RECOVERY_RESULTS.md`, `SECONDARY_SOURCE_RESULTS.md` |

- README ghi nguồn là "Vietstock API, Vietcap, HOSE, HNX" [chỉ theo tài liệu: `BP/README.md`].
- **Không có thống kê mỗi PDF đến từ nguồn nào.** Bảng metadata chuẩn chỉ có 451 bản ghi (169 URL HTTP, 282 đường dẫn máy); 331/1.226 kỳ có metadata, chỉ 78 kỳ có URL HTTP [chỉ theo tài liệu: `08.../PIT_AUDIT_REPORT.md`, `audit_summary.json`].

### 1.2. Cách crawl

- Tải: thử lần lượt từng URL, ưu tiên hợp nhất rồi tới riêng. Nhận file khi HTTP 200, lớn hơn 5.000 byte và mở đầu `%PDF`. Lưu theo SHA-256. Chạy 8 luồng, bỏ qua kỳ đã có [đã kiểm lại: `scripts/download_universe_bctc.py`].
- `financial_pipeline/` là đường thứ hai có cơ chế dự phòng 4 nguồn: `OfficialExchange → CompanyIR → CafeF → Vietstock`, thử lại khi lỗi 429/5xx, kiểm PDF rồi khử trùng bằng SHA-256 [đã kiểm lại: README + `config/pipeline.yaml`].
- **Hai đường này khác nhau.** Đường đã tạo ra 1.226 kỳ là `process_bctc.py` + `scripts/run_ticker_batch.py` + `scripts/evaluate_ticker.py` + bước tóm tắt + `etl_build_multimodal_dataset.py`. Số bản ghi của `financial_pipeline` chỉ là 451 dòng nói trên.

### 1.3. Quy mô

| Chỉ số | Giá trị | Trạng thái |
|---|---|---|
| Số mã | 48 (12 ngân hàng: ACB BID CTG HDB LPB MBB SHB STB TCB VCB VIB VPB; 36 mã khác) | đã kiểm lại: dataset, `Stock_universe.json` |
| Số kỳ | 1.226 (CORPORATE 920, BANKING 306) | đã kiểm lại |
| Theo quý | Q1 329, Q2 332, Q3 283, Q4 282 | đã kiểm lại |
| Theo năm | 2020: 189; 2021: 191; 2022: 191; 2023: 190; 2024: 189; 2025: 186; 2026: 90 | đã kiểm lại |
| Khoảng thời gian | `period_end_date` từ 2020-03-31 đến 2026-06-30 | đã kiểm lại |
| Mã đủ 26 kỳ | 41 mã. Thiếu kỳ: KDH 20, VND 22, SSI 23, VIB 23, VPB 23, VCI 24, PDR 25 | đã kiểm lại |
| Mục tiêu lý thuyết | 48 × 26 = 1.248 kỳ (tôi tự tính, tài liệu không ghi) | tự tính |
| Tỷ lệ có kỳ | 1.226/1.248 = 98,2% | tự tính |
| Tỷ lệ có PDF khớp kỳ | 1.208/1.248 = 96,8% | tự tính |
| Dung lượng PDF | 9,02 tỷ byte | đã kiểm lại: cộng kích thước file |

Ghi chú: tỷ lệ trên chỉ là ước lượng vì một số mã có thể chưa niêm yết đủ cả giai đoạn; `Lỗi dữ liệu BCTC lẫn đơn.txt` và memory ghi README cũ từng để 2018–2024, dữ liệu thực là 2020–2026.

### 1.4. Số PDF và số trang: các con số khác nhau

| Con số | Ý nghĩa | Nguồn | Trạng thái |
|---|---|---|---|
| 1.191 PDF | Số PDF đưa vào Git LFS ngày 06/10 | `BP/README.md`, `EXPERIMENTATION_LOG` §9 | chỉ theo tài liệu |
| 1.208 PDF | PDF có tên khớp một kỳ trong dataset; `pdf_sha256` có giá trị ở 1.208 dòng | audit 14/10 | đã kiểm lại |
| 1.214/1.215 | PDF mở được / tổng PDF | `EXPERIMENTATION_LOG` §10 | đã kiểm lại: 1.214 mở được, PDR_Q2_2020 có 0 trang |
| 1.215 PDF | Tổng file trong `Stock_universe/*/*_raw/` | Proposal ghi "khoảng 1.215" | đã kiểm lại: `find`, Python |
| 1.275 PDF | 1.215 + 60 PDF lưu trong `publication_pdf_versions/` | tự cộng | đã kiểm lại |
| >60.000 trang | Tài liệu ghi | `BP/README.md`, `Data.md` | chỉ theo tài liệu |
| 65.612 trang | Đếm tiêu đề `## Trang` trong 1.226 file full_text | | đã kiểm lại |
| 65.778 trang | Tổng số trang của PDF bằng PyMuPDF | | đã kiểm lại |

- 18 kỳ không có PDF: ACB_Q1_2026, BID_Q3_2024, BID_Q4_2023, CTG_Q3_2025, DGC_Q1_2020, FRT_Q1_2021, HDB_Q3_2024, LPB_Q1_2020, LPB_Q1_2026, LPB_Q2_2020, LPB_Q3_2025, LPB_Q4_2025, SBT_Q1_2026, SBT_Q2_2026, SHB_Q1_2021, SHB_Q3_2020, SHB_Q4_2020, VJC_Q1_2025 [đã kiểm lại]. Các kỳ này do script tạo từ Vietcap API, **không qua OCR**, dù tài liệu tính chung vào "676/676 kỳ" [đã kiểm lại: `fill_missing_15_filings.py`].
- 7 PDF có file nhưng không có kỳ trong dataset: KDH_Q4_2021, KDH_Q4_2022, KDH_Q1_2023, KDH_Q3_2023, KDH_Q1_2024, KDH_Q2_2024, PDR_Q3_2020 [đã kiểm lại]. Cả 7 hiện mở được (38–43 trang) bằng PyMuPDF 1.28 trên minipc, trong khi file đánh giá ghi "Failed to open file" hoặc 0 trang. Lý do lệch chưa rõ.
- 4 kỳ KDH (Q1/2023, Q3/2023, Q1/2024, Q2/2024) từng bị thêm bằng số gõ tay ở T05, sau đó gỡ ở T11 (mục 2, phase 11).
- Trung vị 50 trang mỗi PDF, lớn nhất 195 trang (SSI_Q4_2024) [đã kiểm lại].

### 1.5. Máy xử lý thật

Lấy từ `pdf_path` trong 48 file đánh giá [đã kiểm lại]:

| Máy | Số mã | Mã |
|---|---:|---|
| PC_Bang | 22 | BID CII CTG DCM DGC DPM DXG FPT HAG HDB HPG ITA KBC LPB MBB MWG NVL SBT SHB VHM VIC VNM |
| PC_Tuan | 22 | BVH GAS GMD HAH HSG KDH MSN NKG PDR PLX POW PVD SAB SSI STB TCB VCB VCI VIB VND VPB VRE |
| Lap_Nam | 4 | ACB FRT PNJ VJC |

Mâu thuẫn:

- `EXPERIMENTATION_LOG` §5 ghi PC_Bang gồm VCB, FPT, MWG, VNM, HPG, VIC, VHM, VRE, MSN, GAS, SAB, PLX, POW, VJC, HVN, BVH... HVN không thuộc 48 mã, VJC xuất hiện 2 lần.
- `06.../PHASE_6_TO_8...md` ghi PC_Tuan làm ACB, TPB, STB, EIB, MSB, OCB và Lap_Nam làm VIB, SSB, NAB, BVB. TPB, EIB, MSB, OCB, SSB, NAB, BVB không thuộc 48 mã.
- `EXPERIMENTATION_LOG` §9 ghi PC_Tuan có CII, DCM, DGC, DPM, DXG... trong khi các mã này thuộc PC_Bang theo `pdf_path`.
- `Prompt/Prompt.md` khớp với `pdf_path` ở PC_Bang (22 mã), Lap_Nam (ACB FRT PNJ VJC) và 6 mã PC_Tuan được liệt kê.

### 1.6. Loại PDF: scan hay số

| Nguồn | Con số |
|---|---|
| `BP/README.md` | 85% là scan, không có lớp chữ |
| `EXPERIMENTATION_LOG` §1, file Word | Hơn 90% là scan/photocopy |
| Đo của tôi, nhóm A | 563/1.214 PDF (46,4%): 9 trang mẫu không trang nào đủ chữ |
| Đo của tôi, nhóm B | 1.071/1.214 PDF (88,2%): dưới một nửa số trang mẫu đủ chữ |
| Đo của tôi, nhóm C | 89/1.214 PDF (7,3%): mọi trang mẫu đều đủ chữ |

- Nhóm B bao gồm nhóm A (563 kỳ nằm trong 1.071 kỳ), nên 3 dòng này không cộng lại thành 100%.
- Cách đo [đã kiểm lại]: mỗi PDF lấy tối đa 9 trang (6 trang đầu, trang giữa, 2 trang cuối). Trang "đủ chữ" khi có từ 120 ký tự, cùng ngưỡng với `PdfClassifier` và `process_bctc.py`.
- Đây là ước lượng theo mẫu. Có chữ chưa chắc là PDF số: nhiều file có lớp chữ OCR rất xấu (ví dụ KDH: "Cong ty C 6 phn Du tu'").
- Tỷ lệ nhóm A theo năm: 2020 68,5%; 2021 56,3%; 2022 49,0%; 2023 42,4%; 2024 34,9%; 2025 35,7%; 2026 27,9%.
- Nhóm A theo mã: 0% ở GMD, ITA, POW; 100% ở HSG, PDR, STB, VCB, VCI.

---

## 2. Quy trình theo phase 1 → 11

Tài liệu dùng 2 cách đánh số. Thư mục `BP/` có 01–11. `EXPERIMENTATION_LOG` có "8 giai đoạn" rồi thêm giai đoạn 9, 10 (05–06/10). Bảng dưới theo thư mục, chèn 2 giai đoạn kia đúng thứ tự thời gian. Ngày và số trong bảng [chỉ theo tài liệu] nếu không ghi khác.

| Phase | Ngày | Vấn đề | Cách làm | Số kết quả | Quyết định |
|---|---|---|---|---|---|
| 01 Crawler + DB | 25/09 | Cần dữ liệu BCTC ban đầu | `crawler.py`, `filings_crawler.py` cào chữ vào SQLite/Postgres | Mất cấu trúc thuyết minh, nợ vay, biến động vốn | Phải đọc trực tiếp PDF gốc |
| 02 Thử VLM | 25/09 | PDF không đọc được bằng cách thường | Gọi `qwen2.5vl:7b` qua Ollama, thử HPG Q4/2024 (32 trang) | Trang ngang bị cắt cột, model lặp chữ | Giữ 2 file đầu ra `full_text.md`, `summary.md` |
| 03 So sánh model | 26/09 | Chọn model | Qwen2.5-VL 7B và Gemma | Xem mục 3.1 | Chọn Qwen2.5-VL 7B |
| 04 Vòng kiểm | 26–27/09 | Lỗi bảng, lỗi dấu, bảng giả | 3 vòng đánh giá trên HPG, FPT, MWG (Agent 1 sửa, Agent 2 chấm) | 98,7% → 100% trang; bảng phức tạp 45,0% → 93,5%; 35/36 luật lệch 0 VND | Đạt mốc chạy thật |
| 05 Bằng chứng ảnh | 27/09 | Luật 270 = 440 của HPG không đạt | Xem ảnh gốc | Lệch 49,95 tỷ là lỗi in của doanh nghiệp [đã kiểm lại ảnh `q4_p3.png`] | Giữ nguyên số gốc, không sửa |
| 06 Cụm 3 máy | 28–30/09 | Một máy không đủ | Ollama cổng 11435, 2 luồng, RTX 5060 Ti 16 GB | VRAM 8,3–8,4 GB; 3,5–5 phút/kỳ | Chạy theo lô, 5 checkpoint mỗi mã |
| 07 Tóm tắt ngữ nghĩa | 30/09–03/10 | Regex gán 0 VND khi không khớp; ngân hàng bị áp mẫu doanh nghiệp | `qwen2.5:14B` đọc 9 trang đầu + 3 trang cuối, xuất JSON, 2 mẫu TT49/TT200 | 676/676 kỳ "Clean", 0% số 0 ảo (26 mã) | Bỏ regex. Sau này audit 16/10 cho thấy vẫn còn lỗi (mục 5.6) |
| Giai đoạn 9 Gộp | 05–06/10 | Dữ liệu nằm ở 3 máy | Gộp về `BCTC_Done`, Git LFS | 48 mã, 1.226 kỳ | Một thư mục duy nhất |
| Giai đoạn 10 Kiểm dữ liệu | 06/10 | 193 kỳ ngân hàng/tập đoàn lớn bị chia nhầm 1e6, nợ phải trả âm; 4 kỳ không phải BCTC bị gán 0 | Sửa ETL; đưa PDR Q2/2020, VND Q4/2021, VNM Q1/2023, VNM Q4/2023 về NULL; UPSERT Postgres | 1.226/1.226 kỳ; 0 bản ghi nợ âm | Bộ dữ liệu "V4.0" |
| 08 Kiểm PIT | 14/10 | Dataset không có ngày công bố; pipeline dùng ngày giả định | Quét 3.023 file, 1.226 dòng, 1.208 PDF; tìm bằng chứng công bố | 60 kỳ xác minh, 1.166 kỳ chưa biết; phủ quan sát 16,64% | Không dùng ngày ký, ngày cuối kỳ, hạn nộp làm ngày công bố |
| 09 Ngày nhiều nguồn | 14/10 | 16,64% quá thấp để train | Luật đồng thuận Vietcap + CafeF, lấy ngày muộn nhất | 1.061 kỳ PROVIDER_CONSENSUS; phủ 94,69%; backtest 0 kỳ sớm | Tách trạng thái, bật bằng `--include-provider` |
| 10 Vietcap | 15/10 | OCR không đủ tin cậy | `fetch_vietcap_statements.py` lấy 4 báo cáo của 48 mã | 1.633 kỳ × 2.102 cột [đã kiểm lại]; thư mục chỉ có file thô, không có báo cáo riêng | Số Vietcap thành nguồn chính, OCR chỉ để đối chiếu |
| 11 Đặc trưng và đóng gói | 14–16/10 | Biến BCTC thành đầu vào model | Chọn đặc trưng 2 lần, T07–T11, đóng gói v2–v5 | 0/22 đặc trưng số qua cổng; `finstar_train_ready_v5` 79.676 dòng × 25 cột [đã kiểm lại] | BCTC vào model qua chữ (fact sheet + MD&A), không vào vector số |

Sau phase 11 (ngoài `BP/`):

- Gói data v4 có nhóm token `bctc` 8 cột, chỉ 1 số thật (mục 6.8).
- Thử BCTC dạng sự kiện lần nữa rồi đóng: "ΔMCC chứa 0 ở 3/3 fold; ΔIC val −0,036 [−0,064; −0,010]" [chỉ theo tài liệu: `Training_model/task_board.md`].
- T-013 ngày 26/10: kiểm lỗi đơn vị không lọt vào fact sheet (mục 7.4).

Việc riêng trong phase 11:

| Mã | Nội dung | Kết quả |
|---|---|---|
| T07 | Phân loại ô lệch OCR/API | Mục 5.3 |
| T08 | Vì sao 0/22 | Mục 6.5 |
| T09 | Bỏ câu "lợi suất 5 phiên tới" khỏi lời giải thích, số BCTC lấy từ fact sheet, đóng gói v4 | Trước đó nhãn lộ vào 100% bài giải thích |
| T10 | Thêm 2 ô sự kiện vào vector số | Không đạt cổng: macro-F1 0,3300 → 0,3261; rank-IC 0,0125 → 0,0120 |
| T05 → T11 | 4 kỳ KDH được thêm bằng số gõ tay và ghi PASS không thật, sau đó gỡ | Vi phạm quy tắc không bịa số. Do không có ngày công bố nên chưa từng vào dữ liệu train. Bảng BCTC về 1.226 kỳ |

Mâu thuẫn về thời gian: nhật ký ghi PC_Bang chạy từ 30/09, còn `Prompt.md` ghi CII xong 29/09 02:27 và summary CII Q2/2024 có giờ xử lý 28/09 18:40 [đã kiểm lại file summary].

---

## 3. OCR / VLM

### 3.1. So sánh mô hình và phương pháp

**Mọi số trong bảng này [chỉ theo tài liệu]. Không tìm thấy file kết quả đo gốc.** Code chạy so sánh có trong `03_Phase3...`, kết quả đo thì không.

| Tiêu chí | Qwen2.5-VL 7B | Gemma | Nguồn |
|---|---:|---:|---|
| Tốc độ | 14,2 s/trang | 22,8 s/trang | `EXPERIMENTATION_LOG` §3.3, file Word §3 |
| Độ chính xác tiếng Việt | 98,5% | 91,2% | như trên |
| Giữ bảng Markdown | 95,2% | 78,4% | file Word §3 |
| Giữ số âm trong ngoặc | 100,0% | 86,0% (log: "mất 14%") | như trên |
| VRAM | ~5,9 GB | ~7,2 GB | như trên |
| Kết luận | Chọn | Loại | |

Tên model Gemma khác nhau: tài liệu ghi "Gemma-3-Vision", code ghi `gemma3:12b` [đã kiểm lại: `extract_full_quarter_gemma3.py`].

| Hướng đã thử (`BP/README.md` §2) | Công cụ | Kết quả | Lý do |
|---|---|---|---|
| OCR truyền thống | Tesseract, PaddleOCR | Dưới 15% khớp | Vỡ bảng 4 cột, mất số âm |
| Đọc lớp chữ PDF | pdfplumber, Camelot | Dưới 20% đọc được | PDF scan không có lớp chữ |
| LLM đám mây | GPT-4o, Claude 3.5 Sonnet | Đọc tốt | Chi phí trên 900 USD, vướng giới hạn 429 |
| VLM chạy máy + kiểm kế toán | Qwen2.5-VL 7B | Được chọn | Chi phí 0, chạy trên GPU cá nhân |

- Gemini: có trong `financial_pipeline` (`GeminiMultimodalOcrEngine`, `pipeline.yaml` để gemini đứng đầu chuỗi dự phòng; `DEPLOYMENT_GUIDE.md` khuyến nghị) [đã kiểm lại: code]. **Không có số so sánh Gemini nào** và không có bằng chứng Gemini tạo ra dữ liệu 1.226 kỳ.
- `financial_pipeline/src/pdf/ocr.py` còn có PaddleOCR, EasyOCR, Tesseract, QwenVl, Dummy [đã kiểm lại].

### 3.2. Cấu hình đã chạy

| Thông số | Giá trị | Trạng thái |
|---|---|---|
| Model OCR | `qwen2.5vl:7b` qua Ollama | đã kiểm lại: `process_ticker.py`, `run_ticker_batch.py` |
| `num_ctx`, `num_predict`, `temperature` | 8192, 6144, 0,0 | đã kiểm lại: `process_bctc.py` dòng 306–310 |
| Lúc nào gọi VLM | Trang dưới 120 ký tự, trang xoay ngang, hoặc có số/từ khóa tài chính mà không có bảng | đã kiểm lại: dòng 605 |
| Đọc lại khi luật không đạt | Có, thử lại 2 lần với độ phân giải cao hơn | đã kiểm lại |
| Model tóm tắt | `qwen2.5:14B`, `num_ctx` 28.672, `temperature` 0,05 | đã kiểm lại: `llm_semantic_summary.py` |
| Xử lý song song | 2 luồng | đã kiểm lại: mặc định `--workers 2` |

DPI mâu thuẫn: README ghi 200–300; `EXPERIMENTATION_LOG` §8 mục 7 ghi 150–180; file Word ghi 150; code phase 2–3 để 90–100. Bản chạy thật chưa xác định.

Cấu hình máy PC_Bang mâu thuẫn: báo cáo phase 6 ghi AMD Ryzen 5, 32 GB RAM; tài liệu phase 7 ghi Intel Core i7-12700KF, 16 GB RAM.

### 3.3. Kết quả 3 vòng kiểm trên mẫu

Mẫu: HPG Q4/2024 (32 trang), FPT Q1/2024 (46 trang), MWG Q4/2024 (42 trang); tổng 120 trang. Vòng 0 chỉ có 78 trang. [chỉ theo tài liệu: `04.../evaluation_iteration_00..02.md`]

| Chỉ số | Vòng 0 | Vòng 1 | Vòng 2 | Ngưỡng |
|---|---:|---:|---:|---:|
| Bao phủ trang | 98,7% (77/78) | 100% (120/120) | 100% (120/120) | ≥ 99% |
| Bao phủ chữ | 78,0% | 93,5% | 95,2% | ≥ 90% |
| Ô số đúng | 92,0% | 95,3% | 98,4% | ≥ 95% |
| Dấu đúng | 100% | 100% | 100% | ≥ 99,5% |
| Bảng, tính nghiêm | 76,0% | 91,2% | 94,8% | ≥ 90% |
| Bảng đơn giản | 94,0% | 97,5% | 99,0% | ≥ 95% |
| Bảng phức tạp | 45,0% | 88,5% | 93,5% | ≥ 85% |
| Bảng xoay ngang | 82,0% | 91,0% | 98,0% | ≥ 85% |
| KPI chính | 95,0% | 100% (20/20) | 100% (20/20) | 100% |
| Đẳng thức kế toán | 91,7% | Xem dưới | 100% tin cậy | 100% |
| Số lần ảo giác | 3 | 0 | 0 | 0 |
| Lỗi nghiêm trọng | 4 | 0 | 0 | 0 |

- Mâu thuẫn ở "đẳng thức kế toán" vòng 1: `evaluation_iteration_01.md` và `FINAL_PIPELINE_REPORT.md` ghi "100% tin cậy"; `evaluation_iteration_02.md` và file Word ghi 91,7%.
- Cách tính các tỷ lệ này (ví dụ 98,4% ô số) không có trong tài liệu, phần lớn do tác nhân đánh giá tự nhận định. Mẫu chỉ 3 tài liệu, và các vòng sửa dùng đúng mẫu này nên không phải mẫu độc lập.
- Các lỗi đã sửa trong vòng lặp:
  - HPG trang 29: ô `-` bị coi là dòng trống.
  - FPT trang 8: bảng 2 tầng làm hết token, mất Mã 62.
  - FPT trang 14, 15, 20: văn xuôi bị ép thành bảng cân đối giả.
  - MWG trang 6, 9, 10: xoay nhầm do đường kẻ dọc, sửa bằng `cv2.morphologyEx`.
  - FPT trang 11: số âm trong ngoặc vuông `[...]`.
  - Bộ kiểm sai dấu chi phí khi số đã có ngoặc âm.

### 3.4. Bộ kiểm kế toán

Code `financial_pipeline/src/pipeline/accounting_math_validator.py` (dung sai 1.000 VND) [đã kiểm lại]. Số đạt/không đạt lấy từ 48 file đánh giá hiện có (764 kỳ) [đã kiểm lại]:

| Luật | Nội dung | Đạt | Không đạt |
|---|---|---:|---:|
| BS_001 | Mã 270 = Mã 100 + Mã 200 | 538 | 9 |
| BS_002 | Mã 440 = Mã 300 + Mã 400 | 705 | 11 |
| BS_003 | Mã 270 = Mã 440 | 713 | 13 |
| IS_001 | Doanh thu thuần = Doanh thu − Giảm trừ | 564 | 20 |
| IS_002 | Lợi nhuận gộp = Doanh thu thuần − Giá vốn | 556 | 21 |
| IS_003 | LNST = LNTT − Thuế (± hoãn lại) | 623 | 73 |
| IS_004 | LNST = Công ty mẹ + Không kiểm soát | 585 | 25 |
| CF_001 | Lưu chuyển thuần = HĐKD + ĐT + TC | 636 | 10 |
| CF_002 | Tiền cuối kỳ = Đầu kỳ + Lưu chuyển + Tỷ giá | 414 | 76 |
| XRECON_001 | Tiền CĐKT (110) = Tiền cuối LCTT (70) | 446 | 20 |
| XRECON_002 | Tiền CĐKT = Thuyết minh | 484 | 0 |
| DEBT_001 | Tổng nợ vay | 553 | 0 |
| **Tổng** | | **6.817** | **278** |

- **DEBT_001 luôn đạt** vì code gán `passed=True`, không so sánh gì. Bỏ luật này thì 6.264/6.542 = 95,8%.
- Luật chỉ chạy khi đọc được đủ số. Vì vậy mẫu số thay đổi theo kỳ, và nhiều kỳ ngân hàng không có luật nào được chạy.

### 3.5. Tỷ lệ đạt: tài liệu và dữ liệu

| Nguồn | Nói gì |
|---|---|
| `EXPERIMENTATION_LOG` §1, §3.8; `PHASE_6_TO_8` | 110/110 lượt kiểm đạt, "5/5 CP Pass" |
| `BP/README.md` | "Thành công 100% VAS", "100% kỳ BCTC cân đối" |
| `Data.md` | "100,0% tuyệt đối trên toàn bộ 1.226 kỳ" |
| `Prompt.md` (bảng do người vận hành ghi) | FPT 89,97% (260/289); HPG 98,2%; DXG 94,8%; HAG 93,6%; ITA 94,55%; KBC 96,7%; MWG 98,15%; NVL 81–97%; SBT 95–98%; VHM 76–98%; VIC 92–97%; VNM 82–91%; DGC 94,6%; DPM 89,66%; CII 100% (282/282); DCM 100% |
| `Prompt.md` (quy tắc) | `NEEDS_IMPROVEMENT` không phải PASS; lỗi nguồn không được ghi là thành công |

Dữ liệu còn lưu [đã kiểm lại trên minipc]:

| Tập file | Số kỳ | PASS | FLAGGED | Luật đạt / tổng | Tỷ lệ |
|---|---:|---:|---:|---:|---:|
| 48 file `*_evaluation.json` hiện có trong `BD/Stock_universe/` | 764 | 527 | 237 | 6.817 / 7.095 | 96,1% |
| File checkpoint + milestone trong `_backup/BCTC_Done_cleanup_20261015/` (45 mã) | 1.137 | 670 | 467 | 9.174 / 9.676 | 94,8% |
| Gộp hai tập, mỗi kỳ lấy bản mới nhất (48 mã) | 1.215 | 725 | 490 | 9.988 / 10.514 | 95,0% |

- 130 file checkpoint: 116 `NEEDS_IMPROVEMENT`, 14 `PASSED_PRODUCTION_READY`. 19 file milestone: 17 PASS, 2 FAIL.
- Tài liệu nói 110 lượt (5 × 22 mã); file còn lại có 26 mã × 5 = 130 lượt.
- Quyết định ở 48 file hiện có: 23 mã `NEEDS_IMPROVEMENT`, 22 `PASS (Production Ready)`, 3 `PASSED_PRODUCTION_READY`. Với 22 mã PC_Bang, file hiện có chỉ chứa nhóm kỳ cuối (4–5 kỳ).
- Số luật được chạy ở ngân hàng rất ít sau khi gộp: HDB 0, LPB 1, CTG 3, BID 7, SHB 21 (trong đó đạt 0, 0, 2, 5, 11). 25 kỳ có ghi "CRITICAL: No accounting rules evaluated".
- 8 kỳ bị ghi 0 trang trong file đánh giá: KDH Q4/2021, Q4/2022, Q1/2023, Q3/2023, Q1/2024, Q2/2024; PDR Q2/2020, Q3/2020.
- "Clean" ở phase 7 là phép kiểm yếu: chỉ cần tổng tài sản và vốn chủ có giá trị khác 0, hoặc là tài liệu chỉ có chữ ký (`evaluate_final_summaries.py` dòng 84). Không so số với PDF [đã kiểm lại: code]. Vì vậy "676/676 Clean" không có nghĩa số đúng.
- Báo cáo `LAP_NAM_SUMMARY_QUALITY_AUDIT_REPORT.md` chép nguyên phần "đối soát ngân hàng BID, CTG..." của PC_Bang, dù Lap_Nam không có các mã đó.

### 3.6. Ca HPG 49,95 tỷ

| Nguồn | Mã 270 | Mã 440 | Kỳ |
|---|---|---|---|
| `evaluation_iteration_02.md`, `hpg_q4_2024_full_text.md`, ảnh `q4_p3.png` | 224.439.754.917.009 | 224.489.704.917.009 | Q4/2024 |
| `EXPERIMENTATION_LOG` §3.5 | 194.270 tỷ | 194.320 tỷ | Q4/2024 |
| File Word §5 | 194.270.824.966 VND | 194.320.774.966 VND | Q4/2024 |
| `BP/README.md` | "49.95B" | | Q3/2024 |

- [đã kiểm lại] Ảnh gốc in Mã 270 = 224.439.754.917.009. Vietcap ghi tổng tài sản 224.489,7 tỷ, khớp Mã 440. Kết luận "lỗi in của doanh nghiệp" có cơ sở.
- Tài liệu nói hệ thống gắn nhãn `SOURCE_DOCUMENT_INCONSISTENCY`; summary thực tế chỉ ghi `FAIL (Lệch: 49,950,000,000 VND)` [đã kiểm lại: `hpg_q4_2024_summary.md`].
- Dataset giữ 224.439,75 tỷ, nên `liabilities_ty_vnd` = 109.792,29 tỷ, thấp hơn số Mã 300 là 109.842,25 tỷ. Đây là ví dụ cho thấy cột nợ phải trả là số tính ra.

---

## 4. Point-in-time (chỉ dùng thông tin đã công bố)

### 4.1. Kiểm toán 14/10: vấn đề

[chỉ theo tài liệu: `08.../PIT_AUDIT_REPORT.md`, `audit_summary.json`]

- Dataset khi đó: 1.226 kỳ × 28 cột, không có `published_at` hay `available_at`. `period_end_date` chỉ là ngày cuối quý.
- Pipeline dùng ngày giả định theo hạn nộp: Q1 → 30/04; Q2 → 15/08; Q3 → 30/10; Q4 → 30/03 năm sau.
- Phạm vi kiểm: 3.023 file, toàn bộ 1.226 dòng, 2 trang đầu của 1.208 PDF, 79.676 quan sát.
- Ca chứng minh: POW Q2/2024. Dữ liệu gán 15/08/2024, thật ra công bố 28/08/2024 lúc 18:00, PDF trùng SHA-256 với bản trên website. 10 quan sát bị dùng sớm (9 trước ngày công bố, 1 đúng ngày nhưng trước 18:00).
- 496 kỳ có dấu thời gian ký; 29 kỳ có ngày ký muộn hơn ngày giả định. Tài liệu nhấn mạnh đây chỉ là cảnh báo, không phải ca rò rỉ đã xác nhận.

### 4.2. Sửa ở phase 08

- Thêm 14 cột, dataset từ 28 lên 42 cột, số tài chính giữ nguyên.
- Mỗi kỳ có hash PDF, hash nội dung, `published_at`, độ chính xác thời gian, bằng chứng.
- Không dùng ngày ký, ngày cuối kỳ, hạn nộp làm ngày công bố.
- Mốc quyết định 14:45. Chỉ biết ngày thì dùng từ phiên kế tiếp theo lịch phiên thật.
- POW Q2/2024: `available_at` = 29/08/2024 14:45.
- Số kỳ xác minh tăng dần: 1 → 38 (bằng chứng trong PDF, tôi suy từ 58 − 20) → 58 (web Hòa Phát, PV Power: tải 90 PDF, 21 bản trùng hash, 20 kỳ mới) → 60 (2 kỳ VCI).

### 4.3. PROVIDER_CONSENSUS (phase 09)

Luật trong `point_in_time.consensus_publication` [đã kiểm lại: code]:

1. Với mỗi nguồn (Vietcap `publicDate`, tiêu đề CafeF dạng "TICKER: ... BCTC"), lấy ngày **muộn nhất** nằm trong khoảng (cuối kỳ, cuối kỳ + 150 ngày] và không sớm hơn ngày ký PDF.
2. Các nguồn lệch nhau quá 14 ngày: `PROVIDER_CONFLICT`, để trống.
3. Mọi ngày đều trước ngày ký: `PROVIDER_VERSION_MISMATCH`, để trống.
4. Lấy ngày muộn nhất giữa các nguồn. `updateDate` của Vietcap không bao giờ dùng.

Trạng thái 1.226 kỳ:

| Trạng thái | Số kỳ | Dùng được | Trạng thái kiểm |
|---|---:|---|---|
| VERIFIED_OFFICIAL_PDF | 23 | Có | đã kiểm lại: manifest + dataset |
| VERIFIED_PDF_DISCLOSURE | 37 | Có | đã kiểm lại |
| PROVIDER_CONSENSUS | 1.061 | Có | đã kiểm lại |
| PROVIDER_CONFLICT | 79 | Không | đã kiểm lại: manifest |
| UNVERIFIED | 18 | Không | đã kiểm lại: manifest |
| PROVIDER_VERSION_MISMATCH | 8 | Không | đã kiểm lại: manifest |

Tổng dùng được 1.121, không dùng được 105. Trong dataset, 105 kỳ gộp chung là `UNVERIFIED`, còn manifest giữ 3 loại.

Backtest trên 60 kỳ đã xác minh [chỉ theo tài liệu: `09.../RESULTS.md`, `consensus_summary.json`]:

- 53/60 có ngày đồng thuận; 5 CONFLICT; 2 VERSION_MISMATCH.
- **0 kỳ sớm hơn ngày thật.**
- Lệch trung vị +1 ngày, lớn nhất +64 ngày.
- Kỳ lệch trên 30 ngày: BID_Q4_2024 (64), HPG_Q4_2025 (59), GAS_Q2_2022 (44), DCM_Q4_2024 (38), DCM_Q4_2025 (31).
- Tài liệu cũng ghi: so ngày Vietcap riêng lẻ với 58 kỳ thì 25 trùng, 3 sớm hơn, 30 muộn hơn.

### 4.4. Mức độ kiểm PDF

- Chỉ 60 kỳ có bằng chứng thật: PDF tự ghi đã công bố, hoặc PDF tải về trùng hash với trang chính thức.
- 1.061 kỳ PROVIDER_CONSENSUS **chưa đối chiếu PDF độc lập**. Ngày ký PDF được dùng làm mốc chặn dưới ở 166 kỳ (`signing_dates_used`) [chỉ theo tài liệu].
- HOSE, HNX, SSC chưa được tìm [chỉ theo tài liệu: `09.../RESULTS.md` §5].
- vnstock gọi cùng API Vietcap nên không phải nguồn độc lập.

### 4.5. Độ phủ

| Mốc | Quan sát có BCTC / 79.676 | Trạng thái |
|---|---:|---|
| Ngày giả định (trước sửa) | 75.756 | chỉ theo tài liệu |
| 58 kỳ xác minh | 11.741 (14,74%) | chỉ theo tài liệu |
| 60 kỳ xác minh | 13.258 (16,64%) | chỉ theo tài liệu |
| + PROVIDER_CONSENSUS | 75.448 (94,69%) | chỉ theo tài liệu: `phase2_multimodal_join_report.md` |
| v5 sau khi chỉnh theo `available_at_eff` | 75.435 (94,68%) | đã kiểm lại |

Trong v5 [đã kiểm lại]:

- Theo trạng thái: PROVIDER_CONSENSUS 71.788 (95,2% dòng có BCTC), VERIFIED_PDF_DISCLOSURE 2.345, VERIFIED_OFFICIAL_PDF 1.302.
- 4.241 dòng không có BCTC, toàn bộ ở train, năm 2020. Tài liệu `P11/README.md` §6.4 ghi 4.228; `Training_model` ghi 4.241.
- Dùng BCTC cũ: 7.223 dòng trên 120 ngày, 1.143 dòng trên 200 ngày, lâu nhất 394 ngày.
- Số kỳ khác nhau được dùng: 1.110.

Theo tài liệu: phủ theo tập khi có provider là train 92,92%, các tập khác 100%; chỉ VERIFIED thì train 14,4%, các tập khác 23,4% (`bctc_features_join_summary*.json`). `Training_model/task_board.md` ghi "89% ngày công bố là PROVIDER_CONSENSUS"; tính trên 79.676 dòng tôi ra 90,1%.

### 4.6. `available_at_eff` và kiểm rò rỉ

- `available_at_eff` = ngày muộn hơn giữa ngày công bố và cuối ngày `publicDate` Vietcap [đã kiểm lại: `05d_bctc_api_features.py`]. 69/1.121 kỳ bị đẩy muộn vì lý do này, thường là Q2 soát xét và Q4 kiểm toán [chỉ theo tài liệu].
- Lệch quý trước chỉ dùng khi quý đó đã công bố trước kỳ hiện tại (`lag` trong `05a`) [đã kiểm lại: code].
- Kết quả: 0 trường hợp `available_at > prediction_at`; kiểm cắt theo năm 2022, 2023, 2024 đều 0 [chỉ theo tài liệu: `bctc_features_join_summary.json`, `phase7_package_v5_report.md`].
- Tài liệu nói rõ: không chứng nhận toàn bộ mô hình không rò rỉ.

---

## 5. Vietcap, lỗi dữ liệu, tóm tắt bịa, MD&A

### 5.1. Vietcap statements

- `scripts/fetch_vietcap_statements.py` gọi `iq.vietcap.com.vn/.../financial-statement` cho 4 phần: BALANCE_SHEET, INCOME_STATEMENT, CASH_FLOW, NOTE [đã kiểm lại: code].
- `BD/vietcap_statements_quarterly.parquet`: 1.633 kỳ × 2.102 cột, 48 mã, năm 2018–2026, 34–35 kỳ mỗi mã [đã kiểm lại]. Số 2018–2019 chỉ để tính so cùng kỳ.
- Bản hiện có là số mới nhất của nhà cung cấp, có thể đã điều chỉnh hồi tố, không phải số tại ngày công bố [chỉ theo tài liệu].
- `05d_bctc_api_facts.parquet`: 1.226 dòng × 14 cột; trên 1.121 kỳ dùng được thì doanh thu, LNST công ty mẹ, CFO quý không thiếu ô nào; không có cột ROE; BVH có 24 ô doanh thu = 0 [chỉ theo tài liệu: T07].

### 5.2. Lỗi CFO lũy kế

- Tỷ lệ trung vị so với Q1: CFO 1,00 / 1,44 / 2,58 / 3,56, tức là số **lũy kế từ đầu năm**. Doanh thu (1,00 / 1,15 / 1,15 / 1,33) và NPAT (1,00 / 1,21 / 1,19 / 1,60) là số quý [chỉ theo tài liệu: `P11/reports/bctc_input_audit.md`].
- CFO thiếu 54,6%: chỉ 556/1.226 dòng có giá trị [đã kiểm lại].
- Cách xử lý ban đầu: `cfo_q = lũy kế kỳ này − lũy kế kỳ trước`. Về sau dùng CFO quý từ Vietcap (`cfa18`). Khi đối chiếu thì cộng dồn số Vietcap để so với OCR [đã kiểm lại: `reconcile` trong `05d`].
- Ví dụ khác: ACB Q2/2020 doanh thu 15.463 so với 4.102 theo quý [chỉ theo tài liệu: `CLEANUP_AND_DB_SYNC`].

### 5.3. OCR so với Vietcap

Khớp = lệch tương đối ≤ 2%. Bảng theo `P11/reports/bctc_ocr_vs_api_reconciliation.md`, số ô đã đếm lại từ file CSV [đã kiểm lại].

| Chỉ tiêu | Số ô | Khớp | Tỷ lệ | Lệch trung vị |
|---|---:|---:|---:|---:|
| Tổng tài sản | 1.185 | 1.068 | 90,1% | 0,0% |
| Vốn chủ | 1.121 | 927 | 82,7% | 0,0% |
| Doanh thu (phi ngân hàng) | 757 | 483 | 63,8% | 0,0% |
| CFO (so lũy kế) | 548 | 339 | 61,9% | 0,0% |
| LNST | 1.065 | 595 | 55,9% | 0,2% |
| LNST công ty mẹ | 934 | 370 | 39,6% | 32,6% |
| **Tổng** | **5.610** | **3.782** | **67,4%** | |

- T07 báo 5.630 ô, 3.800 khớp, 1.830 lệch (67,5%), đo khi bảng còn 1.230 kỳ. CSV hiện tại sau T11 là 5.610 ô, 1.828 lệch.
- OCR ở đây là số **đã qua làm sạch `05a`**, không phải số thô.

Nguyên nhân 1.830 ô lệch theo T07 [chỉ theo tài liệu]:

| Nhóm | Số ô | Tỷ lệ | Ví dụ |
|---|---:|---:|---|
| OCR đọc sai thật (sai dòng, sai cột) | 929 | 50,77% | HSG Q1/2021 đọc cột đầu năm; MWG Q1/2023 đọc vốn điều lệ thành LNST |
| Lấy số lũy kế thay số quý | 340 | 18,58% | GAS Q4/2022 doanh thu 100.723,55 so với 22.051,96 tỷ |
| Khác định nghĩa | 335 | 18,31% | HSG, SBT lệch niên độ: 237 ô; công ty chứng khoán, bảo hiểm |
| Vietcap điều chỉnh hồi tố, soát xét | 183 | 10,00% | CII Q2/2024 NPAT 129,29 so với 112,80 tỷ |
| Sai đơn vị hoặc do `clean_scale` | 43 | 2,35% | DXG Q4/2023: 4,97 tỷ bị nhân thành 4.970 tỷ |

Phát hiện khi kiểm lại, T07 chưa ghi [đã kiểm lại]:

- `etl_build_multimodal_dataset.py` dòng 215 đọc "Mã 62" cho `npat_parent` ở 220 kỳ dạng Phase 4/6. Mã 62 là phần của cổ đông không kiểm soát.
- Trong 220 kỳ này, 213 kỳ có Mã 62; 189 kỳ có `npat_parent` bằng đúng Mã 62; 3 kỳ bằng Mã 61.
- Tỷ lệ khớp Vietcap ≤ 2% trên cột thô trong dataset: nhóm Phase 4/6 chỉ 5/213, nhóm Phase 7 là 317/742. Số này khác 370/934 ở bảng trên vì bảng trên dùng số đã qua `05a`.
- Ví dụ T07 nêu ở nhóm "khác định nghĩa": CII Q2/2024 lấy 114,37 tỷ. File summary của kỳ này ghi đúng Mã 61 = 14,92 tỷ và Mã 62 = 114,37 tỷ, nên lỗi nằm ở bước ETL, không phải OCR.
- Số 57,1% "OCR đọc sai thật" của `npat_parent` trong T07 vì vậy cần xem lại. Cột này không vào model.

### 5.4. Lỗi lẫn đơn vị

| Nguồn | Cách đo | Số dòng | Số mã | Dòng ngân hàng |
|---|---|---:|---:|---|
| `Lỗi dữ liệu BCTC lẫn đơn.txt`, `Project_proposal.md` | So vốn hóa cuối kỳ, lệch khoảng 1.000 lần, trên `Data_BCTC/...parquet` | 281/1.226 (23%) | 31 | 196 dòng ở cột tổng tài sản |
| `BP/README.md`, `GIAI_DOAN_2` §7, cột `ocr_api_unit_error_n` | So Vietcap trên 5 cột, |log10| ≥ 2,5 (khoảng 316 lần trở lên) | 173/1.226 | 25 | 7 |
| Memory dự án | Kết luận từ cách đo trên | 173/1.226 | 25 | "banks NOT affected" |
| `EXPERIMENTATION_LOG` §10 | Lỗi chia nhầm 1e6, đã sửa ngày 06/10 | 193 kỳ | 7 ngân hàng + tập đoàn lớn | |

Kiểm lại [đã kiểm lại trên dataset 88 cột]:

- 173 dòng, 25 mã, 7 dòng ngân hàng (HDB 4, VIB 2, SHB 1). Đúng với tài liệu.
- Phân bố: HAG 26, PLX 24, GAS 22, KDH 20, HPG 14, DCM 10, PVD 7, VND 6, PDR 5, MWG 5, DPM 4, SSI 4, HDB 4, ITA 4, VHM 3, SAB 3, FPT 2, VIB 2, VNM 2, HAH 1, DXG 1, POW 1, MSN 1, VCI 1, SHB 1.
- Theo cột: `npat_parent` 123, `npat` 113, `equity` 111, `total_assets` 103, `revenue` 97.
- Số dòng phụ thuộc mạnh vào ngưỡng. Đo trên 4 cột (tài sản, vốn, doanh thu, NPAT so với LNST mẹ của Vietcap):

| Ngưỡng lệch | Số dòng | Số mã | Dòng ngân hàng |
|---:|---:|---:|---:|
| ≥ 10 lần | 257 | 41 | 22 |
| ≥ 31,6 lần | 189 | 31 | 13 |
| ≥ 100 lần | 161 | 29 | 11 |
| ≥ 316 lần | 144 | 24 | 7 |
| ≥ 1.000 lần | 123 | 22 | 6 |

Đối chiếu ví dụ trong file ghi lỗi:

| Ví dụ | Trong file ghi lỗi | Dữ liệu hiện tại | Kết luận |
|---|---|---|---|
| VCB Q1/2020 tổng tài sản | 1,1 | 1.144.270,26 (Vietcap 1.144.270,26) | **Không tái lập được**, cả trên các bản backup còn lại trên PC1. File gốc trên minipc `Data_BCTC` không còn parquet |
| KDH Q1/2020 | 0,70 / 154.751 / 13,6 | 0,7 / 154.751,54 / 13,6 | Tái lập được. Vietcap: 701,08 / 154,48 / 13.595,86 |
| VNM Q2/2020 tổng tài sản | 4,5 | 4,5 (Vietcap 49.596,81) | Tái lập được |
| HAG NPAT | 370.000; 288.000; 320.000 | Đúng ở Q3/2022, Q4/2022, Q3/2023 | Tái lập được |
| Doanh thu = NPAT | 12 dòng | 10 dòng | Lệch nhẹ |

Suy luận, chưa chứng minh: ví dụ VCB (tài sản 1,1 tỷ) giống triệu chứng lỗi 193 kỳ ngân hàng đã sửa ngày 06/10 (`EXPERIMENTATION_LOG` §10). Vì vậy con số 281 và 196 dòng ngân hàng nhiều khả năng được đo trên bản dữ liệu trước khi sửa, còn 173 đo trên bản sau sửa. Bản dữ liệu đó không còn nên không kiểm được.

Xử lý:

- Không ghi đè cột OCR vì nằm trong `payload_sha256`.
- Thêm `ocr_api_unit_error_n`, `ocr_api_unit_error_fields`, 5 cột `ocr_api_fixed_*_ty_vnd`, `api_total_assets_ty_vnd`, `api_equity_ty_vnd` [đã kiểm lại: `08_merge_api_into_dataset.py`].
- Gate 3 không bắt được lỗi này, và cũng không thể bắt được ở mức dataset (mục 0, điểm 1).

### 5.5. Tóm tắt có số bịa

- `full_summary_content` là bảng do LLM tạo, có khi lặp số hoặc tự sinh số. Ví dụ `4.555.555.555.555` [chỉ theo tài liệu: memory, chú thích trong `05a`].
- 12 summary chứa chuỗi kiểu `555.555.555` (có DXG_Q1_2020, PDR_Q4_2020, PDR_Q2_2021, PDR_Q1_2023, PVD_Q4_2021, SAB_Q3_2021, SAB_Q4_2021, SAB_Q3_2022) [đã kiểm lại: regex trên 1.226 dòng]. Đây là số dòng có dấu hiệu, không phải tổng số dòng có số bịa.
- Tổng tài sản có chuỗi 5 chữ số giống nhau: 2 dòng [đã kiểm lại].
- `05a` xóa các giá trị như vậy trước khi làm sạch. Đây chỉ là luật theo mẫu chữ số.
- Thêm các ví dụ OCR sai rõ: VJC Q4/2024 LNST mẹ 23.370 tỷ so với Vietcap −1,2 tỷ; MWG Q1/2023 10.000 tỷ so với 21,27 tỷ [chỉ theo tài liệu].

### 5.6. MD&A và số 0 giả

| Chỉ số | Giá trị | Trạng thái |
|---|---|---|
| `has_mda` = 1 (dài hơn 30 ký tự) | 1.219/1.226 (99,4%) | đã kiểm lại |
| `mda_text` rỗng | 2 dòng | đã kiểm lại |
| Độ dài trung vị | 400 ký tự | đã kiểm lại |
| MD&A mâu thuẫn Vietcap | 69 kỳ → 4.553 dòng train-ready | chỉ theo tài liệu: `phase7_package_v5_report.md` |
| Trong đó sai đơn vị | 50 kỳ (VIC, VHM, HAG, NVL; số ghi "VND" thật ra là triệu đồng) | chỉ theo tài liệu |
| Trong đó số 0 giả | 22 kỳ (PDR Q2/2020, VND Q4/2021, DCM, CII...) | chỉ theo tài liệu |
| Trùng cả hai | 3 kỳ | chỉ theo tài liệu |

- Cách phát hiện ở v5: so từng dòng có mã trong MD&A với Vietcap đúng kỳ. Regex cũ `0.0x tỷ VND` vừa bắt nhầm số nhỏ khác 0, vừa bỏ sót số 0 giả.
- Mã bị đánh dấu: CII, DCM, DGC, DPM, DXG, FPT, HAG, HPG, ITA, NVL, PDR, VHM, VIC, VND.
- Trái với kết luận phase 7 "0% số 0 ảo". README đã ghi rõ Gate 4 chưa đạt.
- Thời điểm phase 7 có `filing_completeness_audit.json` ghi nhiều mã thiếu summary (NVL 11, VNM 14, MWG 18, HAG 20, KBC 21 trên 26) [đã kiểm lại file].
- Nội dung "MD&A" không phải lúc nào cũng là lời giải trình của ban giám đốc. Ví dụ ACB: đoạn trích là định nghĩa rủi ro tín dụng [đã kiểm lại: prompt v5].

### 5.7. Dữ liệu narrative và bảng vnstock bị loại

- `BCTC_pipline.md` đề xuất lấy số từ vnstock, tin từ CafeF, rồi cho `Qwen2.5-7B` **tự viết** đoạn MD&A 150–250 từ. `crawler.py` có các hàm `generate_rich_narrative`, `generate_ai_mda`, `generate_earnings_call_summary` [đã kiểm lại: tên hàm].
- `P11/README.md` quyết định 3: bỏ bảng `financial_reports_quarterly` kiểu vnstock vì có trường bịa: CFO = NPAT × 1,05 ở 100% dòng, P/E, P/B từ hash, `mda_text` là template [chỉ theo tài liệu].
- Kiểm lại trên backup `db_drop_20261016_170933_financial_reports_quarterly.parquet` (3.731 dòng): 3.690 dòng so được, 2.418 dòng có CFO/NPAT = 1,05 [đã kiểm lại].
- Trên backup `db_financial_reports_quarterly_20261015T111100Z.parquet` (1.226 dòng của 48 mã, ngày 15/10): 546 dòng so được, 0 dòng bằng 1,05 [đã kiểm lại]. Vậy "100% dòng" không đúng với 48 mã ở thời điểm đó; tôi không tách backup kia theo mã nên chưa khẳng định 2.418 dòng thuộc mã nào. Không kiểm P/E, P/B.

---

## 6. Đặc trưng BCTC

### 6.1. Hai lần chọn

| | Lần 1 (14/10) | Lần 2 (15/10) |
|---|---|---|
| Nguồn số | OCR + LLM, làm sạch bằng `05a` | Vietcap IQ API |
| Số ứng viên | 54 (số + chữ), 44 qua độ phủ | 23 = 22 đặc trưng + `days_since_disclosure` |
| Nhãn đo IC | `excess_return_5d` | `excess_return_20d` |
| Cổng thống kê | Newey-West \|t\| ≥ 1,5, cùng dấu ≥ 3/4 năm | BH-FDR q = 0,10, cùng dấu ≥ 3/4 năm |
| Ngày công bố | Bản lưu lại: chỉ VERIFIED | VERIFIED + PROVIDER_CONSENSUS |
| Kết quả | 0 được chọn (bản chỉ VERIFIED) | **0 được chọn** |
| Tài liệu | `bctc_feature_selection_verified_only.md` | `bctc_feature_selection.md` |

[đã kiểm lại: đọc 2 báo cáo, registry 23 dòng trên minipc]

Mâu thuẫn về lần 1: memory ghi `mda_pc6`, `mda_pc2` qua cổng; bản lưu lại ghi 0 số, 0 chữ; `P11/README.md` ghi nhúng chữ làm ablation xấu đi (macro-F1 0,361 so với 0,383).

Tên gọi: tài liệu nói "22 feature", báo cáo chọn nói "Ứng viên: 23". Khác nhau ở `days_since_disclosure`.

### 6.2. Công thức 22 đặc trưng

Nguồn: `scripts/finstar/05d_bctc_api_features.py` [đã kiểm lại: code; tên trường theo `10_Vietcap_Statements/raw/labels_*.tsv`].

Ký hiệu:

- TTM = cộng 4 quý gần nhất.
- `avg4(x)` = (x + x cùng kỳ năm trước) / 2.
- YoY = (x − x cùng kỳ) / |x cùng kỳ|; mẫu nhỏ hơn 0,1% tổng tài sản thì bỏ.
- Lấy số quý trước chỉ khi quý đó đã công bố trước kỳ hiện tại.

Phi ngân hàng (10 đặc trưng `c_*`, ngân hàng để trống):

| Đặc trưng | Công thức |
|---|---|
| `c_sue` | (LNST mẹ − LNST mẹ cùng kỳ) / độ lệch chuẩn của 8 mức thay đổi cùng kỳ trước đó (cần ≥ 4), cắt ±10 |
| `c_npat_yoy` | YoY của `isa22` (LNST cổ đông mẹ) |
| `c_rev_yoy` | YoY của `isa3` (doanh thu thuần) |
| `c_d_gross_margin_yoy` | Biên gộp TTM (`isa5`/`isa3`) trừ cùng kỳ |
| `c_d_roe_yoy` | ROE TTM (TTM `isa20` / avg4 `bsa78`) trừ cùng kỳ |
| `c_accruals` | (TTM NPAT − TTM CFO) / avg4 tổng tài sản |
| `c_asset_yoy` | YoY của `bsa53` (tổng tài sản) |
| `c_net_debt_to_equity` | (vay ngắn hạn `bsa56` + vay dài hạn `bsa71` − tiền `bsa2`) / vốn chủ `bsa78` |
| `c_inv_minus_sales_growth` | YoY hàng tồn kho `bsa15` (bỏ nếu dưới 1% tài sản) − YoY doanh thu |
| `c_fscore` | Tỷ lệ đạt trong 8 tín hiệu kiểu Piotroski, cần ≥ 6 tín hiệu có số. Gồm: ROA > 0, CFO > 0, ROA tăng, CFO > NPAT, đòn bẩy dài hạn giảm, thanh toán hiện hành tăng, biên gộp tăng, vòng quay tài sản tăng |

Ngân hàng (12 đặc trưng `b_*`, phi ngân hàng để trống):

| Đặc trưng | Công thức |
|---|---|
| `b_sue` | Như `c_sue` |
| `b_npat_yoy` | YoY của `isa22` |
| `b_ppop_yoy` | YoY của `isb40` (lợi nhuận trước dự phòng) |
| `b_credit_growth_yoy` | YoY của `bsb104` (cho vay khách hàng) |
| `b_d_nim_yoy` | NIM xấp xỉ (TTM `isb27` / avg4 tổng tài sản) trừ cùng kỳ |
| `b_npl_ratio` | (nhóm 3 + 4 + 5) / (nhóm 1 đến 5): `nob42..44` / `nob40..44` |
| `b_d_npl_yoy` | `b_npl_ratio` trừ cùng kỳ |
| `b_credit_cost_ttm` | −TTM `isb41` (trích dự phòng) / avg4 cho vay |
| `b_llr_coverage` | −`bsb105` (dự phòng) / nợ xấu |
| `b_casa` | `nob66` (tiền gửi không kỳ hạn) / `bsb113` (tiền gửi khách hàng) |
| `b_cost_to_income` | −TTM `isb39` (chi phí) / TTM `isb38` (tổng thu nhập hoạt động) |
| `b_d_roe_yoy` | ROE TTM trừ cùng kỳ |

Độ phủ trên kỳ có ngày công bố: `c_*` 67,4–75,7%, `b_*` 23,2–24,3% (tính trên mọi kỳ nên ngân hàng thấp) [chỉ theo tài liệu: `bctc_ocr_vs_api_reconciliation.md`]. Trong nhóm của mình, độ phủ train 88,7–100% [đã kiểm lại: registry].

### 6.3. Các cổng

`scripts/finstar/06_bctc_feature_selection.py` [đã kiểm lại: code]:

1. Độ phủ trong nhóm ≥ 30%, không phải hằng số.
2. Rank-IC theo ngày với `excess_return_20d`, lấy mỗi 5 phiên, ≥ 15 mã/ngày (ngân hàng ≥ 8). p Newey-West 12 độ trễ. BH-FDR q = 0,10. Cùng dấu ≥ 3/4 năm 2021–2024.
3. Bỏ trung bình theo mã, IC phải cùng dấu và |t| ≥ 1.
4. Trùng nhau |rho| > 0,8 thì giữ cái mạnh hơn.
5. Ablation HistGradientBoosting: walk-forward 2022, 2023, 2024 và train → val, 3 seed.

Train 59.889 dòng, val 5.358 dòng, không đọc test.

### 6.4. Kết quả từng đặc trưng

Nguồn: `BD/finstar/bctc_feature_registry.csv`, khớp `bctc_feature_selection.md` [đã kiểm lại]. IC sự kiện là IC 5 phiên trong 10 phiên đầu sau công bố, chỉ để báo cáo.

| Đặc trưng | IC 20 phiên | t | p | Năm cùng dấu | t trong mã | IC sự kiện | IC val | Qua FDR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `b_cost_to_income` | +0,088 | 2,31 | 0,021 | 4/4 | −0,69 | +0,059 | −0,209 | Không |
| `c_accruals` | −0,054 | −2,26 | 0,024 | 4/4 | −2,44 | −0,022 | −0,010 | Không |
| `b_npl_ratio` | −0,051 | −1,73 | 0,083 | 3/4 | −1,40 | −0,052 | +0,027 | Không |
| `b_d_nim_yoy` | −0,044 | −1,50 | 0,133 | 3/4 | −1,71 | +0,080 | −0,048 | Không |
| `b_credit_growth_yoy` | +0,050 | 1,23 | 0,217 | 3/4 | 1,76 | +0,034 | +0,033 | Không |
| `c_inv_minus_sales_growth` | −0,023 | −1,13 | 0,259 | 2/4 | −0,56 | −0,043 | −0,126 | Không |
| `b_ppop_yoy` | +0,050 | 1,13 | 0,260 | 3/4 | 0,69 | −0,089 | −0,082 | Không |
| `days_since_disclosure` | +0,012 | 0,93 | 0,352 | 3/4 | 1,15 | −0,013 | −0,036 | Không |
| `c_net_debt_to_equity` | +0,024 | 0,84 | 0,404 | 2/4 | −1,76 | −0,005 | +0,167 | Không |
| `b_llr_coverage` | +0,025 | 0,69 | 0,489 | 2/4 | 0,73 | +0,018 | −0,015 | Không |
| `b_d_npl_yoy` | −0,023 | −0,68 | 0,496 | 3/4 | −1,25 | −0,093 | −0,047 | Không |
| `c_sue` | +0,017 | 0,56 | 0,577 | 2/4 | −0,09 | +0,081 | −0,018 | Không |
| `b_credit_cost_ttm` | −0,015 | −0,46 | 0,644 | 3/4 | 1,02 | −0,036 | −0,007 | Không |
| `c_asset_yoy` | −0,013 | −0,44 | 0,662 | 2/4 | −0,99 | +0,003 | +0,007 | Không |
| `b_d_roe_yoy` | −0,017 | −0,44 | 0,662 | 2/4 | −0,32 | −0,071 | +0,168 | Không |
| `b_sue` | −0,014 | −0,40 | 0,690 | 2/4 | 0,45 | −0,023 | −0,024 | Không |
| `c_d_gross_margin_yoy` | −0,013 | −0,38 | 0,705 | 3/4 | −0,53 | −0,037 | −0,006 | Không |
| `c_d_roe_yoy` | −0,015 | −0,36 | 0,717 | 3/4 | −0,64 | −0,051 | +0,036 | Không |
| `c_rev_yoy` | −0,010 | −0,36 | 0,721 | 2/4 | −0,67 | +0,024 | +0,021 | Không |
| `b_npat_yoy` | +0,011 | 0,36 | 0,721 | 2/4 | 0,59 | −0,033 | −0,090 | Không |
| `c_fscore` | −0,007 | −0,23 | 0,814 | 2/4 | −0,89 | −0,037 | −0,076 | Không |
| `c_npat_yoy` | +0,005 | 0,13 | 0,896 | 2/4 | −0,41 | +0,071 | −0,056 | Không |
| `b_casa` | +0,002 | 0,07 | 0,945 | 2/4 | 0,18 | −0,050 | +0,096 | Không |

Số qua từng cổng:

| Cổng | T08 ghi | Tôi đếm từ registry |
|---|---:|---:|
| Độ phủ | 22/22 | 23/23 |
| p < 0,05 chưa hiệu chỉnh | 2/22 | 2/23 (`b_cost_to_income`, `c_accruals`) |
| BH-FDR | 0/22 | 0/23 |
| Cùng dấu ≥ 3/4 năm | 11/22 | 11/23, tức 10/22 cộng `days_since_disclosure` |
| Trong mã | 6/22 | 6/23, tức 5/22 cộng `days_since_disclosure` |

Ablation [đã kiểm lại với `bctc_feature_selection.md`; cấu hình C top 2 chỉ theo T08]:

| Cấu hình | Walk-forward macro-F1 | Val macro-F1 | Val MCC | Val rank-IC |
|---|---:|---:|---:|---:|
| Đoán lớp phổ biến nhất | | 0,173 | | |
| A. Giá + vĩ mô | 0,293 | 0,379 | 0,068 | +0,024 |
| B. A + BCTC thô v1 | 0,316 | 0,355 | 0,035 | −0,047 |
| A + 2 đặc trưng tốt nhất (T08) | 0,3145 | 0,3641 | 0,0455 | +0,0025 |
| E. A + toàn bộ ứng viên | 0,316 | 0,360 | 0,040 | −0,041 |

Điểm cần ghi đúng: **walk-forward macro-F1 tăng** khi thêm BCTC (0,293 → 0,316), chỉ val giảm. Nhận định "BCTC làm hỏng mô hình" trong T08 chỉ dựa vào val.

Với cấu hình A, tài liệu còn có số 0,383 ở lần chạy chỉ VERIFIED; không nhầm với 0,379.

### 6.5. Vì sao 0/22

[chỉ theo tài liệu: `T08_why_0_of_22.md`, trừ chỗ ghi khác]

| Giả thuyết | Bằng chứng | T08 kết luận |
|---|---|---|
| Do đổi nguồn OCR sang API | Cả hai đều 0; tương quan Spearman OCR/API 0,47–0,89 tùy đặc trưng | Bác bỏ |
| Tín hiệu tắt nhanh, bị pha loãng | Trong 10 phiên đầu `c_sue` +0,081; toàn kỳ 20 phiên +0,017 | Xác nhận |
| Mẫu nhỏ, thiếu sức kiểm định | 11,5 mã ngân hàng/ngày, 34 mã phi ngân hàng; VIF 2,3–5,8; số ngày hiệu dụng từ 230 còn 40–100 | Xác nhận |
| Cổng đa kiểm định quá chặt | Hạng 1 cần p ≤ 0,10/22 = 0,0045, p nhỏ nhất 0,0207 | Xác nhận |
| Đưa số BCTC dạng bậc thang vào làm giảm val | Val macro-F1 0,3793 → 0,3547 / 0,3601 | Xác nhận |

- `b_cost_to_income` rớt thêm cổng trong mã (t = −0,69): IC đo được phản ánh khác biệt giữa các ngân hàng, không phải thay đổi trong một ngân hàng.
- `c_accruals` chỉ rớt cổng FDR.
- Ngưỡng IC tối thiểu: phần chữ T08 ghi 0,060–0,088; bảng của T08 cho 22 đặc trưng là 0,040–0,088.
- Theo khung 5 phiên toàn kỳ có 2 chỉ tiêu ngân hàng |t| > 2: `b_npl_ratio` −0,041 (t = −2,56), `b_cost_to_income` +0,045 (t = 2,23).
- Kết luận chung của tài liệu: nút thắt là cỡ mẫu (khoảng 25 kỳ × 48 mã), không phải dữ liệu bẩn.

### 6.6. Tín hiệu sự kiện `c_sue`: mâu thuẫn

| Nguồn | Giá trị |
|---|---|
| T08 | IC +0,081, t = 3,785, p = 0,00015, train |
| `GIAI_DOAN_2` §2 | Như trên, thêm "qua BH-FDR 10% trên 46 phép thử". T08 không ghi con số 46 |
| T10 | Train +0,0298 (t = 0,955, 73 ngày); val −0,3393 (8 ngày) |
| `GIAI_DOAN_2` §4 | Val −0,34 trên 8 ngày, chỉ kết luận được là không lặp lại |

Tôi tính lại trên **chỉ tập train**, đặc trưng từ `05_bctc_features_obs.parquet`, không đọc test [đã kiểm lại]:

| Cách lấy mẫu | IC | t Newey-West | Số ngày |
|---|---:|---:|---:|
| Mỗi 5 phiên, ≥ 7 mã (cách của T08) | 0,0814 | 3,785 | 47 |
| Mỗi 5 phiên, ≥ 5 mã | 0,0621 | 2,306 | 57 |
| Mọi ngày, ≥ 7 mã | 0,0747 | 2,378 | 236 |
| Mọi ngày, ≥ 5 mã | 0,0638 | 2,108 | 287 |
| Mọi ngày, ≥ 15 mã | 0,0440 | 1,057 | 110 |

- T08 tái lập đúng, nhưng kết quả phụ thuộc cách lấy mẫu. Trung vị trong cửa sổ chỉ 3 mã mỗi ngày.
- Tôi không tái lập được số +0,0298 của T10; cách lọc của T10 khác (đếm phiên từ `bctc_available_at`).
- Nên viết trong báo cáo: "có dấu hiệu ở 10 phiên đầu trên train, chưa vững, không lặp lại trên val".

### 6.7. Thử lại dạng sự kiện

| Lần | Cấu hình | Kết quả | Quyết định |
|---|---|---|---|
| T10 | 8 ô → 10 ô (`bctc_event_flag`, `c_sue_event`) | Val macro-F1 0,3300 → 0,3261; rank-IC 0,0125 → 0,0120 | Không đạt cổng |
| T10, biến thể gộp `b_sue` | 10 ô | Val macro-F1 0,3316; rank-IC 0,0140, nhích lên so với 0,3300 và 0,0125 | Cổng chỉ xét cấu hình để trống ngân hàng, nên biến thể này không được xét |
| B2 | Sự kiện BCTC, nhãn v4 | ΔMCC chứa 0 ở 3/3 fold; ΔIC val −0,036 [−0,064; −0,010] | Đóng BCTC số |

[chỉ theo tài liệu: `T10_event_bctc_feature.md`, `Training_model/task_board.md`]

### 6.8. Số cột vào bảng train

Có 3 thứ cùng mang số "8", dễ nhầm:

| "8" | Là gì | Có số BCTC không |
|---|---|---|
| `tabular_feature_vector` 8 chiều | `close, daily_return, volume, news_max_deal_value, news_max_shares_volume, news_yoy_growth_pct, news_dividend_pct, news_7d_count` | **Không** |
| Nhóm token `bctc` 8 cột | Xem dưới | Chỉ 1 số thật |
| "BCTC 8 chỉ tiêu" trong Proposal, `Phase_2_Multimodal_PIT_Alignment.md` | Thiết kế cũ: revenue, net_profit, gross_profit, operating_cash_flow, total_assets, total_liabilities, equity, roe | Không còn dùng |

Nhóm token `bctc` [đã kiểm lại: `token_features_v3/token_spec.json`]:

1. `bctc_npat_yoy_pct`: số thật duy nhất, tách từ câu trong lời giải thích v5 (`02_tech_bctc.py`), gốc là số Vietcap
2. `bctc_age_days`
3. `has_bctc`
4. `bctc_published_precision=timestamp`
5. `bctc_published_precision=date`
6. `bctc_publication_status=VERIFIED_OFFICIAL_PDF`
7. `bctc_publication_status=PROVIDER_CONSENSUS`
8. `bctc_publication_status=VERIFIED_PDF_DISCLOSURE`

Số đo về nhóm này:

- `bctc_npat_yoy_pct` có giá trị ở 49.535/59.889 dòng train [đã kiểm lại: `ready_to_train_v4_4`].
- Đuôi rất dày: p1 −95%, p99 1.041%, lớn nhất 4.799%; thu nhỏ bằng `slog` [chỉ theo tài liệu: `REVIEW_GT_FINAL_AND_TRAINING.md`; `token_spec.json`].
- IC theo mốc: train < 2023 +0,034; 2023 −0,027; 2024 −0,031; val −0,009 [đã kiểm lại: `Training_model/runs/t0/token_scan.csv`]. Dấu đổi, không ổn định.
- Ô = 0: 42%; thiếu: 3%. Số BCTC đổi khoảng 75 phiên một lần, train có 648 bộ khác nhau trên 59.889 dòng [chỉ theo tài liệu: `Training_model/process_phases/14_de_xuat_nhan_v4.md`].
- Thêm nhóm `bctc` vào baseline T0: không fold nào cải thiện [chỉ theo tài liệu: `Training_model/task_board.md`].
- CLAUDE.md cấm nhóm token `bctc` làm đầu vào model. `head1/neural_v4.py` bỏ esg và bctc [chỉ theo tài liệu].
- v1 có 9 ô BCTC thô (báo cáo v2); phép ablation trong `06_...py` và T08 dùng 7 trong 9 ô đó [đã kiểm lại code: 7 ô].

---

## 7. Đầu ra đưa vào head 2 và lỗi còn mở

### 7.1. BCTC đi vào head 2 như thế nào

BCTC không vào head 1. Nó vào head 2 dưới dạng chữ: một dòng số liệu Vietcap (fact sheet) kèm đoạn trích MD&A.

Chỉ tiêu trong fact sheet [đã kiểm lại: `fact_text` trong `07_package_v*.py`, mẫu prompt v5]:

- Phi ngân hàng: Doanh thu thuần, LNST công ty mẹ (kèm % so cùng kỳ), Biên LN gộp 4 quý, LCTT kinh doanh quý.
- Ngân hàng: Tổng thu nhập hoạt động, LNST công ty mẹ, Tăng trưởng tín dụng, Tỷ lệ nợ xấu, CASA.

Ví dụ prompt v5, ACB 06/05/2024 [đã kiểm lại]:

> BCTC Q1/2024 [SRC: BCTC_Q1_2024]: Số liệu: Tổng thu nhập hoạt động 8.168 tỷ (+3,1% YoY); LNST công ty mẹ 3.905 tỷ (-5,6% YoY); Tăng trưởng tín dụng YoY +23,1%; Tỷ lệ nợ xấu 1,5%; CASA 21,7%. MD&A: "Rủi ro tín dụng là rủi ro do khách hàng..."

Ví dụ bản dùng để train hiện tại, FPT 06/12/2021, `gt_bctc_vi` [đã kiểm lại]:

> Kết quả kinh doanh (BCTC): LNST quý đạt 1.125 tỷ, cao nhất trong 7 quý có dữ liệu kể từ 03/2020, lợi nhuận đạt đỉnh trong giai đoạn quan sát. Doanh thu thuần quý đạt 8.725 tỷ, cao nhất trong 7 quý...

### 7.2. Các phiên bản

| Bản | Thay đổi với BCTC | Token | Trạng thái |
|---|---|---|---|
| v1 | Số OCR trong vector; lời giải thích có câu "lợi suất 5 phiên tới" (lộ nhãn) | | chỉ theo tài liệu |
| v2 | Bỏ ô BCTC khỏi vector; prompt có fact sheet + MD&A tối đa 512 token; 75.435 dòng có BCTC | p99 prompt 758 | chỉ theo tài liệu |
| v3 | Giá trị trùng v2 | | chỉ theo tài liệu |
| v4 | MD&A còn 120 token; lời giải thích lấy số từ fact sheet; bỏ lộ nhãn; bỏ câu "0,0 tỷ", bỏ ROE | Prompt + giải thích p99: 985 (report v4) hoặc 990 (T09, README). Prompt: 369 hoặc 371 | chỉ theo tài liệu |
| v5 | Bỏ MD&A ở 69 kỳ; BVH bỏ doanh thu 0; 829 dòng đổi `bctc_filing_id`; thêm `bctc_age_days` | p99 983; lớn nhất 1.029; 4 dòng vượt 1.024; prompt p99 369 | 79.676 × 25 đã kiểm lại; token chỉ theo tài liệu |

Trong v5 [đã kiểm lại]: 75.435 prompt có dòng BCTC, 70.610 có MD&A, 4.825 không có MD&A.

Bảng train head 2 hiện tại `ready_to_train_v4_4.parquet` (79.676 dòng × 127 cột) [đã kiểm lại trên minipc, chỉ đếm trên 59.889 dòng train]:

| Chỉ số | Giá trị |
|---|---|
| Dòng có `bctc_filing_id` | 55.648 |
| `n_facts_bctc` = 0 / 1 / 2 / 3 / 4 | 4.241 / 397 / 1.366 / 2.435 / 51.450 |
| `gt_bctc_vi` có nhắc MD&A | 51.885 |
| `fact_sheet_vi` có số BCTC (LNST, doanh thu, thu nhập hoạt động) | 36.804 |
| `fact_sheet_vi` có MD&A | 4.449 |
| `explanation_vi` có nhắc MD&A | 2.325 |
| `explanation_vi` nhắc MD&A mà `fact_sheet_vi` không có | 0 |
| Token fact sheet | Trung vị 346, p99 483 |

`gt_bctc_vi` chỉ là phần tổng hợp theo trụ cột. Lời giải thích đích `explanation_vi` không trích MD&A ngoài fact sheet.

`ground_truth_verify/Data_GroundTruth_v7_bang/scripts/v7_feat_bctc.py` tách lại dòng BCTC thành 20 đặc trưng dùng để viết lời giải thích (LNST, doanh thu, chuỗi tăng, biên gộp, CFO, độ mới, tín dụng, nợ xấu, CASA...). Các đặc trưng này không phải đầu vào head 1 [đã kiểm lại: code].

### 7.3. MD&A mâu thuẫn trong bảng train hiện tại

Tôi kiểm thêm [đã kiểm lại, chỉ tập train]:

- Trên train, v5 có 56 kỳ không có MD&A trong prompt (gồm cả các kỳ bị loại và kỳ vốn không có MD&A).
- Trong `ready_to_train_v4_4`, 3.763 dòng train của 56 kỳ đó có 0 dòng nhắc MD&A ở cả `gt_bctc_vi` và `fact_sheet_vi`.
- Vậy trên train, bản hiện tại đã bỏ MD&A đúng như v5. Val và test chưa kiểm.

### 7.4. Kiểm số trong fact sheet

| Phép kiểm | Kết quả | Trạng thái |
|---|---|---|
| T-013, 26/10 | 45.933 số BCTC trong 37.484 mẫu v4_4, so Vietcap cùng mã, cùng quý: khớp ±2% ở 98,1% / 99,7% / 100% / 99,0% (LNST, doanh thu thuần, tổng thu nhập hoạt động, LCTT); 0 số lệch ≥ 30 lần. 16 mẫu lệch ≥ 100 lần so với trung vị của mã là số nhỏ thật | chỉ theo tài liệu: `task_board.md` |
| Số trong giải thích có trong prompt (v4) | T09: 14.321/14.321; `GIAI_DOAN_2` §3: 515.986/515.986. Hai con số, khả năng khác phạm vi đếm | chỉ theo tài liệu |
| v5 | 0 số BCTC trong giải thích nằm ngoài prompt | chỉ theo tài liệu |
| Chưa kiểm | Số trong đoạn trích MD&A | ghi rõ ở T-013 |

Giới hạn của T-013: chỉ so với Vietcap, nên không phát hiện được sai chính Vietcap hoặc sai kỳ do lệch niên độ (lỗi 7 bên dưới).

### 7.5. Lỗi còn mở

| # | Lỗi | Hiện trạng | Có ảnh hưởng head 2 không |
|---|---|---|---|
| 1 | 1.061 ngày PROVIDER_CONSENSUS chưa kiểm PDF | Mở | Có, về thời điểm dùng BCTC |
| 2 | 105 kỳ không có ngày công bố | Mở, các kỳ này không được dùng; có dòng phải dùng BCTC cũ | Gián tiếp |
| 3 | Cột OCR `*_ty_vnd` lệch đơn vị (173 kỳ theo Vietcap) | Giữ nguyên, có cờ và cột sửa | Không, fact sheet dùng số Vietcap |
| 4 | Cột OCR `npat_parent_ty_vnd` đọc Mã 62 ở 220 kỳ Phase 4/6 | **Mở, chưa thấy tài liệu nào ghi** | Không |
| 5 | Số trong đoạn trích MD&A | Mở | Có |
| 6 | `bctc_multimodal_dataset.mda_text` vẫn còn 69 kỳ MD&A lỗi | Giữ nguyên có chủ đích; chỉ bản train đã loại | Không, nếu dùng đúng bảng train |
| 7 | HSG (niên độ từ 01/10), SBT (từ 01/07): nhãn quý của công ty khác quý dương lịch của Vietcap. T07 tính 237 ô lệch | **Chưa thấy sửa.** `05d` vẫn ghép theo (mã, năm, quý). Fact sheet 2 mã này có thể ghi sai kỳ; tôi chưa kiểm | Có thể có |
| 8 | Số Vietcap là bản mới nhất, có thể điều chỉnh hồi tố (T07: 183 ô) | Mở | Có |
| 9 | 18 kỳ không có PDF, 7 PDF không có kỳ, PDR_Q2_2020 PDF 0 trang | Mở | Rất nhỏ |
| 10 | Proposal còn ghi 281/1.226 (nhiều khả năng là số cũ, mục 5.4); tài liệu phase 7 và Data.md còn ghi "100%" | Cần sửa tài liệu | Không |
| 11 | 4 dòng vượt 1.024 token | Trainer phải cắt | Nhỏ |
| 12 | BCTC cũ: trên 120 ngày ở train 6,7%, val 19,8%, test 15,4% | Mở, nên báo riêng nhóm BCTC mới | Có |
| 13 | Live: fact sheet phiên mới dùng số BCTC Q2/2026 | Theo thiết kế | Có |

Nguồn dòng 12: `README_V7_BANG.md`. Nguồn dòng 13: `task_board.md` T-027.

---

## 8. Bảng tổng kết pipeline BCTC

| # | Bước | Đầu vào | Đầu ra | Số lượng | Trạng thái số |
|---:|---|---|---|---|---|
| 1 | Tải PDF | 48 mã × 26 kỳ, CDN Vietstock/CafeF | `<MÃ>_raw/*.pdf` | 1.215 PDF, 9,02 tỷ byte | đã kiểm lại |
| 2 | Xoay trang, chọn trang cần đọc | PDF | Ảnh trang | 65.778 trang | đã kiểm lại |
| 3 | OCR bằng Qwen2.5-VL 7B | Ảnh trang | `*_full_text.md` | 1.226 file (1.208 từ PDF + 18 từ API), 65.612 trang | đã kiểm lại |
| 4 | Kiểm luật kế toán | Số trong full_text/summary | `*_evaluation.json` | 1.215 kỳ, 725 PASS, 490 FLAGGED, 95,0% luật | đã kiểm lại |
| 5 | Tóm tắt bằng Qwen2.5 14B | full_text | `*_summary.md` | 1.226 file | đã kiểm lại |
| 6 | ETL | summary | `bctc_multimodal_dataset` | 1.226 × 28; 1.006 kỳ Phase 7, 220 kỳ Phase 4/6 | số dòng và phase đã kiểm lại |
| 7 | Ngày công bố | PDF, web, Vietcap, CafeF | manifest, lineage, versions | 1.226 / 1.208 / 1.121 × 42; 60 + 1.061 | manifest, versions đã kiểm lại |
| 8 | Lấy Vietcap | API | `vietcap_statements_quarterly` | 1.633 × 2.102 | đã kiểm lại |
| 9 | Tính đặc trưng, fact sheet, đối chiếu | Vietcap + dataset | `05d_*`, file đối chiếu | 1.226 × 28; 1.226 × 14; 5.610 ô | số ô đã kiểm lại |
| 10 | Gộp vào dataset | Bước 6, 9 | Dataset | 1.226 × 42 → 79 → 88 | 88 cột đã kiểm lại |
| 11 | Ghép theo thời điểm | 79.676 quan sát | `05_bctc_features_obs` | 75.448 dòng có BCTC (94,69%) | chỉ theo tài liệu |
| 12 | Chọn đặc trưng | Bước 11 | `bctc_feature_registry.csv` | 0/22 (23 ứng viên) | đã kiểm lại |
| 13 | Đóng gói | v1–v5 | `finstar_train_ready_v5` | 79.676 × 25 | đã kiểm lại |
| 14 | Nhãn v4, lời giải thích, fact sheet | v5 + nguồn khác | `ready_to_train_v4_4`, `token_features_v3` | 79.676 × 127; nhóm `bctc` 8 cột | đã kiểm lại |
| 15 | Nạp DB | v5 | `train_ready_v5`, `train_ready_meta` | 79.676 dòng | chỉ theo tài liệu |

Mâu thuẫn tên schema ở bước 15: `P11/README.md` ghi `finstar.train_ready_v5`; tài liệu `Training_model` ghi `bctc.train_ready_v5`, và cron minipc có `DROP SCHEMA finstar CASCADE`. Không truy vấn DB nên chưa xác nhận.

Ba bảng BCTC cũ trong Postgres đã xóa ngày 16/10, backup ở `P11/backups/db_drop_20261016_*.parquet`. `Project_proposal.md` vẫn nêu `sync_parquet_to_database.py`, trong khi tài liệu phase 11 cấm chạy lại script này và `09_sync_database.py`.

---

## 9. Hạn chế đã biết

Về dữ liệu:

1. Quy mô nhỏ: khoảng 25 kỳ × 48 mã; 12 ngân hàng khiến kiểm định nhóm này rất yếu.
2. 95,2% dòng có BCTC dùng ngày chưa kiểm PDF. `09.../RESULTS.md` khuyên chạy 2 cấu hình (chỉ VERIFIED và có provider) rồi so sánh. Backtest chỉ trên 53 kỳ; không có kỳ sớm không loại trừ được rò rỉ ở 1.061 kỳ còn lại.
3. Ngày đồng thuận lấy muộn nhất nên có thể trễ tới 64 ngày, mất tín hiệu sớm.
4. Số Vietcap không phải số tại thời điểm công bố.
5. Số OCR không dùng được làm số chính: khớp Vietcap chỉ 39,6–90,1% tùy chỉ tiêu.
6. Đầu 2020 có 4.241 dòng không có BCTC.
7. Không có thông tin từng PDF đến từ nguồn nào; chỉ giữ một phiên bản cho mỗi kỳ, có thể là bản tự lập hoặc bản soát xét.
8. ESG không xét ở đây, nhưng tài liệu BCTC ghi ESG đã xác minh = 0.

Về đánh giá:

9. Các tỷ lệ OCR 98,4%, 93,5%... chỉ đo trên 3 tài liệu, cũng là 3 tài liệu dùng để sửa lỗi.
10. So sánh Qwen và Gemma không có file kết quả; chi phí 900 USD không có phép tính.
11. Mức "100%", "tuyệt đối", "hoàn hảo" trong tài liệu phase 4–7 không dùng được nguyên văn cho báo cáo.
12. Luật kế toán gần như không chạy với ngân hàng. Cần ghi rõ phạm vi khi nói về tỷ lệ đạt.
13. Bộ kiểm `Clean` của phase 7 chỉ xem có số khác 0.
14. Phép kiểm cân đối trong dataset là hiển nhiên do cột nợ phải trả được tính ra.
15. 14/10 audit, T07–T11 phần lớn do tác nhân AI chạy và tự báo cáo; một số do Orchestrator kiểm lại.

Về đặc trưng:

16. Kết quả 0/22 cho biết kiểm định không phát hiện được tín hiệu, không chứng minh BCTC vô giá trị. Tài liệu nêu rõ kiểm định thiếu sức.
17. Tín hiệu sự kiện `c_sue` phụ thuộc cách lấy mẫu và không lặp lại trên val, val chỉ có 8 ngày.
18. Ablation val có thể khác hướng walk-forward.
19. T09 lấy nhãn `{DOWN: 0, FLAT: 1, UP: 2}`, còn CLAUDE.md ghi `{-1: 0, 0: 1, 1: 2}` cho `Training_model`. Hai chỗ khác nhau; cần nêu đúng code đang dùng khi viết báo cáo.

Mâu thuẫn nhỏ khác:

- SHA-256 scaler v4: T09 ghi `9a8fc522...`, T11 ghi `a0525714...`.
- Kích thước parquet: README ghi 1,38 MB (bản 28 cột cũ), file 88 cột hiện tại là 2.071.389 byte [đã kiểm lại].

---

## 10. Chưa đọc được / còn thiếu

Đã đọc toàn bộ: `BP/README.md`, `EXPERIMENTATION_LOG`, file Word (qua `zipfile`), 3 file Prompt (`prompt_2.md` đọc phần khác với `prompt_1.md`), tài liệu phase 04, 06, 07, 08, 09, `P11/README.md`, `CLEANUP`, `GIAI_DOAN_2`, T07–T11, các báo cáo v2–v5, file lỗi đơn vị, memory dự án.

Chỉ đọc một phần hoặc chỉ tìm từ khóa:

- Phase 01: `crawler.py`, `filings_crawler.py` chỉ xem tên hàm. Các CSV không mở.
- Phase 02, 03: chỉ tìm model và tham số; không đọc hết script.
- Phase 04: chưa đọc `generate_bctc_process_docx.py`, `tests/test_regression.py`, `evaluation_iteration_*.json` (đã đọc đầu `latest_evaluation.json`).
- Phase 05: chỉ xem 1/7 ảnh (`q4_p3.png`).
- Phase 07: đã đọc đầu `fill_missing_15_filings.py`, `evaluate_final_summaries.py`; chưa đọc các script batch, patch, monitor.
- Phase 08: chưa mở `filing_publication_audit.csv`, `publication_candidates.jsonl`, `signature_after_proxy_candidates.csv`, `official_web_recovery/summary.json`, `secondary_source_probe/summary.json`.
- Phase 09: chưa mở `backtest_vs_verified.csv`, `consensus_by_filing.csv`.
- Phase 10: chỉ có file thô, không có báo cáo; chỉ tra nhãn trong `labels_*.tsv`.
- Phase 11: chưa đọc `Phase_1...md`, `Phase_4...md`, `t08_diagnostic_raw_data.json`, `verify_t11_phase_b.py`, phần sau của `06_bctc_feature_selection.py`; `bctc_feature_selection_verified_only.md` chỉ đọc 60 dòng đầu.
- `financial_pipeline/src`: đọc README, config, `accounting_math_validator.py`, đầu `classifier.py`; các file còn lại chỉ xem cấu trúc.
- `scripts/`: chưa đọc đủ `point_in_time.py`, `recover_publication_metadata.py`, `enrich_publication_dataset.py`, `apply_provider_consensus.py`, `run_ticker_batch.py`, `run_semantic_summary_batch.py`, `sync_parquet_to_database.py`.
- `docs/superpowers`, 2 file `.drawio`: chưa mở.

Chưa làm được hoặc không có:

- Không tái lập con số 281 dòng: chưa chạy lại phép so vốn hóa; file gốc trên minipc không còn.
- Không tái lập số +0,0298 của T10.
- Không có file đo gốc cho Qwen/Gemma, chi phí đám mây, tăng tốc 3,2 lần, các số VRAM.
- Không có thống kê tải PDF theo nguồn hoặc tỷ lệ thành công của lần crawl.
- Không truy vấn DB `fin_cap`; các bảng BCTC cũ đã xóa.
- Mọi phép kiểm trên `ready_to_train_v4_4` và tính lại IC chỉ dùng tập train; không đọc val/test của các bảng này. Kiểm 56 kỳ MD&A chưa phủ val/test.
- Chưa kiểm HSG, SBT có sai kỳ trong fact sheet hay không.
- Loại PDF chỉ là ước lượng từ tối đa 9 trang mỗi file.
