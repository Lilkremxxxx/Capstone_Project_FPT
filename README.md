# Đồ Án Tốt Nghiệp: Hybrid Multi-Task Transformer for Stock Prediction & Self-Rationalization

> **Đề tài:** Nghiên cứu và hiện thực kiến trúc Decoder-Only Transformer đa nhiệm xử lý dữ liệu lai (Chuỗi thời gian giá – Báo cáo tài chính – ESG) cho dự đoán xu hướng cổ phiếu và tự động sinh giải trình.  
> **English Title:** *A Multi-Task Decoder-Only Transformer for Hybrid Time-Series, Financial-Text, and ESG Data in Stock Trend Prediction and Self-Rationalization.*

---

## 📌 1. Tổng quan Kiến trúc Đề tài

Hệ thống xây dựng theo mô hình Deep Learning đa phương thức (Multi-Modal) hợp nhất 3 nguồn dữ liệu không đồng nhất vào một chuỗi đầu vào thống nhất:

$$\mathbf{H}_0 = [\mathbf{T}_{ts} \; ; \; \mathbf{E}_{text} \; ; \; \mathbf{E}_{esg} \; ; \; [\text{DECISION}]]$$

1. **Chuỗi thời gian giá ($\mathbf{T}_{ts}$):** Chuỗi giá lịch sử OHLCV 30 ngày (patch 30 ngày), chiếu qua Linear Projection kết hợp Temporal Positional Embedding.
2. **Văn bản tài chính ($\mathbf{E}_{text}$):** Bản Thuyết minh Báo cáo tài chính (Notes to Financial Statements) kết hợp Báo cáo của Ban Điều hành (MD&A), mã hóa qua Tokenizer chuyên biệt và Segment Embedding.
3. **Chỉ số ESG ($\mathbf{E}_{esg}$):** Điểm số phát triển bền vững liên tục (Continuous Feature Embedding) kết hợp văn bản thuyết minh ESG.
4. **Shared Backbone:** Mô hình Decoder-Only Transformer đa nhiệm: Trọng tâm là **Qwen2.5-1.5B** (và mở rộng **Qwen2.5-3B** với QLoRA 4-bit) nhằm tối ưu khả năng sinh giải trình (Self-Rationalization) tự nhiên, sắc bén; đồng thời sử dụng **Qwen2.5-0.5B** và **LLaMA-3.2-1B** làm Baseline đối chứng trong thực nghiệm Model Scaling. Toàn bộ tối ưu qua QLoRA 4-bit, Gradient Checkpointing và Paged 8-bit AdamW.
5. **Multi-Task Output Heads:**
   * **Prediction Head (MLP):** Dự đoán xu hướng giá Tăng/Giảm (Up/Down sau 5 ngày) kèm độ tin cậy.
   * **Explanation Head (Language Head):** Tự động sinh văn bản lý giải nguyên nhân tài chính (Self-Rationalization).
   * **Calibrated Consistency Loss & Financial Guardrail (2-in-1):** Ứng dụng **OpenJev (Verdict 2.0 / ModernBERT-151M Calibrated Decision Engine)** thay thế hoàn toàn cho NLI truyền thống (DeBERTa-MNLI):
     * *Lúc Huấn luyện:* Tính hàm phạt mất mát nhất quán (`Calibrated Consistency Loss`) giữa nhãn dự đoán và văn bản giải trình, đồng thời phạt hiện tượng ảo giác (hallucination) thiếu số liệu qua cơ chế độc quyền `__insufficient_evidence__`.
     * *Lúc Triển khai:* Đóng vai trò làm tầng kiểm định an toàn thời gian thực (**Real-time Financial Risk Guardrail** ~20–25ms trên GPU) qua 3 cửa ải: Bằng chứng (Evidence Gate), Nhất quán (Consistency Gate), và Độ tự tin hiệu chuẩn (Confidence Gate $\ge 75\%$).


---

## 📂 2. Cấu trúc Dự Án & Hồ Dữ Liệu Tập Trung (Data Lake Architecture)

Hệ thống tuân thủ nguyên tắc **Single Source of Truth** — loại bỏ hoàn toàn các file dữ liệu phân mảnh để tập trung vào bảng dữ liệu hợp nhất duy nhất:

```
CapstoneProject/
├── stocks_universe.json               # Danh mục 48 cổ phiếu thực nghiệm (Point-in-time & Anti-Survivorship Bias)
├── data/
│   ├── train_ready_useful_news_v2.parquet # 🚀 DATA TRAIN SẠCH: 36.048 bài hữu ích, 78 cột phẳng (feat_*, mask_*, tech_*, target_*)
│   ├── enriched_news_v2.parquet       # ⭐ MASTER ENRICHED V2: 61.173 bài (2020–2026) với Provenance & Causal Time (78 cột phẳng)
│   └── archive/news.parquet (124 MB)  # 📰 MASTER RAW: 61.173 bài báo sạch toàn văn (27 cột) từ 2020–2026
│
├── News_process/                      # 📜 QUY TRÌNH 8 GIAI ĐOẠN XỬ LÝ DỮ LIỆU TOÀN DIỆN
│   ├── phase_1_link_crawling/         # Phase 1: Thu thập liên kết báo chí
│   ├── phase_2_html_extraction/       # Phase 2: Thử nghiệm & trích xuất nội dung HTML
│   ├── phase_3_llm_filtering_v1/      # Phase 3: Pipeline lọc & gán nhãn Format A
│   ├── phase_4_jaccard_clustering/    # Phase 4: Phân cụm sự kiện Jaccard & Media Burst
│   ├── phase_5_format_b_universal/    # Phase 5: Chuẩn hóa Format B song ngữ 3 trụ cột
│   ├── phase_6_scope_and_dual_role_benchmark/ # Phase 6: Dual-Role SOTA Benchmark 6 mô hình
│   ├── phase_7_offline_enrichment_and_provenance_v2/ # Phase 7: Gọt semantic rác & Schema V2
│   ├── phase_8_large_scale_nli_and_data_quality_evaluation/ # Phase 8: Thẩm định diện rộng NLI & Xuất Train-ready
│   └── README.md                      # Báo cáo tổng thể toàn bộ quy trình 8 Phase
│
├── scripts/                           # 🛠️ CÔNG CỤ XỬ LÝ & ĐỐI CHUẨN ĐỊNH LƯỢNG
│   ├── export_train_ready_dataset.py  # Trích xuất & làm phẳng 75 features ra train-ready dataset
│   ├── run_full_nli_and_feature_eval_2020_2026.py # Kiểm toán NLI Tiếng Việt Bi-Encoder 61k spans
│   ├── run_english_nli_and_consensus.py # Kiểm toán DeBERTa-v3 Tiếng Anh & Phân tích đồng thuận
│   ├── offline_enrichment_pipeline.py # Pipeline làm sạch & gắn nhãn ngoại tuyến
│   ├── evaluate_dataset_quality.py    # Đo kiểm tính toàn vẹn và phân phối dataset
│   └── deep_audit_quality_sample.py   # Kiểm toán chất lượng chuyên sâu 4 tầng
```

---

## 📊 3. Từ Điển Dữ Liệu Master Table (`data/news.parquet`)

Bảng dữ liệu Master duy nhất gồm **78.006 dòng** với đầy đủ các trường phục vụ toàn diện cho cả 2 nhánh mô hình:

### 3.1. Nhóm Trường Cơ Bản & Nội Dung (Base Metadata & Full Content)
* `url` *(string, Unique)*: Đường dẫn gốc duy nhất của bài báo (Primary Key).
* `ticker` *(string)*: Mã cổ phiếu tương ứng trong rổ 48 mã (`HPG`, `FPT`, `ACB`, `VCB`...).
* `title` *(string)*: Tiêu đề bài viết.
* `publish_time` *(string)*: Thời gian xuất bản bài viết (`YYYY-MM-DD HH:MM:SS`).
* `source` *(string)*: Nguồn báo chính thống (`vietstock`, `cafef_search`, `tinnhanhchungkhoan`).
* `content` *(string)*: Nội dung toàn văn sạch (Full-text Body) đã loại bỏ toàn bộ widget quảng cáo, script, thẻ liên kết.

### 3.2. Nhóm Trường Thẩm Định Ngữ Nghĩa & Tóm Tắt (LLM Filtering & Summaries)
* `status` *(string)*: Trạng thái xử lý (`'pending'`, `'completed'`, `'invalid_link'`).
* `is_useful` *(boolean)*: Kết quả thẩm định bởi LLM tài chính (True nếu là sự kiện trọng yếu tác động tới giá/thanh khoản; False nếu là tin rác hành chính).
* `catalyst_type` *(string, Enum)*: Phân loại sự kiện chuẩn hóa cố định phục vụ đầu ra phụ cho **Multi-Task Learning**:
  - `earnings_release`: BCTC, doanh thu, lợi nhuận, kết quả kinh doanh.
  - `ownership_change`: Giao dịch lãnh đạo nội bộ, cổ đông lớn, thoái vốn, mua bán cp quỹ.
  - `dividend_issuance`: Cổ tức tiền mặt, cổ tức cổ phiếu, ESOP, phát hành quyền mua.
  - `m_and_a`: Mua bán sáp nhập, thâu tóm, chuyển nhượng dự án, liên doanh.
  - `legal_penalty`: Khởi tố, thanh tra thuế, xử phạt UBCK, tranh chấp pháp lý.
  - `macro_industry`: Chính sách ngành, thuế quan, lãi suất, giá hàng hóa.
  - `operational_expansion`: Khởi công dự án mới, ký kết hợp đồng lớn, mở rộng nhà máy.
  - `administrative`: Thủ tục hành chính, đổi địa chỉ phòng GD (is_useful=false).
  - `other`: Tin tức khác.
* `numerical_features` *(string JSON)*: **Từ điển biến định lượng thô (Raw Scalars)** đưa trực tiếp vào nhánh **Tabular/MLP**, triệt tiêu hoàn toàn hiện tượng vỡ token (BPE fragmentation) trong nhánh Text:
  - `shares_volume`: Số lượng cổ phiếu giao dịch/phát hành (dạng số nguyên).
  - `deal_value_vnd`: Giá trị giao dịch/dự án/cổ tức tính bằng VNĐ.
  - `ownership_pct_target`: Tỷ lệ sở hữu dự kiến sau giao dịch (% float).
  - `ownership_pct_change`: Tỷ lệ sở hữu thay đổi (% float).
  - `cash_dividend_pct`, `stock_dividend_pct`: Tỷ lệ cổ tức tiền mặt / cổ phiếu (% float).
  - `revenue_vnd`, `net_profit_vnd`, `yoy_growth_pct`: Số liệu doanh thu, lợi nhuận và tăng trưởng.
  - `record_date`, `ex_rights_date`: Ngày ĐKCC và **Ngày GDKHQ** (tự động phân tách và chuẩn hóa theo vi cấu trúc sàn HOSE/HNX: lùi 1 ngày làm việc, nếu thứ Hai thì lùi về thứ Sáu tuần trước).
