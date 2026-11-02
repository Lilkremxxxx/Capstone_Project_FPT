# HỆ THỐNG TIỀN XỬ LÝ & MÔ HÌNH HÓA TIN TỨC TÀI CHÍNH (NEWS PROCESSING PIPELINE)
## Báo Cáo Tiến Trình Nghiên Cứu & Thực Nghiệm (Engineering & Research Progress Report)

> **Dự án:** Capstone Project - Multimodal Stock Trend Prediction with Explainable Financial Transformer  
> **Tác giả:** Nhóm Nghiên cứu Kỹ thuật  
> **Cập nhật:** Tháng 09/2026  

---

## 1. TỔNG QUAN TIẾN TRÌNH NGHIÊN CỨU (EXECUTIVE SUMMARY)

Báo cáo này tài liệu hóa toàn bộ hành trình thực nghiệm từ con số 0 trong việc xây dựng hệ sinh thái tiền xử lý dữ liệu tin tức tài chính cho **48 mã cổ phiếu trọng điểm** của thị trường chứng khoán Việt Nam. Quá trình phát triển trải qua 6 giai đoạn (Phases) với các bài học thực chứng, những thất bại được phát hiện kịp thời và các quyết định tái cấu trúc kiến trúc mang tính bước ngoặt:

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
    --> P9["Phase 9: Hậu Xử Lý, Tinh Lọc Chuyên Sâu & Đóng Băng Tập Train Hoàn Thiện<br/>• Triệt tiêu vỏ bọc đính kèm PDF & ảo giác LLM (Over-inference)<br/>• Khóa cứng khung thời gian 2020-2026, loại bỏ 2.114 bài rò rỉ mốc thời gian<br/>• Chống rò rỉ chéo thực thể (Entity Alignment Guard 48 mã)<br/>• Khử bài nhại lại OHLCV (Tự doanh, Dòng tiền), sàn chuẩn độ dài (&ge; 600 ký tự)<br/>• Đóng băng chính thức: 27.895 bài báo siêu sạch 100% cho Multimodal Transformer"]
