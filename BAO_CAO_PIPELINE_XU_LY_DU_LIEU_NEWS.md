# BÁO CÁO TOÀN DIỆN: HỆ THỐNG TIỀN XỬ LÝ & KỸ NGHỆ DỮ LIỆU TIN TỨC TÀI CHÍNH
## (Multimodal Financial News Preprocessing, Feature Engineering & Quality Assurance Pipeline)

> **Dự án:** Capstone Project - Multimodal Stock Trend Prediction with Explainable Financial Transformer  
> **Sinh viên thực hiện:** Nhóm Nghiên cứu Đồ án Tốt nghiệp  
> **Phiên bản dữ liệu:** Frozen Canonical Schema v2 (`train_ready_useful_news_v2.parquet`)  
> **Cập nhật:** Tháng 10/2026  

---

## MỤC LỤC

1. [TỔNG QUAN HỆ THỐNG & TRIẾT LÝ DỮ LIỆU (EXECUTIVE SUMMARY)](#1-tổng-quan-hệ-thống--triết-lý-dữ-liệu-executive-summary)
2. [CẤU TRÚC THƯ MỤC VÀ KIẾN TRÚC HỒ DỮ LIỆU TẬP TRUNG](#2-cấu-trúc-thư-mục-và-kiến-trúc-hồ-dữ-liệu-tập-trung)
3. [CHI TIẾT TIẾN TRÌNH XỬ LÝ DỮ LIỆU QUA 8 PHASES TRONG `News_process`](#3-chi-tiết-tiến-trình-xử-lý-dữ-liệu-qua-8-phases-trong-news_process)
   - [Phase 1: Thu thập liên kết báo chí đa nguồn (Link Crawling)](#phase-1-thu-thập-liên-kết-báo-chí-đa-nguồn-link-crawling)
   - [Phase 2: Thử nghiệm & Trích xuất nội dung HTML 4 tầng (HTML Extraction)](#phase-2-thử-nghiệm--trích-xuất-nội-dung-html-4-tầng-html-extraction)
   - [Phase 3: Pipeline Lọc ban đầu (Format A) & Bài học thất bại (Failure Analysis)](#phase-3-pipeline-lọc-ban-đầu-format-a--bài-học-thất-bại-failure-analysis)
   - [Phase 4: Phân cụm sự kiện Jaccard & Động học truyền thông (Two-Stream Media Dynamics)](#phase-4-phân-cụm-sự-kiện-jaccard--động-học-truyền-thông-two-stream-media-dynamics)
   - [Phase 5: Bước ngoặt kiến trúc Format B toàn diện (Universal Format B)](#phase-5-bước-ngoặt-kiến-trúc-format-b-toàn-diện-universal-format-b)
   - [Phase 6: Thu hẹp phạm vi (2020–Nay) & Dual-Role SOTA Benchmark](#phase-6-thu-hẹp-phạm-vi-2020nay--dual-role-sota-benchmark)
   - [Phase 7: Chuẩn hóa ngoại tuyến, Kiểm toán kế toán & Đóng băng Schema v2](#phase-7-chuẩn-hóa-ngoại-tuyến-kiểm-toán-kế-toán--đóng-băng-schema-v2)
   - [Phase 8: Thẩm định diện rộng NLI & Bỏ phiếu đồng thuận đa mô hình (Consensus Voting)](#phase-8-thẩm-định-diện-rộng-nli--bỏ-phiếu-đồng-thuận-đa-mô-hình-consensus-voting)
4. [CÁC CƠ CHẾ SỬA LỖI NGỮ NGHĨA CHUYÊN SÂU (SEMANTIC FAILURE MODES & REMEDIATION)](#4-các-cơ-chế-sửa-lỗi-ngữ-nghĩa-chuyên-sâu-semantic-failure-modes--remediation)
5. [TỪ ĐIỂN DỮ LIỆU ĐÍCH: 78 CỘT PHẲNG (`train_ready_useful_news_v2.parquet`)](#5-từ-điển-dữ-liệu-đích-78-cột-phẳng-train_ready_useful_news_v2parquet)
6. [ĐÁNH GIÁ MỨC ĐỘ BÃO HÒA KỸ THUẬT & KHUYẾN NGHỊ ABLATION STUDY (FREEZE GATE)](#6-đánh-giá-mức-độ-bão-hòa-kỹ-thuật--khuyến-nghị-ablation-study-freeze-gate)
7. [KỊCH BẢN THUYẾT TRÌNH BẢO VỆ TRƯỚC GIẢNG VIÊN HƯỚNG DẪN](#7-kịch-bản-thuyết-trình-bảo-vệ-trước-giảng-viên-hướng-dẫn)

---

## 1. TỔNG QUAN HỆ THỐNG & TRIẾT LÝ DỮ LIỆU (EXECUTIVE SUMMARY)

### 1.1. Mục tiêu Đề tài
Đề tài hướng tới xây dựng một kiến trúc mạng nơ-ron học sâu đa phương thức (**Multimodal Decoder-Only Transformer**) kết hợp 3 dòng thông tin:
1. **Dữ liệu số chuỗi thời gian:** Giá OHLCV lịch sử 30 phiên giao dịch và các chỉ báo kỹ thuật ($RSI_{14}$, $Volatility_{20d}$, $Beta_{60d}$).
2. **Dữ liệu văn bản tài chính & tin tức:** Tin tức thời sự doanh nghiệp, Báo cáo tài chính (BCTC), Thuyết minh (Notes) và Báo cáo ban điều hành (MD&A).
3. **Chỉ số ESG & Biến định lượng kế toán:** Điểm phát triển bền vững và các chỉ tiêu tài chính cốt lõi (Doanh thu, Lợi nhuận, Cổ tức, Khối lượng giao dịch).

Mô hình không chỉ dừng lại ở bài toán dự báo biến động giá ngắn hạn (5 phiên tiếp theo), mà còn có nhiệm vụ **tự động sinh văn bản lý giải tài chính minh bạch (Self-Rationalization / Explainable AI)**, giúp nhà đầu tư và cơ quan quản lý hiểu rõ nguyên nhân cơ bản đằng sau mỗi quyết định đầu tư.

### 1.2. Vai trò của Pipeline Tiền Xử Lý Tin Tức
Tin tức tài chính trên mạng Internet tại Việt Nam có đặc thù: **phi cấu trúc, nhiều nhiễu quảng cáo, giật tít không nhất quán, và dễ gây ảo giác (hallucination) cho mô hình học máy**. 

Hệ sinh thái tiền xử lý dữ liệu trong thư mục này được xây dựng theo định hướng **Data-Centric AI** nhằm biến **78.006 bài báo thô** cào từ 3 trang tin lớn thành một **Feature Store chuẩn mực (78 cột phẳng)**, đáp ứng các tiêu chuẩn khắt khe của toán học tài chính định lượng:
* **Anti-Survivorship Bias (Chống thiên kiến sống sót):** Rổ 48 cổ phiếu được chọn lựa bao quát 10 nhóm ngành, trong đó chủ động đưa vào nhóm doanh nghiệp từng nằm trong VN30 nhưng sau đó gặp khủng hoảng, sa sút hoặc bị đình chỉ giao dịch (`NVL`, `HAG`, `CII`, `ITA`, `SBT`, `BVH`).
* **No-Lookahead Causal Alignment (Khóa thời gian nhân quả):** Tin tức được gắn chặt chẽ với vi cấu trúc sàn chứng khoán (HOSE/HNX). Tin phát hành sau giờ đóng cửa (15:00) được khóa vào phiên khớp lệnh ATO sáng hôm sau; toàn bộ chỉ báo kỹ thuật được tính tại thời điểm $T_0$ trước khi tin tức tác động lên giá, loại trừ 100% rò rỉ dữ liệu tương lai.
* **Anti-BPE Tokenizer Fragmentation (Chống vỡ token số học):** Các bộ Tokenizer văn bản (PhoBERT, Qwen, DeBERTa) thường băm nát các số tài chính lớn thành các token con rời rạc (ví dụ: `31712000000000` bị băm thành `31`, `712`, `000`...). Hệ thống bóc tách các số liệu này thành các **biến số thực (Float Scalars)** đưa thẳng vào **Tabular MLP Head**, bảo toàn độ nhạy toán học.
* **Provenance-Backed Accounting (Kiểm toán nguồn gốc kế toán):** 100% số liệu trích xuất đều phải gắn liền với câu văn nguồn nguyên bản (`source_sentence`), phân định rạch ròi giữa Lợi nhuận trước thuế (EBT) và Sau thuế (EAT).

---

## 2. CẤU TRÚC THƯ MỤC VÀ KIẾN TRÚC HỒ DỮ LIỆU TẬP TRUNG

Hệ thống tuân thủ nguyên tắc **Single Source of Truth** — loại bỏ các tập tin phân mảnh tạm thời, quy hoạch dữ liệu thành các kho lưu trữ rõ ràng:

```
CapstoneProject_News/
├── stocks_universe.json                   # Danh mục 48 cổ phiếu phân tầng (10 ngành + nhóm rủi ro survivorship)
│
├── data/                                  # HỒ DỮ LIỆU VÀ FEATURE STORE CHÍNH
│   ├── train_ready_useful_news_v2.parquet # 🚀 DATASET HUẤN LUYỆN CHÍNH THỨC: 36.048 bài hữu ích, 78 cột phẳng
│   ├── enriched_news_v2.parquet           # ⭐ MASTER ENRICHED V2: 61.173 bài (2020–2026) kèm Provenance & Market Context
│   └── archive/                           # HỒ SƠ LƯU TRỮ VÀ KIỂM TOÁN VÀNG (GOLD BENCHMARKS)
│       ├── news.parquet (124 MB)          # Master Raw: 61.173 bài báo sạch toàn văn (27 cột)
│       ├── holdout_100_diverse.md/.csv    # 95 bài kiểm thử diện rộng trên 19 mã cổ phiếu
│       ├── audit_export_acb_50.md/.csv    # 50 ca kiểm toán hồi quy của ACB (vượt qua 5 bài test biên)
│       ├── audit_export_cii_cases.md/.csv # 12 ca kiểm thử trọng điểm về quan hệ công ty mẹ - con
│       ├── confirmed_data_anomalies_consensus.csv # 84 ca nghi ngờ từ bộ lọc NLI
│       └── backup_pre_quality_remediation/ # Bản sao lưu an toàn trước đợt chuẩn hóa chất lượng
│
├── News_process/                          # 📜 QUY TRÌNH 8 GIAI ĐOẠN XỬ LÝ DỮ LIỆU THỰC CHỨNG
│   ├── phase_1_link_crawling/             # Thu thập liên kết từ Vietstock, CafeF, TinNhanhCK
│   ├── phase_2_html_extraction/           # Benchmark 4 thư viện & pipeline trích xuất 4 tầng
│   ├── phase_3_llm_filtering_v1/          # Pipeline Format A ban đầu, bài học False Rejection & Micro-Batching
│   ├── phase_4_jaccard_clustering/        # Gom cụm Jaccard, Cửa sổ phiên giao dịch & thất bại Lexical Mismatch
│   ├── phase_5_format_b_universal/        # Bước ngoặt Format B song ngữ & tóm tắt cả bài reject
│   ├── phase_6_scope_and_dual_role_benchmark/ # Thu hẹp 2020-nay & Benchmark 6 mô hình SOTA trên GPU RTX 4060
│   ├── phase_7_offline_enrichment_and_provenance_v2/ # Gọt rác sidebar, sửa nhầm EBT/EAT & Schema v2
│   ├── phase_8_large_scale_nli_and_data_quality_evaluation/ # Thẩm định NLI diện rộng 58k bài & Bỏ phiếu đồng thuận
│   └── README.md                          # Báo cáo tổng thể toàn bộ 8 giai đoạn
│
├── scripts/                               # BỘ MÃ NGUỒN CÔNG CỤ XỬ LÝ TỰ ĐỘNG
│   ├── export_train_ready_dataset.py      # Trích xuất và làm phẳng 78 features ra file train-ready
│   ├── offline_enrichment_pipeline.py     # Pipeline chuẩn hóa và gắn nhãn ngoại tuyến (0 chi phí token)
│   ├── remediate_news_quality_v2.py       # Engine 7 bộ lọc ngữ nghĩa (chống rò rỉ chéo, kiểm toán kế toán)
│   ├── run_full_nli_and_feature_eval_2020_2026.py # Chạy BKAI Bi-Encoder tiếng Việt trên 58.128 bài
│   ├── run_english_nli_and_consensus.py   # Chạy DeBERTa-v3 tiếng Anh & Phân tích đồng thuận
│   ├── evaluate_dataset_quality.py        # Đo kiểm tính toàn vẹn và phân phối dữ liệu
│   └── deep_audit_quality_sample.py       # Kiểm toán chuyên sâu đa tầng trên tập mẫu
│
├── ARCHITECTURE_BLUEPRINT_MULTITASK_TRANSFORMER.md # Thiết kế chi tiết Transformer & Hàm mất mát đa nhiệm
├── DATA_DICTIONARY_SCHEMA_V2.md           # Từ điển dữ liệu chi tiết từng cột của Schema v2
├── GUARDRAIL_AND_CLUSTERING_GUIDE.md      # Hướng dẫn chi tiết NLI Guardrail và thuật toán gom cụm
├── review.md                              # Đánh giá kỹ thuật thực chứng và quyết định đóng băng (Freeze Gate)
└── AGENTS.md                              # Bảng phân loại 9 lỗi ngữ nghĩa cốt lõi và quy chuẩn sửa đổi
```

---

## 3. CHI TIẾT TIẾN TRÌNH XỬ LÝ DỮ LIỆU QUA 8 PHASES TRONG `News_process`

```mermaid
flowchart TD
    P1["Phase 1: Thu Thập Liên Kết (Link Crawling)<br/>• 3 nguồn báo chính thống: Vietstock, CafeF, TinNhanhCK<br/>• 48 mã cổ phiếu (78.006 links)"] 
    --> P2["Phase 2: Trích Xuất Nội Dung (HTML Extraction)<br/>• Benchmark: Newspaper3k, BS4, Trafilatura<br/>• Kiến trúc Hybrid: LXML XPath + Trafilatura + Regex"]
    --> P3["Phase 3: Pipeline Lọc Ban Đầu (Format A)<br/>• LLM phân loại is_useful<br/>• Thử nghiệm: Reject thì không tóm tắt<br/>• Nhận diện lỗi: False Rejection & Mất mát thông tin"]
    --> P4["Phase 4: Phân Cụm Jaccard & Đặc Trưng Cụm<br/>• Cửa sổ phiên giao dịch (Trading-Day Window)<br/>• Two-Stream Features (Semantic Alpha & Media Dynamics)<br/>• Phát hiện lỗi: 96.7% cụm đơn lẻ do Jaccard mù ngữ nghĩa"]
    --> P5["Phase 5: Bước Ngoặt Format B Toàn Diện<br/>• Bắt buộc tóm tắt 100% kể cả bài Reject (Cascading Filter)<br/>• Chuẩn hóa Song ngữ (summary_vi + summary_en)<br/>• Bóc tách cấu trúc: catalyst_type & numerical_features"]
    --> P6["Phase 6: Tối Ưu Scope (2020-Nay) & Dual-Role SOTA Benchmark<br/>• Tối ưu phạm vi: 61.680 bài (2020-nay, thanh khoản cao)<br/>• Dual-Role Framework: Semantic Clustering & Consistency Guardrail<br/>• Benchmark GPU RTX 4060: BKAI Bi-Encoder vs FinBERT vs ModernBERT"]
    --> P7["Phase 7: Chuẩn Hóa Ngoại Tuyến, Kiểm Toán Nguồn Gốc & Đóng Băng Schema v2<br/>• Triệt tiêu Semantic Contamination (bóc tách 666k ký tự rác)<br/>• Kiểm toán kế toán EBT vs EAT (1.504 ca) & Source Sentence (46k số)<br/>• Causal Timing, Excess Return vs VN-Index & Counterfactual Regimes<br/>• Khóa Frozen Canonical Schema v2 cho toàn bộ 59.135 bài"]
    --> P8["Phase 8: Đánh Giá Diện Rộng Chất Lượng Dữ Liệu & Đối Chuẩn Đồng Thuận Đa Mô Hình NLI<br/>• Kiểm toán Tiếng Việt (BKAI SBERT trên 58.132 bài) & Tiếng Anh (DeBERTa-v3 trên 58.128 bài)<br/>• Verbalize 61.788 spans số liệu kế toán; 100% True Positives, 0% Rác lọt lưới<br/>• Xác nhận 97.56% True Negatives, bóc tách 84 ca nghi ngờ lọc nhầm"]
```

---

### Phase 1: Thu Thập Liên Kết Báo Chí Đa Nguồn (Link Crawling)

* **Báo cáo gốc:** [`News_process/phase_1_link_crawling/PHASE_1_REPORT.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/News_process/phase_1_link_crawling/PHASE_1_REPORT.md)
* **Mục tiêu:** Xây dựng hệ thống thu thập tự động toàn bộ URLs và siêu dữ liệu (metadata: tiêu đề, thời gian xuất bản, nguồn tin, ticker) cho **48 mã cổ phiếu** trong rổ Universe từ 2016 đến 2026.
* **Ba nguồn báo chí chính thống:**
  1. `Vietstock.vn`: Cơ sở dữ liệu tài chính chuẩn mực, các văn bản giải trình BCTC, biên bản ĐHCĐ, báo cáo sở hữu cổ đông lớn.
  2. `CafeF.vn`: Tin tức thời sự thị trường, nhận định vĩ mô, tâm lý giao dịch của các CTCK.
  3. `Tinnhanhchungkhoan.vn`: Cơ quan báo chí chuyên sâu thuộc Báo Đầu Tư, có phân tích chuyên gia và phỏng vấn lãnh đạo doanh nghiệp.
* **Kỹ thuật chuẩn hóa Canonical URL:**
  - Mỗi trang tin thường sinh ra các tham số tracking ngẫu nhiên (`?utm_source=...`, `&ref=...`, `fbclid=...`).
  - Trang Vietstock sinh ra các URL biến thể dài hơn 150 ký tự dẫn về cùng một bài viết gốc.
  - Sử dụng Regular Expression để chuẩn hóa về đường dẫn duy nhất:
    $$\text{URL} \longrightarrow \text{Canonical URL: } \texttt{https://vietstock.vn/\{YYYY/MM\}/news-\{article\_id\}.htm}$$
* **Chống Rate-Limit & Anti-Scraping:**
  - Thiết lập Session HTTP bất đồng bộ (`httpx.AsyncClient`).
  - Xoay vòng User-Agent Header chuẩn trình duyệt.
  - Thêm độ trễ ngẫu nhiên (Jitter delay 0.5s – 1.2s) giữa các trang pagination.
* **Kết quả thu thập:**
  - Thu thập thành công **78.006 bài báo** phủ kín **48/48 mã cổ phiếu**.
  - Giai đoạn 2007 – 2019: **16.326 bài**.
  - Giai đoạn 2020 – 2026: **61.680 bài** (chiếm 79.1% tổng dữ liệu).

---

### Phase 2: Thử Nghiệm & Trích Xuất Nội Dung HTML 4 Tầng (HTML Extraction)

* **Báo cáo gốc:** [`News_process/phase_2_html_extraction/PHASE_2_REPORT.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/News_process/phase_2_html_extraction/PHASE_2_REPORT.md)
* **Đặt vấn đề:** HTML thô từ các trang báo tài chính Việt Nam có cấu trúc DOM rất phức tạp và nhiều "rác": banner mở tài khoản chứng khoán, hotline môi giới chèn giữa các đoạn văn, và nguy hiểm nhất là khối **"Tin cùng chuyên mục / Tin liên quan"** (`div.tinlienquan`, `div.box-tinkhac`) chứa các mã chứng khoán khác nằm ngay trong body bài viết.
* **Kết quả đối chuẩn (Benchmark) 4 phương pháp:**

| Phương Pháp / Thư Viện | Tốc Độ (ms) | Giữ Số Liệu Tài Chính | Khử Hộp "Tin Liên Quan" | Khử Hotline / Banner | Đánh Giá Chung |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **newspaper3k** | 12.5 ms | Kém (thường cắt cụt bảng số) | ❌ Thất bại | ❌ Dính hotline | Thư viện cũ, ngừng bảo trì, lỗi tiếng Việt |
| **BeautifulSoup4 (Heuristic)** | **1.07 ms** | Tốt nếu trúng selector | Khá (nếu hardcode class) | Khá | Dễ vỡ (fragile) khi tòa soạn đổi giao diện |
| **Trafilatura (Thô)** | 6.05 ms | Rất tốt (nhận diện body chuẩn) | ❌ Dính box tin liên quan | Khá | Thuật toán mạnh nhưng chưa hiểu web Việt |
| **Hybrid Custom (LXML + Trafilatura + Regex)** | **1.39 ms** | **Xuất sắc (100% ngữ cảnh số)** | **✅ Lọc sạch tuyệt đối** | **✅ Lọc sạch tuyệt đối** | **LỰA CHỌN TỐI ƯU CỦA ĐỒ ÁN** |

* **Kiến trúc Pipeline Trích Xuất 4 Tầng:**
  1. *Tầng 1 (LXML XPath Pruning):* Cắt tỉa triệt để toàn bộ cây con DOM độc hại (`div.tinlienquan`, `div.box-tinkhac`, `.modal`, `.social-share`, widget quảng cáo) trước khi render text.
  2. *Tầng 2 (Trafilatura Core Engine):* Bóc tách thân bài (body) bài báo, bảo toàn các đoạn văn bản và bảng số liệu.
  3. *Tầng 3 (Domain Rules & Regex):* Bóc tách chuyên biệt vùng `.article-content` của Vietstock, xóa triệt để số điện thoại Hotline, Email tòa soạn, Tuyên bố miễn trừ trách nhiệm.
  4. *Tầng 4 (Sapo / Meta Fallback):* Đối với các bài viết dạng chùm ảnh, infographic hoặc video không có body text, hệ thống tự động fallback lấy nội dung từ thẻ `meta[name="description"]` hoặc `input#hdSapo`.
* **Kết quả:** Áp dụng trên toàn bộ **78.006 bài báo**, tỷ lệ trích xuất văn bản thành công đạt **99.4%** (0.6% bài bị lỗi do link gốc 404 hoặc video không có chữ).

---

### Phase 3: Pipeline Lọc Ban Đầu (Format A) & Bài Học Thất Bại (Failure Analysis)

* **Báo cáo gốc:** [`News_process/phase_3_llm_filtering_v1/PHASE_3_REPORT.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/News_process/phase_3_llm_filtering_v1/PHASE_3_REPORT.md)
* **Ý tưởng ban đầu (Format A):** Để tiết kiệm chi phí gọi API và tăng tốc độ, áp dụng triết lý:
  - Nếu bài viết hữu ích (`is_useful = true`): Trả về phân loại và tóm tắt ngắn 2–3 câu (`summary`).
  - Nếu bài viết không hữu ích (`is_useful = false`): Nêu lý do từ chối (`rejection_reason`) và **để trống trường tóm tắt (`summary = ""`)**.
* **Phát hiện 3 lỗ hổng kiến trúc nghiêm trọng:**
  1. *Hiện tượng False Rejection (Loại bỏ sai sót):* Các bài báo vĩ mô hoặc ngành (ví dụ: *NHNN nới room tín dụng*, *Quy hoạch điện VIII*, *Giá quặng sắt thế giới giảm sâu*) có tác động mang tính sống còn đến cổ phiếu ngân hàng và Hòa Phát (`HPG`), nhưng thường bị LLM gán nhãn `is_useful = false` (vì bài viết không nhắc riêng tên công ty). Việc để `summary = ""` đã **xóa sạch toàn bộ nội dung của bài viết khỏi hạ tầng phân tích**.
  2. *Mất mát thông tin vĩnh viễn (Irreversible Information Loss):* Kho dữ liệu bị phân mảnh thành 2 nhóm (~60% có tóm tắt và ~40% hoàn toàn trống trơn). Các tầng downstream sau này (như phân cụm sự kiện hoặc đo lường tâm lý vĩ mô) không thể khôi phục ngữ cảnh của 40% bài báo này trừ khi tốn chi phí gọi lại API từ đầu.
  3. *Trói buộc đơn ngữ:* Bản tóm tắt tự do chỉ có tiếng Việt khiến dự án không thể sử dụng các mô hình NLP tài chính hàng đầu thế giới vốn được huấn luyện bằng tiếng Anh (FinBERT, DeBERTa-v3).
* **Tối ưu hóa kỹ thuật gọi API: Từ Single-Item sang Micro-Batching:**
  - *Single-Item (1 bài/request):* Tốc độ chỉ đạt ~25 bài/phút trên 23 API keys, lãng phí quota hàng ngày (1.500 requests/key/ngày chỉ xử lý được 1.500 bài).
  - *Thực nghiệm Micro-Batching:* Thử nghiệm gộp 1, 2, 4, 8 bài vào một prompt duy nhất trên mô hình Gemini 2.5 Flash:

| Kích Thước Batch | Tốc Độ Hệ Thống | Tiêu Thụ Quota | Độ Chuẩn JSON | Giữ Ngữ Cảnh | Đánh Giá Kỹ Thuật |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **Batch = 1 bài** | ~25 bài/phút | Tốn 100% quota | 100% | Tốt | Quá chậm, nhanh hết quota ngày |
| **Batch = 2 bài** | ~50 bài/phút | Tiết kiệm 50% | 100% | Tốt | Tốc độ cải thiện nhưng chưa tối ưu |
| **Batch = 4 bài** | **~85 bài/phút** | **Tiết kiệm 75%** | **99.8% chuẩn JSON** | **Tuyệt đối chính xác** | **ĐIỂM CÂN BẰNG VÀNG (SWEET SPOT)** |
| **Batch = 8 bài** | ~90 bài/phút | Tiết kiệm 87.5% | 94.2% (đôi khi thiếu) | Latency > 12s | Dễ lỗi cú pháp JSON |

  - *Lý do chọn Batch = 4:* Mô hình Gemini 2.5 Flash có cửa sổ ngữ cảnh lên tới **1.000.000 tokens**. Bốn bài báo gộp lại chỉ chiếm ~3.500 – 4.500 tokens (chưa tới 0.5% dung lượng), mô hình xử lý song song (*In-Context Parallel Reasoning*) cực kỳ chính xác. Công suất xử lý tăng gấp 4 lần: **1 key xử lý được tới 6.000 bài/ngày**.

---

### Phase 4: Phân Cụm Sự Kiện Jaccard & Động Học Truyền Thông (Two-Stream Media Dynamics)

* **Báo cáo gốc:** [`News_process/phase_4_jaccard_clustering/PHASE_4_REPORT.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/News_process/phase_4_jaccard_clustering/PHASE_4_REPORT.md)
* **Cơ sở lý thuyết tài chính định lượng:**
  1. *Chống Overfitting do Media Syndication:* Khi một doanh nghiệp ra tin lớn (ví dụ: công bố cổ tức khủng), hàng chục trang báo đồng loạt đưa tin. Nếu nạp tất cả các bài viết này vào Transformer, mô hình sẽ bị **học vẹt (overfit)** vào các sự kiện có độ phủ truyền thông cao.
  2. *Khai thác tín hiệu Media Attention Dynamics:* Độ "nóng" của một sự kiện (số bài báo cùng nói về nó, độ đa dạng nguồn tin, tốc độ lan truyền) phản ánh tâm lý chú ý của nhà đầu tư (*Investor Attention*), là một biến định lượng mạnh mẽ dự báo biến động giá.
* **Kiến trúc Two-Stream Feature Engineering:**
  - *Stream 1 (Semantic Alpha):* Gom các bài viết trùng lặp thành một cụm sự kiện (`cluster_id`), sau đó bầu chọn đúng **1 bài báo đại diện duy nhất (`is_representative = true`)** dựa trên trọng số nguồn tin (`tinnhanhchungkhoan` > `vietstock` > `cafef`) và độ đầy đủ của nội dung để đưa vào nhánh Text Encoder.
  - *Stream 2 (Media Dynamics):* Trích xuất các biến số cấp độ cụm đưa vào nhánh Tabular MLP: `cluster_size`, `log_cluster_size` ($\ln(1 + \text{cluster\_size})$), `cluster_source_diversity`, `cluster_time_span_h`, `media_burst_flag` ($\ge 3$ bài), `is_pre_market`.
* **Thiết kế Cửa sổ phiên giao dịch (Trading-Day Window):**
  - Tin từ `00:00 -> 15:00` ngày $T$ $\implies$ Ảnh hưởng phiên giao dịch ngày $T$.
  - Tin sau `15:00` ngày $T$ $\implies$ Đẩy sang ảnh hưởng phiên ngày $T+1$.
  - Tin cuối tuần (Thứ 6 sau 15h, Thứ 7, Chủ Nhật) $\implies$ Nén chung vào **phiên ATO sáng Thứ Hai**.
* **Thất bại thực nghiệm của thuật toán Jaccard từ vựng:**
  - Nhóm nghiên cứu ban đầu áp dụng thuật toán so khớp từ vựng: Character 5-grams Jaccard $\ge 0.70$ trên tiêu đề hoặc $\ge 0.50$ trên tiêu đề kết hợp $\ge 0.60$ trên đoạn đầu.
  - *Kết quả trên 78.006 bài báo:* Tạo ra 75.432 cụm, trong đó **72.942 cụm là cụm đơn lẻ (chiếm 96.7%)**, chỉ có 3.3% cụm đa bài!
  - *Nguyên nhân thất bại (Root Cause):* Thuật toán Jaccard hoàn toàn **"mù" về mặt ngữ nghĩa (Lexical Mismatch)**. Báo chí cạnh tranh câu view nên luôn giật tít khác nhau cho cùng một sự kiện:
    - Tin Nhanh Chứng Khoán: *"ACB chi 1.000 tỷ đồng mua lại trái phiếu trước hạn"*
    - Vietstock: *"ACB muốn chi tối đa 10,000 tỷ đồng mua lại trước hạn trái phiếu"*
    - Điểm tương đồng Jaccard 5-gram chỉ đạt **0.2865** (rớt sâu dưới ngưỡng 0.50), khiến giải thuật coi đây là 2 sự kiện hoàn toàn tách biệt.
* **Bài học kinh nghiệm:** Cửa sổ phiên giao dịch và Kiến trúc Two-Stream là hoàn toàn chuẩn xác, nhưng giải thuật gom cụm bằng từ vựng phá sản; **bắt buộc phải chuyển sang mô hình Semantic Embedding (SBERT/Bi-Encoder)**.

---

### Phase 5: Bước Ngoặt Kiến Trúc Format B Toàn Diện (Universal Format B)

* **Báo cáo gốc:** [`News_process/phase_5_format_b_universal/PHASE_5_REPORT.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/News_process/phase_5_format_b_universal/PHASE_5_REPORT.md)
* **Ba trụ cột thay đổi cốt lõi của Format B:**

```mermaid
flowchart LR
    A["Raw Financial News"] --> B["Gemini 2.5 Flash Pipeline"]
    B --> C["Trụ Cột 1: Tóm tắt 100%<br/>(Kể cả bài is_useful = false)"]
    B --> D["Trụ Cột 2: Song ngữ Song song<br/>(summary_vi VÀ summary_en)"]
    B --> E["Trụ Cột 3: Bóc tách Cấu trúc<br/>(catalyst_type & numerical_features)"]
```

1. *Trụ Cột 1: Bắt buộc tóm tắt 100% kể cả bài Reject (Cascading Multi-Stage Filtering):*
   - Bài viết bị gán nhãn `is_useful = false` vẫn được tóm tắt cô đọng 80–120 tokens kèm lý do loại trừ (`rejection_reason`).
   - Giữ lại toàn bộ thông tin vĩ mô, ngành và thị trường chung. Các tầng downstream sau này có thể lọc linh hoạt mà không bị mất dữ liệu.
2. *Trụ Cột 2: Chuẩn hóa Song ngữ Song song:*
   - `summary_vi` (Tiếng Việt cấu trúc 3 phần): `su_kien_va_thuc_the`, `sac_thai_chien_luoc`, `kenh_truyen_dan_thi_truong`.
   - `summary_en` (Tiếng Anh chuẩn mực CFA): `event_and_entities`, `strategic_context`, `market_transmission_channel`.
   - Giải quyết nút thắt ngôn ngữ: vừa dùng được các mô hình SBERT tiếng Việt, vừa tận dụng được các mô hình tài chính SOTA quốc tế (FinBERT, DeBERTa).
3. *Trụ Cột 3: Bóc tách Biến số Định lượng & Chất xúc tác:*
   - Tự động trích xuất các con số cụ thể (`revenue_vnd`, `net_profit_vnd`, `cash_dividend_pct`, `shares_volume`...).
   - Phân loại sự kiện vào bảng danh mục chất xúc tác chuẩn (`catalyst_type`).

---

### Phase 6: Thu Hẹp Phạm Vi (2020–Nay) & Dual-Role SOTA Benchmark

* **Báo cáo gốc:** [`News_process/phase_6_scope_and_dual_role_benchmark/PHASE_6_REPORT.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/News_process/phase_6_scope_and_dual_role_benchmark/PHASE_6_REPORT.md)
* **Quyết định 1: Thu hẹp phạm vi dữ liệu về giai đoạn 2020 – Nay:**
  - *Cơ sở thị trường tài chính:* Trước 2020, thị trường chứng khoán Việt Nam có thanh khoản rất thấp (2.000 – 4.000 tỷ/phiên), nhà đầu tư cá nhân ít, tin tức số chưa chi phối mạnh. Từ 2020 (kỷ nguyên Covid-19 và nhà đầu tư cá nhân F0), thanh khoản vọt lên 15.000 – 30.000 tỷ/phiên, tin tức phản ánh trực tiếp vào giá.
  - *Quy mô sau tối ưu:* Giai đoạn 2020 – 2026 gồm **61.680 bài báo (chiếm 79.1% tổng lượng tin)**. Loại bỏ 16.326 bài trước 2020 giúp loại trừ nhiễu lệch chế độ thị trường (*market regime shift*), tập trung tài nguyên vào giai đoạn có tính đại diện cao nhất.
* **Quyết định 2: Khung Đánh Giá Mô Hình Kép (Dual-Role Framework):**
  - *Vai trò 1 (Semantic Event Clustering):* Thay thế hoàn toàn Jaccard từ vựng.
  - *Vai trò 2 (Financial Consistency Guardrail & Loss):* Đóng vai trò làm trọng tài đóng băng (**Frozen Oracle**) trong quá trình huấn luyện Transformer. Khi mô hình dự đoán xu hướng giá và sinh văn bản giải trình, Guardrail sẽ phạt hàm mất mát nếu có sự mâu thuẫn (ví dụ: dự đoán GIẢM nhưng phần giải trình toàn nêu lợi nhuận tăng đột biến).
* **Kết quả Benchmark trên GPU NVIDIA RTX 4060 (500 bài báo thực tế):**

| Mô Hình | Ngôn Ngữ Input | Vai Trò Đề Xuất | Cosine (Cùng SK) | Cosine (Khác SK) | **Margin Gap** (Độ phân tách) | Throughput (RTX 4060) | Thời gian mã hóa 61.680 bài |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Lexical Jaccard 5-gram** | Tiếng Việt | Baseline cũ | **0.2865** | 0.0886 | - (Trượt ngưỡng 0.5) | - | - |
| **BKAI SBERT Bi-Encoder** | `summary_vi` | **Clustering (Tiếng Việt)** | **0.8098** | 0.3726 | **+0.4372** (Sắc nét) | **98.2 bài/s** | **~10.4 phút** |
| **PhoBERT Base v2** | `summary_vi` | Backbone Tiếng Việt | 0.9417 | 0.9251 | +0.0165 (Co cụm) | 98.0 bài/s | ~10.5 phút |
| **FinBERT Financial** | `summary_en` | **Clustering & Guardrail (Tiếng Anh)** | **0.9470** | 0.5567 | **+0.3904** (Xuất sắc) | **99.4 bài/s** | **~10.3 phút** |
| **ModernBERT Base** | `summary_en` | Long-Context Backbone | 0.9847 | 0.9577 | +0.0269 (Co cụm) | 69.1 bài/s | ~14.9 phút |
| **DeBERTa-v3 MNLI** | `summary_en` | **Guardrail Oracle (NLI)** | - | - | Entailment / Contradiction | 201 ms/sample | Giám sát suy luận |

* **Khám phá khoa học đắt giá:**
  1. *Hiện tượng Anisotropy (Dị hướng vector):* Các mô hình Masked LM truyền thống (`PhoBERT`, `ModernBERT`) chưa qua huấn luyện tương phản câu khiến vector bị co cụm trong một hình nón hẹp (Cosine similarity giữa 2 bài khác hẳn nhau vẫn lên tới 0.92–0.95, Margin Gap chỉ +0.01 đến +0.02).
  2. *Sức mạnh của SBERT & FinBERT:* **BKAI SBERT Bi-Encoder** đạt Margin Gap lên tới **+0.4372**, phân tách cực kỳ sắc nét bài cùng sự kiện (~0.81) và khác sự kiện (~0.37). **FinBERT** đạt Margin Gap **+0.3904** trong miền tài chính tiếng Anh.
  3. *Tốc độ thực thi:* Với tốc độ ~100 bài/s trên GPU RTX 4060, toàn bộ 61.680 bài báo được mã hóa sang vector chỉ mất đúng **10.3 phút**.

---

### Phase 7: Chuẩn Hóa Ngoại Tuyến, Kiểm Toán Kế Toán & Đóng Băng Schema v2

* **Báo cáo gốc:** [`News_process/phase_7_offline_enrichment_and_provenance_v2/PHASE_7_REPORT.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/News_process/phase_7_offline_enrichment_and_provenance_v2/PHASE_7_REPORT.md)
* **Phát hiện 5 lỗi hệ thống nghiêm trọng từ đợt kiểm toán thực tế:**
  1. *Semantic Contamination (Rò rỉ thanh điều hướng):* Điển hình ở bài MBB, văn bản cào bị dính hơn 1.100 ký tự thanh sidebar chứa thông tin SFC, BCG, AgriS, Angimex kèm mốc giờ. Khiến Transformer học nhầm các mã này là đặc trưng của MBB.
  2. *Accounting Ambiguity (Nhập nhằng kế toán EBT vs EAT):* Bài báo viết MBB đặt kế hoạch lợi nhuận trước thuế 31.712 tỷ, nhưng schema cũ chỉ có `net_profit_vnd` (sau thuế) nên LLM bị ép gán 31.712 tỷ vào sau thuế. Trong tài chính, EBT và EAT chênh nhau 20% thuế TNDN, sai sót này làm phá hủy việc định giá P/E của mô hình.
  3. *Missing Provenance Spans:* Các con số trích xuất không có liên kết với câu văn nguồn nguyên bản (`source_sentence`), khiến nhánh giải trình (*Explainability*) không thể tự kiểm chứng chống ảo giác.
  4. *Giả định sai lầm tin tốt = giá tăng:* Thực tế có hiện tượng **Sell-the-news** (MBB tin cực tốt nhưng giá giảm $-1.27\%$) hoặc **Priced-in** (NKG báo lỗ quý thứ 3 liên tiếp nhưng giá bật tăng $+4.08\%$).
  5. *Khuyết thiếu Author & Date ở tầng gốc:* Ngày giờ bị giấu bên trong khối con, tác giả bị bộ lọc HTML loại bỏ nhầm.
* **Kiến trúc Offline Enrichment Engine ([`scripts/offline_enrichment_pipeline.py`](file:///home/zafkiel/Workspace/CapstoneProject_News/scripts/offline_enrichment_pipeline.py)):**
  - Xử lý hoàn toàn ngoại tuyến qua Pandas và Regex, **chi phí API = $0$**.
  - Tốc độ xử lý: **39.512 bài báo trong 124.5 giây** (~317 bài/giây).
  - Bóc tách **666.486 ký tự rác** sidebar.
  - Neo câu dẫn chứng `source_sentence` cho **45.988 số liệu định lượng**.
  - Tự động sửa **1.504 ca phân loại nhầm EBT sang EAT**.
  - Tính toán nhãn **Excess Return 5 phiên (Alpha so với VN-Index)** và phân bổ 3 lớp rất cân bằng: `UP` (34.0%), `DOWN` (39.9%), `FLAT` (22.2%).
  - Phát hiện gần **2.500 trường hợp phản thực tế** (*Priced-in* và *Sell-the-news*).
* **Kết quả:** Đóng băng **Frozen Canonical Schema v2 (78 cột phẳng)** tại `data/enriched_news_v2.parquet`.

---

### Phase 8: Thẩm Định Diện Rộng NLI & Bỏ Phiếu Đồng Thuận Đa Mô Hình (Consensus Voting)

* **Báo cáo gốc:** [`News_process/phase_8_large_scale_nli_and_data_quality_evaluation/PHASE_8_REPORT.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/News_process/phase_8_large_scale_nli_and_data_quality_evaluation/PHASE_8_REPORT.md)
* **Quy mô thực nghiệm:** **58.128 bài báo thực tế** (giai đoạn 2020–2026) được thẩm định toàn diện trên GPU NVIDIA RTX 4060.
* **Nguyên tắc cô lập ngôn ngữ tuyệt đối (Language Isolation Principle):** Tiếng Việt chỉ nạp vào mô hình tiếng Việt; Tiếng Anh chỉ nạp vào mô hình tiếng Anh.
* **Thiết kế Hệ Thống Bỏ Phiếu Đồng Thuận Đa Mô Hình:**
  1. *Tầng 1 - Kiểm định Tiếng Việt (`BKAI Bi-Encoder 135M`):*
     - Tiền đề: Tiêu đề + 300 ký tự đầu body tiếng Việt.
     - So khớp với 2 mỏ neo đối lập: Neo Thủ tục/PR ($H_{\text{proc}}$) vs Neo Sự kiện Tài chính ($H_{\text{fin}}$).
     - Đo lường Margin: $\text{Margin}_{\text{vi}} = \text{Cosine}(P_{\text{vi}}, H_{\text{fin}}) - \text{Cosine}(P_{\text{vi}}, H_{\text{proc}})$.
  2. *Tầng 2 - Kiểm định Tiếng Anh (`DeBERTa-v3 Cross-Encoder 141.9M`):*
     - Tiền đề: `summary_en` (sự kiện + ngữ cảnh chiến lược).
     - NLI Inference xác suất: $P(\text{Entailment} \mid H_{\text{material}})$ vs $P(\text{Entailment} \mid H_{\text{procedural}})$.
  3. *Tầng 3 - Feature Verbalization (Kiểm toán số liệu kế toán):*
     - Chuyển đổi **61.788 spans số liệu kế toán** thành câu ngôn ngữ tự nhiên bằng template code thuần (ví dụ: *"Doanh nghiệp đạt lợi nhuận sau thuế là 1.250,5 tỷ đồng"*).
     - Dùng NLI so khớp trực tiếp câu verbalize với câu văn nguồn nguyên bản (`source_sentence`).
* **Kết quả đối chuẩn định lượng:**

| Phân Loại Dữ Liệu | Số Lượng Kiểm Định | Xác Nhận Hợp Lệ (Consensus) | Tỷ Lệ Đạt (%) | Bất Thường Xác Nhận | Tỷ Lệ Bất Thường (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Tập Hữu Ích (`is_useful = True`)** | **33,998 bài** | **33,998 bài (True Positives)** | **100.00%** | **0 bài (Rác lọt lưới)** | **0.00%** |
| **Tập Bị Loại (`is_useful = False`)** | **24,130 bài** | **23,541 bài (True Negatives)** | **97.56%** | **84 bài (Nghi ngờ lọc nhầm)** | **0.35%** |

* **Độ tinh khiết:** 100.00% bài trong tập hữu ích được cả 2 mô hình xác nhận có sự kiện tài chính rõ ràng, 0% rác lọt lưới.
* **Kiểm toán 84 ca nghi ngờ lọc nhầm:** Khi đối soát thủ công từng trường hợp, phát hiện phần lớn là do crawler bắt nhầm từ khóa (ví dụ: bài *"HLV Ten Hag xác nhận Ronaldo ở lại MU"* bị crawler bắt nhầm từ `"HAG"` của Hoàng Anh Gia Lai $\rightarrow$ Gemini loại bỏ là hoàn toàn chính xác).

---

## 4. CÁC CƠ CHẾ SỬA LỖI NGỮ NGHĨA CHUYÊN SÂU (SEMANTIC FAILURE MODES & REMEDIATION)

Dựa trên tài liệu kiểm toán chuyên sâu [`AGENTS.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/AGENTS.md) và engine sửa lỗi [`scripts/remediate_news_quality_v2.py`](file:///home/zafkiel/Workspace/CapstoneProject_News/scripts/remediate_news_quality_v2.py), nhóm nghiên cứu đã xây dựng **7 bộ bảo vệ xác định (Deterministic Validators)** nhằm triệt tiêu các lỗi ngữ nghĩa tinh vi:

1. **Cross-Entity Fact Guard (Chống rò rỉ số liệu chéo mã):**
   - *Lỗi cũ:* KSF báo lãi 285 tỷ tăng 796%; PDR chỉ xuất hiện vì KSF có khoản phải thu 990 tỷ từ PDR, nhưng hàng của PDR lại bị gán `net_profit_vnd = 285B` và `yoy_growth = 796%`.
   - *Cơ chế sửa:* Kiểm tra tính tương thích giữa `subject_entity` và `target_ticker`. Nếu câu dẫn chứng không nhắc tới mã đích hoặc các bí danh của nó, toàn bộ biến định lượng bị đưa về `0.0` và `mask = 0`.
2. **Percentage Semantic Binding (Ràng buộc ngữ nghĩa tỷ lệ %):**
   - *Lỗi cũ:* Câu *"35% đến 50% tổng tài sản"* bị map nhầm thành `ownership_pct = 35%` và gán nhãn `insider_sell`.
   - *Cơ chế sửa:* Không bao giờ map chỉ dựa vào ký tự `%`. Bắt buộc phân tích danh từ đi kèm: `% tổng tài sản` $\rightarrow$ quy mô đầu tư; `% vốn/cổ phần` $\rightarrow$ sở hữu; `% tăng trưởng` $\rightarrow$ tăng trưởng kinh doanh; `% cổ tức` $\rightarrow$ tỷ lệ cổ tức.
3. **Sector/Macro Scope Feature Guard (Chặn số liệu tổng hợp ngành/sàn):**
   - *Lỗi cũ:* Câu *"Khối lượng giao dịch toàn sàn HOSE trung bình 496 triệu cp/phiên"* bị đưa vào `BID.shares_volume = 496M`.
   - *Cơ chế sửa:* Khi phạm vi bài viết là `sector` hoặc `macro`, toàn bộ biến định lượng cấp doanh nghiệp bị xóa sạch, đẩy số liệu vào ngữ cảnh thị trường chung.
4. **Subsidiary vs Parent Company Guard (Bảo vệ quan hệ Công ty mẹ - con):**
   - *Lỗi cũ:* Số liệu của các công ty con (LGC, CEE, BOT Ninh Thuận...) bị gán nhầm vào công ty mẹ (`CII`).
   - *Cơ chế sửa:* Xác định vai trò thực thể (`entity_role`). Nếu mã đích chỉ đóng vai trò bảo lãnh, cấp vốn hoặc là công ty mẹ không hợp nhất, số liệu không được nạp vào dòng của mã đích.
5. **Intermediary / Counterparty Gate (Cửa ải đối tác & trung gian):**
   - Ngân hàng chỉ làm trung gian phong tỏa tài khoản bên thứ ba theo lệnh tòa án $\implies$ Chặn không gán nhãn `legal_penalty` cho ngân hàng.
   - Doanh nghiệp chỉ là đối tác hợp tác kinh doanh $\implies$ Chặn không gán nhãn `m_and_a`.
6. **Accounting Sanity & EBT Migration:**
   - Quét câu văn nguồn, nếu có từ khóa *"trước thuế"*, *"kế hoạch LNTT"* $\implies$ Tự động di trú sang `feat_pre_tax_profit_vnd`, không để lọt vào `net_profit_vnd`.
7. **Bất biến Nhị phân Đồng bộ (Mask Invariance):**
   - Đảm bảo bất biến toán học tuyệt đối:
     $$\text{mask}_{k} = 1 \iff \text{feat}_{k} \neq 0.0$$
     $$\text{mask}_{k} = 0 \iff \text{feat}_{k} = 0.0$$

---

## 5. TỪ ĐIỂN DỮ LIỆU ĐÍCH: 78 CỘT PHẲNG (`train_ready_useful_news_v2.parquet`)

Tập dữ liệu dùng để huấn luyện mô hình có **36.048 dòng** (bài báo hữu ích) và **78 cột phẳng**, được chia thành 7 nhóm logic:

```
CẤU TRÚC 78 CỘT TRONG train_ready_useful_news_v2.parquet
│
├── 1. ĐỊNH DANH VÀ NGUỒN GỐC (8 cột)
│   ├── article_id (int64)             : Khóa chính duy nhất của bài báo
│   ├── ticker (str)                   : Mã cổ phiếu trong 48 mã (VCB, FPT, HPG...)
│   ├── relevance_scope (str)          : Phạm vi liên quan (company, sector, macro)
│   ├── publish_time (str)             : Thời gian xuất bản chính xác (YYYY-MM-DD HH:MM:SS)
│   ├── date (str)                     : Ngày giao dịch gắn liền (YYYY-MM-DD)
│   ├── source (str)                   : Nguồn báo (vietstock, cafef_search, tinnhanhchungkhoan)
│   ├── url (str)                      : Đường dẫn gốc bài báo
│   └── content (str)                  : Thân bài toàn văn đã gọt sạch 100% rác sidebar
│
├── 2. TÓM TẮT & GIẢI TRÌNH EXPLAINABLE AI (14 cột)
│   ├── title (str)                    : Tiêu đề bài viết
│   ├── text_summary_vi (str)          : Bản tóm tắt tiếng Việt phẳng đầy đủ
│   ├── text_summary_en (str)          : Bản tóm tắt tiếng Anh phẳng chuẩn CFA
│   ├── sum_event_vi / sum_event_en    : Khía cạnh 1: Sự kiện và thực thể cốt lõi
│   ├── sum_context_vi / sum_context_en: Khía cạnh 2: Sắc thái chiến lược doanh nghiệp
│   ├── sum_transmission_vi / _en      : Khía cạnh 3: Kênh truyền dẫn tác động lên giá
│   ├── grounded_evidence (object)     : 1–2 câu bằng chứng thực tế gốc (Conditioning Input)
│   ├── financial_mechanism (str)      : Nhãn đích cho nhánh Language Decoder tự sinh luận giải
│   └── summary_vi / summary_en (str)  : Cấu trúc JSON gốc phục vụ kiểm toán
│
├── 3. BIẾN ĐỊNH LƯỢNG KẾ TOÁN THÔ (TABULAR SCALARS - 10 cột float64)
│   ├── feat_net_profit_vnd            : Lợi nhuận sau thuế (VNĐ)
│   ├── feat_revenue_vnd               : Doanh thu thuần (VNĐ)
│   ├── feat_pre_tax_profit_vnd        : Lợi nhuận trước thuế (VNĐ)
│   ├── feat_yoy_growth_pct            : Tỷ lệ tăng trưởng so với cùng kỳ (%)
│   ├── feat_cash_dividend_pct         : Tỷ lệ cổ tức tiền mặt (%)
│   ├── feat_stock_dividend_pct        : Tỷ lệ cổ tức cổ phiếu (%)
│   ├── feat_shares_volume             : Khối lượng cổ phiếu giao dịch/phát hành
│   ├── feat_deal_value_vnd            : Giá trị thương vụ / quy mô dự án (VNĐ)
│   ├── feat_ownership_pct_target      : Tỷ lệ sở hữu dự kiến sau giao dịch (%)
│   └── feat_ownership_pct_change      : Tỷ lệ sở hữu thay đổi (%)
│
├── 4. MẶT NẠ HIỆN DIỆN SỐ LIỆU (MASKING GATES - 10 cột int64)
│   └── mask_net_profit, mask_revenue, mask_pre_tax_profit, mask_yoy_growth,
│       mask_cash_dividend, mask_stock_dividend, mask_shares_volume, mask_deal_value,
│       mask_ownership_pct_target, mask_ownership_pct_change (1 = có số, 0 = không có)
│
├── 5. BỐI CẢNH THỊ TRƯỜNG T0 NO-LOOKAHEAD (12 cột float64)
│   ├── tech_return_1d_pct             : Tỷ suất sinh lời phiên T-1
│   ├── tech_return_5d_pct             : Tỷ suất sinh lời 5 phiên trước tin
│   ├── tech_return_20d_pct            : Tỷ suất sinh lời 20 phiên trước tin
│   ├── tech_rsi_14                    : Chỉ số sức mạnh tương đối RSI (14 phiên)
│   ├── tech_vol_ratio_20d             : Tỷ lệ thanh khoản Vol(T0) / MA20(Vol)
│   ├── tech_price_vs_sma20_pct        : Độ lệch giá so với đường trung bình SMA20 (%)
│   ├── tech_volatility_20d            : Độ biến động giá lịch sử 20 phiên
│   ├── tech_beta_60d                  : Hệ số Beta 60 phiên so với chỉ số VN-Index
│   └── tech_ohlcv_open/high/low/close : Mức giá phiên T0 phục vụ chuẩn hóa
│
├── 6. ĐỘNG HỌC TRUYỀN THÔNG & ĐA CHIỀU (8 cột)
│   ├── cluster_id (str)               : Mã cụm sự kiện theo phiên giao dịch
│   ├── cluster_size (int64)           : Số bài báo cùng đưa tin về sự kiện
│   ├── media_burst_flag (bool)        : Cờ đánh dấu bùng nổ truyền thông (>= 3 bài)
│   ├── is_pre_market (bool)           : Tin ra ngoài giờ giao dịch (động lực Gap Open)
│   ├── source_tier_score (float64)    : Điểm số trọng số uy tín của nguồn báo
│   └── dim_fundamental / _sentiment / _business: Đánh giá 3 chiều thời gian
│
└── 7. NHÃN MỤC TIÊU HUẤN LUYỆN ĐA NHIỆM (11 cột)
    ├── target_forward_return_1d       : Tỷ suất sinh lời thực tế sau 1 phiên (%)
    ├── target_forward_return_5d       : Tỷ suất sinh lời thực tế sau 5 phiên (%)
    ├── target_forward_return_20d      : Tỷ suất sinh lời thực tế sau 20 phiên (%)
    ├── target_vnindex_return_5d       : Tỷ suất sinh lời của VN-Index cùng kỳ 5 phiên (%)
    ├── target_excess_return_5d        : Lợi nhuận Alpha vượt trội so với thị trường chung (%)
    ├── target_abnormal_return_5d      : Lợi nhuận bất thường đã hiệu chỉnh theo CAPM Beta
    ├── target_risk_adjusted_return_5d : Lợi nhuận Alpha chia cho độ biến động giá
    ├── target_direction (str)         : Phân loại 3 lớp: UP (>= +1%), DOWN (<= -1%), FLAT
    ├── target_reaction_regime (str)   : 5 chế độ thị trường (congruent, priced_in, sell_the_news...)
    └── provenance_spans, catalysts, market_context, labels, metadata (JSON chi tiết gốc)
```

---

## 6. ĐÁNH GIÁ MỨC ĐỘ BÃO HÒA KỸ THUẬT & KHUYẾN NGHỊ ABLATION STUDY (FREEZE GATE)

Dựa trên kết luận nghiệm thu tại [`review.md`](file:///home/zafkiel/Workspace/CapstoneProject_News/review.md), toàn bộ pipeline tiền xử lý tin tức đã đạt **ngưỡng bão hòa kỹ thuật (saturation milestone)**. Lợi ích cận biên (*marginal return*) của việc tiếp tục tinh chỉnh tiền xử lý đang giảm dần, trong khi việc chuyển sang huấn luyện mô hình, kiểm nghiệm giả thuyết và đo đạc kết quả là trọng tâm quyết định chất lượng của đồ án.

### Bảng Đánh Giá Mức Độ Sẵn Sàng Của Từng Nhóm Feature:

| Nhóm Feature | Trạng Thái Kỹ Thuật | Khuyến Nghị Khoa Học Khi Huấn Luyện Mô Hình |
| :--- | :---: | :--- |
| **1. Văn bản sạch & Tóm tắt 3 trụ cột** | **RẤT TỐT (Freeze)** | Loại bỏ 100% rác sidebar; tóm tắt song ngữ chuẩn CFA; zero hallucination số liệu. **Sẵn sàng 100% nạp vào Language Model Backbone (Qwen2.5 / LLaMA-3.2)**. |
| **2. Lọc bài hữu ích (`is_useful`)** | **RẤT TỐT (~97.5% Freeze)** | Xác thực qua bỏ phiếu đồng thuận NLI. **Sẵn sàng 100%**: Chỉ dùng tập `is_useful = true` (36.048 bài) để nạp vào DataLoader chính; tập `is_useful = false` dùng làm Negative Samples. |
| **3. Biến định lượng & Provenance** | **ĐỦ DÙNG (Freeze)** | Sửa dứt điểm EBT/EAT; chặn rò rỉ số liệu công ty con; 100% tuân thủ mask nhị phân. **Sẵn sàng nạp trực tiếp vào Tabular MLP Head**. |
| **4. Bối cảnh kỹ thuật chuẩn hóa** | **TỐT (Đã chuẩn hóa)** | Khóa phiên T0 không lookahead; đã loại bỏ khối lượng tuyệt đối để tránh thiên kiến vốn hóa, sử dụng tỷ lệ thanh khoản `tech_vol_ratio_20d`. |
| **5. Phân loại sự kiện (`catalyst_type`)** | **CÒN NHIỄU (Noise)** | Đã sửa các quy luật lớn (tăng vốn, chia cổ tức), nhưng vẫn còn nhiễu ở một số bài tổng hợp nhiều mã hoặc đảo chiều tăng trưởng. <br>👉 **BẮT BUỘC ABLATION STUDY:**<br>1. Huấn luyện Model Baseline (Không dùng Catalyst).<br>2. Huấn luyện Model có thêm Catalyst.<br>3. Nếu Catalyst không cải thiện hoặc làm giảm validation score $\implies$ **Loại bỏ hoàn toàn khỏi Final Model**.<br>4. Trình bày trung thực limitation này trong luận văn tốt nghiệp. |

---

## 7. KỊCH BẢN THUYẾT TRÌNH BẢO VỆ TRƯỚC GIẢNG VIÊN HƯỚNG DẪN

Để buổi làm việc với Giảng viên hướng dẫn đạt kết quả cao nhất, nhóm có thể triển khai bài báo cáo theo 4 luận điểm trọng tâm sau:

### Luận Điểm 1: Tiếp Cận Theo Phương Pháp Luận Data-Centric AI Hiện Đại
* *"Thưa Thầy/Cô, nhóm không tiếp cận theo hướng truyền thống là cào dữ liệu thô rồi nạp vội vào mô hình như một 'hộp đen'. Nhóm dành phần lớn thời gian xây dựng pipeline chuẩn mực qua 8 Phase thực nghiệm, giải quyết triệt để bài toán rác dữ liệu, bảo đảm tính nhân quả thời gian và kiểm toán kế toán có dẫn chứng nguồn gốc."*

### Luận Điểm 2: Bài Học Thất Bại Thực Chứng & Cách Nhóm Vượt Qua (Điểm Nhấn Học Thuật)
* *"Trong quá trình thực hiện, nhóm đã chủ động đối chuẩn (benchmark) và phát hiện ra các sai lầm kỹ thuật để kịp thời tái cấu trúc:
  - **Ở Phase 3:** Nhận ra triết lý 'reject thì bỏ tóm tắt' làm mất dữ liệu vĩ mô và ngành, nhóm đã chuyển sang Format B tóm tắt 100% cả bài reject.
  - **Ở Phase 4:** Thuật toán Jaccard từ vựng bị thất bại hoàn toàn (96.7% cụm đơn lẻ) do báo chí giật tít khác nhau. Nhóm đã benchmark trên GPU RTX 4060 giữa 6 mô hình và chứng minh **BKAI SBERT Bi-Encoder** vượt trội để thay thế.
  - **Ở Phase 7:** Phát hiện LLM nhầm lẫn giữa Lợi nhuận trước thuế (EBT) và Sau thuế (EAT), nhóm xây dựng Offline Engine tự động sửa 1.504 ca và gắn câu văn nguồn cho 46.000 số liệu."*

### Luận Điểm 3: Thẩm Định Độc Lập Bằng Đồng Thuận Đa Mô Hình NLI Trên GPU
* *"Nhóm không đánh giá chất lượng dữ liệu bằng cảm tính trên vài bài mẫu, mà triển khai hệ thống bỏ phiếu đồng thuận song ngữ (Consensus Voting) giữa **BKAI Bi-Encoder (Tiếng Việt)** và **DeBERTa-v3 Cross-Encoder (Tiếng Anh)** trên toàn bộ 58.128 bài báo. Kết quả khẳng định tập huấn luyện đạt **100.00% True Positives (0% rác lọt lưới)** và bộ lọc loại trừ đạt **97.56% True Negatives**."*

### Luận Điểm 4: Tính Sẵn Sàng & Kế Hoạch Đóng Băng Dữ Liệu Chuyển Sang Huấn Luyện
* *"Dữ liệu hiện tại đã được chuẩn hóa và đóng băng tại file `train_ready_useful_news_v2.parquet` với 36.048 bài báo hữu ích và 78 cột phẳng sạch sẽ. Nhóm đã phân định rõ các nhóm biến có độ tin cậy cao và biến còn nhiễu (Catalyst), sẵn sàng thực hiện **Ablation Study** khi huấn luyện mô hình Multimodal Transformer."*

---
*Tài liệu được tổng hợp và đối soát tự động từ toàn bộ kho mã nguồn và dữ liệu thực tế tại dự án.*
