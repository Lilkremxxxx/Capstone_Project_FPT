# Hồ sơ dữ kiện: Báo cáo thường niên (BCTN) và ESG

Dùng cho báo cáo capstone FinSTAR. Lập ngày 30/10/2026, bổ sung 31/10/2026. Chỉ đọc, không sửa gì trong dự án hay minipc.

## 0. Cách đọc hồ sơ

**Hai nhãn cho mọi con số:**

- **[KL]** = đã kiểm lại trong phiên này, từ file dữ liệu hoặc code thật (ghi rõ file).
- **[TL]** = chỉ theo tài liệu, chưa tự kiểm.

**Viết tắt đường dẫn:**

| Viết tắt | Đường dẫn |
|---|---|
| `PC1/` | `D:\Learning\FPT\Semester 9\AI Capstone\` |
| `MINI/` | `/home/nhatbang/FPT_Capstone/` trên minipc |
| `BU/` | `MINI/Data_Folder/BCTNupdate/` |
| `BE/` | `MINI/Data_Folder/Data_BCTN_ESG/` |
| `PP/` | `BE/Phase_Process/` (20 phase + README) |
| `ESGD/` | `BU/docs/ESG_v3/` |
| `D32/` | `BU/data/esg_v3_2/` |

**Quy ước số:** dấu `.` là hàng nghìn, dấu `,` là thập phân. Riêng tên file và giá trị chép nguyên thì giữ như gốc.

### Mười điều phải biết trước khi viết báo cáo

1. **Nhiều tài liệu phase là "tự công bố" và đã bị phủ định sau đó.** Audit 15/10 kết luận "Phase 0–8 VERIFIED" là **không đúng** (`ESGD/FEATURE_ENGINEERING_READINESS_AUDIT.md` §0). Nguồn đáng tin nhất là `ESGD/ESG_DATA_PROCESSING_FINAL_REPORT.md` (v3.2.0, 16/10) và dữ liệu thật trong `D32/`.
2. **Kết quả Phase 18 (A6 MCC 0,1420, +72,9%, placebo p = 0,005, 95,1% grounding) không có bằng chứng.** Không có script train, không có log, không có file kết quả; phase này còn ghi trước khi `model_ready` tồn tại 2 ngày. **Không được dùng** trong báo cáo, trừ khi nêu như một sai sót đã phát hiện.
3. **"225/283 báo cáo đã xác minh ngày công bố" (Phase 12) đã bị bác.** Đó là ngày ký kiểm toán, không phải ngày công bố. Số đúng hiện tại là **267/283 đã xác minh, 16 chưa** [KL].
4. **"420 PDF 2016–2026" không phải BCTN.** Đó là thư mục PDF theo quý, chủ yếu ngân hàng (xem mục 1.2).
5. **"99,43% căn cứ" chỉ là độ trùng từ ≥ 0,35**, không phải ≥ 85% như Phase 10 viết [KL: `BU/src/finstar_evaluator.py:79`].
6. **"Thang ESG 18 tiêu chí" chưa bao giờ vào mô hình.** Điểm rubric gắn nhãn EXPERIMENT_ONLY và có lỗi (coverage luôn bằng 1,0) [KL].
7. **Con số 43% tính trên cả tập test.** Định nghĩa thật là `n_facts_esg > 0` trên `head2_mask`, gồm mọi split. Chỉ train + val là **39,2%**. Nếu đếm theo từ khóa trong chữ thì chỉ **29,5%** [KL]. Xem mục 7.3.
8. **Số quản trị (HĐQT) trong fact sheet sai nhiều:** 25/66 ý sai trên dòng tóm tắt (T-009). Ý "có/không" (GRI, SDGs...) thì đúng 14/14. Đến nay chưa sửa.
9. **Cột `sector` trong `esg_addon.parquet` là `other` ở cả 283 dòng** [KL]; ngành thật chỉ có từ v3.1. Phát thải Scope 1/2 đã bị loại hoàn toàn khỏi feature vì phần lớn là rác.
10. **Docs ngày 18/10 trong `BU/docs/` viết trước khi gộp gói Windows.** Các câu "thiếu `data/esg_v3*`, thiếu tests, thiếu `classify_coverage.py`" nay đã lỗi thời: minipc đã có các thứ đó (`BU/UPDATE_20261018.md`, [KL] bằng `ls`). Riêng `raw.pdf` vẫn không có (0 file) [KL].

---

## 1. Thu thập

### 1.1 Phạm vi

| Hạng mục | Giá trị | Nhãn, nguồn |
|---|---|---|
| Vũ trụ | 48 mã HOSE, 10 nhóm | [KL] registry có 48 mã; `MINI/Stock_universe.json`, `BU/Universe.json` |
| Ô khảo sát | 48 × 7 = 336 (2020–2026) | [KL] `BU/data/feature_summary_v2.json`: slots 336, valid 283, missing 3, invalid 2, not_yet 48 |
| Báo cáo dùng được | **283** (trong 288 ô FY2020–2025) | [KL] `D32/report_registry_verified.parquet`: 283 dòng, 283 sha256 khác nhau |
| Năm tài chính thật | **FY2020–2025**, không có FY2026 | [KL]. Phase 10 viết "2020–2026" là sai |

**Số báo cáo theo năm** [KL `D32/esg_canonical_raw.parquet`]:

| 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---:|---:|---:|---:|---:|---:|---:|
| 46 | 48 | 48 | 48 | 47 | 46 | 0 |

**5 ô thiếu** [KL `BU/legacy/capstone_v1/data/manifests/annual_report_manifest.csv`, cột `terminal_status`: SUCCESS 283, NOT_YET_EXPECTED 48, NOT_FOUND_VERIFIED 5]:

| Ô | Lý do theo manifest | Lý do theo phase doc |
|---|---|---|
| DCM-2020 | Không có trong kho công bố | SOURCE_MISSING |
| GAS-2024 | Công văn 2 trang (556/KVN-TC), chỉ có flipbook online | "Invalid do scan hỏng" (Phase 01), "PDF gốc bị hỏng" (Phase 11) |
| ITA-2020 | Thông báo 2 trang (103/TB-TCKT-ITACO21) | SOURCE_INVALID |
| ITA-2025 | Tạm ngừng giao dịch, không có BCTN 2025 | SOURCE_MISSING |
| SBT-2025 | Không có trong kho công bố | SOURCE_MISSING |

Lưu ý: 5 ô này được **gán cứng** trong code (`BE/src/feature_extractor_v2.py:632-640`) [KL], không phải kết quả tự động của crawler. SSC vẫn có sự kiện "BCTN năm 2024" của GAS ngày 19/03/2025 (`ESGD/FE_00A_PUBLICATION_DATE_BACKFILL.md` phụ lục D) [TL].

### 1.2 Câu hỏi "283 hay 420 PDF?"

- **283 trong registry: đúng** [KL].
- **420 PDF 2016–2026: có thật nhưng không phải BCTN.** Thư mục `MINI/pc1_upload_20261026/Capstone_Project_FPT/data/raw/pdf/` có 420 file, 2,4 GB, cấu trúc `<năm>/Q1..Q4/<mã>/<sha>.pdf` [KL]. Có 16 mã, chủ yếu ngân hàng: VCB 41, MBB 41, CTG 40, ACB 40, STB 39, BID 39, TCB 33, VPB 31, HDB 31, SHB 28, VIB 24, MWG 8, FPT 8, HPG 7, LPB 6, VNM 4 [KL]. Lấy mẫu 60 file đọc 6 trang đầu: **0/60 có chữ "thường niên"**, 2/60 có chữ "báo cáo tài chính" hoặc tương đương, phần lớn không trích được chữ (scan hoặc chỉ có dấu chữ ký số) [KL]. Kết luận: đây là PDF báo cáo theo quý, nhiều khả năng là BCTC, không thuộc pipeline BCTN. `survey_data.md` cũng ghi một bộ tài liệu quý 2016–2026 cùng dạng (`quarterly_documents.parquet`, 451 dòng, 17 mã) [TL]. Chưa xác nhận từng file.
- Nguồn gây nhầm: `Process_phases/01_tach_head_4_may.md:67` ghi đúng "420 PDF 2016–2026, khác bộ 1.215 PDF của BCTC_Done", nhưng `Project_proposal.md:32` để dưới dòng "Giá, vĩ mô, tin, ESG".

**Bộ PDF BCTN thật nằm ở đâu:**

| Nơi | Số file | Nhãn |
|---|---|---|
| Máy MSI: `C:\Users\MSI\Desktop\BCTN\data\{T}\{Y}\raw.pdf` | 283 file, 5,31 GB | [TL] `BU/docs/audit_20261018/audit_bctn.md` §7 |
| Máy MSI: `raw/pdf/` | 285 PDF, 5,2 GB | [TL] cùng nguồn |
| minipc `BU/data/*/*/raw.pdf` | **0 file** | [KL] |
| minipc `MINI/Script_auto_crawl/data/bctn/*/2025/raw.pdf` | 32 PDF, **29 trùng sha256 registry** | [KL] |

### 1.3 Nguồn và cách lấy

**Tài liệu mô tả crawler nhiều tầng "IR → cơ quan quản lý → cổng tin". Thực tế khác:**

- `BU/legacy/capstone_v1/data/manifests/download_manifest.csv`: 285 dòng, HTTP 200 cả 285, **100% URL ở `static2.vietstock.vn`**, ví dụ `.../data/HOSE/2020/BCTN/VN/ACB_Baocaothuongnien_2020.pdf` [KL]. Cột `source` lại ghi "HOSE/HNX Official Disclosures Archive". Nghĩa là tệp do Vietstock lưu, không phải tải thẳng từ HOSE.
- Định dạng tải về: pdf 204, rar 45, zip 36; tổng 4,88 GB [KL]. Thời điểm ghi nhận `retrieved_at` = 05/10/2026 [KL `source_manifest.csv`].
- `BU/data/*/*/source_meta.json` (283 file): `source_domain` = `local_raw_archive` 281, `fpt.com` 2; `source_tier` = 0 ở 281, 1 ở 2 [KL]. Nghĩa là pipeline BCTN nhận PDF từ kho có sẵn ở máy (Tier 0), trừ 2 báo cáo FPT tải từ fpt.com.
- Suy ra: bộ crawler cũ của nhóm (`capstone_v1`, Vietstock + giải nén zip/rar) mới là nơi tải PDF; `src/crawler.py` chủ yếu kiểm và chép. Audit 18/10 xác nhận `BCTN/raw` là bản giống hệt `Capstone_Project_FPT/data/raw` [TL `BU/docs/audit_20261018/audit_capstone.md`].
- Trong DB, `source_url` của registry là đường dẫn máy (`data/ACB/2020/raw.pdf`) [KL], nên URL gốc không nằm trong bảng chính thức. Muốn truy nguồn phải dùng manifest cũ.

**`src/crawler.py` theo code** [KL đọc code; TL phần đánh giá từ `BU/docs/audit/STAGES_A_B_C_D_J_AUDIT.md`]:

- Thứ tự: Tier 0 kho cục bộ → FPT (6 URL gán cứng) → CafeF → Vietstock → DuckDuckGo.
- Không có tầng HOSE/HNX/SSC; `SourceTier.REGULATOR` chỉ là tên.
- Thiếu `import json` nên phần kiểm "đã tải rồi" chết âm thầm.
- `max_retries: 3` không được đọc.

**`src/source_validator.py`** [KL đọc code]:

- Kiểm `%PDF`, sha256, ít nhất 10 trang.
- Đọc 15 trang đầu; 8 mẫu từ chối áp vào 3.000 ký tự đầu (báo cáo quản trị, nghị quyết, tài liệu ĐHĐCĐ, bản cáo bạch, BCTC quý/bán niên).
- Cần từ khóa "báo cáo thường niên / annual report / bctn" trong chữ hoặc URL.
- Kiểm năm và mã **chỉ bằng tìm chuỗi con**.
- Khác tài liệu: ngưỡng cỡ file là 1 KB chứ không phải 100 KB (`pdf_utils.py:45`) [TL audit]; không phân biệt được năm T và T+1.

### 1.4 Trích văn bản và OCR

**Khối lượng:**

| Chỉ số | Giá trị | Nhãn |
|---|---|---|
| Tổng trang | **37.765** | [KL] tổng `page_count` trong 283 `source_meta.json`. `annual_report_manifest.csv` cộng ra 37.767 (lệch 2) |
| Trang/báo cáo | TB 133,4; trung vị 119; min 15; max 442 | [KL]. Tài liệu viết "100–350+" |
| Có chữ dùng được | 31.982 (84,69%) | [TL] Phase 02 |
| Không có chữ | 5.783 (15,31%) | [KL] `BU/data/v2_visual_coverage_state.json` |

**Phân lớp báo cáo** [KL `BU/data/coverage_audit.json` và `coverage_completion_report.json`]:

| Lớp | Tên | Số báo cáo | Trang không có chữ [TL] |
|---|---|---:|---:|
| A | Đã có text sẵn | 14 | 0 |
| B | Vector gần trọn | 55 | 0 |
| C | Phần lớn vector | 161 | 607 |
| D | Toàn ảnh scan | 11 | 1.142 |
| E | Hỗn hợp nhiều ảnh | 42 | 4.034 |

**Lọc thị giác trên 5.783 trang** [KL `BU/data/v2_visual_coverage_state.json`]:

| Bước | Số trang |
|---|---:|
| Quét độ phân giải thấp (72 DPI), loại | 5.393 (93,26%) |
| Giữ lại xem kỹ (150 DPI) | 390 (6,74%) |
| Tile mode 300 DPI | 0 |
| `recovered_features_count` | **0** |

Điểm cần ghi rõ: **tệp trạng thái cho thấy bước thị giác không thu hồi được đặc trưng nào** (`recovered_features_count = 0`, `recovered_details` rỗng). `coverage_completion_report.json` cũng cho `before_counts` = `after_counts`, `recovered_features` rỗng [KL]. Phase 03 không nói số này.

**Mô hình OCR:**

- `Qwen/Qwen2.5-VL-7B-Instruct`, lượng tử hóa 4-bit NF4 (bitsandbytes), `cuda:0`. Cấu hình `...-AWQ` trong YAML luôn bị thay (`qwen_engine.py:125-127`) [TL audit].
- Không có VietOCR, Paddle hay Tesseract trong pipeline BCTN [TL].
- Bản thử đầu ở `capstone_v1` dùng PaddleOCR PP-OCRv6 + VietOCR cho 8 mã (10 PDF), độ giữ dấu tiếng Việt khoảng 0,26, nên bỏ [TL `audit_capstone.md` §3].

**Tỷ lệ thành công:**

| Chỉ số | Giá trị | Nhãn |
|---|---|---|
| Báo cáo có `qwen_pages` | 265/283 | [KL] 22.649 file `.md` |
| Báo cáo có `content.md` / `eval_report.json` | **11/283** | [KL] |
| Trạng thái 11 báo cáo đó | 7 PASSED, 2 FAILED, 2 MANUAL_REVIEW | [TL audit_bctn §8] |
| Trang còn xếp hàng Qwen | 15.130 QUEUED | [TL audit_bctn §8] |
| Báo cáo không có chữ nào | 13 (ảnh scan, chưa chép) | [KL] `boolean_evidence`: NO_TEXT 65 dòng = 13 × 5 |
| Nguồn chữ cho grounding | Qwen 265, lớp text PDF 5, không có 13 | [KL] QWEN_PAGE 1.325, PDF_TEXT_LAYER 25, NO_TEXT 65 |

Như vậy OCR toàn văn theo thiết kế ban đầu **không hoàn tất**; pipeline chạy theo kiểu "cần trang nào làm trang đó". Tỷ lệ tải được là 283/288 (98,3%).

**Số không nên trích dẫn** (chuỗi in cứng trong code, không phải đo): VRAM 6.850 MiB, GPU 85%, "0% OOM" (`v2_visual_coverage_runner.py:299-353`) [TL audit; số VRAM cũng in cứng theo `KNOWN_ISSUES.md` K-8].

---

## 2. Quy trình từng phase và phiên bản

### 2.1 Bản đồ phiên bản

| Thế hệ | Ngày | Số đặc trưng | Đầu ra | Trạng thái |
|---|---|---|---|---|
| v1 | 07–09/10 | 19 | `features.md` | Cũ |
| v2 | 09–10/10 | 32 | `features_v2.json` | Cũ |
| FinSTAR 3-Tier | 10–11/10 | 23 số + 8 chữ | `esg_addon.parquet`, `public.esg_addon` | Cũ, nhưng là **đầu vào thô** của v3.2 |
| v3.0.0 | 14/10 | 18 tiêu chí rubric, 56 cột feature trên giấy | `data/esg_v3/` | Bị audit bác phần lớn |
| v3.1.0 | 15/10 | Canonical 63 cột | `data/esg_v3_1/` | Sửa nền |
| v3.1.1 | 15/10 | Thêm ngày công bố | `data/esg_v3_1/` | 88 báo cáo verified |
| **v3.2.0** | 16/10 | 27 mặc định + 4 tùy chọn | `data/esg_v3_2/`, `esg.*_v32` | **Bản chính thức** |
| Gói train v1→v4 | 19–21/10 | esg 31 → 18 → bỏ khỏi head 1 | `token_features_*` | Xem mục 4, 7 |

**Số đếm đặc trưng theo từng bảng** (`BU/docs/FEATURE_ENGINEERING_STATUS.md` §1):

| Thế hệ, bảng | Số đếm | Nhãn |
|---|---|---|
| v1 `feature_extractor.py` | 19, trong đó 4 cột điểm luôn rỗng | [TL] |
| v2 `feature_extractor_v2.py` | 32: 8 E, 7 nhân sự, 8 G, 6 rủi ro và chiến lược, 3 tự sự | [TL] |
| v2, ô suy diễn | 19: 17 `board_size`, 2 giờ đào tạo | [TL] |
| `public.esg_addon` | 23 số/Boolean + 8 chữ + 6 giải thích, audit; bảng 283 × 48 | [TL] |
| `public.esg_metrics_yearly` | 12: 11 heuristic + 1 chữ; bảng 293 × 23 | [TL] |
| v3.0 `ESGFeatureEngineer` | 56: 28 giá trị + 28 mask; không nơi nào gọi | [TL] |
| Rubric v1 | 26: 18 tiêu chí + 4 điểm + 4 coverage | [TL] |
| v3.2 canonical | 75 cột | [KL] |
| v3.2 mức báo cáo | 29 feature + 3 định danh = 32 cột | [KL] |
| v3.2 theo ngày | 41 cột: 30 feature + 11 định danh/PIT (tài liệu tính 31 + 10, xếp `report_available` vào feature) | [KL] |
| v3.2 `model_ready` | 27 + 4 + 5 định danh = 36 cột; dòng 42.623 / 54.549 / 66.272 / 75.061 | [TL số cột], [KL số dòng] |

27 cột mặc định chỉ mang **11 tín hiệu** thật (4 E, 2 S, 5 G), cộng `report_available` và tuổi báo cáo. Final report ghi "12 tín hiệu cấu trúc" vì tính cả tuổi báo cáo [TL].

### 2.2 Bảng phase 00–19

Nguồn: `PP/` (phase 00–10 có cả ở `PC1/Final_Capstone/Capstone_Project_FPT/BCTN_ESG_Process/Phase_Process/`). Số trong bảng là [TL] trừ khi ghi [KL]. Cột cuối ghi điều audit sau này phát hiện.

| Phase | Vấn đề | Cách làm | Số kết quả | Quyết định | Ghi chú kiểm chứng |
|---|---|---|---|---|---|
| 00 | Cần dữ liệu trực giao với BCTC | Kế thừa BCTC 48 mã, 1.226 kỳ, 3 node | 1.226 kỳ | Chuyển Universe sang BCTN | Nền tảng, không phải BCTN |
| 01 | BCTN 100–350 trang, nhiều tài liệu giả tên | Crawler nhiều tầng, SourceValidator, 2 agent | 48 mã, 336 ô, 5 ngoại lệ | Tách trích xuất và thẩm định | Crawler thật khác mô tả (mục 1.3) |
| 02 | OCR toàn văn tốn 210 giờ GPU | Vector-first, phân lớp A–E | 37.765 trang, 84,69% có chữ | Chỉ OCR trang không có chữ | Phân lớp [KL]. Tiết kiệm 85% là ước tính |
| 03 | 5.783 trang không có chữ | Qwen 4-bit: 72 → 150 → 300 DPI | 5.393 loại, 390 xem kỹ, 0 tile [KL] | Không OCR toàn bộ | Thu hồi 0 đặc trưng [KL]; VRAM là chuỗi in cứng |
| 04 | v1 19 chỉ tiêu còn thiếu | Schema v2 32 chỉ tiêu, 19 suy diễn, phân loại null | 336 cặp file | Dùng 32 chỉ tiêu | 2 ca "suy diễn" là hằng số gán cứng; có mặc định `board_size = 7` |
| 05 | Không tin được bóc tách | Gói `src/audit`, sổ cái Draft-7 | 38/38 test | Sổ cái sai lệch | Tests chạy được trên minipc sau 18/10 |
| 06 | Cần test độc lập | 5 tầng test | 152/152 | Dùng làm cổng | 18/10 trên minipc: 275 pass, 9 skip, 2 fail (gộp mọi test) [TL] |
| 07 | Mẫu thử trước khi mở rộng | 40 báo cáo, 200 khẳng định | Grounded 46,8% | Hiệu chỉnh theo ngành | Danh sách 40 báo cáo trong code khác tài liệu |
| 08 | Bỏ sót và bằng chứng giả | Kiểm toán 2 chiều | 1.518 phát hiện [KL] | 6 hành động sửa | **Chỉ gắn nhãn, không code nào áp dụng sửa** |
| 09 | Dữ liệu phân mảnh | 3 tầng, trần chống tẩy xanh 0,60 | 283 × 41 [KL], 1.916 evidence [KL], 283 XAI [KL] | Parquet hợp nhất | Tier 1 thật 13 cột, Tier 2 thật 25 cột (mục 8.3) |
| 10 | Nạp DB, đánh giá | Import PostgreSQL, Agent 2 | 1.905/1.916 = 99,43% [KL] | "Production ready" | Ngưỡng thật 0,35 [KL] |
| 11 | Lỗ hổng PIT, điểm heuristic | Audit DB, baseline 23 trường | 293 vs 283 giải thích được | Cô lập điểm cũ | Baseline [KL một phần] |
| 12 | Rò tương lai | Registry, as-of join | 225/283 "verified" | Dùng ngày ký kiểm toán | **Bị bác ở v3.1** |
| 13 | Tách thực tế và mục tiêu | Chuẩn hóa 15 thuộc tính | 1.916 VALIDATED 100% [KL] | Bảng evidence | `value`, `unit` rỗng 100% [KL] |
| 14 | Điểm cũ tùy tiện | Rubric 18 tiêu chí, thang 0–3 | TB 11,14/100 [KL] | Thay heuristic | 12/18 tiêu chí không có bằng chứng ở mọi báo cáo |
| 15 | Feature số | log1p, 3 trạng thái, delta, scaler | 5/5 test | | **Đầu ra rỗng 100%** [KL] |
| 16 | Giải thích bịa | Truy xuất PIT, verifier | 6/6 test | | Chưa nằm trong pipeline chạy thật |
| 17 | Đưa vào Transformer | 4 token E/S/G/META | 6/6 test | | Không có code map feature vào token (lúc đó) |
| 18 | Đo giá trị ESG | A0–A6, placebo | MCC 0,1420; p 0,005 | "ESG có ích" | **Không có bằng chứng** (mục 8.3) |
| 19 | Khóa sổ | 5 file, 3 view | 59/59 test | v3.0.0 | Bảng và view v3 sau đó không còn trong DB [TL audit 15/10] |

### 2.3 Sau phase 19: phần không có phase doc

Phần quan trọng nhất lại không nằm trong `PP/` (`BU/docs/VERSION_CONFLICT_REPORT.md` §4 xác nhận). Nguồn là `ESGD/`.

**Audit 15/10** (`FEATURE_ENGINEERING_READINESS_AUDIT.md`): điểm sẵn sàng **30/100**, kết luận NO-GO, 8 lỗi P0.

| Phát hiện | Số | Nhãn |
|---|---|---|
| `esg_numeric_features.parquet` dựng nhầm từ `esg_metrics_yearly` | 284 × 41; 9 cột engineered 0% có giá trị; 9 mask hằng số 1 | [KL] |
| Scope 1 rác | 45/54 giá trị < 10 | [KL] `esg_addon.parquet` |
| Scope 2 rác | 15 giá trị < 10; 5 giá trị là số năm; tổng 20/34 | [KL phần < 10], [TL phần số năm] |
| `ceo_chair_duality` | False cả 283 | [KL] |
| Boolean | NULL biến thành False | [TL] |
| Đơn vị doanh thu trong script export | chia thừa 1e9 | [TL] |

**FE-0, v3.1.0** (`FE_00_CANONICAL_INPUT.md`): chuyển nguồn về `public.esg_addon`; map ngành 48/48; Boolean 3 trạng thái thô (TRUE 622, FALSE 0, UNKNOWN 793); loại Scope khỏi model; tỷ lệ về [0,1], (0,1] thành `AMBIGUOUS_SCALE`; sửa parser `vn_number_v2`; đặt `branch_mode = raw`; purge 5 phiên. Kết quả ngày công bố: chỉ **3/283**; 280 báo cáo dùng ước tính 110 ngày. Strict 0,8%, estimated 80,1%. 241 test pass. Trạng thái PARTIAL.

**FE-0A, v3.1.1** (`FE_00A_PUBLICATION_DATE_BACKFILL.md`): lấy ngày từ API HOSE theo chuyên mục và cổng SSC. Verified 88 (toàn FY2024–2025), strict 20,2%. Không dùng ngày trên site IR vì có ngày giả hoặc sớm hơn (VNM FY2023 ghi 01/01/2024). Kết luận NO cho FE-1. 248 test pass.

**v3.2.0, 16/10** (`ESG_DATA_PROCESSING_FINAL_REPORT.md`):

- Phát hiện endpoint HOSE theo tổ chức niêm yết, archive về tận 2006–2020; 47/48 mã có, ITA không có. 659 tin BCTN trên HOSE, 105 dòng SSC.
- Thêm luật: ngày khả dụng ≥ mọi ngày in trong tài liệu (ví dụ VJC-2024).
- Verified 88 → **267** [KL]. Strict 20,2% → **83,23%** [KL].
- Boolean grounding có trang + câu trích, TRUE giảm mạnh (mục 3.6).
- Dựng 27 feature mặc định, token map, sample builder, 4 fold, preprocessing fold-safe, evidence corpus 2.202 [KL].
- 263 test pass. Kết luận: DATA PROCESSING COMPLETE, READY FOR TRANSFORMER: YES, kèm 7 giới hạn. **Chưa train gì.**

**Import PostgreSQL** (`ESG_V32_POSTGRES_IMPORT.md`): tài liệu ghi schema `finstar`, 9 đối tượng, 0 vi phạm. Thực tế bảng nằm ở schema `esg`, không có PK trừ `contexts` [KL `BU/metadata/esg_schema_ddl.sql`]; view `v_esg_model_ready_v32` không thấy; loader thật không tìm được [TL `VERSION_CONFLICT_REPORT.md` C-2].

---

## 3. Thiết kế thang ESG

### 3.1 Hai thế hệ thang

| | Điểm cũ (FinSTAR 3-Tier) | Rubric v1 (v3.0) |
|---|---|---|
| Thang | 0–1 | 0–3 mỗi tiêu chí, quy về 0–100 |
| Ý nghĩa | "Điểm ESG" | Mức độ **công bố**, không đo hiệu quả thật |
| Trạng thái | LEGACY, đã cô lập | EXPERIMENT_ONLY |
| Vào model? | Không | Không |

**Điểm cũ** (`BE`/`BU/src/finstar_extractor.py:372-405`; `ESGD/LEGACY_DEPENDENCY_MAP.md`) [TL công thức]:

- `e = 0,20 + 0,30·ghg + 0,20·re + 0,15·gri + 0,15·sdg`, trần 0,60 nếu không có kiểm kê KNK.
- `s = 0,25 + 0,25·(nữ ≥ 30%) + 0,25·(đào tạo ≥ 15h) + 0,15·tot + 0,10·txt`.
- `g = 0,30 + 0,25·(không kiêm nhiệm) + 0,25·(độc lập ≥ 25%) + 0,10·(có nữ) + 0,10·(họp ≥ 4)`.
- `overall = 0,35e + 0,35s + 0,30g`, trần 0,60 nếu không có đảm bảo độc lập.

Giá trị [KL `esg_addon.parquet`]: overall 0,32–1,00 (TB 0,533); e 0,20–1,00 (0,611); s 0,25–1,00 (0,433); g 0,55–1,00 (0,692).

Vì sao bỏ (`ESGD/DECISIONS.md` ADR-001, ADR-003): không công bố gì vẫn có điểm dương; `has_independent_assurance` khớp chuỗi con `"ey"` và tên hãng kiểm toán BCTC; "chống tẩy xanh 0 vi phạm" là hiển nhiên vì chính công thức đã chặn trần.

### 3.2 Nguồn tham chiếu của rubric

Theo `ESGD/SOURCE_REFERENCES.md`, `RUBRIC_SOURCE_MAPPING.csv` [TL]:

1. **CSI 2025** (VBCSD, VCCI).
2. **GRI Standards 2021** (Universal; 302, 305, 401, 404, 405...).
3. **Heliyon 2024**: "The impact of environmental, social and governance disclosure on stock prices: Empirical research in Vietnam", Nguyen et al., Heliyon 10(19), e38757, DOI `10.1016/j.heliyon.2024.e38757`. Cơ sở cho thang 0–3 và trung bình 3 trụ.
4. **ASEAN Corporate Governance Scorecard** cho trụ G.
5. **Thông tư 96/2020/TT-BTC**, **Nghị định 155/2020/NĐ-CP**, **Luật Doanh nghiệp 2020**, COSO, ISO 14001/45001/14064.

`SOURCE_REFERENCES.md` §2 nói rõ đây là **rubric nghiên cứu tự dựng**, không được VCCI, GRI hay Heliyon cấp phép.

Tôi không tìm bản gốc CSI 2025, GRI, Heliyon trong dự án và không đối chiếu từng mã tham chiếu (ví dụ "CSI 2025 E1.1") với văn bản gốc.

### 3.3 Thang điểm và 18 tiêu chí

**Mức điểm** (`ESGD/RUBRIC_V1.md`, ADR-002):

| Mức | Ý nghĩa |
|---|---|
| 0 | Không công bố sau khi rà soát |
| 1 | Cơ bản, định tính, chủ trương, hoặc giải trình chưa làm |
| 2 | Cụ thể: số liệu năm hiện tại hoặc mục tiêu có mốc |
| 3 | Chuyên sâu: so sánh nhiều năm, phân tích, tiến độ, xác nhận độc lập |

**18 tiêu chí** (`ESGD/RUBRIC_V1.md`, `RUBRIC_SOURCE_MAPPING.csv`) [TL]:

| Mã | Tiêu chí | Tham chiếu | Mã | Tiêu chí | Tham chiếu |
|---|---|---|---|---|---|
| E01 | Phát thải KNK và kiểm kê | CSI E1.1, GRI 305-1/2 | S04 | An toàn và sức khỏe | CSI S2.2, GRI 403 |
| E02 | Tiêu thụ năng lượng | CSI E1.2, GRI 302 | S05 | Phúc lợi, quan hệ lao động | CSI S3.1, GRI 401-2, 2-30 |
| E03 | Năng lượng tái tạo | CSI E1.3, GRI 302 | S06 | Khách hàng và cộng đồng | CSI S4, GRI 413, 418 |
| E04 | Nước và chất thải | CSI E2, GRI 303/306 | G01 | Cơ cấu, độc lập HĐQT | ACGS, CSI G1.1, GRI 2-9/10 |
| E05 | Rủi ro, tuân thủ môi trường | CSI E3.1, GRI 2-27 | G02 | Tách bạch Chủ tịch và CEO | ACGS, NĐ 155/2020, GRI 2-11 |
| E06 | Mục tiêu môi trường | CSI E4.1, GRI 305-5 | G03 | Đa dạng giới HĐQT | ACGS, GRI 405 |
| S01 | Quy mô, cơ cấu nhân sự | CSI S1.1, GRI 2-7 | G04 | Hoạt động HĐQT | Luật DN 2020, GRI 2-12/13 |
| S02 | Đa dạng, bình đẳng giới | CSI S1.2, GRI 405 | G05 | Quản trị rủi ro, kiểm soát | CSI G2.1, COSO, GRI 2-25 |
| S03 | Đào tạo và phát triển | CSI S2.1, GRI 404 | G06 | Minh bạch và đạo đức | CSI G3.1, GRI 205 |

Phase 14 mô tả G06 là "Đảm bảo độc lập ESG & Đạo đức", code là minh bạch, đạo đức, chống tham nhũng, không có tiêu chí đảm bảo độc lập [TL `FEATURE_ENGINEERING_STATUS.md` §6].

**Công thức** (`ESGD/SCORING_FORMULAS.md`) [TL]:

- `Coverage(P) = số tiêu chí hợp lệ / số tiêu chí áp dụng`.
- `Pillar(P) = 100 × tổng điểm / (3 × N)` nếu Coverage ≥ 80%, ngược lại NULL.
- `Index = trung bình cộng 3 trụ` nếu cả 3 trụ đủ, ngược lại NULL.
- Áp dụng theo ngành: 18/18 tiêu chí, riêng Chứng khoán 17/18 (bỏ E04) (`RUBRIC_APPLICABILITY.md`).

**Kết quả thật** [KL `BU/data/esg_v3/esg_disclosure_scores.parquet`]:

| Trụ | TB | Trung vị | Max |
|---|---:|---:|---:|
| E | 10,48 | 11,11 | 20,00 |
| S | 5,19 | 5,56 | 11,11 |
| G | 17,75 | 22,22 | 27,78 |
| Tổng hợp | 11,14 | 12,96 | 16,67 |

**Vì sao thang này không dùng được** [KL trừ khi ghi khác]:

- `*_coverage_ratio` = 1,0 ở cả 283 dòng, nên cổng 80% không bao giờ chạy.
- Evidence chỉ phủ **6/18 tiêu chí**: G05 707, E01 246, G01 243, S01 241, E02 240, G04 239 (`esg_evidence_normalized.parquet`).
- Gán tiêu chí theo **tên mục văn bản**, không theo nội dung (`semantic_classifier.py`) [TL].
- `value`, `unit` rỗng 100%, nên nhánh "có số" gần như không chạy; không ô nào đạt mức 3.
- Vì thế điểm đo "có trích được mục văn bản không", không đo mức công bố (audit §16) [TL].
- `KNOWN_LIMITATIONS.md` diễn giải 11,14/100 là "thực trạng công bố ở Việt Nam" là **sai cách đọc**.
- Bảng độ nhạy (`SCORING_SENSITIVITY.md`) chạy trên điểm này và ghi trọng số gốc 35/35/30, trong khi công thức chính là trung bình đều. Không nên trích.

**Cách chấm thật trong code** [KL `BU/src/rubric/engine.py`]:

1. Không áp dụng cho ngành: `None`.
2. Không có bằng chứng: 0.
3. Chỉ có câu phủ định, không có số: 1.
4. Có số và (có `historical`, hoặc ≥ 2 bằng chứng, hoặc câu trích dài hơn 150 ký tự): 3.
5. Có số: 2.
6. Có `target` hoặc `planned`: 2 nếu câu có chữ số, ngược lại 1.
7. Còn lại: 1.

**Phân bố 5.094 ô (283 × 18)** [KL `indicator_scores_json`]:

| Mức | Số ô |
|---|---:|
| 0 | 3.625 |
| 1 | 1.205 |
| 2 | 246 |
| 3 | 0 |
| Không áp dụng | 18 |

- 12 tiêu chí luôn bằng 0 ở mọi báo cáo: E03, E04 (hoặc không áp dụng), E05, E06, S02–S06, G02, G03, G06 [KL].
- Suy ra mức 2 đến từ câu mục tiêu hoặc kế hoạch có chữ số, vì `value` luôn rỗng. Chữ số đó có thể chỉ là số năm, nên mức 2 ở đây không có nghĩa "có số liệu thật".
- Gán tiêu chí theo mục: chiến lược, kế hoạch, rủi ro vào G05; MD&A vào G04; dự án đầu tư vào E02; không rõ thì vào G06 [TL `FEATURE_DICTIONARY.md` §5].

### 3.4 Trích dẫn

| Nơi | Định dạng |
|---|---|
| `ESGD/CITATION_FORMAT.md` | `[ESG|<TICKER>|FY<YEAR>|P.<PAGE>|<EVIDENCE_ID>] <EXACT_QUOTE>` |
| `context_text` trong v3.2 | `[ESG|TICKER|FY|p.N|evidence_id]` [TL final report §11] |
| Fact sheet, dòng tóm tắt | `Báo cáo thường niên năm {fy} (hiệu lực từ phiên {dd/mm/yyyy}): ...` [KL `v6_esg.py`] |
| Fact sheet, dòng trích | `Trích BCTN {fy} (tr. {pg}): «...»` [KL `06_layer1.py:148`] |
| Facts JSON | `source_span = esg:{report_id}:p{page}` [KL `v7_feat_esg.py`] |

**"tr. N" là số thứ tự trang trong file PDF, không phải số in trên trang** (T-009 §4 ý 9).

### 3.5 Evidence corpus

`D32/evidence_corpus.parquet`: **2.202 dòng × 11 cột, 249 báo cáo** [KL].

| Thành phần | Số [KL] |
|---|---:|
| `EVIDENCE_UNIT` (đoạn văn theo mục, từ v3.0) | 1.916 |
| `BOOLEAN_GROUNDING` (câu có/không) | 286 |

| `quality` [KL] | Số | | Trụ, chỉ tính OK [KL] | Số |
|---|---:|---|---|---:|
| OK | **1.763** | | E | 593 |
| TOO_SHORT | 162 | | S | 198 |
| HEADING_ONLY | 158 | | G | 972 |
| DUPLICATE | 78 | | | |
| BOILERPLATE_HISTORY | 37 | | | |
| GARBLED_TEXT | 4 | | | |

- OK theo nguồn: EVIDENCE_UNIT 1.567, BOOLEAN_GROUNDING 196 [KL]. 247 báo cáo có ít nhất 1 câu OK [KL].
- `statement_type`: actual 1.594, target 332, policy 222, unknown 40, historical 10, planned 4 [KL].
- `evidence_contexts`: 283 dòng; 247 có nội dung, **36 rỗng**; trung vị 3 đoạn, 164 token; tối đa 200 token; `RULE_BASED_v1` [KL].
- Phương pháp: theo luật, không embedding; token đếm theo khoảng trắng [TL].

**Lớp lọc thứ hai, ít được nói tới:** `v7_esg_quality.py` của Ground Truth đánh giá lại 2.202 câu. 1.575 câu (71,5%) bị gắn cờ nhiễu; **chỉ 519 câu (23,6%) `usable`**; 202/249 báo cáo còn ít nhất 1 câu sạch; S chỉ 69/249 (27,7%) [TL `PC1/ground_truth_verify/Data_GroundTruth_v7_bang/reports/ESG_DATA_QUALITY.md`]. Điều kiện `usable` gồm `quality == "OK"` [KL `v7_esg_quality.py:354-358`]. Do đó **"1.763 OK" không phải số câu đi vào fact sheet**; fact sheet chỉ lấy câu `usable`, tối đa 2 câu mỗi báo cáo [KL `06_layer1.py`].

### 3.6 Boolean 3 trạng thái

`BU/src/evidence/boolean_grounding.py`, `D32/boolean_evidence.parquet` (1.415 = 283 × 5) [KL]:

| Feature | TRUE | FALSE | UNKNOWN | Trước đó (cũ, TRUE) |
|---|---:|---:|---:|---:|
| has_gri_standards | 100 | 0 | 183 | 158 |
| has_sdgs_alignment | 66 | 0 | 217 | 180 |
| has_renewable_energy | 63 | 0 | 220 | 160 |
| has_ghg_inventory | 54 | 0 | 229 | 124 |
| has_independent_assurance | 3 | 0 | 280 | 73 |

- TRUE: có câu khẳng định, kèm trang và trích. Bỏ câu kế hoạch, phủ định, quy định, tín dụng.
- FALSE: chỉ khi có câu phủ định rõ và không có câu khẳng định. Không tìm thấy câu nào, nên FALSE = 0.
- UNKNOWN: không thấy, mâu thuẫn, hoặc không có chữ.
- 3/3 TRUE của assurance đều là STB, nên feature này thành "mã nhận diện cổ phiếu" và bị đẩy sang tùy chọn.
- Kiểm tay: 25/30 (≈ 83%) trước khi chỉnh, 19/20 (≈ 95%) mẫu giữ riêng, n nhỏ [TL]. Recall chưa đo.
- Cột `reason`: POSITIVE_EVIDENCE, EXPLICIT_NEGATIVE, CONFLICT, NOT_FOUND, NO_TEXT. `evidence_id` = `BOOL_{report_id}_{feature}_p{page}`; câu trích là ±150 ký tự quanh chỗ khớp, tối đa 320 [TL `FEATURE_DICTIONARY.md` §8].
- Hai cách đọc FALSE = 0: final report gọi là "kết quả trung thực"; `FEATURE_DICTIONARY.md` §8 nhận xét thiết kế làm FALSE gần như không đạt được, vì câu dương bị bỏ nếu chứa "không/chưa" còn mẫu câu âm lại cần đúng các từ đó. Tôi chưa kiểm sâu (mục 8.3).

### 3.7 Chế độ strict / estimated, `effective_session`

| | STRICT (chính) | ESTIMATED (độ nhạy) |
|---|---|---|
| Báo cáo | Chỉ `publication_verified = TRUE` | Thêm báo cáo chưa verify |
| Ngày | Ngày công bố chính thức | `max(cuối năm TC + 110 ngày, ngày muộn hơn trong tài liệu)` |
| Bảng | `esg_daily_asof_strict.parquet` | `esg_daily_asof_estimated_sensitivity.parquet` (`ESTIMATED_SENSITIVITY_NOT_PRIMARY`) |
| Phủ mẫu ngày | **83,23%** (63.252/76.001) [KL] | 84,55% [KL] |

Bảng estimated [KL]: VERIFIED 60.892, ESTIMATED 3.365. Trong 3.365 đó: 1.005 mẫu strict không có báo cáo, 2.360 mẫu dùng báo cáo khác strict. Khớp đúng `3.365` ở `08_db_fin_cap_4_module.md`.

**`effective_session`:** phiên giao dịch thật đầu tiên **sau** ngày công bố, dùng `bisect_right` [KL `export_canonical_esg.py:153`]. Kể cả biết giờ đăng trên HOSE vẫn lấy phiên kế tiếp.

### 3.8 Canonical raw 75 cột

`D32/esg_canonical_raw.parquet`: 283 × 75 [KL].

| Nhóm | Số cột | Cột |
|---|---:|---|
| Định danh | 3 | report_id, stock_id, fiscal_year |
| Ngành | 4 | sector, sector_group, universe_group, sector_source |
| PIT, registry | 14 | publication_status, publication_verified, published_at, effective_session, estimated_available_at, estimate_basis, effective_session_estimated, first_publication_at, revision_publication_at, publication_source, publication_source_type, publication_source_url, report_version, verification_confidence |
| Số đếm | 4 | board_size, board_meetings, total_employee_count, training_hours_per_emp |
| Tỷ lệ [0,1] | 5 | independent_board_ratio, female_board_ratio, board_attendance_rate, female_workforce_ratio, employee_turnover_rate |
| Boolean | 5 | 5 `has_*` (TRUE/FALSE/UNKNOWN) |
| Trạng thái | 9 | `*_status` của 9 cột số và tỷ lệ |
| Mask | 9 | `mask_*` của 9 cột số và tỷ lệ |
| Audit tỷ lệ gốc | 5 | `audit_*_raw_pct` |
| Audit Boolean cũ | 5 | `audit_has_*_legacy_raw` |
| Audit Scope | 4 | audit_scope{1,2}_tco2e_raw, audit_scope{1,2}_tco2e_status |
| Provenance | 3 | audit_source_table, audit_extraction_status, audit_source_updated_at |
| Bằng chứng | 5 | `has_*_evidence_id` |

Trạng thái Scope [KL]: Scope 1: MISSING 229, REJECTED_SUSPECT 45, UNVALIDATED_UNGROUNDED 9. Scope 2: MISSING 249, REJECTED_SUSPECT 20, UNVALIDATED_UNGROUNDED 14.

Ngành [KL, tính theo báo cáo]: banking 72, real_estate 58, consumer_goods 29, technology_retail 24, energy_oil_gas 23, logistics_transport 18, materials_steel 18, securities 18, chemicals_fertilizers 17, insurance 6.

### 3.9 Bảng theo ngày

`D32/esg_daily_asof_strict.parquet`: 76.001 × 41 [KL]; 1.607 ngày, 04/05/2020 → 07/10/2026 [KL].

- 11 cột định danh và PIT: dataset_mode, sample_id, stock_id, prediction_date, label_end_date, report_id, fiscal_year, effective_session, report_available, report_age_days, pit_mode_used.
- 30 cột feature còn lại (mục 4.1).
- Tuổi báo cáo trung vị 174 ngày [KL]. Không có báo cáo: state = −1, mask = 1, số là NaN.

---

## 4. Feature engineering

### 4.1 v3.2 ở mức báo cáo và token

`D32/esg_token_feature_map.json`, `D32/esg_features_report_level.parquet` (283 × 32) [KL]. Mặc định 27 cột, tùy chọn 4 cột.

| Token | Chiều | Cột |
|---|---:|---|
| ESG_E | 8 | state_ + mask_ của has_ghg_inventory, has_renewable_energy, has_gri_standards, has_sdgs_alignment |
| ESG_S | 4 | norm_female_workforce_ratio, mask_; log_total_employee_count, mask_ |
| ESG_G | 10 | norm_independent_board_ratio, mask_; log_board_size, mask_; norm_board_attendance_rate, mask_; log_board_meetings, mask_; delta_independent_board_ratio, mask_ |
| ESG_META | 5 | report_available, report_age_years, mask_pillar_E, mask_pillar_S, mask_pillar_G |
| Tùy chọn | 4 | norm_female_board_ratio, mask_; state_has_independent_assurance, mask_ |

**Phủ cấp báo cáo** [KL `esg_features_report_level.parquet`, n = 283]:

| Feature | Có giá trị | % |
|---|---:|---:|
| log_board_size | 195 | 68,9 |
| norm_independent_board_ratio | 164 | 58,0 |
| delta_independent_board_ratio | 107 | 37,8 |
| log_board_meetings | 99 | 35,0 |
| log_total_employee_count | 77 | 27,2 |
| norm_board_attendance_rate | 75 | 26,5 |
| norm_female_workforce_ratio | 63 | 22,3 |
| norm_female_board_ratio | 45 | 15,9 |

Trụ không thiếu hoàn toàn [KL]: E 56,2%, S 38,9%, G 72,4%.

**Biến đổi** (`BU/src/features/v3_2_features.py`) [KL]:

- `log1p` sau khi kiểm khoảng: nhân sự 10–500.000, HĐQT 3–30, họp 1–366; ngoài khoảng để thiếu, không cắt.
- Tỷ lệ: 0 giữ nguyên; (1, 100] chia 100; (0, 1] thành `AMBIGUOUS_SCALE`; còn lại `INVALID_RANGE` [KL `export_canonical_esg.py:105-116`].
- Boolean: TRUE 1, FALSE 0, UNKNOWN −1.
- `delta_independent_board_ratio`: chỉ khi cùng mã, 2 năm liên tiếp, cả hai OBSERVED (107 cặp).
- `report_age_years = report_age_days / 365,25`, không fit.
- `mask_pillar_*` = 1 khi mọi feature của trụ đều thiếu.
- **Không tạo:** delta_board_size, scope, ghg_intensity, delta khác có độ phủ thấp.

**Loại bỏ** [KL manifest `excluded_features`]: training_hours_per_emp (7,8%), employee_turnover_rate (6,0%), Scope 1/2 và mọi dẫn xuất, ceo_chair_duality / management_change / auditor_change, mọi điểm cũ, điểm rubric, delta_board_size, tóm tắt LLM.

**Tiền xử lý theo fold:** fit trên các báo cáo duy nhất mà train nhìn thấy (89 / 130 / 175 / 220); median, z-score; winsor q01/q99 chỉ khi n ≥ 30 [TL final report §13; 89 và 130 đã KL trong manifest].

**4 fold ESG** (khác với 3 fold huấn luyện cuối) [KL số dòng từ `D32/model_ready/`; % strict KL fold 1–2 từ manifest, TL fold 3–4]:

| Fold | Train ≤ | Test ≤ | train / val / test | Strict % train / val / test |
|---|---|---|---|---|
| 1 | 2022-12-31 | 2023-12-31 | 31.391 / 5.328 / 5.904 | 60,8 / 97,9 / 97,9 |
| 2 | 2023-12-31 | 2024-12-31 | 43.343 / 5.280 / 5.926 | 71,0 / 97,9 / 99,1 |
| 3 | 2024-12-31 | 2025-12-31 | 55.274 / 5.123 / 5.875 | 76,9 / 100 / 100 |
| 4 | 2025-06-30 | 2026-10-07 | 60.867 / 5.640 / 8.554 | 79,1 / 100 / 100 |

**Nhược điểm đã biết** (`FEATURE_ENGINEERING_STATUS.md` §5) [TL]:

- Vì FALSE = 0 nên `state = 1 − 2 × mask`: 8 chiều ESG_E thật ra chỉ mang 4 bit.
- `mask_pillar_E = 1` trộn "không thấy công bố" với "không có báo cáo".
- `independent_board_ratio` gốc là **số lần xuất hiện chữ "độc lập" chia board_size**, hoặc giá trị v2 giả định `board_size = 7`.
- **Chỉ 5 Boolean có trang và câu trích.** Các cột số (HĐQT, lao động, tỷ lệ) không có liên kết tới trang PDF (`FEATURE_DICTIONARY.md` §9, cột Evidence grounding = none).

### 4.2 Từ 31 cột xuống 18 cột `esg_*`

**Token v1: 31 cột** [KL `MINI/FinSTAR_train_data_v1.zip`, `token_features_v1/token_spec.json`]:

```
esg_report_available, esg_report_age_years,
esg_state_has_ghg_inventory, esg_mask_has_ghg_inventory,
esg_state_has_renewable_energy, esg_mask_has_renewable_energy,
esg_state_has_gri_standards, esg_mask_has_gri_standards,
esg_state_has_sdgs_alignment, esg_mask_has_sdgs_alignment,
esg_state_has_independent_assurance, esg_mask_has_independent_assurance,
esg_norm_female_workforce_ratio, esg_mask_female_workforce_ratio,
esg_norm_independent_board_ratio, esg_mask_independent_board_ratio,
esg_norm_board_attendance_rate, esg_mask_board_attendance_rate,
esg_norm_female_board_ratio, esg_mask_female_board_ratio,
esg_log_total_employee_count, esg_mask_total_employee_count,
esg_log_board_size, esg_mask_board_size,
esg_log_board_meetings, esg_mask_board_meetings,
esg_delta_independent_board_ratio, esg_mask_delta_independent_board_ratio,
esg_mask_pillar_E, esg_mask_pillar_S, esg_mask_pillar_G
```

**Token v2/v3: 18 cột** [KL `PC1/New_method_training/Seperate_task/data/token_features_v3/token_spec.json`, cả 4 bản `token_spec.json` trên PC1 giống nhau về danh sách]:

```
esg_report_available, esg_report_age_years,
esg_state_has_ghg_inventory, esg_state_has_renewable_energy,
esg_state_has_gri_standards, esg_state_has_sdgs_alignment,
esg_state_has_independent_assurance,
esg_norm_female_workforce_ratio, esg_norm_independent_board_ratio,
esg_norm_board_attendance_rate, esg_norm_female_board_ratio,
esg_log_total_employee_count, esg_log_board_size, esg_log_board_meetings,
esg_delta_independent_board_ratio,
esg_has_pillar_E, esg_has_pillar_S, esg_has_pillar_G
```

**Phép cộng:** 31 − 16 cột `esg_mask_*` + 3 cột `esg_has_pillar_*` = 18 [KL đếm].

**Lý do** (`MINI/FinSTAR_data_v2_2026-10-19/01_THAY_DOI_DU_LIEU.md:70`) [KL đọc dòng]: `esg_mask_*` của nguồn **ngược cực** (1 = thiếu) và trùng thông tin. Với cột số thì trùng "giá trị thiếu" đã có trong mask của token features; với cột trạng thái thì trùng `state = −1`.

**Đổi cực tính mask:**

| Nơi | Ý nghĩa mask |
|---|---|
| `esg.*_v32`, bảng GT, `esg_mask_*` | 1 = thiếu |
| Token features v2 trở đi, `esg_has_pillar_E/S/G` | 1 = có dữ liệu |

### 4.3 `esg_delta_*`

Trong token và bảng train chỉ có **một** cột delta là `esg_delta_independent_board_ratio` và mask của nó (ở v1) [KL]. Phủ [KL `ready_to_train_v4_1.parquet`]: train 20,9%, val 49,6%; `process_phases/10_danh_gia_data_v2.md` ghi chung 23% (khớp phép tính gộp). IC val 0,083 vượt mọi nửa năm train, bị coi là đáng ngờ [TL].

Đừng nhầm với **`f_esg_delta_*`** (5 cột) trong Ground Truth (`v7_feat_esg.py`): chúng chỉ để sinh dữ kiện giải thích, không phải đầu vào model, và **không kiểm năm liên tiếp**, lại dùng cả `delta_board_size` mà manifest v3.2 đã loại [KL đọc code]. GT có chặn sai số: bỏ thay đổi tỷ lệ > 40 điểm, bỏ HĐQT đổi ≥ 5 người.

### 4.4 Cột `esg_*` trong bảng train

`ready_to_train_v4_1.parquet`: 35 cột `esg_*` [KL] = 31 cột trên (nhưng giữ `esg_mask_*`) + `esg_report_id`, `esg_fiscal_year`, `esg_effective_session`, `esg_report_age_days`. Thêm `gt_esg_vi`, `n_facts_esg`. Tài liệu `FEATURE_DICTIONARY.md` ghi `esg_by_sample` = 39 cột, là file trung gian của GT, không phải bảng train.

Scaler v3: `robust` với center, scale fit trên train; `esg_report_available` là binary [KL phần đầu `token_spec.json`]. Token dùng đầu vào đã cắt ±5, chỗ thiếu = 0 [TL `01_THAY_DOI_DU_LIEU.md`].

Hiện trạng số cuối ở `14_de_xuat_nhan_v4.md`: esg 18 cột, ô bằng 0 là 70%, ô thiếu 33% [TL].

---

## 5. Point-in-time

### 5.1 Vấn đề

Dữ liệu cũ không có ngày công bố: `published_at` có giá trị 0/284 dòng trong `esg_numeric_features.parquet` [KL]; `public.esg_addon` cũng NULL cả 283 dòng [TL]. Nối theo năm tài chính sẽ làm mô hình thấy BCTN năm Y trong năm Y.

### 5.2 Diễn biến số báo cáo xác minh ngày

| Mốc | Nguồn ngày | Verified / chưa | Phủ strict | Nhãn, nguồn |
|---|---|---|---|---|
| v3.0 lúc đầu | Ngày trong tài liệu | 60 / 223 | | [TL] `CHANGELOG.md`, `REPORT_REGISTRY_AUDIT.md` |
| v3.0 cuối (Phase 12) | Ngày ký kiểm toán, chữ ký số | 225 / 58 | | [KL] `data/esg_v3/esg_report_registry.parquet`, `DOC_SIGNOFF_DAY` 225 |
| v3.1.0 | Tuyên bố công bố BCTN trong tài liệu | 3 / 280 | 0,8% | [TL] FE-0 |
| v3.1.1 | HOSE chuyên mục + SSC | 88 / 195 | 20,2% | [TL] FE-0A |
| **v3.2.0** | + HOSE theo tổ chức | **267 / 16** | **83,23%** | [KL] |

**Vì sao 225 bị bác:** kiểm lại thấy 128 là ngày ký kiểm toán/BCTC, 25 là chữ ký số, 72 là regex khác; chỉ 5 câu là tuyên bố công bố, trong đó 2 câu nói về BCTC. Có ngày sai rõ ràng như nhiệm kỳ HĐQT, số công văn. Ngày ký kiểm toán sớm hơn ngày công bố vài tuần đến hơn 1 tháng [TL FE audit §8, FE-0 §3.7].

**Phân rã 267** [KL registry]:

| `publication_status` | Số |
|---|---:|
| VERIFIED_OFFICIAL_EXCHANGE (HOSE) | 199 |
| VERIFIED_OFFICIAL_REGULATOR (SSC) | 62 |
| VERIFIED_IN_DOCUMENT | 3 |
| REVISION | 3 |
| UNVERIFIED | 16 |

Nguồn: HOSE 201, SSC 63, trong tài liệu 3. Độ tin cậy: HIGH 64 (≥ 2 nguồn lệch ≤ 3 ngày), MEDIUM 203 [KL].

**Theo năm tài chính** [KL]:

| FY | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|---:|
| Verified / tổng | 44/46 | 45/48 | 41/48 | 45/48 | 46/47 | 46/46 |

**16 báo cáo chưa xác minh** [KL]: BID-2020, CII-2022, HAG-2022, HAH-2022, HDB-2021, HDB-2022, HSG-2023, ITA-2021, ITA-2022, ITA-2023, ITA-2024, PLX-2023, SAB-2021, SAB-2022, SHB-2020, VHM-2022.

**3 bản sửa đổi** [TL final report §3]: DGC-2025, MSN-2024, VCI-2023. Dùng ngày bản sửa vì không chứng minh được PDF đang có là bản đầu.

**Phủ strict theo năm lịch** [KL strict parquet]:

| 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 67,14% | 96,45% | 97,92% | 98,52% | 100% | 100% |

2020 là 0% vì không có BCTN FY2019, đúng thiết kế.

### 5.3 Hạn công bố 110 ngày

Thông tư 96/2020/TT-BTC: BCTN công bố chậm nhất 20 ngày sau BCTC kiểm toán và không quá 110 ngày sau khi kết thúc năm tài chính [KL comment `export_canonical_esg.py:73`; chưa đối chiếu văn bản gốc].

- Chỉ dùng cho chế độ ESTIMATED. `estimate_basis`: LEGAL_DEADLINE_110D 277, LATER_DOCUMENT_DATE 3 [KL].
- Năm tài chính lệch: SBT kết thúc 30/6, HSG kết thúc 30/9 [TL T-009, FE-0A].
- **Bằng chứng không an toàn:** số báo cáo verified công bố **sau** ngày ước tính là 44 [TL final report §3], tôi đếm được **45** trên 264 báo cáo có cả hai ngày [KL]. Ví dụ PLX-2022 14/07/2023, VCI-2023 30/10/2024, VNM-2020 19/05/2021.

### 5.4 Kiểm 0 dòng dùng trước khi công bố

| Kiểm tra | Kết quả | Nhãn |
|---|---:|---|
| `effective_session > published_at` | 267/267 | [KL] registry |
| Mẫu có `effective_session > prediction_date` | 0/63.252 | [KL] strict |
| Mẫu dùng báo cáo vào hoặc trước ngày công bố | 0/63.252 | [KL] strict nối registry |
| Mẫu dùng báo cáo chưa verify | 0 | [KL] |
| `report_age_days < 0` | 0 | [KL]. Phép kiểm này có thể yếu: `as_of_join.py` kẹp `max(0, age_days)` [KL], tôi chưa kiểm `sample_builder.py` (nơi tạo bảng strict) có kẹp không. Phép kiểm thật là dòng `effective_session > prediction_date` |
| Bảng train: `esg_effective_session > date` | 0/48.288 (train + val) | [KL] `ready_to_train_v4_1.parquet` |
| Dòng GT so với bảng strict | Trùng 100% trên 75.296 dòng chồng | [KL] code có `assert` ở `v6_esg.py:189`; [TL] đã chạy |
| "hiệu lực từ phiên" trong fact sheet = registry | 157/157 cặp; 0/3.679 dòng xuất hiện sớm | [TL] T-009 §4 ý 8 |

**Lưu ý:** "0 vi phạm" chỉ chứng minh join đúng **với ngày trong registry**. Rủi ro còn lại nằm ở chính ngày đó: ngày SSC là ngày gửi, không có giờ; PDF có thể là bản cập nhật không ghi "sửa đổi"; regex Boolean và luật chất lượng chữ được chỉnh trên toàn bộ 2020–2025 (lộ nhẹ ở khâu thiết kế) [TL `FEATURE_ENGINEERING_STATUS.md` §4].

### 5.5 Độ phủ 72% train / 100% val

| Split | Có báo cáo | Tổng | % | Tuổi trung vị (ngày) |
|---|---:|---:|---:|---:|
| train | 42.930 | 59.889 | **71,68%** | 179 |
| val | 5.358 | 5.358 | **100%** | 265 |

[KL `ready_to_train_v4_1.parquet`]. Test có 100% trên các dòng `head2_mask` [KL, chỉ đếm cột đầu vào]. Nguyên nhân: mẫu 2020 và đầu 2021 chưa có báo cáo (không có FY2019), cộng 16 báo cáo chưa xác minh ngày. Hệ quả ở mục 7.1.

Con số 83,23% (bảng strict, 76.001 mẫu, mọi giai đoạn) và 71,68% (train của bảng train) đo trên **hai tập mẫu khác nhau**, không mâu thuẫn.

**Lưu ý hệ chia:** ESG v3.2 có 4 fold riêng; huấn luyện thực tế dùng split của gói train: train 59.889, val 5.358, test 13.959, embargo 235 × 2 [KL manifest v4_1].

---

## 6. Kiểm chứng

### 6.1 Các lớp kiểm và giá trị thật

| Lớp | Công bố | Thực chất | Nhãn |
|---|---|---|---|
| Sổ cái kiểm toán (Phase 08) | 1.518 phát hiện | 710 / 706 / 55 / 46 / 1 theo 5 lớp. Chỉ gắn nhãn, không sửa. 566 dòng là 2 trường `ceo_chair_duality`, `summary_rationale` (283 mỗi trường) | [KL matrix]; [TL phần "không sửa"] |
| Agent 2 (Phase 10) | 1.905/1.916 = 99,43%, trùng ≥ 85% | Trùng tập từ ≥ **0,35** | [KL] `finstar_audit_summary.json`, `finstar_evaluator.py:79` |
| Quality gate v3.0 | 1.916 VALIDATED 100% | Không loại câu nào; `extraction_confidence` = 1,0 hết; `value`, `unit` rỗng | [KL] |
| Test tự động | 152 / 59 / 263 | Xem 8.3. Không thay được đối chiếu PDF | |
| **T-009 (26/10)** | Đối chiếu tay với PDF gốc | **Bằng chứng mạnh nhất** | Mục 6.2 |

### 6.2 T-009: 20 dòng fact sheet so với PDF

Nguồn: `PC1/New_method_training/Seperate_task/checks/T009_esg_citations.md`. [TL] phần đọc PDF; tôi không đọc lại PDF. [KL] các phép cộng bảng, và mục 6.3.

**Cách làm:** chọn ngẫu nhiên seed 0 từ `ready_to_train_v4_4.parquet` (201 dòng khác nhau, không phải ~419): 5 dòng "Trích BCTN" + 15 dòng tóm tắt; 14 dòng val/test, 6 dòng train. PDF tìm theo `pdf_sha256`, tải lại 19 báo cáo từ Vietstock, **19/19 trùng sha256 registry**; 7 file là zip/rar. Dùng `pdftotext`; ACB 2023 và MWG 2020 là scan, đọc bằng mắt ảnh 90 dpi.

**Kết quả dòng:**

| Kết quả | Số dòng |
|---|---:|
| Khớp (mọi ý đúng) | 8/20 |
| Một phần | 12/20 |
| Sai hết | 0/20 |

- 5 dòng "Trích BCTN": **5/5 khớp, đúng trang**.
- 15 dòng tóm tắt: **3/15 khớp hết**; 9/15 sai từ một nửa số ý trở lên.
- Tách thành 66 ý: **41 đúng, 25 sai (38% sai)** [KL phép cộng: 41 + 25 = 66].

**Theo loại ý** [KL cộng dòng: tổng 41/66]:

| Loại ý | Đúng / tổng |
|---|---:|
| GRI / SDGs / kiểm kê KNK / NL tái tạo | 14/14 |
| Số cuộc họp HĐQT | 7/8 |
| Số lao động | 1/1 |
| Tỷ lệ lao động nữ | 5/7 |
| Số thành viên HĐQT | 7/14 |
| Tỷ lệ nữ trong HĐQT | 3/6 |
| Tỷ lệ HĐQT độc lập | **4/12** |
| Tỷ lệ tham dự họp HĐQT | **0/4** |

**"0 dòng SAI" không có nghĩa dữ liệu ổn:** một dòng chỉ bị tính SAI khi mọi ý đều sai.

### 6.3 Lỗi HĐQT

**Các lỗi có hệ thống** (T-009 §4) [TL]:

1. **Lấy sai thời điểm:** ACB 2023 (7 của nhiệm kỳ cũ, thật 9), SHB 2022 (7 → 6), VNM 2022 (11 theo điều lệ, thật 10), HAG 2025 (chia 7 người trong năm, cuối năm 5), BVH 2024 (bỏ sót 3 độc lập từ 26/12/2024). Cần quy tắc chung "danh sách tại 31/12".
2. **Tử và mẫu khác nhóm:** ACB 2021 HĐQT 8 nhưng nữ 2/7; HAG 2025 HĐQT 5 nhưng 1/7, 3/7.
3. **Tỷ lệ tham dự 0/4:** bằng chứng là câu do máy viết, không có trong PDF. Ví dụ HAG 2024 "34.17% (82/240)", VCB 2023 "93.18% (41/44)". Đề xuất bỏ trường này.
4. **Bằng chứng trỏ vào mục lục hoặc câu suy ra:** VCI 2025 "Trang 5", VIC 2022 "Trang 2". Không tin được `Evidence` trong `features_v2.md`.
5. **Nhầm chỉ số:** VCB 2023 lấy "53% lãnh đạo là nữ" làm lao động nữ (đúng 60%); SHB 2022 đổi "trên 50%" thành "50,0%".
6. **"Áp dụng chuẩn GRI" quá lời:** pipeline ghi "có thuật ngữ GRI nhưng chưa có tuyên bố áp dụng", fact sheet vẫn viết "áp dụng". ACB 2023 chỉ nhắc GRI khi phân loại phát thải.
7. **Dòng "Trích BCTN":** "tr. N" là số trang trong file; HPG 2025 dùng bản tiếng Anh; câu trích có thể ghép đoạn không liền (GMD 2023); nhiều câu ít giá trị dự báo.

**Kiểm lại trên toàn bộ dữ liệu** [KL `D32/esg_canonical_raw.parquet`]:

| Kiểm tra | Kết quả | So với tài liệu |
|---|---:|---|
| Tỷ lệ độc lập × số thành viên không nguyên | **9/164** | Khớp T-009 |
| Tỷ lệ nữ × số thành viên không nguyên | **2/45** | Khớp T-009 |
| Tỷ lệ độc lập ≥ 0,8 | **15** báo cáo | Khớp T-009 |
| Tỷ lệ độc lập = 1,0 | **9** báo cáo | `ESG_DATA_QUALITY.md`, `KNOWN_ISSUES.md` ghi 8, nhưng danh sách trong đó có 9 tên |
| `board_meetings` > 30 | 18 | Khớp FE audit |
| `board_attendance_rate` < 0,5 | 4 | Khớp FE audit |

9 báo cáo tỷ lệ độc lập = 100% [TL danh sách]: DPM 2025, GMD 2024, PDR 2020, PDR 2022, PVD 2021, PVD 2023, SAB 2025, SBT 2023, STB 2025.

**Nguyên nhân gốc** (`FEATURE_ENGINEERING_STATUS.md` §5, `ESG_DATA_QUALITY.md` §3) [TL]: đếm số lần chữ "độc lập" xuất hiện rồi chia board_size; giả định `board_size = 7` khi không biết; nhầm Ủy ban Kiểm toán với HĐQT.

**Lỗi cùng họ ở số lao động** [TL `ESG_DATA_QUALITY.md` §3.3]: 10 trường hợp nhảy > 3 lần do lẫn công ty mẹ và hợp nhất. FPT 23.626 → 1.681 → 48.161; VCB 23.493 → 280 → 23.457; PLX 18.623 → 522 → 19.041.

**Lỗi số khác** [TL `FEATURE_DICTIONARY.md` §7, `FEATURE_ENGINEERING_STATUS.md` §5]: 14/137 cặp năm có HĐQT đổi ≥ 5 người; tỷ lệ nữ của PNJ khoảng 4%; không chốt nào trong v3.2 bắt được. Giá trị gán cứng theo mã từ v1, v2 đi thẳng vào `esg_addon`: Scope BVH-2023, bảng ACB-2022, tên thành viên HĐQT, hằng số SBT-2024 và VPB-2022.

**Dòng "lần đầu ghi nhận" có thể sai** [KL, dựng lại logic `v7_feat_esg.py:121-126` trên `D32/`]. Cờ `new_has_*` bật khi năm nay là 1 và báo cáo verified liền trước khác 1, kể cả khi không có báo cáo trước (NaN khác 1):

| Sự kiện `new_has_*` ở mức báo cáo | Số |
|---|---:|
| Tổng | 132 |
| Rơi vào báo cáo verified đầu tiên của mã (không có năm trước để so) | 27 |
| So với báo cáo không liền năm | 6 |
| Năm trước đã TRUE nhưng chưa verify | 7 |

Các nhóm có thể chồng nhau. T-009 chưa kiểm loại dòng này (T-009 §5).

**Tình trạng:** chưa sửa. Nếu sửa phải trích lại từ PDF, dựng lại fact sheet và GT (`Project_proposal.md:117`). PDF gốc 2020–2024 không có trên PC1 hay minipc; T-009 tải lại được từ manifest.

---

## 7. Vai trò cuối

### 7.1 Bỏ số ESG khỏi head 1: vì sao

| Ngày | Sự kiện | Số | Nguồn | Nhãn |
|---|---|---|---|---|
| 19/10 | Thêm nhóm esg vào LightGBM t0b_fair, 3 fold | MCC TB 0,071 (gốc 0,076); AUC chiều 0,518 (gốc 0,526); 2023 ΔAUC −0,030*; đạt 0/3 fold | `process_phases/07_goi_du_lieu_moi_v1.md` | [TL] |
| 19/10 | Khuyến nghị 4 module | "Bỏ khỏi head 1", giữ dữ kiện cho giải thích | `08_db_fin_cap_4_module.md` | [TL] |
| 20/10 | Đánh giá gói v2 | 18 cột; 11 cột gần hằng theo mã | `10_danh_gia_data_v2.md` | [TL] |
| Gói v2 | Thử mạng nơ-ron | Bỏ nhóm ESG: MCC đổi < 0,01 (nhiễu) | `01_THAY_DOI_DU_LIEU.md:94` | [KL đọc dòng] |
| 21/10 | Thêm chữ vào LightGBM | 12/12 phép so có CI chứa 0 | `13_them_chu_vao_lightgbm.md` | [TL] |
| 21/10 | Chọn hướng 2 | "Bỏ số ESG. Thêm chữ ESG/BCTC/BCTN cho head 2" | `14_de_xuat_nhan_v4.md` | [TL] |
| 22/10 | Code | `head1/lgbm_v4.py:23` bỏ cột `esg.`, `bctc.`; `neural_v4.py` cũng bỏ | `PC1/Training_model/head1/` | [KL] |

**Lý do gộp lại:**

1. **Gần hằng số theo mã:** một năm đổi một lần. Mỗi báo cáo lặp khoảng 250 phiên, nên thực chất chỉ có 283 quan sát độc lập, khoảng 4,7 báo cáo mỗi mã (FE audit §30) [TL].
2. **Phủ lệch:** 71,68% ở train, 100% ở val [KL]. Mô hình có thể học "thiếu = giai đoạn sớm".
3. **Không có tín hiệu đo được:** đạt 0/3 fold, làm xấu 2023. Giới hạn trung thực: chỉ xấu ở **1 fold**, không phải "ESG luôn có hại" (`08_...` mục Giới hạn).
4. **Thông tin cũ:** tuổi trung vị 179–265 ngày [KL]; giá đã phản ánh.
5. **Chất lượng số thấp:** mục 6, và thang tự dựng không có bên chính thống.

### 7.2 Chỉ dùng chữ cho head 2

- `CLAUDE.md`: nhóm token `esg`, `bctc` là đầu vào bị cấm.
- `Project_proposal.md:21`: "ESG chỉ dùng chữ".
- Head 2 đọc `fact_sheet_vi`; `h2/train_h2.py` không tham chiếu cột `esg_*` nào [KL grep].

**Đường đi của chữ ESG vào fact sheet** [KL đọc code]:

```
esg.*_v32 → v6_esg.py → esg_pillar_vi (dòng tóm tắt + "Thông lệ công bố")
evidence_contexts + esg_evidence_clean (usable) → 06_layer1.py → tối đa 2 dòng "Trích BCTN"
v7_feat_esg.py → facts_esg (mới công bố, lần đầu ghi nhận, tăng/giảm tỷ lệ)
→ selector → selected_facts_json, gt_esg_vi, fact_sheet_vi
```

ESG được gán độ ưu tiên thấp cố định (`sal_pct` 0,5 và 0,4), với lý do trong code: "ESG rarely drives a 5-session move" [KL `06_layer1.py`].

Các dòng trong fact sheet [TL T-009 §2]: 201 dòng khác nhau: 152 tóm tắt (116 có số liệu + 36 "chưa có thông tin công bố chi tiết"), 21 "Trích BCTN", 17 "tăng/giảm X điểm", 6 "mới công bố", 5 "lần đầu ghi nhận".

### 7.3 Con số 43%

**Tài liệu:** `14_de_xuat_nhan_v4.md:214`: "43% fact sheet có chữ ESG/BCTN. Trong các mẫu có báo cáo thường niên đang hiệu lực, tỉ lệ là 55%. Ở những mẫu đó, 69% lời giải thích có nhắc tới." Cũng ở `Process_phases/01_tach_head_4_may.md:148`.

**Tái lập** [KL, chỉ đếm trên cột đầu vào, không dùng nhãn]:

| Tập (`head2_mask` = 1), `ready_to_train_v4_1.parquet` | n | `n_facts_esg > 0` | Từ khóa BCTN/thường niên/ESG trong `fact_sheet_vi` |
|---|---:|---:|---:|
| **Mọi split** (định nghĩa của 43%) | 79.322 | **43,09%** | 29,47% |
| Mọi split, có báo cáo hiệu lực (55%) | 62.392 | **54,78%** | 37,41% |
| **Train + val** | 64.926 | **39,16%** | 27,31% |
| Train | 59.623 | 36,83% | 26,15% |
| Val | 5.303 | 65,42% | 40,37% |
| Test | 13.930 | 60,85% | 39,20% |

Bản `ready_to_train_v4_4.parquet` (bảng head 2 cuối, `runs/FROZEN.md`) gần như giữ nguyên: mọi split 43,12% và 30,41%; có báo cáo 54,82% [KL].

**Cách viết đúng trong báo cáo:** "39% mẫu train + val có ít nhất một dữ kiện ESG được chọn vào fact sheet (43% nếu tính cả test và embargo)". Vì tính trên `n_facts_esg`, không nên viết "43% fact sheet có chữ ESG/BCTN": đếm theo từ khóa chỉ khoảng 30%, phần chênh là các dòng trích hoặc dữ kiện không chứa từ khóa.

Số 69% là [TL], tôi không đo lại. Tôi không thấy phép đo nào cho biết chữ ESG làm lời giải thích tốt hơn bao nhiêu.

Đếm trên test được làm sau mốc đóng băng 27/10 (`runs/FROZEN.md`), chỉ trên cột đầu vào, không dùng nhãn và không để chọn gì.

---

## 8. Bảng tổng kết và hạn chế

### 8.1 Bảng pipeline

| Bước | Đầu vào | Đầu ra | Số | Nhãn |
|---|---|---|---|---|
| Tải | Vietstock (capstone_v1) | 285 file → 283 hợp lệ | 283/288 | [KL] |
| Phân lớp, OCR có chọn lọc | 283 PDF | `qwen_pages` | 37.765 trang; 22.649 trang Qwen ở 265 báo cáo | [KL] |
| Trích đặc trưng | Chữ + regex | `features_v2.json` | 336 file, 32 chỉ tiêu | [KL số file] |
| Tầng hợp nhất | v2 | `esg_addon.parquet` | 283 × 41 | [KL] |
| Bằng chứng | Trang theo mục | `evidence_units.jsonl` | 1.916 | [KL] |
| Kiểm toán | v2 + PDF | `audit_discrepancy_matrix.json` | 1.518 | [KL] |
| Ngày công bố | HOSE, SSC, tài liệu | `report_registry_verified.parquet` | 283 × 27; 267 verified | [KL] |
| Canonical | `esg_addon`, registry | `esg_canonical_raw.parquet` | 283 × 75 | [KL] |
| Boolean có căn cứ | Qwen, lớp text PDF | `boolean_evidence.parquet` | 1.415 × 15 | [KL] |
| Feature báo cáo | Canonical | `esg_features_report_level.parquet` | 283 × 32 | [KL] |
| Theo ngày | Feature + `finstar.labels` | `esg_daily_asof_strict.parquet` | 76.001 × 41 | [KL] |
| Corpus chữ | Evidence + Boolean | `evidence_corpus.parquet` | 2.202; OK 1.763 | [KL] |
| Ngữ cảnh | Corpus | `evidence_contexts.parquet` | 283; 247 có nội dung | [KL] |
| Sạch hóa GT | Corpus | `esg_evidence_clean` | 519 usable | [TL] |
| Vào GT, bảng train | v32 | 35 cột `esg_*`, `fact_sheet_vi` | 79.676 dòng | [KL] |
| Token số | Bảng train | 31 → 18 cột | | [KL] |
| Head 1 | | **Không dùng ESG** | | [KL code] |
| Head 2 | `fact_sheet_vi` | Chữ ESG | 39,16% train + val có dữ kiện | [KL] |

Các con số chung: 48 mã; 283 báo cáo; 283 sha256 riêng; 76.001 mẫu ngày ESG; 79.676 mẫu bảng train.

**Trạng thái theo audit 18/10** (`BU/docs/PIPELINE_COVERAGE_MATRIX.md`) [TL]. VERIFIED_WORKING nghĩa là có dòng trong PostgreSQL và SHA256 code trùng manifest, hoặc số dòng khớp script cũ; không có nghĩa là giá trị đúng. Không bước nào được chạy lại từ đầu tới cuối trên minipc.

| Trạng thái | Thành phần |
|---|---|
| VERIFIED_WORKING | Backfill ngày công bố, Boolean grounding, canonical, feature báo cáo, daily as-of, preprocessing và walk-forward, evidence contexts, registry, as-of join, importer cũ, 18 smoke test |
| IMPLEMENTED_NOT_TESTED | Universe, tải và validate, phân loại trang, prescan, OCR engine, retry ladder, OCR gate, FinSTAR 3-Tier, `model_ready`, adapter 4 token, ablation, placebo, CLI |
| PARTIALLY_IMPLEMENTED | Tìm báo cáo, lưu nguồn gốc URL, thứ tự đọc, lọc thị giác |
| EXPERIMENTAL | Rubric, các runner chạy hàng loạt |
| LEGACY | Feature v1/v2, kiểm toán cũ, script ghi đè `sustainability_highlights` |
| MISSING | Trích bảng, VietOCR, bỏ header/footer, feature chiến lược, rủi ro, sentiment, cạnh tranh |
| UNKNOWN | Importer v3.2 |

Dòng "bộ test 263 thiếu" và "`classify_coverage.py` thiếu" trong bảng đó đã lỗi thời sau khi gộp gói Windows (mục 0, ý 10).

**Bộ model-ready phủ những nhóm nội dung nào** (`FEATURE_ENGINEERING_STATUS.md` §2) [TL]:

| Nhóm | Có trong bộ 27 + 4? | Kết luận |
|---|---|---|
| Phát thải định lượng | Không | Thiếu, số cũ bị loại |
| Kiểm kê KNK, GRI, SDGs | Cờ có/không | Có, chỉ là cờ |
| Năng lượng | Cờ năng lượng tái tạo | Một phần; tiêu thụ năng lượng, nước, chất thải thiếu |
| Lao động | 2 tín hiệu | Có; tỷ lệ nghỉ việc thiếu |
| Đào tạo; an toàn, phúc lợi, cộng đồng | Không | Thiếu |
| HĐQT | 5 tín hiệu mặc định + 1 tùy chọn | Có |
| Chiến lược, rủi ro, sentiment, cạnh tranh | Không | Thiếu; bản v2 không đáng tin |
| Độ tin cậy | Mask, tuổi báo cáo, trang và câu trích của Boolean | Có |

### 8.2 Hạn chế đã biết

**Dữ liệu:**

- Boolean theo luật, độ chính xác 83–95% trên mẫu nhỏ, chưa đo recall, không có FALSE.
- Độ phủ S và nhiều G thấp (22–38%), S trụ chỉ 38,9%.
- 16 báo cáo không có ngày; 13 báo cáo không có chữ; 36 báo cáo không có ngữ cảnh.
- Không có FY2019 nên 2020 không có ESG; FY2026 chưa có.
- Không có phát thải định lượng, năng lượng tiêu thụ, nước/chất thải, đào tạo, an toàn lao động, chiến lược, rủi ro, sentiment trong bộ model-ready (`FEATURE_ENGINEERING_STATUS.md` §2).
- Số HĐQT và số lao động sai nhiều (mục 6.3), chưa sửa. Các cột số này không có liên kết tới trang PDF.
- Chưa xác thực phạm vi thực thể (mẹ/hợp nhất) cho delta.

**Chữ:**

- Evidence là đoạn văn cắt theo mục; 71,5% câu bị gắn cờ nhiễu [TL]; xếp hạng theo luật.
- Câu trích có thể không phải nguyên văn liền nhau (GMD 2023).
- `summary_rationale` là tóm tắt sinh tự động, đã loại khỏi nguồn v3.2.

**Quy trình:**

- Nguồn gốc URL không nằm trong registry; PDF gốc 2020–2024 chỉ ở máy MSI.
- Không tái lập được toàn bộ: script chụp SSC không có code; `build_v3_2` cần DB; loader thật của `esg.*_v32` không rõ.
- Bảng `esg.*_v32` không có PK, trừ `contexts` [KL DDL]; bảng `public.esg_metrics_yearly` có cột bịa như `renewable_energy_pct = 100` (`KNOWN_ISSUES.md` K-1) [TL].
- Mask và `report_available` có thể khiến mô hình học "thiếu = giai đoạn sớm": fold 1 chỉ phủ 60,8% ở train.
- Bản sao lưu DB ngày 18/10: `~/backups/BACKUP_ANNUAL_REPORT_20261018_121108/db/`, gồm 9 bảng `esg.*` và 4 bảng `public.esg_*` [TL `DATA_INVENTORY.md` §3].

**Mô hình:**

- Không có thí nghiệm nào chứng minh ESG giúp dự báo; thí nghiệm thật cho kết quả ngược lại hoặc trung tính (mục 7.1).
- Adapter 4 token và rubric có code nhưng không dùng trong model cuối.
- Không có đo riêng đóng góp của chữ ESG cho head 2.

### 8.3 Bảng mâu thuẫn tài liệu (liệt kê, không tự chọn)

| # | Nội dung | Bên A | Bên B | Kiểm được |
|---|---|---|---|---|
| 1 | Báo cáo verified | Phase 12, `KNOWN_LIMITATIONS.md`: 225 | `CHANGELOG.md`, `REPORT_REGISTRY_AUDIT.md`: 60. v3.2: 267 | 267 hiện hành [KL]; 225 là cột `audit_legacy_*` [KL] |
| 2 | Kết quả ablation | Phase 18: MCC 0,1420, p 0,005 | `PHASE_SUMMARY.md`, FE audit: không có runner, không có artifact, code ablation không phân biệt A1/A2/A3 | Không có bằng chứng ủng hộ. Bảng sector trong `PLACEBO_RESULTS.md` chỉ 6 dòng nhưng kết luận "cả 10 ngành" |
| 3 | Năm | Phase 10: 2020–2026 | Dữ liệu FY2020–2025 | [KL] B đúng |
| 4 | Ngưỡng Agent 2 | Phase 10: ≥ 85% | Code ≥ 0,35 | [KL] B đúng |
| 5 | Số test | 152 (Phase 06) / 59 (Phase 19) / 263 (manifest, final report) / 268 (import doc) | 18/10: 275 pass, 9 skip, 2 fail trên minipc (`UPDATE_20261018.md`); audit: 263 pass, 5 skip | Tôi **không chạy lại** test nào |
| 6 | 293 vs 283 | `DATASET_MANIFEST.md`: `esg_addon` 293, `esg_audit_discrepancies` 10 | Mọi nguồn khác: 283, 1.518 | [KL] 283 và 1.518 |
| 7 | Phân lớp sổ cái | `CONTRADICTION_REPORT.md`: CONFIRMED 1.463, EVIDENCE_MISMATCH 0 | Phase 08: 710, 706 | [KL] B đúng |
| 8 | Tổng trang | Tài liệu, `source_meta.json`: 37.765 | `annual_report_manifest.csv`: 37.767 | [KL] cả hai đúng theo nguồn của mình |
| 9 | Công bố sau ước tính | Final report: 44 | Tôi đếm: 45 | [KL] 45; có thể do cách so ngày |
| 10 | Tỷ lệ độc lập = 1,0 | `ESG_DATA_QUALITY.md`, K-2: 8 | Dữ liệu: 9; danh sách trong chính tài liệu cũng 9 tên | [KL] 9 |
| 11 | Tier 1 | Docs: 283 × 12 | Parquet: 283 × 13 | [KL] B |
| 12 | Tier 2 | Docs: 283 × 27, "25 chỉ số" | CSV: 283 × 25 (23 chỉ số + ticker, year) | [KL] B |
| 13 | `esg_addon` | Parquet 41 cột | DB 48 cột [TL]; DDL và view 42 [TL] | [KL] parquet 41 |
| 14 | `management_change`, `auditor_change` | Phase 11, parquet: 176, 170 có giá trị [KL] | FE audit: 100% NULL trong DB [TL] | Chưa kiểm DB |
| 15 | Lý do thiếu GAS-2024 | Phase 01: scan hỏng; Phase 11: PDF hỏng | Manifest: công văn 2 trang | Xem 1.1 |
| 16 | Phiên giao dịch | Phase 12: 1.684 | v3.1 trở đi: 1.691 | Khác thời điểm chốt dữ liệu |
| 17 | Mẫu ngày | 80.832 (Phase 12) | 81.168 (FE-0), 76.001 (`labels`), 79.676 (GT) | Khác định nghĩa tập mẫu |
| 18 | Schema v32 | Import doc: `finstar.*_v32`, có PK | Audit 18/10: `esg.*_v32`, không PK | [KL] DDL `BU/metadata/esg_schema_ddl.sql`: `CREATE SCHEMA esg`, 9 bảng, chỉ `esg_evidence_contexts_v32` có PK |
| 19 | Ngân sách ngữ cảnh | Phase 16: 100–150 token | ARCHITECTURE: 100–200; thực tế ≤ 200, trung vị 164 | [KL] |
| 20 | Tiêu chí G06 | Phase 14: đảm bảo độc lập | Code: minh bạch, đạo đức | [TL] |
| 21 | Doanh thu cho `ghg_intensity` | Phase 15: 997 cặp | `CHANGELOG.md`: 1.031 cặp | Không kiểm; feature đã bỏ |
| 22 | SHA256 registry v3.0 | `CHANGELOG.md`: `541b9f7a...` | Manifest: `e40f0c9f...` | Manifest là bản chính |
| 23 | Thu hồi của bước thị giác | Phase 03 mô tả tích hợp findings | State file: `recovered_features_count = 0` | [KL] |
| 24 | Kiểm toán sửa dữ liệu | Phase 07, 08: "khắc phục 100%" | Audit: chỉ gắn nhãn, không code áp dụng | [TL], nhưng Scope vẫn rác ở parquet [KL] |
| 25 | Trọng số rubric | `SCORING_FORMULAS.md`: trung bình đều | `SCORING_SENSITIVITY.md`: gốc 35/35/30 | Không kiểm |
| 26 | Nghĩa của 43% | Ghi "có chữ ESG/BCTN" | Thực tế `n_facts_esg > 0`, gồm test | [KL] |
| 27 | `esg_*` số cột | 35 (bảng train) | 31 (token v1), 18 (token v2+), 39 (`esg_by_sample`) | [KL] cả bốn đúng cho từng file (39 là [TL]) |
| 28 | Cỡ file tối thiểu | Phase 01: 100 KB | Code: 1 KB | [TL] |
| 29 | Mức điểm rubric | FE audit §16: không có điểm ≥ 2 | Dữ liệu: 246 ô mức 2, 0 ô mức 3 | [KL] B đúng |
| 30 | Ý nghĩa FALSE = 0 | Final report: kết quả trung thực | `FEATURE_DICTIONARY.md` §8: thiết kế làm FALSE gần như không đạt được | Chưa kiểm sâu |
| 31 | `esg_disclosure_feature_count` | Phase 04: 0–32 | Code đếm 12 khóa, 0–12 | [TL] |
| 32 | 19 suy diễn | Phase 04: 100% từ giá trị có căn cứ | 2 ca giờ đào tạo là hằng số gán cứng | [TL] |
| 33 | Trần điểm cũ | Phase 09: `e_score` bị chặn khi thiếu kiểm kê hoặc đảm bảo độc lập | Code: `e_score` theo kiểm kê; `overall` theo đảm bảo độc lập | [TL] |
| 34 | Chế độ adapter | `TRAINING_CONFIG_V3.md`: `both` | Code `ESGModelConfig`: mặc định `raw` | [TL] |
| 35 | Nơi có dữ liệu | `DATA_INVENTORY.md`, `PHASE_SUMMARY.md`: `esg_v3*`, `model_ready`, tests chỉ ở Windows | Minipc đã có sau khi gộp 18/10 | [KL] |

---

## 9. Chưa đọc được / còn thiếu

**Chưa đọc hoặc chỉ đọc một phần** (không ảnh hưởng số ở trên, trừ khi ghi khác):

- `BE/src/`: đọc đầy đủ `source_validator.py`; đọc các đoạn chính của `crawler.py`, `feature_extractor_v2.py`; **chưa đọc hết** 28 file còn lại (khoảng 330 KB). Dựa vào hai bản audit có trích dòng `BU/docs/audit/STAGES_*.md`, đã đọc hết. Theo `VERSION_COMPARISON.md`, 31 file đó giống hệt byte với `BU/src/`.
- Đã đọc hết: `BU/docs/FEATURE_DICTIONARY.md` (313 dòng), `FEATURE_ENGINEERING_STATUS.md`, `PIPELINE_COVERAGE_MATRIX.md`, `DATA_INVENTORY.md`.
- `BU/docs/IMPLEMENTATION_INVENTORY.md`, `DEPENDENCY_GRAPH.md`, `MINIPC_SETUP.md`, `PACKAGE_CHANGES.md`: **chưa đọc** (danh sách module, cài đặt).
- `BU/docs/phase_history/`: không đọc riêng; md5 cho thấy trùng `Phase_Process`, trừ 3 file (Phase 10, 11, README) bị che thông tin DB.
- Bản README minipc 36 KB: đọc mục lục và mục 12; phần còn lại trùng bản PC1.
- `BU/metadata/*.sql`: chỉ đọc các dòng tạo bảng và khóa. `esg_manifest_v32.json` có nội dung JSON giống hệt `D32/manifest.json` [KL].
- `config/company_aliases.json`: đếm được 48 mã, 10 nhóm [KL], không đọc từng dòng; `domain_lexicon.txt`: đọc phần đầu.
- Ngoài phạm vi, không đọc: `BU/ANNUAL_REPORT_V2_PIPELINE_TECHNICAL_REPORT.md`, `ANNUAL_REPORT_V2_PIPELINE_AUDIT_OUTPUT.md`, `FINSTAR_FINAL_PIPELINE_TECHNICAL_REPORT.md`, `-BÁO-CÁO-LỊCH-SỬ-THỰC-NGHIỆM-VÀ-TI.txt`, `PROJECT.md`, `TEST_INFRA.md`, `TEST_READY.md`, `MANIFEST.md`.

**Chưa kiểm được:**

- **Không truy cập DB `fin_cap`** (không đọc `.env` theo luật). Số dòng, số cột trong DB (ví dụ 48 cột `public.esg_addon`) là [TL]; cấu trúc bảng chỉ biết qua file DDL ngày 18/10. Số trong parquet là [KL] nhưng tôi không so parquet với DB.
- **Không đọc PDF BCTN gốc.** Các kết luận T-009 là [TL].
- **Không chạy lại test** hay pipeline nào.
- Không tái lập số 69% (lời giải thích có nhắc ESG), 0,70 và 0,33 ở `14_de_xuat_nhan_v4.md`, số LightGBM ở `07_...`, độ chính xác 25/30 và 19/20, 519 usable.
- Không xác nhận từng PDF trong bộ 420 là BCTC; chỉ kết luận theo cấu trúc thư mục và mẫu 60 file.
- Không đối chiếu Thông tư 96/2020, CSI 2025, GRI, bài Heliyon với bản gốc.
- Fold 3, 4: % strict là [TL], số dòng là [KL].
- `Script_auto_crawl/data/bctn`: 32 PDF, 29 trùng; chưa tìm hiểu 3 PDF lệch.
- Trong `manifest`, `publication_date` của `annual_report_manifest.csv` (285 dòng, nguồn Vietstock) **chưa từng được dùng** cho PIT. So sơ với registry trên 267 báo cáo: trung vị lệch −1 ngày, trung bình −18 ngày, thấp nhất −578 ngày; 153 báo cáo có ngày Vietstock muộn hơn registry [KL]. Không rõ cột này là ngày đăng lại hay ngày công bố, nên không kết luận.
- Tệp `audit_bctn.md` và các tài liệu 18/10 ghi "thiếu tests": nay `BU/tests/` đã có. Chưa rà lại từng câu lỗi thời trong các tài liệu đó.
- Số `source_meta.json.file_size_bytes` cộng lại chỉ 0,03 GB, không khớp 5,31 GB [KL]; cột này có vẻ sai đơn vị, tôi không dùng.