```

---

## 2. BẢN ĐỒ CẤU TRÚC THƯ MỤC THỰC NGHIỆM

```
News_process/
├── README.md                                           # Báo cáo tổng thể toàn bộ hành trình
│
├── phase_1_link_crawling/                              # PHASE 1: THU THẬP LIÊN KẾT BÁO CHÍ
│   ├── PHASE_1_REPORT.md                               # Báo cáo: Chiến lược cào đa nguồn, canonical URL, phân bổ thời gian
│   ├── crawl_vietstock_cafef_tnck.py                  # Mã nguồn cào dữ liệu từ 3 trang tin lớn
│   ├── crawl_news_links.py                             # Script crawler link CafeF & Vietstock
│   ├── crawl_tnck_news.py                              # Script crawler link Tin Nhanh Chứng Khoán
│   ├── merge_news_sources.py                           # Script hợp nhất các nguồn cào vào Master Table
│   └── sample_links.json                               # Dữ liệu mẫu 5 bản ghi URL cào thực tế
│
├── phase_2_html_extraction/                            # PHASE 2: THỬ NGHIỆM TRÍCH XUẤT HTML
│   ├── PHASE_2_REPORT.md                               # Báo cáo: Benchmark 4 thư viện, lý do chọn Trafilatura + LXML
│   ├── benchmark_extractors.py                         # Mã nguồn đối chuẩn hiệu năng các thư viện trích xuất
│   ├── custom_vietnamese_extractor.py                  # Pipeline trích xuất 4 tầng chuyên biệt cho web Việt Nam
│   ├── extraction_comparison_result.json               # Số liệu thực nghiệm độ sạch và tốc độ trích xuất
│   ├── populate_news_content.py                        # Trích xuất body toàn văn CafeF & Vietstock
│   ├── populate_tnck_content.py                        # Trích xuất body toàn văn Tin Nhanh Chứng Khoán
│   ├── prefetch_news_content.py                        # Prefetch HTML hàng loạt
│   ├── fetch_tnck_remaining_body.py                    # Quét vét Full Body chuyên sâu TNCK
│   └── fetch_vietstock_remaining_content.py            # Quét vét Full Body chuyên sâu Vietstock
│
├── phase_3_llm_filtering_v1/                           # PHASE 3: PIPELINE LỌC BAN ĐẦU (FORMAT A)
│   ├── PHASE_3_REPORT.md                               # Báo cáo: Triết lý ban đầu, phát hiện lỗi False Rejection
│   ├── prompt_format_a.py                              # Mã nguồn Prompt Format A (bài reject để trống summary)
│   ├── sample_format_a_output.json                     # Dữ liệu mẫu kết quả Format A giai đoạn đầu
│   ├── process_news_gemini.py                          # Bản chạy thử Gemini Format A đơn lẻ ban đầu
│   ├── process_news_deepseek.py                        # Bản thử nghiệm DeepSeek API
│   ├── process_news_opencode.py                        # Bản thử nghiệm OpenCode API
│   ├── process_news_opencode_cli.py                    # Bản thử nghiệm OpenCode CLI
│   └── OPENCODE_GUIDE.md                               # Hướng dẫn OpenCode giai đoạn thử nghiệm
│
├── phase_4_jaccard_clustering/                         # PHASE 4: PHÂN CỤM SỰ KIỆN JACCARD
│   ├── PHASE_4_REPORT.md                               # Báo cáo: Cửa sổ giao dịch, Two-Stream features, thất bại của Jaccard
│   ├── cluster_jaccard_engine.py                       # Mã nguồn thuật toán phân cụm Jaccard 5-gram + Union-Find
│   ├── cluster_events.py                               # Thuật toán phân cụm sự kiện hai luồng
│   ├── deduplicate_news.py                             # Module kiểm thử tương đồng Jaccard
│   └── clustering_stats.json                           # Thống kê thực tế: 96.7% cụm đơn lẻ trên 78.006 bài
│
├── phase_5_format_b_universal/                         # PHASE 5: BƯỚC NGOẶT FORMAT B TOÀN DIỆN
│   ├── PHASE_5_REPORT.md                               # Báo cáo: Triết lý tóm tắt cả bài reject, Cascading Filter, song ngữ
│   ├── format_b_schema.py                              # Mã nguồn định nghĩa schema Format B (JSON cấu trúc)
│   ├── sample_format_b_record.json                     # Mẫu thực tế bài reject vẫn được tóm tắt hoàn chỉnh
│   ├── process_news_multikey_format_b.py               # Script Format B thế hệ đầu (đơn lẻ 1 bài/request)
│   ├── test_sample_summaries.py                        # Script kiểm thử mẫu tóm tắt
│   ├── test_4_real_samples.py                          # Script kiểm thử 4 bài thực tế
│   └── clear_old_summaries.py                          # Script dọn dẹp các bản ghi thử nghiệm
│
├── phase_6_scope_and_dual_role_benchmark/              # PHASE 6: THU HẸP 2020-NAY & DUAL-ROLE BENCHMARK
│   ├── PHASE_6_REPORT.md                               # Báo cáo: Thu hẹp scope, Dual-Role, Benchmark 6 mô hình trên 2.400 bài báo
│   ├── NLI_GUARDRAIL_BENCHMARK_REPORT.md               # Báo cáo chuyên sâu: NLI Guardrail, Consistency Loss & 3 Cửa ải
│   ├── run_comprehensive_nli_guardrail_benchmark.py    # Mã nguồn đối chuẩn 4 mô hình NLI Guardrail trên 2.400 mẫu phân tầng
│   ├── benchmark_vietnamese_models_guardrail.py        # Mã nguồn đối chuẩn 2 mô hình Tiếng Việt (BKAI & PhoBERT)
│   ├── benchmark_summary.json                          # Bảng kết quả định lượng tổng hợp cả 6 mô hình ứng viên
│   ├── nli_guardrail_benchmark_2400.json               # Dữ liệu định lượng chi tiết nhóm mô hình NLI Guardrail
│   ├── vietnamese_models_benchmark_2400.json           # Dữ liệu định lượng chi tiết nhóm mô hình Tiếng Việt
│   ├── benchmark_models.py                             # Mã nguồn đối chuẩn mô hình gom cụm
│   └── download_benchmark_models.py                    # Script tải trước các checkpoint SOTA từ HuggingFace
│
│
├── phase_7_offline_enrichment_and_provenance_v2/       # PHASE 7: CHUẨN HÓA NGOẠI TUYẾN & ĐÓNG BĂNG SCHEMA V2
│   ├── PHASE_7_REPORT.md                               # Báo cáo: Bóc tách rác semantic, Provenance kế toán, Excess Return, Schema v2
│   ├── run_offline_enrichment_benchmark.py             # Script đối chuẩn hiệu năng làm sạch & gắn nhãn ngoại tuyến
│   ├── offline_enriched_benchmark_report.md            # Báo cáo định lượng chi tiết benchmark
│   ├── offline_enriched_benchmark_report.json          # File số liệu định lượng benchmark
│   ├── export_audit_samples.py                         # Script trích xuất bài báo kiểm toán đa chiều
│   ├── audit_samples_after_enrichment.md               # Kết quả kiểm toán thực tế các bài mẫu (MBB, NVL...)
│   ├── export_5_samples.py                             # Script xuất 5 bài báo mẫu đa dạng
│   ├── sample_5_processed_articles.md                  # Văn bản chi tiết 5 bài báo mẫu chuẩn hóa
│   └── sample_5_processed_articles.json                # JSON cấu trúc của 5 bài báo mẫu
│
├── phase_8_large_scale_nli_and_data_quality_evaluation/# PHASE 8: ĐÁNH GIÁ DIỆN RỘNG NLI & ĐỒNG THUẬN ĐA MÔ HÌNH
│   ├── PHASE_8_REPORT.md                               # Báo cáo: Đo kiểm 58.128 bài, BKAI Bi-Encoder (VN) + DeBERTa-v3 (EN), Verbalization 61k spans
│   ├── evaluate_dataset_quality.py                     # Script kiểm tra tính toàn vẹn và tỷ lệ khuyết thiếu toàn dataset
│   ├── deep_audit_quality_sample.py                    # Script kiểm toán chuyên sâu 100 mẫu (Audit 4 tầng)
│   ├── test_feature_verbalizer_nli.py                  # Script thử nghiệm Feature Verbalization qua NLI Bi-Encoder
│   ├── run_full_nli_and_feature_eval_2020_2026.py      # Script chạy BKAI Bi-Encoder tiếng Việt trên toàn bộ 58.128 bài
│   ├── run_english_nli_and_consensus.py                # Script chạy Cross-Encoder DeBERTa-v3 (EN) & Phân tích đồng thuận
│   ├── export_train_ready_dataset.py                   # Script trích xuất và làm phẳng 75 features ra file train-ready
│   ├── multi_model_consensus_report.json               # Tổng hợp số liệu đồng thuận đa mô hình (Confusion Matrix, Metrics)
│   ├── nli_eval_2020_2026_summary.json                 # Số liệu định lượng NLI tiếng Việt 2020-2026
│   ├── confirmed_data_anomalies_consensus.csv          # Danh sách chi tiết các bài báo bất thường cần kiểm toán
│   └── flagged_rejection_anomalies.csv                 # Danh sách 84 bài reject bị nghi ngờ (đã khôi phục 14 bài tiềm năng)
│
└── phase_9_data_cleaning_and_hardening/                # PHASE 9: HẬU XỬ LÝ & ĐÓNG BĂNG TẬP TRAIN HOÀN THIỆN
    └── PHASE_9_REPORT.md                               # Báo cáo: Triệt tiêu vỏ rỗng PDF, khóa thời gian 2020-2026, chống rò rỉ thực thể & 27.895 bài sạch chuẩn mực