* `rejection_reason` *(string)*: Lý do từ chối cụ thể đối với các bài `is_useful = False` (Làm nhãn âm - Negative Labels cho mô hình).
* `summary_vi` *(string JSON)*: Bản tóm tắt tiếng Việt Format B chuẩn 3 khía cạnh: `su_kien_va_thuc_the`, `sac_thai_chien_luoc`, `kenh_truyen_dan_thi_truong`.
* `summary_en` *(string JSON)*: Bản tóm tắt tiếng Anh chuẩn CFA: `event_and_entities`, `strategic_context`, `market_transmission_channel`.
* `model_used` *(string)*: Tên mô hình LLM và mã Key thực thi (`gemini-2.5-flash`, `gemini-flash-latest`, `gemini-3.8-flash`...).
* `updated_at` *(string)*: Dấu thời gian ghi nhận bản ghi.

### 3.3. Nhóm Trường Động Học Truyền Thông & Phân Cụm Hai Luồng (Two-Stream Features)
* `cluster_id` *(string)*: Mã định danh cụm sự kiện theo phiên giao dịch (`{Ticker}_{YYYYMMDD}_C{id}`).
* `is_representative` *(boolean)*: **True** cho đúng 1 bài đại diện chất lượng cao nhất đưa vào **Luồng 1 (Semantic Stream)**; **False** cho các bài trùng lặp/vệ tinh của **Luồng 2 (Media Dynamics)**.
* `cluster_size` *(int)*: Số lượng bài báo đưa tin về cùng sự kiện này ($M_k$).
* `log_cluster_size` *(float)*: $\ln(1 + M_k)$ — Chỉ số cường độ chú ý truyền thông đã log-transform phục vụ hồi quy nến giá.
* `media_burst_flag` *(boolean)*: Đánh dấu sự kiện bùng nổ truyền thông diện rộng ($M_k \ge 3$).
* `cluster_source_diversity` *(int)*: Số nguồn báo độc lập cùng đưa tin ($1 \to 3$).
* `cluster_time_span_h` *(float)*: Độ trễ lan truyền thông tin từ bài đầu tiên đến bài cuối cùng trong cụm (giờ).
* `is_pre_market` *(boolean)*: Bài xuất hiện ngoài giờ giao dịch (15h chiều đến 9h sáng hôm sau), động lực chính tạo bước nhảy Gap Open ATO.
* `lead_source` *(string)*: Nguồn báo nổ phát súng đầu tiên đưa tin về sự kiện.
* `source_tier_score` *(float)*: Điểm số trọng số uy tín của nguồn báo.

### 3.4. Tập Dữ Liệu Đích Chuẩn Hóa Schema v2 (`data/enriched_news_v2.parquet`)
> [!IMPORTANT]
> **Đây là tập dữ liệu đích chính thức (Multimodal Feature Store) nạp trực tiếp vào DataLoader của mô hình Multimodal Transformer.**  
> Chi tiết tài liệu hóa 100% các cột, trường con lồng nhau và cơ chế sinh dữ liệu được lưu độc lập tại:  
> 👉 [**DATA_DICTIONARY_SCHEMA_V2.md (Từ Điển Dữ Liệu Chi Tiết Schema v2)**](DATA_DICTIONARY_SCHEMA_V2.md)

**Cấu trúc 6 khối cốt lõi trong `enriched_news_v2.parquet`:**
1. **Metadata & Cleaned Content:** `article_id`, `ticker`, `title`, `date`, `author`, `source`, `url`, `content` (loại bỏ 100% rác sidebar).
2. **Grounded Reasoning:** `grounded_evidence` (1-2 câu sự kiện gốc) và `financial_mechanism` (Động cơ chiến lược & Kênh truyền dẫn).
3. **Tabular Scalars & Provenance:** `provenance_spans` (21 biến số thực đưa vào Tabular MLP, gắn liền `source_sentence` và kiểm toán EBT/EAT).
4. **Hierarchical Catalysts & Dimensions:** `catalysts` (`primary`, `secondary`, `confidence`) và `impact_dimensions` (3 chiều: cơ bản, tâm lý ngắn hạn, dài hạn).
5. **Market Context & Causal Timing:** `causal_time` (khóa ATO/ATC, ngày $T_0$) và `market_context` (nến giá $T_0$, $RSI_{14}$, $Volatility_{20d}$, $Beta_{60d}$).
6. **Multi-Task Labels:** `labels` (`direction` 3 lớp, `excess_return_5d` hồi quy Alpha liên tục so với VN-Index, `reaction_regime` 5 chế độ thị trường).

---

### 3.5. Báo cáo Thực trạng Dữ liệu News & Khuyến nghị Sử dụng Feature (Feature Readiness & Ablation Guide)

Theo tinh thần nghiệm thu và phân tích bão hòa tại [`review.md`](review.md), pipeline tiền xử lý tin tức đã đạt **ngưỡng bão hòa kỹ thuật (saturation milestone)**. Toàn bộ 61.173 bài viết đã được làm sạch, kiểm toán kế toán chặt chẽ và chuẩn hóa thành 78 cột phẳng. 

Dưới đây là bức tranh toàn cảnh về thực trạng từng nhóm feature, đánh giá mức độ tin cậy và hướng dẫn sử dụng trong quá trình huấn luyện mô hình:

| Nhóm Feature | Các cột đại diện | Trạng thái kỹ thuật | Khuyến nghị sử dụng khi Train Model |
|:---|:---|:---:|:---|
| **1. Văn bản sạch & Tóm tắt 3 trụ cột** | `title`, `content`, `grounded_evidence`, `financial_mechanism`, `summary_vi`, `summary_en` | **RẤT TỐT (Freeze)** <br>• Loại bỏ 100% rác sidebar/quảng cáo.<br>• Khử lặp tiêu đề đầu bài.<br>• Tóm tắt chuẩn CFA, zero hallucination số liệu. | **Sẵn sàng 100%**: Nạp trực tiếp vào Language Model Backbone (Qwen2.5 / LLaMA-3.2) để học biểu diễn ngữ nghĩa và sinh văn bản giải trình. |
| **2. Lọc nhiễu & Phân loại bài hữu ích** | `is_useful`, `rejection_reason`, `relevance_scope` | **RẤT TỐT (~95%+ Freeze)** <br>• Lọc 583+ thông báo đăng ký giao dịch trái phiếu hành chính định kỳ.<br>• Intermediary Gate: Chặn ngân hàng làm trung gian phong tỏa tài khoản bên thứ 3.<br>• Counterparty Gate: Chặn nghị quyết vay vốn của bên thứ 3.<br>• Tách `fact_scope != article_scope` trong bản tin tổng hợp. | **Sẵn sàng 100%**: Chỉ lấy tập con `is_useful == True` (36.048 bài) để đưa vào tập huấn luyện chính (`train_ready_useful_news_v2.parquet`). Các bài `is_useful == False` dùng làm Negative Samples. |
| **3. Biến định lượng & Dấu vết nguồn** | `feat_*`, `mask_*`, `provenance_spans` | **ĐỦ DÙNG (Freeze)** <br>• Di trú hạch toán 1.476 ca LNTT sang `feat_pre_tax_profit_vnd`.<br>• Deal Value Audit: Disqualify 9.033 số liệu giả deal (thuế, phí, doanh thu).<br>• Subsidiary Guard: Chặn triệt để leak số liệu công ty con (LGC, CEE, BOT Ninh Thuận...) sang công ty mẹ (CII).<br>• 100% tuân thủ bất biến $\text{mask} = 1 \iff \text{scalar} \neq 0$. | **Sẵn sàng**: Nạp trực tiếp vào Tabular MLP Head. Khi mask=0, giá trị là 0.0 (mô hình học qua cơ chế gating của mask). Không đưa các bài con riêng lẻ vào slot công ty mẹ. |
| **4. Bối cảnh kỹ thuật chuẩn hóa** | `tech_vol_ratio_20d`, `tech_return_1d_pct`, `tech_rsi_14`, `tech_volatility_20d`, `tech_beta_60d` | **TỐT (Đã chuẩn hóa)** <br>• Nối nhân quả (causal join) tại phiên $T_0$ trước giờ tin ra.<br>• **Đã loại bỏ `tech_ohlcv_volume`** để triệt tiêu trùng lặp với nhánh chuỗi thời gian OHLCV và tránh bias quy mô vốn hóa. | **Khuyên dùng**: Các chỉ báo tỷ lệ như `tech_vol_ratio_20d` ($\frac{\text{Vol}_{T_0}}{\text{MA20}}$) và `tech_volatility_20d` mang tính chuẩn hóa cao, hỗ trợ rất tốt cho bài toán dự báo ngắn hạn. |
| **5. Phân loại sự kiện & Chất xúc tác** | `catalyst_type`, `catalysts` (`primary`, `secondary`, `confidence`) | **CÒN NHIỄU (Noise)** <br>• Đã sửa các ca quy luật lớn: bond conversion $\to$ `capital_increase`, insider trade $\to$ `insider_sell`, Forbes $\to$ `brand_marketing`.<br>• Tuy nhiên vẫn còn nhiễu ở một số bài tổng hợp nhiều mã, góc nhìn phân tích viên hoặc đảo chiều tăng trưởng. | **BẮT BUỘC ABLATION STUDY**: <br>1. Huấn luyện Model Baseline (Không dùng Catalyst).<br>2. Huấn luyện Model với Catalyst.<br>3. Nếu Catalyst làm giảm hoặc không tăng điểm validation/test $\to$ **Loại bỏ hoàn toàn khỏi Final Model**.<br>4. Ghi rõ limitation này trong luận văn tốt nghiệp. |

---

### 3.6. Cơ cấu & Quản lý Thư mục Lưu trữ (`data/archive/`)

Thư mục `data/archive/` được tinh gọn và quy hoạch rõ ràng theo 2 nhóm mục đích:

1. **Bộ Hồ sơ Kiểm toán Nghiệm thu (Gold Benchmarks - BẮT BUỘC LƯU TRỮ):**
   * [`audit_export_cii_cases.md`](data/archive/audit_export_cii_cases.md) (`.csv`, `.json`): 12 ca kiểm thử trọng điểm chứng minh khắc phục thành công toàn bộ phản hồi về công ty con, giao dịch nội bộ và bản tin tổng hợp.
   * [`audit_export_acb_50.md`](data/archive/audit_export_acb_50.md) (`.csv`, `.json`): 50 ca kiểm toán hồi quy của ACB (vượt qua 100% 5 bài test bắt buộc: NII 28 bank, HD Securities/HDBank, Volume toàn sàn, Nợ xấu 27 bank, Hanta virus).
   * [`holdout_100_diverse.md`](data/archive/holdout_100_diverse.md) (`.csv`, `.json`): 95 bài kiểm thử diện rộng trên 19 mã cổ phiếu khác nhau, chứng minh tính tổng quát hóa (generalization) của toàn bộ validator.
   * `news.parquet` (124 MB): Bảng dữ liệu tin tức gốc đã làm sạch toàn văn (61.173 bài viết).
   * `backup_pre_quality_remediation/`: Bản sao lưu dự phòng an toàn trước đợt chuẩn hóa chất lượng.