```

---

## 3. TỔNG HỢP SO SÁNH GIỮA CÁC GIAI ĐOẠN

| Tiêu Chí Đánh Giá | Thiết Kế Cũ (Phase 1 – 4) | Format B Ban Đầu (Phase 5 – 6) | Chuẩn Hóa Schema v2 (Phase 7) | Thẩm Định NLI & Đồng Thuận (Phase 8) | Tinh Lọc & Đóng Băng Tuyệt Đối (Phase 9) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phạm vi thời gian** | 2016 – nay (78.006 bài) | 2020 – nay (61.680 bài) | 2020 – nay (59.135 bài đại diện) | 2020 – 2026 (58.128 bài chuẩn hóa) | **2020 – 2026 (27.895 bài train chuẩn 100%)** |
| **Xử lý bài Reject** | Bỏ trống `summary = ""` | Tóm tắt 100% cả bài Reject | Tóm tắt 100% kèm Provenance & Cơ chế thị trường | Đối chuẩn Dual-Anchor: 97.56% True Negatives | **Thanh lọc 8.153 bài rác/rò rỉ/nhại giá, phân định lý do minh bạch** |
| **Độ sạch Content** | Thô, dính sidebar/quảng cáo | Thô, dính sidebar/quảng cáo | Dọn sạch Semantic Boilerplate (gọt 666k ký tự rác) | 100% True Positives, 0.00% Rác lọt lưới | **Triệt tiêu 100% vỏ PDF rỗng, bài lặp dòng, bài cào cụt Sapo (&ge; 600 ký tự)** |
| **Độ tin cậy số liệu** | Văn bản phi cấu trúc | Trích xuất thô, dễ nhầm EBT/EAT | Kiểm toán EBT vs EAT + Căn cứ Source Sentence | Verbalize 61.788 spans, 0% lỗi toán học | **Bảo toàn 100% số liệu Provenance, gọt sạch CW bóc sai kiểu** |
| **Ràng buộc Thực thể** | Dễ nhầm mã | Nhầm lẫn vai trò thực thể | Phân tách Broker / Target entity | Đối soát chéo NLI song ngữ | **100% bài gắn đúng Ticker/Tên công ty (0% Cross-Entity Leak)** |
| **Định danh Catalyst** | Không phân loại | Đơn nhãn cứng nhắc | Đa nhãn phân cấp (Primary + Secondary) | Đối soát chéo NLI song ngữ (Entailment >96%) | **Loại bỏ catalyst giả lập do LLM over-inference** |
| **Độc lập với OHLCV** | Bị trùng lặp | Bị trùng lặp | Khóa phiên T0, Excess Return | 100% Khớp nối thị trường No-Lookahead | **Cắt bỏ hoàn toàn bài Tự doanh, Lịch sự kiện GD, Dòng tiền hồi tố** |

---

## 4. CHI TIẾT TRUY CẬP CÁC BÁO CÁO THÀNH PHẦN

1. [Báo Cáo Phase 1: Thu Thập Liên Kết Báo Chí](News_process/phase_1_link_crawling/PHASE_1_REPORT.md)
2. [Báo Cáo Phase 2: Thử Nghiệm Trích Xuất Nội Dung HTML](News_process/phase_2_html_extraction/PHASE_2_REPORT.md)
3. [Báo Cáo Phase 3: Pipeline Lọc & Gán Nhãn Ban Đầu (Format A)](News_process/phase_3_llm_filtering_v1/PHASE_3_REPORT.md)
4. [Báo Cáo Phase 4: Phân Cụm Sự Kiện Jaccard & Đặc Trưng Truyền Thông](News_process/phase_4_jaccard_clustering/PHASE_4_REPORT.md)
5. [Báo Cáo Phase 5: Bước Ngoặt Tóm Tắt Cả Bài Reject & Format B Song Ngữ](News_process/phase_5_format_b_universal/PHASE_5_REPORT.md)
6. [Báo Cáo Phase 6: Thu Hẹp Phạm Vi (2020-Nay) & Dual-Role SOTA Benchmark](News_process/phase_6_scope_and_dual_role_benchmark/PHASE_6_REPORT.md)
7. [Báo Cáo Phase 7: Chuẩn Hóa Ngoại Tuyến, Kiểm Toán Nguồn Gốc & Đóng Băng Schema v2](News_process/phase_7_offline_enrichment_and_provenance_v2/PHASE_7_REPORT.md)
8. [Báo Cáo Phase 8: Đánh Giá Diện Rộng Chất Lượng Dữ Liệu & Đối Chuẩn Đồng Thuận Đa Mô Hình NLI](News_process/phase_8_large_scale_nli_and_data_quality_evaluation/PHASE_8_REPORT.md)
9. [Báo Cáo Phase 9: Hậu Xử Lý, Tinh Lọc Chuyên Sâu & Đóng Băng Tập Train Hoàn Thiện](News_process/phase_9_data_cleaning_and_hardening/PHASE_9_REPORT.md)