2. **Dữ liệu Trung gian / Bãi bỏ (Đã dọn dẹp sạch sẽ):**
   * Đã xóa các file nháp cũ không còn giá trị (`audit_export_acb_45.*`).
   * Đã xóa hoàn toàn 2 file dump raw text trung gian khổng lồ (`enriched_news_v2.jsonl` 358MB, `format_b_results.jsonl` 132MB), giải phóng 490MB dung lượng đĩa cứng, vì toàn bộ dữ liệu tinh túy đã được kết tinh và kiểm toán trọn vẹn trong `data/enriched_news_v2.parquet` (78 cột phẳng).

---

## 📊 4. Chi tiết các File Dữ liệu Thị trường & Báo cáo Thường niên (`data/processed/`)

### 4.1. `all_stocks_prices.csv` (Giá OHLCV hàng ngày đến ngày hôm nay)
* **Số lượng bản ghi:** **91.908 dòng** (chuỗi giao dịch liên tục từ **01/01/2019 đến 23/09/2026**).
* **Cấu trúc cột:**
  * `time`: Ngày giao dịch (`YYYY-MM-DD 07:00:00`)
  * `open`, `high`, `low`, `close`: Giá mở cửa, cao nhất, thấp nhất, đóng cửa (đã điều chỉnh chia cổ tức, thưởng cổ phiếu và quyền mua).
  * `volume`: Khối lượng giao dịch khớp lệnh.
  * `ticker`: Mã cổ phiếu (`VCB`, `FPT`, `HPG`, `NVL`, `HAG`...).

### 3.2. `all_stocks_ratios.csv` (Chỉ số tài chính Quý)
* **Số lượng:** Đầy đủ cho 48 mã theo từng quý trượt đến năm 2026.
* **Các chỉ tiêu chính:** P/E, P/B, EPS, ROE, ROA, Net Margin, Biên lợi nhuận gộp, Hệ số thanh toán ngắn hạn, Tỷ lệ Nợ/Vốn chủ sở hữu (D/E)...

### 3.3. `all_stocks_financial_texts.csv` & `.parquet` (Văn bản BCTN Đa thành phần & Tóm tắt Song ngữ)
* **Quy mô:** **192 báo cáo tài chính** phủ kín **48/48 mã cổ phiếu** qua các năm 2021 – 2025 (kết hợp cả Digital PDF và Scanned PDF đã OCR).
* **Cấu trúc cột:**
  * `ticker`: Mã cổ phiếu
  * `year`: Năm báo cáo (`2021` – `2025`)
  * `notes_text`: Bản Thuyết minh BCTC Định tính (Targeted Narrative Notes, lọc sạch ma trận số).
  * `mda_text`: Báo cáo của Ban Điều hành / Ban Tổng Giám đốc (MD&A).
  * `esg_text`: Báo cáo ESG (Môi trường, xã hội, quản trị).
  * `summary_text`: **Bản tóm tắt định tính Tiếng Việt chuẩn mực** (kết hợp Ground-Truth số từ API + BCTN).
  * `summary_text_en`: **Bản tóm tắt định tính Tiếng Anh chuẩn mực CFA** (Institutional Equity Research).
  * `summary_words`, `summary_words_en`: Số lượng từ tương ứng (100% đầy đủ, **0 giá trị null**).

### 3.4. `all_stocks_quarterly_texts.csv` & `.parquet` (Văn bản Báo cáo & Giải trình Quý lẻ năm 2026)
* **Mục đích (Phương án A):** Bù đắp khoảng trống thông tin cho năm hiện tại (**2026**) khi chưa đến kỳ phát hành Báo cáo Thường niên (cuốn BCTN 2026 phải tới tháng 4/2027 mới ra mắt).
* **Nội dung:** Văn bản tóm tắt tình hình hoạt động kinh doanh và thuyết minh của **Quý 1/2026 (Q1/2026)** và **Quý 2/2026 (Q2/2026)**.

### 3.5. `all_stocks_summaries.csv` & `.parquet` (⭐ Tập Tóm Tắt Song Ngữ Chuẩn CFA — 100% READY TO USE)
* **Quy mô & Trạng thái:** **192 / 192 báo cáo** của toàn bộ 48 mã cổ phiếu đã được tóm tắt và dịch song ngữ hoàn chỉnh, **sẵn sàng 100% để nạp trực tiếp vào DataLoader của mô hình**.
* **Đặc tính kỹ thuật:**
  * **Zero Hallucination:** Nạp trực tiếp dữ liệu số đã kiểm định từ API (`all_stocks_prices` và `all_stocks_ratios`) làm Ground-Truth để đối chiếu chéo.
  * **Bản Tiếng Việt (VI):** **203.232 từ vựng** (trung bình ~1.058 từ/bản), cấu trúc 4 đề mục chuẩn mực (Động lực kinh doanh, Cơ cấu nợ vay lãi suất, Rủi ro dự phòng & sau niên độ, Thực thi ESG).
  * **Bản Tiếng Anh (EN):** **135.236 từ vựng** (trung bình ~704 từ/bản), văn phong phân tích tài chính quốc tế (CFA / Institutional Equity Research).
  * **Lưu trữ độc lập:** Ngoài file tổng hợp Parquet/CSV, từng bản tóm tắt riêng lẻ được lưu thành file text tại [`data/text/summaries/{TICKER}_{YEAR}_SUMMARY.txt`](data/text/summaries/) và `{TICKER}_{YEAR}_SUMMARY_EN.txt` (tổng cộng **384 file text**).

---

## 🔍 5. Nguồn Gốc Dữ Liệu & Phân Công Thư Viện / Công Cụ (Data Provenance & Tooling Architecture)

Nhóm **không sử dụng một thư viện duy nhất** cho toàn bộ hệ thống, mà thiết kế một pipeline phân tầng chuyên biệt, kết hợp tối ưu giữa các công cụ xử lý dữ liệu số, crawler văn bản và xử lý ngôn ngữ tự nhiên:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                               CAPSTONE DATA PIPELINE                                   │
└────────────────────────────────────────────────────────────────────────────────────────┘
          │                                 │                                │
    [ Dữ liệu Số ]                   [ Văn bản PDF ]                  [ Điểm ESG ]
          │                                 │                                │
          ▼                                 ▼                                ▼
    Thư viện vnstock                Crawl Vietstock CDN               Báo cáo BCTN &
 (KBSV / VCI / Vietstock)             & Corporate IR                   Chỉ số HOSE VNSI
          │                                 │                                │
          ▼                                 ▼                                │
   - Chuỗi giá OHLCV             Module extract_financial_text               │
   - BCTC Quý (VAS)               (PyMuPDF + Page-Scoring)                   │
          │                                 │                                │
          ▼                                 ▼                                ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                 ĐÓNG GÓI & ĐỒNG BỘ HÓA (pandas + pyarrow)                              │
│              data/processed/*.csv  &  data/processed/*.parquet                         │
└────────────────────────────────────────────────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│             HUẤN LUYỆN MÔ HÌNH ĐA NHIỆM (PyTorch + transformers + unsloth)             │
│                 H_0 = [T_ts ; E_text ; E_esg ; [DECISION]]                             │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 5.1. Phân công vai trò Thư viện & Công cụ (Tooling Division)

| Tầng chức năng | Thư viện / Công cụ | Vai trò & Lý do lựa chọn |
| :--- | :--- | :--- |
| **Thu thập Dữ liệu Số** *(Market & Financial Data)* | `vnstock` (v4.0.8) | Kết nối API từ các cổng dữ liệu CTCK (VCI, KBSV, Vietstock backend). Thu thập bảng số liệu đã chuẩn hóa, tránh sai số do OCR bảng biểu. Tự động xử lý rate-limit và session token. |
| **Thu thập Tài liệu Gốc** *(Document Retrieval)* | `requests`, HTTP Session | Tự động tải Báo cáo Thường niên (BCTN) nguyên bản dạng PDF (80–250 trang/file) từ Vietstock CDN và cổng Quan hệ Cổ đông (IR). |
| **Bóc tách & Khai phá Text** *(Text Mining & Parsing)* | `PyMuPDF` (`fitz`) + Thuật toán **Page-Scoring** | Đọc trực tiếp lớp text số hóa (digital text layer) trong PDF mà không cần OCR. Thuật toán tự động tính điểm từ khóa và mật độ tiêu đề để cắt lọc chính xác 3 phần: MD&A, Bản Thuyết minh BCTC, Báo cáo ESG. Xử lý cực nhanh (~0.2s/file 200 trang). |
| **Kỹ nghệ & Đóng gói Dữ liệu** *(Data Packaging)* | `pandas`, `pyarrow` | Làm sạch, khử nhiễu văn bản (regex Unicode, xuống dòng vô nghĩa), căn chỉnh chuỗi thời gian, xuất đồng thời ra `.csv` (để nạp Database/SQL) và `.parquet` (nén cao, tối ưu nạp vào RAM cho PyTorch DataLoader). |
| **Mô hình & Huấn luyện** *(Deep Learning & Modeling)* | `PyTorch`, `transformers`, `unsloth`, `peft` | Hiện thực hóa kiến trúc Multi-Task Transformer (Qwen2.5-0.5B / LLaMA-3.2-1B), Tokenizer tiếng Việt, cơ chế chiếu biểu diễn lai $H_0$, QLoRA 4-bit và huấn luyện đa nhiệm. |

---

### 5.2. Chi tiết Nguồn gốc Pháp lý & Ý nghĩa Từng Cột Dữ Liệu (Data Provenance & Regulatory Basis)

Mọi dữ liệu trong đồ án đều có xuất xứ pháp lý minh bạch từ các cơ quan quản lý thị trường chứng khoán Việt Nam:

#### A. Bảng Giá Lịch Sử (`all_stocks_prices.csv`)
* **Cơ quan quản lý & Nguồn:** Hệ thống khớp lệnh điện tử của **Sở Giao dịch Chứng khoán TP.HCM (HOSE)** và **Sở Giao dịch Chứng khoán Hà Nội (HNX)**, phân phối qua cổng dữ liệu CTCK.
* **Chi tiết từng cột:**
  * `time`: Ngày giao dịch (`YYYY-MM-DD 07:00:00`).
  * `open`, `high`, `low`, `close`: Giá mở cửa, đỉnh, đáy, đóng cửa trong ngày. **Lưu ý:** Toàn bộ giá đã được điều chỉnh kỹ thuật (Adjusted Price) theo các sự kiện doanh nghiệp: chi trả cổ tức bằng tiền mặt, cổ tức bằng cổ phiếu, thưởng cổ phiếu và phát hành thêm quyền mua để đảm bảo chuỗi thời gian liên tục, không bị nhảy gap giả tạo.
  * `volume`: Khối lượng cổ phiếu khớp lệnh trong phiên.
  * `ticker`: Mã định danh chứng khoán theo chuẩn UBCKNN (3 ký tự).

#### B. Bảng Chỉ số Tài chính Quý (`all_stocks_ratios.csv`)
* **Căn cứ Pháp lý:** Lập và công bố theo **Thông tư 96/2020/TT-BTC** của Bộ Tài chính hướng dẫn công bố thông tin trên TTCK, tuân thủ Chuẩn mực Kế toán Việt Nam (**VAS - Vietnamese Accounting Standards** / Thông tư 200/2014/TT-BTC).
* **Nguồn gốc cụ thể các chỉ số:**
  * `P/E`, `P/B`: Tỷ số giữa Giá thị trường của cổ phiếu chia cho Thu nhập trên mỗi cổ phần (EPS) và Giá trị sổ sách trên mỗi cổ phần (BVPS).
  * `ROE` *(Lợi nhuận trên vốn chủ)*, `ROA` *(Lợi nhuận trên tổng tài sản)*: Lấy từ mục **Lợi nhuận sau thuế** trên *Báo cáo Kết quả Hoạt động Kinh doanh (Báo cáo số 02)* chia cho **Vốn chủ sở hữu / Tổng tài sản** trên *Bảng Cân đối Kế toán (Báo cáo số 01)*.
  * `Net Margin` *(Biên lãi ròng)*, `Gross Margin` *(Biên lãi gộp)*: Tính từ Doanh thu thuần, Lợi nhuận gộp và Lợi nhuận sau thuế trên Báo cáo KQKD.
  * `Current Ratio` *(Hệ số thanh toán hiện hành)*, `Debt/Equity` *(Nợ/Vốn CSH)*: Tính từ Tài sản ngắn hạn, Nợ ngắn hạn và Tổng nợ phải trả trên Bảng Cân đối Kế toán.

#### C. Bảng Văn bản Tài chính Đa thành phần (`all_stocks_financial_texts.csv`)
* **Căn cứ Pháp lý:** Được trích xuất từ **Báo cáo Thường niên (Annual Report - BCTN)** kiểm toán hàng năm nộp cho Ủy ban Chứng khoán Nhà nước (UBCKNN - SSC), công bố bắt buộc theo **Phụ lục IV - Thông tư 96/2020/TT-BTC**.
* **Ý nghĩa & Nguồn gốc từng cột văn bản:**
  * `notes_text` (**Bản Thuyết minh Báo cáo Tài chính** - *Báo cáo số 04 theo VAS*):
    * Đây là phần quan trọng nhất giải mã chi tiết các con số trên BCTC:
      * Báo cáo bộ phận: Cơ cấu doanh thu và lợi nhuận theo từng mảng kinh doanh và khu vực địa lý.
      * Chi tiết danh mục các khoản vay ngân hàng, kỳ hạn và lãi suất cụ thể.
      * Dự phòng giảm giá hàng tồn kho, trích lập dự phòng nợ xấu / nợ khó đòi.
      * Nợ tiềm tàng, các vụ kiện tụng, tranh chấp pháp lý và các cam kết bảo lãnh tài chính.
  * `mda_text` (**Báo cáo của Ban Điều hành / Ban Tổng Giám đốc** - *Management Discussion & Analysis*):
    * Phân tích của ban lãnh đạo về tình hình hoạt động, nguyên nhân tăng/giảm doanh thu lợi nhuận so với kế hoạch.
    * Đánh giá tác động của bối cảnh kinh tế vĩ mô, biến động lãi suất, tỷ giá ngoại tệ.
    * Nhận định các rủi ro kinh doanh trọng yếu và định hướng chiến lược kinh doanh cho giai đoạn tiếp theo.
  * `esg_text` (**Báo cáo Phát triển Bền vững / Báo cáo Tác động Môi trường & Xã hội**):
    * Công bố theo chuẩn mực phát triển bền vững trong BCTN:
      * Môi trường (E): Tiêu thụ năng lượng, sử dụng nước, phát thải khí nhà kính (Scope 1, Scope 2), xử lý chất thải.
      * Xã hội (S): Chính sách người lao động, đào tạo, an toàn vệ sinh lao động, trách nhiệm cộng đồng.
      * Quản trị (G): Cơ cấu Hội đồng Quản trị, tỷ lệ thành viên độc lập, kiểm toán nội bộ và quản trị rủi ro.

> [!NOTE]
> **Về Văn bản Giải trình Chênh lệch Lợi nhuận (Earnings Variance Explanations):**  
> Theo Điều 14 Thông tư 96/2020/TT-BTC, doanh nghiệp **chỉ phải nộp văn bản giải trình riêng biệt khi**:
> 1. Lợi nhuận sau thuế tại kỳ báo cáo biến động từ **10% trở lên** so với cùng kỳ năm trước.
> 2. Lợi nhuận sau thuế trong kỳ bị **lỗ** hoặc chuyển từ lãi sang lỗ (hoặc ngược lại).  
> Do đó, văn bản giải trình là tài liệu mang tính chất **đột xuất (event-driven)** chứ không phải định kỳ lúc nào cũng có. Trong thiết kế đồ án, toàn bộ nội dung bản chất của văn bản giải trình đã được bao hàm đầy đủ và hệ thống hóa trong mục **Báo cáo của Ban Điều hành (MD&A - `mda_text`)**.

---

## 🚀 6. Hướng dẫn Import dữ liệu vào Database

### Cách 1: Nạp nhanh bằng Python (Hỗ trợ PostgreSQL, MySQL, SQLite)
Chạy script sau để tạo bảng và import toàn bộ chỉ trong vài giây:

```python
import pandas as pd
from sqlalchemy import create_engine

# Kết nối Database (thay đổi thông tin kết nối phù hợp)
engine = create_engine("postgresql://username:password@localhost:5432/stock_db")

# 1. Import bảng Giá OHLCV
df_prices = pd.read_csv("data/processed/all_stocks_prices.csv")
df_prices.to_sql("stock_prices", engine, if_exists="replace", index=False)
print("Import xong bảng stock_prices!")

# 2. Import bảng Văn bản tài chính
df_texts = pd.read_csv("data/processed/all_stocks_financial_texts.csv")
df_texts.to_sql("financial_texts", engine, if_exists="replace", index=False)
print("Import xong bảng financial_texts!")
```

### Cách 2: Lệnh SQL trực tiếp (PostgreSQL)
```sql
CREATE TABLE stock_prices (
    time TIMESTAMP,
    open FLOAT,
    high FLOAT,
    low FLOAT,
    close FLOAT,
    volume BIGINT,
    ticker VARCHAR(10)
);

COPY stock_prices FROM '/path/to/data/processed/all_stocks_prices.csv' WITH (FORMAT csv, HEADER true);
```

---

## 🛠️ 7. Checklist & To-Do List Các Công Việc Cần Hoàn Thiện Tiếp Theo

Dưới đây là danh mục các hạng mục còn lại được ghi nhận vào **To-Do List** để hoàn thiện trọn vẹn đề tài:

### 📌 [ĐÃ HOÀN THÀNH 100%] Bước 2: Bù đắp toàn bộ 59 file Scan & Hoàn Tất Tập Tóm Tắt Song Ngữ (Phủ kín 48/48 mã cổ phiếu)
> [!NOTE]
> **Hiện trạng ma trận sau khi hoàn tất Bước 2:**
> * Toàn bộ **59 file PDF scan ảnh** (ACB, SSI, DGC, ITA, CII, SAB, VIB, SHB, SBT, VND, VHM, GAS, VNM, MWG...) đã được xử lý thành công 100% qua pipeline [`ocr_and_summarize_scanned_reports.py`](ocr_and_summarize_scanned_reports.py).
> * **Giải pháp đột phá đã áp dụng:** Sử dụng năng lực thị giác OCR tài liệu bản địa của Gemini Multimodal kết hợp với Ground-Truth số từ API (`all_stocks_prices` và `all_stocks_ratios`).
> * **Kết quả:** Nâng tổng số lượng báo cáo tài chính có tóm tắt định tính song ngữ từ **133 lên 192 báo cáo**, phủ kín trọn vẹn **48/48 mã cổ phiếu** trong rổ thực nghiệm.
> * Cả hai dataset [`all_stocks_summaries.parquet`](data/processed/all_stocks_summaries.parquet) (1.02 MB) và [`all_stocks_financial_texts.parquet`](data/processed/all_stocks_financial_texts.parquet) đều đã cập nhật đủ **192 bản ghi sạch 100% không có null**, sẵn sàng nạp thẳng vào DataLoader.

### 3. Nhập điểm số định lượng ESG (E_score, S_score, G_score)
* **Thực trạng:** Đề tài đã có văn bản thuyết minh ESG (`esg_text` với hơn 711.000 từ), nhưng nhánh toán học $E_{esg}$ trong đồ án cần 3 số thực: Điểm E, Điểm S, Điểm G (thang điểm 0–100).
* **Cách thực hiện:**
  1. Tạo file CSV: `data/processed/esg_numerical_scores.csv`.
  2. Tra cứu điểm số công bố hàng năm trong rổ **VNSI (Chỉ số Phát triển Bền vững của Sở GDCK TP.HCM - HOSE)** hoặc bảng đánh giá phát triển bền vững trong Báo cáo thường niên của công ty.
  3. Cấu trúc bảng gồm 5 cột: `ticker`, `year`, `e_score`, `s_score`, `g_score`.

### 4. Bổ sung Quý lẻ cho năm hiện tại 2026 (Phương án A)
* Vì năm 2026 chưa kết thúc và chưa có BCTN, chúng ta đã chạy script:
  ```bash
  python download_quarterly_explanations_2026.py
  ```
  Để tự động thu thập các văn bản báo cáo & giải trình của **Quý 1/2026 và Quý 2/2026** vào file tổng hợp [`all_stocks_quarterly_texts.csv`](data/processed/all_stocks_quarterly_texts.csv).

---

## 💻 8. Môi trường & Cách chạy Scripts

Môi trường khuyến nghị:
```bash
conda activate capstone
```

* **Tải lại dữ liệu giá & chỉ số tài chính:**
  ```bash
  python download_market_data.py
  ```
* **Tải và bóc tách Báo cáo thường niên (MD&A, Thuyết minh, ESG) các năm 2021 - 2025:**
  ```bash
  python download_and_extract_reports.py
  ```
* **Thu thập BCTC & Văn bản giải trình các quý lẻ năm 2026 (Phương án A):**
  ```bash
  python download_quarterly_explanations_2026.py
  ```
* **Kiểm tra trích xuất text 1 file PDF bất kỳ:**
  ```bash
  python extract_financial_text.py
  ```
* **Chạy Pipeline Tóm tắt Tài chính Lai Song Ngữ (Digital BCTN):**
  ```bash
  python summarize_financial_reports.py
  ```
* **Chạy Pipeline Multimodal OCR & Tóm tắt Song Ngữ (Scanned BCTN):**
  ```bash
  python ocr_and_summarize_scanned_reports.py
  ```


