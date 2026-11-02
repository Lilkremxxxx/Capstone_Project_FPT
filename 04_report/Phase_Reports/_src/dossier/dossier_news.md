# Hồ sơ dữ kiện: mảng TIN TỨC (FinSTAR, 48 mã HOSE)

Lập ngày 30/10/2026. Chỉ đọc, không sửa gì trên PC1 hay minipc. Hồ sơ này dùng làm tư liệu cho báo cáo capstone, đường dẫn để nguyên để truy vết.

## 0. Cách đọc và các cảnh báo chính

### 0.1. Nhãn độ tin cậy

| Nhãn | Nghĩa |
|---|---|
| `[KL-data]` | Đã kiểm lại: tôi tự đọc từ parquet / npz trong phiên này |
| `[KL-file]` | Đã kiểm lại: đối chiếu với file kết quả do máy sinh (json, csv, log). Không chạy lại thí nghiệm |
| `[KL-code]` | Đã kiểm lại: đọc trực tiếp code |
| `[TL]` | Chỉ theo tài liệu (báo cáo viết tay), chưa kiểm được |

Không có nhãn thì coi là `[TL]`.

### 0.2. Viết tắt nguồn

| Viết tắt | Đường dẫn |
|---|---|
| `NP/` | PC1 `D:\Learning\FPT\Semester 9\AI Capstone\Final_Capstone\Capstone_Project_FPT\News_Process\` |
| `DN/` | minipc `/home/nhatbang/FPT_Capstone/Data_Folder/Data_News/` |
| `v1P<n>` | `DN/v1/News_process/phase_<n>_*/PHASE_<n>_REPORT.md` (27/27 file .md/.json ở `NP/News_process/` trùng md5 với minipc `[KL-file]`) |
| `v2P<n>` | `DN/v2/process/phase_<n>_*/PHASE_<n>_REPORT.md` |
| `LOG#n` | `DN/v2/PROCESS_LOG.md`, mục #n |
| `RV2`, `R21` | `DN/v2/docs/history/README_V2.md`, `README_V2_1.md` |
| `R22`, `R23`, `R24` | `DN/v2/README_V2_2.md`, `README_V2_3.md`, `README_V2_4.md` |
| `BAO_CAO` | `NP/BAO_CAO_PIPELINE_XU_LY_DU_LIEU_NEWS.md` |
| `AUD/` | `DN/v2/data_v2_2/audit/` |
| `EVC/` | `DN/v2/eval/embed_cluster_2026-10-21/results/` |
| `EXP/` | minipc `Training_model/exp_news_v4/` (csv/json trùng md5 với `DN/v2/process/phase_7_news_predictive_value/` `[KL-file]`) |
| `GT/` | minipc `Data_Folder/Data_GroundTruth/` |

### 0.3. Mười điều dễ viết sai trong báo cáo

1. **"18 cột `media_*`" thật ra là 17 cột `media_*` + `news_n_articles_5s`.** Cả 18 thuộc nhóm token `media`. `[KL-file]` (mục 5.1)
2. **Embedding 768 chiều là bản cũ** (BKAI, V2.1/V2.2, `token_features_v2`). **Bản đang dùng là bge-m3 1024 chiều** (V2.3 trở đi, `token_features_v3`). `[KL-data]` (mục 5.3)
3. **Không có model sentiment riêng.** "Cảm xúc" trong các thí nghiệm là `nl_net` tính từ `growth_direction_fixed`, mà nhãn này là **chiều của con số trong bài**, không phải tin tốt / xấu (v2P7). Cột `dim_*` của V1 không còn trong V2. `[KL-data]`
4. **Không trích các câu tuyệt đối của tài liệu cũ:** "100% True Positives", "0% rác lọt lưới", "sạch 100%", "Triệt tiêu 100% Lookahead". Chúng đã bị đính chính hoặc chỉ là hệ quả của ngưỡng. (mục 3.3, 9)
5. **Tập test đã bị xem một lần** cho riêng giả thuyết tin pháp lý (`legal_test.py`, 21/10). Bắt buộc ghi rõ khi nêu con số −1,74.
6. **Bài giờ `00:00:00` chưa được chuyển phiên** dù `R22` mục 8 nói đã xử lý: 18/22 bài vẫn `ato` cùng ngày, 4/6 trong train-ready. `[KL-data]` (mục 6.4)
7. **Hai bộ baseline khác nhãn, không so thẳng:** Phase 7 / 9 (nhãn v4) MCC 0,0642 / 0,0176 / 0,0286; `exp_text_v2` (nhãn v2) MCC 0,092 / 0,047 / 0,107.
8. **`exp_text_v2` không phải thí nghiệm tin tức.** Nó thử fact sheet **đã bỏ nhóm tin**. Phép thử tin tức thật là `exp_news_v4`.
9. **Phase 8 chỉ có nguồn HOSE + danh sách vi phạm.** Tải Vietcap dừng ở 17/48 mã và không dùng.
10. **So sánh "24,98% so với 3,3%" (V2 hơn V1 gấp 7,5 lần) là khác mẫu số:** 24,98% là tỷ lệ **bài**, 3,3% là tỷ lệ **cụm**. (mục 4.2)

---

## 1. Thu thập

### 1.1. Nguồn và khoảng ngày

- **Nguồn:** Vietstock, CafeF (`cafef_search`), Tin Nhanh Chứng Khoán (`tinnhanhchungkhoan`). 48/48 mã. (v1P1, v2P0)
- **Cách cào:** `httpx.AsyncClient`, xoay User-Agent, jitter 0,5–1,2 giây, chuẩn hoá canonical URL bằng regex. (v1P1)
- **Khoảng ngày:**
  - Mục tiêu ban đầu 2016 → nay; kết quả báo cáo tách 2007–2019 và 2020–2026. (v1P1)
  - V2.3 canonical: `2020-01-01 08:23:00` → `2026-09-24 18:44:00`, 0 NaT, 48 mã. `[KL-data]`
  - `effective_trade_date`: 2020-01-02 → 2026-09-25. `[KL-data]`
  - V2.4 thêm tin hằng ngày 24/09 09:02 → 21/10 13:59, 1.227 bài. `[KL-file: v2_4_report.json]`
- **Lịch:** 1.691 phiên, 81.168 dòng OHLCV, 2020-01-02 → 2026-10-14, khớp 100%. (LOG#1)

### 1.2. Số bài theo nguồn

| Tập | Vietstock | CafeF | TNCK | Tổng |
|---|---|---|---|---|
| V1 enriched `[KL-data]` | 27.436 | 22.719 | 11.018 | 61.173 |
| V2.3 canonical `[KL-data]` | 8.340 | 20.846 | 10.211 | 39.397 |
| V2.3 train-ready `[KL-data]` | 4.518 | 10.789 | 5.597 | 20.904 |
| V2.4 train-ready `[KL-data]` | 4.592 | 11.108 | 5.689 | 21.389 |

Vietstock giảm mạnh ở bước lọc vì nhiều bài là vỏ công bố thông tin kèm PDF (v1P9, v2P1).

### 1.3. Funnel

| Bước | Số bài | Trạng thái |
|---|---|---|
| Crawl link | **78.006** (2007–2019: 16.326; 2020–2026: 61.680; 79,1%) | `[TL]` v1P1, v2P0. File gốc không còn, chưa kiểm được |
| DOM clean (hybrid 4 tầng) | 99,4% thành công trên 78.006 | `[TL]` v1P2 |
| Cào thành công + khử trùng URL | 71.987 | `[TL]` chỉ có ở `BAO_CAO` mục 8.7, mâu thuẫn với 99,4% (mục 9) |
| Master sau chuẩn hoá văn bản | **61.173** (56 cột) | `[KL-data]` `DN/v1/data/enriched_news_v2.parquet` |

Trong 61.173 bài: 58.131 có năm 2020–2026, 2.976 trước 2020, 1 sau 2026, 65 NaT. `[KL-data]` Vì vậy câu "61.173 bài (2020–2026)" ở v2P0 không đúng.

**Nhánh V1** (LLM trước, lọc sau):

| Bước | Số bài | Trạng thái |
|---|---|---|
| Train-ready ban đầu | 36.048 | `[TL]` v1P9 |
| Sau 4 đợt lọc vỏ rỗng / sàn 350 ký tự | 32.447 | `[TL]` v1P9 |
| Phase 9 vòng 1 (thời gian, thực thể, tự doanh) | 29.767 | `[TL]` v1P9 |
| Phase 9 vòng 2 (stub, lịch sự kiện, CW, ETF) | 28.321 | `[TL]` v1P9 |
| Phase 9 vòng 3 (sàn 600 ký tự, dòng tiền) | **27.895** | `[KL-data]` |

**Nhánh V2** (lọc trước, LLM sau):

| Bước | Số bài | Trạng thái |
|---|---|---|
| Đầu vào | 61.173 | `[KL-data]` |
| Lọc tất định: năm 2020–2026 và `len(content) ≥ 600` | **39.397** (loại 21.776; 64,40% giữ lại) | `[KL-data]` tái lập từ V1 enriched: khớp đúng 39.397 / 21.776 |
| LLM trích xuất | 39.397, 100% `gemini-3.8-flash-low` | `[KL-data]` cột `model_used` |
| `is_useful = True` | **26.837** (loại 12.560) | `[KL-data]` |
| `is_company_subject = True` | **20.907** | `[KL-data]` |
| `is_quality_approved` | V2.2: 20.767 (−140); V2.3: 20.907 (−0) | V2.3 `[KL-data]`; V2.2 `[TL]` `AUD/report_temporal.md` |
| `~is_suspected_intraday_lookahead` | V2.2: **20.764**; V2.3: **20.904** (−3) | `[KL-data]` |
| V2.4 thêm tin hằng ngày | **21.389** (+485 trong 1.227 bài) | `[KL-data]` |

**Lý do loại 12.560 bài** `[KL-data]`: `ohlcv_echo` 4.292, `pr_marketing` 4.119, `noise_incidental` 2.851, `pure_administrative` 638, `csr_charity` 536, `empty_stub` 124.

**Hai bảng đi kèm** `[KL-data]`: context 4.070 (V2.3) → 4.358 (V2.4); media 32.444 → 33.153 mốc. Canonical V2.4: 40.624.

**Sau gom cụm:** 20.907 bài hữu ích về chính công ty ứng với 15.355 sự kiện riêng (v2P6); V2.4: 21.392 bài → 15.679 sự kiện `[KL-file: v2_4_report.json]`.

### 1.4. Phân bố V2.3 train-ready `[KL-data]`

- **Theo năm:** 2020: 1.819; 2021: 2.521; 2022: 2.720; 2023: 2.968; 2024: 3.399; 2025: 3.860; 2026: 3.617.
- **Theo mã:** ít nhất BVH 133, nhiều nhất MWG 1.181, trung vị 378. V2.4: 134 / 1.188 / 391.
- **`growth_direction_fixed`:** positive 11.008; not_applicable 5.119; negative 3.361; neutral 1.416.
- **`relevance_scope`:** company_specific 16.045; multi_company 4.859.
- **`catalyst_group` (15 nhóm):** earnings_release 6.510; ownership_change 3.883; operational_expansion 3.748; dividend_issuance 1.794; debt_issuance 786; management_change 685; business_partnership 674; legal_penalty 601; m_and_a 565; debt_redemption 482; equity_issuance 437; macro_industry 354; market_wrap 141; administrative 122; other 122.
- **Số bài có số liệu (mask = 1):** yoy_adj 8.433; revenue_adj 7.881; net_profit_adj 7.235; shares_volume 6.656; deal_value 5.938; ownership_target 3.851; pre_tax_adj 3.301; ownership_change 2.533; cash_dividend 1.921; stock_dividend 1.695.
- **Bài điểm tin nhiều mã:** 1.069 bài, 1.057 có `digest_target_snippet`.

---

## 2. Phiên bản

| Bản | Ngày | Canonical | Train-ready | Cột (canon / train) | Điểm chính |
|---|---|---|---|---|---|
| V1 | 09–10/2026 | 61.173 | 27.895 | 56 / 56 `[KL-data]` | LLM trước, lọc sau. Format A → Format B. Jaccard |
| V2 | 13/10 | 39.397 | 26.349 | 73 / 73 `[KL-data]` | Lọc code trước LLM. Trích lại toàn bộ. BKAI, gom cụm offline |
| V2.1 | 14/10 | 39.397 | 20.764 | 93 / 82 `[KL-data]` | Gom cụm online, mốc 14:15 / 08:45, bảng media |
| V2.2 | 16/10 (đóng băng) | 39.397 | 20.764 | 119 / 102 `[KL-data]` | F1–F9, luật sửa nhãn, trọng tài LLM, holdout mù |
| V2.3 | 21/10 | 39.397 | 20.904 | 119 / 102 `[KL-data]` | bge-m3, ngưỡng 0,787, bỏ luật loại tin, NLI bge-m3 |
| V2.4 | 21/10 (bỏ đóng băng) | 40.624 | 21.389 | 119 / 102 `[KL-data]` | V2.3 + tin hằng ngày 24/09–21/10 |

### 2.1. Vì sao làm lại

**V1 → V2:**
- Nhãn V1 kém: `catalyst_type` đúng 51,3% [44,4; 58,1] so với V2 82,9% [77,1; 87,5] trên bộ 200 bài (LOG#7).
- V1 lạm dụng `administrative` (37% toàn tập) và bỏ sót số BCTC. (LOG#7, `AUD/report_blind_pairwise.md`)
- V1 gọi LLM trên bài chưa sạch, nên LLM suy diễn trên vỏ PDF (v1P9). Bài học ghi ở v1P7: phải dọn rác trước khi gọi LLM.

**V2 → V2.1** (`R21`):
- Gom cụm offline rò rỉ tương lai ở 5.901 bài (14,98%).
- Bỏ sót khoảng 14:15–14:45 (1.151 bài).
- Thiếu ngày nghỉ 2026.
- 1.941 bài cuối tuần bị gán `intraday`.
- Context lẫn tin rác.

**V2.1 → V2.2:** kiểm toán 16/10 thấy lỗi nhãn và số liệu (LOG#0); xem mục 3.2.

**V2.2 → V2.3:**
- Gom cụm recall chỉ 0,54, chủ yếu do luật chặn theo nhóm loại tin (v2P6).
- Bộ lọc NLI loại nhầm khoảng 87% số bài nó loại (v2P6).

**V2.3 → V2.4:** người dùng quyết định không đóng băng nữa, gộp tin mới (LOG#13). Pipeline hằng ngày vẫn chạy luật V2.2 `[KL-file: "daily-b/1.0 (V2.2 rules)"]`, phần V2.3 được làm lại lúc gộp.

### 2.2. Bản nào đi vào model

- GT v8 trở đi và bảng train lấy tin từ **V2.3**: `snapshot_20261021_news_v2_3/SNAPSHOT_MANIFEST.json` `[KL-file]`.
  - `news_articles_input`: 20.904 dòng × 98 cột (102 trừ 4 cột `label_cluster_*`).
  - `news_context`: 4.070 × 103. `news_media_attention`: 32.444 × 21.
  - `built_at` 2026-10-21T06:10:39+00:00, các bảng khác là hard link tới `snapshot_20261017`.
- `news_items.npz` của `token_features_v3` lấy 21.389 bài **V2.4** `[KL-data]`, nhưng khung mẫu GT dừng ở 16/09/2026 nên bài mới chưa có mẫu đi kèm (R24).
- Bảng train cuối: `ready_to_train_v4_4.parquet`, 79.676 × 127, sha256 `d1d3f1b7…` `[KL-file: manifest]`.

---

## 3. Từng phase

### 3.1. V1 (phase 1–9)

| Phase | Vấn đề | Cách làm | Kết quả | Quyết định |
|---|---|---|---|---|
| 1 Link | Thu URL cho 48 mã | 3 nguồn, canonical URL | 78.006 link | Lọc thực thể để bước sau |
| 2 HTML | DOM nhiều rác | So 4 cách: newspaper3k 12,5 ms, BS4 1,07 ms, Trafilatura 6,05 ms, Hybrid 1,39 ms | Thành công 99,4% | Chọn Hybrid 4 tầng (LXML, Trafilatura, Regex, fallback Sapo khi < 50 ký tự) |
| 3 Format A | LLM lọc `is_useful` | Gemini 2.5 Flash, 23 API key, reject thì `summary = ""` | Khoảng 40% bài trống tóm tắt; batch 1 / 2 / 4 / 8 bài: 25 / 50 / 85 / 90 bài/phút, JSON 100 / 100 / 99,8 / 94,2% | Bỏ Format A, chốt batch 4 |
| 4 Jaccard | Tin trùng, đo độ chú ý | 5-gram ký tự, Two-Stream, cửa sổ phiên 15:00 | 75.432 cụm, 96,7% cụm đơn `[KL-file]` | Giữ cửa sổ và Two-Stream, bỏ Jaccard |
| 5 Format B | Mất tin, đơn ngữ, không có số | Tóm tắt 100%, song ngữ, trích `numerical_features`, `catalyst_type` | Schema mới | Thay Format A |
| 6 Dual-Role | Phạm vi, chọn model | Thu về 2020+, benchmark embedding và NLI | BKAI margin +0,4372; FinBERT +0,3904 `[TL]` | Chọn BKAI; đề xuất Consistency Loss (sau không dùng) |
| 7 Offline enrichment | Sidebar, EBT/EAT, thiếu nguồn | Regex + Pandas, 0 chi phí API, 124,5 giây | 39.512 bài; gọt 666.486 ký tự; 45.988 số có `source_sentence`; sửa 1.504 ca EBT/EAT | Đóng băng Schema v2 |
| 8 NLI diện rộng | Kiểm chất lượng | BKAI (VI) + DeBERTa (EN), 61.788 span | Báo cáo 100% TP, 97,56% TN (xem cảnh báo 3.3) | Tuyên bố đóng băng |
| 9 Hardening | 5 lỗi hệ thống còn sót | Phễu nhiều tầng | 36.048 → 27.895 (loại 8.153) `[KL-data: 27.895]` | Tuyên bố "đóng băng tuyệt đối" |

Số liệu V1 Phase 7 về nhãn (±1%, so VN-Index) là bộ nhãn cũ, không dùng nữa. Các kế hoạch OpenJev / Consistency Loss không đi vào model cuối: head 2 chấm bằng C1–C7 (`Project_proposal.md`).

### 3.2. V2 (phase 0–9)

| Phase | Vấn đề | Cách làm | Kết quả | Quyết định |
|---|---|---|---|---|
| 0 Crawl + DOM | Như V1 | Dùng lại crawler và extractor V1 | 78.006 link, 99,4% `[TL]` | Lấy 61.173 bài làm đầu vào |
| 1 Lọc tất định | Tốn LLM cho bài vô ích | Code thuần: năm 2020–2026, ≥ 600 ký tự | 39.397 `[KL-data]`; đối chiếu 15.281 bài < 600 ký tự: 95,46% là vỏ PDF `[TL]`; tiết kiệm 35,6% lượt gọi LLM (R22) | Ngưỡng 600 ký tự |
| 2 LLM | Trích có cấu trúc | `gemini-3.8-flash-low` qua Antigravity CLI, 4 shard (9.850 / 9.850 / 9.850 / 9.847), gom batch động ≤ 12.000 ký tự, ≤ 5 bài; bài ≥ 8.000 ký tự đi riêng `[KL-code]` | 39.397/39.397 `[KL-data]`; 8 bài lỗi JSON do timeout, chạy lại xong | Schema 40 cột (28 cột do LLM) |
| 3 Gom cụm | Jaccard thất bại | BKAI, Union-Find, cosine ≥ 0,75, 36 giờ | 9.842 bài trong cụm đa bài (24,98%) `[KL-file]` | Sau đó thay bằng online ở V2.1 |
| 4 NLI | Kiểm `is_useful` | Hai trọng tài; điểm = 0,5 × VI + 0,5 × EN | 96,90% đồng thuận `[KL-file]` | Gắn cờ 220 bài (sau đánh giá lại) |
| 5 Export | Dạng phẳng cho model | 3 phiên, 10 cặp `feat_*` / `mask_*`, kiểm thực thể | 26.349 bài `[KL-data]`; thực thể đạt 98,61% (38.849) `[KL-file]` | Xuất train + canonical |
| 6 bge-m3 | Recall cụm 0,54 | So 6 model trên 420 cặp | F1 0,659 → 0,765 | V2.3 |
| 7 Giá trị dự báo | Tin có giúp head 1? | LightGBM + kiểm đơn biến | Không | Tin dành cho head 2 |
| 8 Sự kiện chính thức | Công bố sàn có dự báo? | HOSE + vi phạm, event study | Chỉ `court` đứng vững | Ưu tiên `court` cho head 2 |
| 9 Cờ rủi ro | Thêm cờ vào head 1? | LightGBM A / B / C / D + đối chứng hoán vị | Không tác dụng | Không thêm |

**V2.2, các bước F** (R22, LOG#2–#9):

| Bước | Việc | Số |
|---|---|---|
| F1 | Embedding kèm `article_id` | 39.397 × 768 `[KL-data]` |
| F2 | `publish_time` ISO 8601 +07:00, thêm `publish_time_precision` | second 37.909, hour 1.466, day 22 `[KL-data]` |
| F3 | Nhận diện bài điểm tin nhiều mã | Canonical 1.250, train 1.069 `[KL-data]` |
| F4 | Kiểm hợp lý theo vốn hoá OHLCV | 266 bài train bị mask (LOG#2) |
| F5 | Bỏ 6 cột pipeline khỏi train-ready | `[KL-file]` |
| F6 | `catalyst_group` | Ngưỡng ≥ 100 bài `[KL-file]` |
| F7 | 4 nhãn cụm hậu nghiệm, cấm làm input | `label_only` `[KL-file]` |
| F8 | Tập tin bối cảnh 4.070 bài | Phiên có tin 16,55% → 19,76% (LOG#4) |
| Luật | Sửa nhãn luật 2, 3, 4, 5 | 692 bài train; bỏ luật 1 (precision 30%) và 6 (0%) |
| F9 | Trọng tài LLM 5.073 bài V1/V2 bất đồng | 1.691 bài đổi ít nhất một trường (33,3%) (LOG#8) |

### 3.3. LLM, schema, guardrail, NLI

**Model LLM:**

| Việc | Model | Trạng thái |
|---|---|---|
| V1 trích xuất | Nhiều phiên bản Gemini: Gemini 2.5 Flash (v1P3, v1P5); `gemini-2.5-flash`, `gemini-flash-latest`, `gemini-3.8-flash` (`DN/v1/README.md` mục 3.2); `gemini-3.1-flash-lite-preview` (ví dụ ở `NP/DATA_DICTIONARY_SCHEMA_V2.md`). Có thử DeepSeek, OpenCode | `[TL]`; cột `model_used` không còn trong file V1 nên chưa kiểm được |
| V2 trích xuất | `gemini-3.8-flash-low`, Antigravity CLI, không dùng API key ngoài | `[KL-data]` |
| Trọng tài F9 | Gemini 3.8 Flash Low, 6 tài khoản | `[TL]` LOG#7, #8 |
| Chấm holdout | LLM họ Gemini (cùng họ với trọng tài) | `[TL]` R22 mục 6 |
| Chấm cụm / NLI ở Phase 6 | Claude Sonnet + Claude Opus | `[TL]` v2P6 |
| Tin hằng ngày | `gemini-3.8-flash-low` | `[TL]` R24 |

**Format B và schema LLM:**
- Mọi bài, kể cả bài bị loại, đều có tóm tắt 3 phần song ngữ: sự kiện, bối cảnh chiến lược, kênh truyền dẫn. `[KL-code: prompt_spec.py]`
- Phân biệt `grounded_evidence` (bằng chứng) và `financial_mechanism` (cơ chế).
- LLM sinh 28 cột trong 40 cột canonical (`LLM_AGENT_WORKER_GUIDE.md`):
  - 4 cột kiểm thực thể và chiều.
  - 4 cột phân loại.
  - 12 cột số liệu (10 `feat_*`, `record_date`, `ex_rights_date`).
  - 8 cột tóm tắt.
  - 12 cột còn lại: 7 metadata, 4 runtime, 1 `raw_llm_json`.
- **Vai trò thực thể:** `subject`, `counterparty`, `intermediary`, `incidental_mention`, `irrelevant`.

**Guardrail trong prompt** `[KL-code: DN/v2/script/prompt_spec.py]`:
1. Khoá thực thể: chỉ điền `feat_*` khi `target_entity_role == 'subject'`.
2. Giữ đúng chiều tăng / giảm.
3. Không map số theo ký tự `%`, phải đọc mẫu số.
4. Bảng loại sự kiện cố định.
5. Bảo thủ với bài ngắn dưới 150 từ, không suy diễn.
6. Tóm tắt 100% bài.

R22 mục 8 đính chính: guardrail chỉ **giảm** lỗi, không triệt tiêu. Danh sách 9 failure modes nằm trong `AGENTS.md` của repo cũ, không còn (mục 10).

**Độ chính xác đo được:**

| Phép đo | Kết quả | Hạn chế |
|---|---|---|
| Kiểm nhanh 40 bài V2.1 (`AUD/report_semantic.md`) | `catalyst_type` sai 25%, entity 20%, `feat_*` 20% (6/30), `growth_direction` 10%; 0/40 bịa số | Mẫu nhỏ |
| Bộ 200 bài, seed 7 (`AUD/label_audit_200.md`) | `catalyst_type` 17,0% [12,4; 22,8]; `growth_direction` 8,5% [5,4; 13,2]; entity 5,0% [2,7; 9,0]; `feat_*` 15,2% [12,0; 19,0] trên 415 số; 17,6% [12,3; 24,5] theo bài | Tạo khi xem nhãn V2, nên thiên vị V2 (LOG#9) |
| Kiểm chéo 50 dòng | Đồng ý 25/25 (wrong), 24/25 (ok) | |
| Chấm mù cặp V1 / V2, 100 bài bất đồng | Catalyst: V2 83,3%, V1 13,3% (n = 60). Số liệu: V2 55,0%, V1 37,5% (n = 40) | Chỉ trên bài bất đồng |
| Holdout mù, tập general, lỗi lenient | Bài có ≥ 1 số sai 13,2% → 9,9% (n = 91); `catalyst_type` 21,7% → 18,1% (n = 83); `growth_direction` 11,7% (n = 60) | Người chấm cùng họ với trọng tài |
| Holdout mù, tập trọng tài | LNST 16,0 → 1,2%; doanh thu 19,5 → 2,4%; LNTT 8,4 → 0%; YoY 24,3 → 2,7%. Strict: 27,2 → 8,6; 29,3 → 8,5; 39,2 → 14,9 | Như trên |
| Đồng thuận 2 người chấm holdout | Số liệu 87–99%; catalyst 83% (kappa 0,81); growth 82% (kappa 0,68) `[KL-file: blind_eval_results.csv]` | **Chưa có người thật chấm** |

**Lỗi đặc trưng:** nhầm kế hoạch với thực tế (38 ca), sai loại sự kiện (35), sai kỳ (21), bài không về mã (10), đảo chiều (9), rò số công ty con (2). (`AUD/label_audit_200.md`)

**NLI:**

| Lần chạy | Cách làm | Kết quả | Nhận xét |
|---|---|---|---|
| V1 Phase 8 | BKAI (2 câu neo) + DeBERTa `cross-encoder/nli-deberta-v3-small` trên 58.128 bài | 100% TP, 97,56% TN, 84 ca nghi lọc nhầm `[KL-file]` | **"100%" là hệ quả ngưỡng:** TP định nghĩa là `nli_margin_en >= -0.10` `[KL-code]`. Riêng BKAI cho TP 89,45%, TN 77,22%, 12,99% ứng viên FN `[KL-file: nli_eval_2020_2026_summary.json]` |
| V2 Phase 4 | Như trên; điểm đồng thuận; TP ≥ −0,05; TN ≤ 0,15 | 38.176 / 39.397 (96,90%); TP 26.617 (99,18%); TN 11.559 (92,03%); FP 220; FN 1.001 `[KL-file]` | Kiểm tay: 1.001 FN phần lớn là rác có số tiền; 145/220 FP thật ra là bài tốt (`AUD/report_semantic.md`) |
| V2.3 | Thay BKAI bằng bge-m3, giữ neo và ngưỡng | 0 bài hữu ích bị gắn FP; FN 1.012 `[KL-data: is_quality_approved False = 1.012]` | Chấm mù 339 bài: nhóm bị loại chỉ 11–13% không hữu ích, đối chứng 2–3% → **khoảng 87% bài bị loại là tin hữu ích** (v2P6) |

**Kết luận về NLI:** không dùng làm bộ lọc chất lượng chính (R22 mục 8). Ở V2.3 bộ lọc thực tế không loại bài hữu ích nào; lọc rác dựa hẳn vào `is_useful` của LLM (R23).

Benchmark model NLI cho guardrail ở V1 (2.398 mẫu, bảng 4 model) có trong `nli_guardrail_benchmark_2400.json` `[KL-file]`, nhưng kế hoạch dùng các model này làm loss / guardrail không được hiện thực. Bảng cosine 0,8098 / 0,3726 ở v1P6 không có file kết quả đi kèm `[TL]`.

---

## 4. Gom cụm

### 4.1. Diễn tiến

| Bản | Cách gom | Ngưỡng | Số cụm | Tỷ lệ bài trong cụm ≥ 2 | Trạng thái |
|---|---|---|---|---|---|
| V1 | Jaccard 5-gram ký tự, tiêu đề ≥ 0,70 HOẶC (tiêu đề ≥ 0,50 và đoạn đầu ≥ 0,60) | | 75.432 (72.942 đơn; lớn nhất 18) | 6,5% (tự tính, xem 4.2) | `[KL-file: clustering_stats.json]` |
| V2 | BKAI 768, Union-Find **offline** | 0,75; 36 giờ | không ghi | 24,98% (9.842) | `[KL-file]`. Có rò rỉ, 288 giờ, sau đó bỏ |
| V2.1 / V2.2 | BKAI, **online theo mã**, so với bài đầu và bài mới nhất, cụm sống ≤ 36 giờ, **có** luật nhóm loại tin | 0,75 | 34.474 | 21,9% | `[KL-code]`, `[KL-file]`, tuổi cụm tối đa 35,98 giờ |
| V2.3 | bge-m3, online, **bỏ** luật nhóm loại tin | 0,787 | 32.629 | 29,4% | `[KL-file: EVC/c3_final.txt]` |
| V2.4 | Như V2.3 trên toàn dòng thời gian | 0,787 | 33.529 | 29,88% | `[KL-file: v2_4_report.json]` |

V2.3 và V2.4: cụm lớn nhất 15 bài. V2.4 có phân bố kích thước: 1 bài 28.485; 2 bài 3.566; 3 bài 1.102; 4 bài 262; 5 bài 76; 6 bài 38. `[KL-file]`

### 4.2. Hai cảnh báo khi trích số

- **96,7% của V1 là tỷ lệ cụm đơn trong số cụm.** Đổi sang tỷ lệ bài: 78.006 − 72.942 = 5.064 bài trong cụm đa bài, khoảng 6,5% (tôi tự tính). Vậy "24,98% cao gấp 7,5 lần 3,3%" ở `RV2` so hai mẫu số khác nhau. Cùng mẫu số thì khoảng 3,8 lần, và tập bài cũng khác nhau.
- **"Precision 99,56%" ở v2P3 không phải precision.** Đó là tỷ lệ cụm BKAI được DeBERTa xác nhận, trong khi DeBERTa gom tới 76,10% bài vào cụm, nên xác nhận rất dễ. Đồng thuận tổng thể chỉ 48,67%. `[KL-file: dual_model_clustering_benchmark.json]`

### 4.3. Đánh giá Phase 6

**Thiết kế** (v2P6):
- 420 cặp bài cùng mã cách nhau ≤ 36 giờ, trên tổng thể 54.118 cặp.
- Lấy mẫu phân tầng (180 + 240), mọi số có trọng số nghịch đảo xác suất chọn.
- Sonnet và Opus chấm độc lập; đồng thuận 393/420, kappa 0,89; 27 cặp lệch do model thứ ba xử.
- Nhãn: 235 SAME / 89 RELATED / 96 DIFFERENT.

**So model** `[KL-file: EVC/b1_final.txt, b2_final.txt]`:

| Model | AUC cùng sự kiện [95%] | Loại tin macro-F1 | Chiều macro-F1 |
|---|---|---|---|
| BKAI như V2 | 0,960 [0,940; 0,976] | 0,602 | 0,432 |
| BKAI tách từ | 0,960 [0,937; 0,978] | 0,631 | 0,437 |
| **bge-m3** | 0,968 [0,951; 0,983] | **0,646** | 0,501 |
| AITeamVN | 0,948 [0,918; 0,973] | 0,625 | **0,513** |
| halong | 0,967 [0,951; 0,981] | 0,645 | 0,480 |
| e5-large-instruct | **0,971** [0,958; 0,982] | 0,601 | 0,496 |

Mọi KTC ΔAUC so với BKAI đều chứa 0, tức các model **hoà nhau** về nhận tin trùng. `[KL-file]`

**So cấu hình** (v2P6 mục 4.2; hàng bge-m3 `[KL-file: c3_final.txt]`):

| Cấu hình | Precision | Recall | F1 | ΔF1 so V2.2 [95%] |
|---|---|---|---|---|
| V2.2 (BKAI, 0,75, có luật) | 0,854 | 0,537 | 0,659 | |
| BKAI, 0,75, bỏ luật | 0,852 | 0,583 | 0,692 | +0,032 [+0,010; +0,055] |
| BKAI tách từ, 0,75, bỏ luật | 0,796 | 0,741 | 0,767 | +0,109 [+0,049; +0,175] |
| **bge-m3, 0,787, bỏ luật** | 0,800 | 0,732 | 0,765 | **+0,108 [+0,046; +0,171]** |
| bge-m3, 0,819, bỏ luật | 0,885 | 0,661 | 0,757 | +0,099 [+0,042; +0,159] |

**Kiểm chéo ngoài mẫu:** trung bình +0,052 F1, phân vị 5 là −0,037, hơn V2.2 ở 84% số lần chia. `[KL-file: EVC/c4_final.txt]` Lần nào cũng chọn bản bỏ luật, nhưng bộ embedding đổi qua lại, nên **bỏ luật mới là thay đổi chắc chắn, không phải đổi model.**

### 4.4. Phát hiện trùng và tác động

- Chọn tin cho mẫu: giữ mỗi `cluster_id_causal` tối đa 1 bài (ưu tiên bài đầu cụm), lấy 3 bài. `[KL-code: GT/scripts/v6_news.py]`
- Xét **lựa chọn của V2.2 theo cụm mới**: 4.544/20.334 mẫu có ≥ 2 tin (22,3%) bị lặp sự kiện; 1.313 mẫu có sự kiện thứ ba thay được. `[KL-file: EVC/t3_selected_dups.txt]` Đây không phải lỗi của V2.3.
- Dựng lại GT: 6.564 mẫu đổi 3 tin được chọn; nội dung ý được chọn đổi ở 6.974 mẫu (8,8%). (`GT/reports/GT_NEWS_V2_3_REBUILD.md`, snapshot manifest)
- Head 1 (nhãn v2): đổi cụm cho ΔMCC −0,0023 / −0,0030 / −0,0042, mọi KTC chứa 0. `[KL-file: EVC/m1.log]`

### 4.5. Giới hạn

- Recall trần khoảng 0,85, vì chỉ so bài đầu và bài mới nhất. (v2P6)
- Ngưỡng chọn trên chính 420 cặp; lạc quan khoảng một nửa (+0,11 trong mẫu, +0,05 ngoài mẫu). (v2P6)
- Người chấm là LLM.
- Cùng một chuyện đưa lại cách nhau hơn 36 giờ vẫn tính là sự kiện riêng. (`GT_NEWS_V2_3_REBUILD.md`)

---

## 5. Feature engineering tin

### 5.1. 18 cột nhóm `media` `[KL-file: New_method_training/token_features_v3/token_spec.json]`

Cả 18 cột có trong `ready_to_train_v4*.parquet` `[KL-data]` và trong 79 cột `MHQc_final`, 65 cột `MHQc_live` `[KL-file: manifest]`. `BAO_CAO_CHINH.md` ghi "tin tức 18".

| # | Cột | Nghĩa `[KL-code: build_media_attention_v2_1.py]` | Scaler |
|---|---|---|---|
| 1 | `media_has_row` | Mẫu có dòng trong bảng media | binary |
| 2 | `media_company_news_volume_total` | Số bài `is_company_subject` trong cửa sổ | robust + slog |
| 3 | `media_company_news_volume_useful` | Trong đó `is_useful` | robust + slog |
| 4 | `media_company_news_volume_noise` | Total − useful | robust + slog |
| 5 | `media_useful_news_ratio` | Useful / total | robust + slog |
| 6 | `media_counterparty_news_volume` | Số bài đối tác | robust + slog |
| 7 | `media_sector_macro_context_volume` | Số bài ngành / vĩ mô hữu ích | robust + slog |
| 8 | `media_total_context_volume` | Hợp hai nhóm trên, đếm theo `is_context_relevant` | robust + slog |
| 9 | `media_unique_sources_count` | Số nguồn báo | robust + slog |
| 10 | `media_source_hhi` | HHI nguồn báo | robust + slog |
| 11 | `media_max_cluster_size_so_far` | Cụm lớn nhất tính đến lúc đó | robust + slog |
| 12 | `media_max_minutes_since_first_article` | Độ trễ lớn nhất so với bài đầu cụm | robust + slog |
| 13 | `media_news_velocity_30m_sum` | Tổng tốc độ tin 30 phút (bài hợp lệ) | robust + slog |
| 14 | `media_news_velocity_60m_sum` | Tổng tốc độ tin 60 phút | robust + slog |
| 15 | `media_has_earnings_news` | Có `earnings_release` | binary |
| 16 | `media_has_corporate_action` | Có cổ tức, thay đổi sở hữu, phát hành cổ phiếu | binary |
| 17 | `media_has_debt_news` | Có phát hành / trả nợ | binary |
| 18 | `news_n_articles_5s` | **Không phải cột media:** số bài trong t-4..t | robust + slog |

**Lưu ý:**
- Cột 1–17 lấy từ dòng `decision_regime == 'intraday_atc'` của ngày t, tức cửa sổ **một phiên** (14:15 hôm trước → 14:15 hôm nay). Cột 18 là cửa sổ **5 phiên**. `[KL-code: v6_news.py]`
- Mẫu không có dòng media: mọi cột điền 0, kể cả HHI. `[KL-code]` Trong khi `AUD/report_temporal.md` gợi ý mặc định HHI = 1,0. Có `media_has_row` để phân biệt.
- Cờ 15–17 dùng cột `catalyst_type` gốc, không phải bản `_fixed`. `[KL-code]`
- Độ phủ: phiên có tin công ty 13.432 / 81.168 (16,55%); bảng media phủ 20,14% số mốc lý thuyết. (LOG#4, `AUD/report_temporal.md`)
- Bảng media V2.3: `intraday_atc` 18.910 dòng, `pre_market_ato` 13.534; 28.482 mốc có tin công ty, 3.962 mốc chỉ có tin bối cảnh. `[KL-data]`
- Nhóm `media` chỉ chiếm 0,28% gain ở baseline (`01_THAY_DOI_DU_LIEU_V3.md`).

### 5.2. 11 số liệu trên mỗi bài `[KL-file: token_spec.json, mục news]`, `[KL-data: num (N, 11)]`

1. `feat_revenue_vnd_adj`
2. `feat_net_profit_vnd_adj`
3. `feat_pre_tax_profit_vnd_adj`
4. `feat_yoy_growth_pct_adj`
5. `feat_cash_dividend_pct`
6. `feat_stock_dividend_pct`
7. `feat_deal_value_vnd`
8. `feat_shares_volume`
9. `feat_ownership_pct_target`
10. `feat_ownership_pct_change`
11. `cluster_size_causal`

Kèm `num_mask (N, 11)`. Dùng robust + slog. Bốn cột `_adj` là bản sau trọng tài. Cả mười `feat_*` đều có mặt nạ, để phân biệt số 0 thật với không có số.

### 5.3. Embedding

| Bản | Model | Chiều | Tham số | File `[KL-data]` |
|---|---|---|---|---|
| V2.1 / V2.2 | BKAI `vietnamese-bi-encoder` | **768** | mean pooling, max 192 token, **không tách từ** (model card yêu cầu tách) | `embeddings_bkai_v2_2.npz` (39.397 × 768) |
| V2.3 | `BAAI/bge-m3` rev `5617a9f6` | **1024** | CLS, L2, fp16, max 512 token | `embeddings_bgem3_v2_3.npz` (39.397 × 1024) |
| V2.4 | bge-m3 | **1024** | như trên | `embeddings_bgem3_v2_4.npz` (40.624 × 1024) |
| `token_features_v2` | BKAI | **768** | | `news_items.npz` (20.610 × 768) |
| `token_features_v3` (hiện tại) | bge-m3 | **1024** | | `news_items.npz` (21.389 × 1024) |

- Văn bản đầu vào: `title + ". " + sum_event_vi`, trung bình 69 token, tối đa 204. `[KL-file: EVC/run_all.log]`
- Ghép theo `article_id`, không theo thứ tự dòng. Không trộn hai không gian.
- `news_items.npz` có: `article_id`, `emb`, `cat`, `dir`, `num`, `num_mask`, `effective_trade_date`. `[KL-data]`
- Mỗi mẫu trỏ bài qua `news_idx`, `news_age`; lấy tối đa 16 bài mới nhất. `[KL-code: finstar_tokens.py]`

### 5.4. Sentiment / tone

- **Không có model sentiment.** Tín hiệu tone lấy từ nhãn LLM.
- `growth_direction_fixed` có 4 giá trị: positive, negative, neutral, not_applicable. `[KL-data]`
- **Đây là chiều của con số, không phải tin tốt / xấu.** Ví dụ "HAG bị phạt 155 triệu", "DGC vào diện cảnh báo" mang `not_applicable` hoặc `positive` (v2P7).
- Vì vậy luật tone ở GT coi `legal_penalty` đi kèm `not_applicable` là tiêu cực (`_log_v7_news.md`), và GT v11 đặt tin pháp lý luôn chiều `-` (`00_DUNG_FILE_NAY.md`).
- `nl_net = (pos − neg) / n` trong thí nghiệm Phase 7. `[KL-code: news_feats.py]`
- Đặc trưng GT: `f_news_dominant_direction`, `f_news_hist_neg_share_20s/60s`, `f_news_hist_neg_z_20s/60s`; fact `hist_tone_trend`. `[KL-data]`
- `dim_fundamental`, `dim_short_term_sentiment`, `dim_long_term_business` chỉ có ở V1 `[KL-data]`, không còn trong cột V2.

### 5.5. Sự kiện

- `catalyst_type` (LLM), `catalyst_type_fixed` (sau luật), `catalyst_group`.
- Vocab token `news_cat`, 15 nhãn: administrative, business_partnership, debt_issuance, debt_redemption, dividend_issuance, earnings_release, equity_issuance, legal_penalty, m_and_a, macro_industry, management_change, market_wrap, operational_expansion, other, ownership_change. `[KL-file: token_spec.json]`
- Canonical `catalyst_group` có 16 giá trị (thêm `other_event`), train-ready 15. `[KL-data]`

### 5.6. Id bài và cột tin của mẫu `[KL-data: ready_to_train_v4_4]`

- Trong bảng train: `news_n_articles_5s`, `news_all_article_ids`, `news_selected_article_ids` (tối đa 3), `news_catalyst_types`, `gt_news_vi`, `n_facts_news`.
- Trong `news_by_sample.parquet`: thêm `news_facts_json`, `news_pillar_vi`, `news_prompt_vi`.

### 5.7. Cờ `is_suspected_intraday_lookahead`

- Mục đích: bắt bài có giờ buổi sáng nhưng nội dung là kết quả phiên chiều (CMS sửa đè bài). `[KL-code]`
- Cách phát hiện: giờ trước 14:15 ngày thường + từ khoá trong bài, cộng danh sách cứng `{74554}`. `[KL-code]` `AUD/report_temporal.md` nhận xét detector chỉ bắt chuỗi "kết phiên DD/MM", bỏ lọt "chiều tối", "tối ngày".
- Số lượng: 7 bài canonical, loại 3 bài khỏi train-ready. `[KL-data]`
- Vai trò `provenance_or_filter`, **không phải đầu vào model**. `[KL-file: MANIFEST.json]` Dùng làm điều kiện lọc train-ready và context. `[KL-code]`

### 5.8. Đặc trưng dẫn xuất khác

- **Cụm (train-ready):** `cluster_id_causal`, `cluster_size_causal`, `log_cluster_size_causal`, `is_cluster_head_causal`, `minutes_since_first_article`, `herfindahl_media_index_causal`, `news_velocity_{30,60}m_{eligible,raw}`. `[KL-data]`
- **`label_cluster_*` (4 cột):** nhãn hậu nghiệm, cấm làm input. `[KL-file]`
- **`f_news_*`:** 27 cột trong `feat_news.parquet` `[KL-data]`. `_log_v7_news.md` ghi 18 ở đợt 1; đợt 2 thêm 9. `A2_V7_LEAK_AUDIT.md` cũng ghi 27. Danh sách:
  - Độ chú ý: `n_articles_5s`, `burst_z`, `burst_ratio_5s`, `unique_sources`, `max_cluster_size`, `velocity_60m`.
  - Nội dung: `dominant_direction`, `has_key_figure`, `key_figure_val`, `context_count_5s`.
  - Biến động không tin: `session_change_pct`, `daily_vol20`, `silent_move`.
  - Tiền lệ: `prec_n_events`, `prec_beat_share`, `prec_drop_share`, `prec_median_excess`, `prec_last_excess`.
  - Lịch sử: `hist_media_record_sessions`, `hist_story_persistence_sessions`, `hist_neg_share_20s`, `hist_neg_share_60s`, `hist_neg_z_20s`, `hist_neg_z_60s`, `hist_sessions_since_legal`, `hist_sessions_since_mgmt`, `hist_sessions_since_debt`.
- **14 cột nội dung LLM của Phase 7** `[KL-code: news_feats.py]`: `nl_n`, `nl_pos`, `nl_neg`, `nl_other`, `nl_net`, `nl_events`, `nl_earn_yoy`, `nl_age_last`, `nl_cat_{earnings, ownership, capital, legal, management, operations}`.

---

## 6. Point-in-time

### 6.1. Mốc cắt `[KL-code: vn_trading_calendar.py]`

Giờ dự báo của dự án là 14:45 (`Project_proposal.md`, `CLAUDE.md`). Tin cắt lúc 14:15, chừa 30 phút.

| Giờ đăng | `effective_session` | `effective_trade_date` |
|---|---|---|
| Ngày giao dịch, ≤ 08:45:00 | `ato` | Cùng ngày |
| Ngày giao dịch, 08:45:01–14:15:00 | `intraday` | Cùng ngày |
| Ngày giao dịch, ≥ 14:15:01 | `next_day_ato` | Phiên kế tiếp |
| Ngày nghỉ | `next_day_ato` | Phiên kế tiếp |

Số bài `[KL-data]`:
- Canonical V2.3: next_day_ato 21.406; intraday 13.655; ato 4.336.
- Train-ready: 11.522 / 6.966 / 2.416.

Diễn tiến mốc: V1 Phase 4 dùng 15:00; V1 Phase 7 và `DATA_DICTIONARY_SCHEMA_V2.md` dùng 14:45; V2 Phase 5 dùng 3 phiên 09:00 / 14:45; từ V2.1 dùng 14:15 / 08:45.

### 6.2. Cửa sổ `[KL-code: build_media_attention_v2_1.py, v6_news.py]`

- **Bảng media:** cả hai mốc đều bắt đầu từ 14:15:00 phiên trước.
  - `pre_market_ato`: (14:15 phiên trước, 08:45 hôm nay].
  - `intraday_atc`: (14:15 phiên trước, 14:15 hôm nay], **tính lũy tiến**.
  - `AUD/report_temporal.md` mô tả đúng như code. `RV2` mục 6.3 và v2P5 ghi `intraday_atc` từ 08:45:01 là **sai so với code**.
- **Tin của mẫu:** bài có `effective_trade_date` thuộc t-4..t; `v6_news.py` có assert 0 bài đăng sau 14:15 ngày t.

### 6.3. Kiểm rò rỉ

| Kiểm | Kết quả | Trạng thái |
|---|---|---|
| Mọi bài V2.3: `publish_time` ≤ `effective_trade_date` 14:15 | 0 vi phạm (canonical và train-ready) | `[KL-data]` |
| Audit V2.1, 7 phép thử | 7/7 pass: tuổi cụm 35,98 giờ; 1.151 bài vùng 14:15–14:45 đều sang ATO; 32.444 mốc đúng cutoff; 0 bài cuối tuần `intraday` | `[KL-file: temporal_leakage_audit_report.json]` |
| Rò rỉ cụm offline | 5.901 bài (14,98%) → 0 | `[TL]` R21 |
| Cột hậu nghiệm | `news_articles_input` 98 cột, không có `label_cluster_*` | `[KL-file]` |
| Pytest bộ dữ liệu | V2.2 và V2.3: 21 passed, 1 xfailed (#68183); V2.4: 22 passed, 1 xfailed | `[TL]` LOG#10, #12, #13 |
| Kiểm cắt cụt 30 mẫu ở `feat_news` | Không đổi giá trị | `[TL]` `_log_v7_news.md` |
| `news_feats.py --check` (cửa sổ, cutoff, xáo bài tương lai) | Đọc được code; **file kết quả không còn** | `[KL-code]`, kết quả chưa kiểm |

### 6.4. Lỗ hổng còn lại

**Tài liệu nói đã sửa, dữ liệu cho thấy chưa:**
- `R22` mục 8 dòng 1 nói V2.2 phân định phiên tiếp theo cho mốc `00:00:00`.
- Thực tế V2.3: 22 bài giờ `00:00:00`, trong đó **18 bài vẫn `ato` cùng ngày**, 4 bài `next_day_ato`. Trong train-ready: 6 bài, **4 bài `ato`**. `[KL-data]`
- `publish_time_precision = 'day'` đánh dấu đúng 22 bài này, nhưng phiên không đổi. `[KL-data]` Ví dụ từ `AUD/report_temporal.md`: bài 63454 (VCB, "BCTC chiều tối 29/4") gán ATO 29/4.

**Giờ không chính xác:**
- Giờ tròn `HH:00:00`: 1.488 bài canonical, 772 train-ready V2.3 (767 trên 20.764 bài V2.2). `[KL-data]`
- Bài trước 05:00: 482 canonical (350 `ato`, 132 `next_day_ato`), 271 train-ready. `[KL-data]`
- `AUD/report_temporal.md`: 168 bài sáng / ATO trong train-ready chứa từ khoá kết phiên, chiều tối; cờ lookahead chỉ có 7 bài.

**Kiến thức sau ngày đăng trong tóm tắt LLM:** hai nguồn khác nhau (mục 9). `AUD/report_temporal.md`: 1.579 bài (7,60%) có năm lớn hơn năm đăng, 1.305 bài có năm không nằm trong bài gốc. LOG#0: chỉ còn 37 bài khi kiểm chặt, đều là diễn đạt kỳ vọng.

**Ngày chốt quyền:** `record_date`, `ex_rights_date` có thể sau ngày ra tin; LOG#0 coi là hợp lệ vì đã công bố trước. Hai cột vẫn trong train-ready, vai trò `other`. `[KL-file]`

---

## 7. Giá trị dự báo của tin

### 7.1. Bối cảnh các phép thử

| Thí nghiệm | Dữ liệu | Nhãn | Mốc MCC (F2023 / F2024 / Fval) | Có phải tin? |
|---|---|---|---|---|
| `exp_text_v2` (`13_them_chu_vao_lightgbm.md`) | Fact sheet, **bỏ nhóm tin** | v2 | 0,0923 / 0,0470 / 0,1066 `[KL-file]` | **Không** |
| `exp_news_v4` = Phase 7 | News V2.3 | v4 | 0,0642 / 0,0176 / 0,0286 `[KL-file]` | Có |
| Phase 8 | Công bố HOSE + vi phạm | v4 | Event study | Công bố chính thức |
| Phase 9 | Cờ rủi ro GT v10 | v4 | 0,0642 / 0,0176 / 0,0286 `[KL-file]` | Có |

Giao thức Phase 7 và 9: LightGBM tham số cố định, trọng số cân bằng lớp, dừng sớm trên inner, 5 seed, bootstrap khối 5 phiên.

### 7.2. `exp_text_v2`: chữ không phải tin `[KL-file: Training_model/exp_text_v2/result_*.csv]`

ΔMCC so với chỉ số:

| Bản | F2023 | F2024 | Fval |
|---|---|---|---|
| sign (130 cột) | +0,0028 [−0,0056; +0,0110] | −0,0055 [−0,0136; +0,0022] | +0,0010 [−0,0070; +0,0106] |
| value (189 cột) | −0,0053 [−0,0132; +0,0021] | −0,0085 [−0,0181; +0,0005] | +0,0026 [−0,0065; +0,0138] |
| emb (154 cột) | −0,0059 [−0,0139; +0,0023] | −0,0007 [−0,0101; +0,0091] | +0,0113 [−0,0013; +0,0240] |
| text (261 cột) | −0,0086 [−0,0184; +0,0015] | −0,0032 [−0,0157; +0,0092] | +0,0046 [−0,0092; +0,0193] |

12/12 KTC chứa 0.

### 7.3. Phase 7: LightGBM có tin `[KL-file: EXP/results.csv]`

ΔMCC so với `base`, toàn bộ mẫu:

| Biến thể | F2023 | F2024 | Fval |
|---|---|---|---|
| `nonews` (bỏ nhóm media) | −0,0077 [−0,0160; +0,0006] | +0,0014 [−0,0040; +0,0071] | +0,0103 [−0,0099; +0,0296] |
| `llm` (+14 cột nội dung) | −0,0016 [−0,0097; +0,0068] | +0,0047 [−0,0027; +0,0114] | −0,0039 [−0,0185; +0,0108] |
| `llm_emb` (+32 PCA bge-m3) | +0,0005 [−0,0093; +0,0104] | +0,0059 [−0,0024; +0,0141] | **−0,0262 [−0,0476; −0,0074]** |
| `fresh` (+4 cột, chọn sau khi xem số) | +0,0001 [−0,0073; +0,0076] | +0,0063 [+0,0007; +0,0121] | −0,0029 [−0,0217; +0,0158] |

- Không biến thể nào thắng cả 3 fold.
- `fresh` ở F2024 là ô dương duy nhất loại 0, nhưng đặc trưng chọn sau khi xem dữ liệu, nên không tính là bằng chứng.
- Phần gain của tin: `llm` 1,65% / 1,87% / 0,54%; `llm_emb` 10,0% / 12,1% / 3,2%. `[KL-file]` Báo cáo ghi "1,7–1,9%" và "10–12%" chỉ cho 2 fold đầu.
- Fval dừng sau 1–20 cây ở mọi biến thể, nên chênh lệch ở fold này phần lớn là nhiễu.

### 7.4. Tin khớp quá khứ, không khớp tương lai `[KL-file: EXP/contemporaneous.csv, univariate.csv]`

IC Spearman theo ngày, train + val:

| Tín hiệu | past5 | day_t | next1 | fut5 (nhãn) |
|---|---|---|---|---|
| Cảm xúc ròng, tin t-4..t | **+0,082** [+0,061; +0,103] | +0,034 | +0,017 | +0,013 [−0,007; +0,033] |
| Cảm xúc ròng, tin phiên t | +0,079 | **+0,082** [+0,056; +0,108] | +0,025 | +0,032 [+0,004; +0,059] |
| Tăng trưởng lợi nhuận trong tin, phiên t | **+0,101** [+0,040; +0,165] | +0,095 | +0,000 | −0,016 [−0,073; +0,043] |
| Tin tiêu cực, phiên t | −0,073 | **−0,080** [−0,106; −0,054] | −0,026 | −0,026 |
| Tin pháp lý, phiên t | **−0,126** [−0,186; −0,066] | −0,077 | −0,051 | −0,062 [−0,121; −0,007] |

Tin giải thích biến động đã xảy ra gấp khoảng 3–6 lần mức dự báo được. Tín hiệu tắt từ phiên t+1. Tương quan cùng thời điểm có thể một phần theo chiều ngược (báo viết tích cực vì giá đã tăng). Bảng này là cơ sở tách hai head.

### 7.5. Tin qua đêm `[KL-file: EXP/overnight.csv]`

7.042 sự kiện (mã, phiên), 10,7% cặp mã-phiên. Chênh lệch tích cực − tiêu cực, điểm %:

| Cửa sổ | Toàn bộ | Mua được |
|---|---|---|
| ref(s) → open(s), gap | **+0,401** [+0,300; +0,512] | n/a |
| open(s) → close(s) | **+0,200** [+0,090; +0,311] | **+0,225** [+0,112; +0,344] |
| open(s) → close(s+4) | +0,424 [+0,058; +0,803] | +0,312 [−0,044; +0,665] |
| close(s) → close(s+5) | +0,207 [−0,171; +0,575] | +0,044 [−0,318; +0,407] |

Nhỏ hơn chi phí một vòng mua-bán (phí 0,15–0,25% mỗi chiều + thuế bán 0,1%), và VN không cho bán khống.

### 7.6. Tin xấu và tin pháp lý `[KL-file: EXP/negative_news.csv, legal_test.json, catalyst_scan.csv]`

Train + val, so với mẫu không tin:

| Nhóm | Mẫu | Excess `adj` (điểm %) | Tỷ lệ DOWN |
|---|---|---|---|
| Tin tiêu cực phiên t | 2.150 (3,3%) | −0,12 [−0,35; +0,10] | +2,03 [−0,52; +4,62] |
| Tin tiêu cực 5 phiên | 8.111 (12,5%) | −0,08 [−0,26; +0,10] | +1,26 [−0,52; +3,15] |
| **Tin pháp lý 5 phiên** | **950 (1,5%)** | **−0,62 [−1,07; −0,13]** | **+7,60 [+3,21; +12,12]** |
| Chỉ tin tích cực | 18.083 (28,0%) | −0,05 [−0,16; +0,06] | +0,22 [−1,07; +1,60] |

Tin pháp lý theo năm (`adj`): 2020 −1,00; 2021 +0,09; 2022 −0,91; 2023 −0,37; 2024 −1,13 [−1,73; −0,51]; 2025 +0,24.

**Kiểm một lần trên test** (`legal_test.py`, 21/10 tối). **Test đã bị xem cho riêng giả thuyết này.** Giả thuyết cố định trong docstring trước khi chạy, script có assert chặn chạy lại, không lựa chọn model nào dùng kết quả này.

| Thước đo | Train + val | Test |
|---|---|---|
| **Chính:** theo vụ, `adj` so với không tin | −0,93 [−1,46; −0,42] | **−1,738 [−2,704; −0,765]** |
| Tỷ lệ vụ âm | 62% | 63,8% |
| Phụ: theo mẫu | −0,62 [−1,07; −0,13] | −0,526 [−1,372; +0,289] |
| Phụ: tỷ lệ DOWN | +7,6 [+3,2; +12,1] | +3,96 [−2,79; +10,63] |

- Test: 13.959 mẫu, 365 mẫu có tin pháp lý, 127 vụ, 25 mã. Quyết định: `confirmed`.
- Hai thước đo phụ cùng dấu nhưng KTC chứa 0.
- Hiệu ứng tập trung ở vài mã: DGC −2,03; PNJ −4,18; NVL −3,23. Có mã ngược chiều: VIC +3,77; GAS +10,45.

**Quét loại tin (khoảng 50 ô, là bằng chứng yếu):** Pháp lý `not_applicable` −1,23 [−1,83; −0,61], âm 6/6 năm; trả nợ / mua lại trái phiếu `not_applicable` −1,20 [−1,94; −0,37], âm 5/6 năm. Kết quả kinh doanh, cổ tức, mở rộng, sở hữu, nhân sự, M&A nằm quanh 0.

### 7.7. Phase 8: công bố chính thức `[KL-file: event_study_hose.csv, placebo_hose.csv, events_summary_hose.csv]`

**Nguồn:** HOSE 23.611 bài, 47 mã (thiếu ITA); danh sách vi phạm 70 dòng thuộc rổ. 468 sự kiện, 391 trong train + val. **Không đọc test.** Mẫu 64.693 (06/02/2020 → 07/07/2025). Tải Vietcap dừng ở 17/48 mã, không dùng.

| Loại | Vụ / mã | Theo vụ [KTC] (điểm %) | Bỏ mã nhiều nhất | Placebo p |
|---|---|---|---|---|
| **`court`** | 19 / 8 | **−2,46 [−3,58; −1,51]** | bỏ NVL: −2,22 [−3,68; −0,93] | **< 0,001** |
| `price_explain` | 9 / 3 | −6,08 [−11,70; +0,22] | bỏ NVL: −2,82 | < 0,001 (chỉ đợt 11/2022) |
| `disclosure` | 85 / 32 | −0,82 [−1,75; +0,09] | bỏ ITA: −0,41 [−1,31; +0,55] | 0,052 |
| `warn_out` | 7 / 4 | −0,75 [−4,82; +2,84] | | 0,322 |
| `warn_remedy` | 22 / 3 | −0,46 [−2,23; +1,41] | bỏ HAG: −1,97 | 0,248 |
| `filing_delay` | 121 / 42 | −0,28 [−0,94; +0,45] | −0,39 | 0,530 |
| `sanction` | 60 / 26 | +0,33 [−0,61; +1,22] | +0,28 | 0,793 |
| `debt_distress` | 13 / 4 | +1,23 [−0,90; +3,59] | +1,42 | 0,835 |

- `warn_in`, `criminal`, `audit_opinion` quá ít để đo.
- `court`: âm 5/5 năm, 17/19 vụ, 89 mẫu (0,14%). Excess 5 phiên trước đó +1,45, nên không phải hiệu ứng đã giảm sẵn.
- Chỉ 18% mẫu `court` đã có tin `legal_penalty`, nên phần lớn là thông tin mới. 16 vụ không có tin pháp lý: −1,96 [−3,18; −0,92].
- `court` gộp cả thắng và thua kiện. DXG 27–28/06/2024 thực chất một bản án tính thành hai vụ.
- 87% `sanction` là phạt thuế, không có tác động.
- Đề xuất ghi trước giả thuyết `court` cho D3. **Trong `runs/FROZEN.md`, `runs/report_test.md` không thấy nhắc `court`**, tức chưa có bằng chứng đã kiểm trên test. Sau 07/2025 chỉ có 6 công bố của 2 mã (v2P8).
- Dùng cho head 2: GT v10 luôn chọn tin pháp lý và công bố `court` (`gt_v10/GT_V10_RISK_PRIORITY.md`).

### 7.8. Phase 9: cờ rủi ro cho head 1 `[KL-file: results.csv, subgroup.csv, coverage.csv, k_choice.csv]`

**Cờ:** `f_risk_legal`, `f_risk_court`, `f_risk_other`, `n_legal_art`, cửa sổ t-4..t. Phủ 1,2–1,5% mẫu fit, 1,8 / 2,3 / 2,4% mẫu eval. **Không đọc test.**

| So sánh | ΔMCC F2023 | ΔMCC F2024 | ΔMCC Fval |
|---|---|---|---|
| B − A (thêm cờ) | −0,0060 [−0,0148; +0,0027] | −0,0019 [−0,0089; +0,0043] | −0,0067 [−0,0192; +0,0054] |
| C − C0 (ràng buộc đơn điệu) | −0,0051 [−0,0136; +0,0029] | +0,0076 [−0,0008; +0,0166] | **−0,0210 [−0,0325; −0,0083]** |
| D − A (phủ p_up × k) | 0 (k = 1) | 0 (k = 1) | +0,0025 [−0,0006; +0,0067] (k = 0,6) |

- **Đối chứng hoán vị:** ở Fval, B và Bp1–3 giống hệt nhau, nên ΔIC −0,037 là nhiễu do thêm cột (`feature_fraction`), không do cờ.
- Phần gain của cờ < 0,1%; `min_data_in_leaf` 200 so với 361–787 mẫu có cờ trong fit.
- Tác động trực tiếp chỉ đáng kể ở F2024: Δp_up −0,46 / Δp_down +0,83 (B); −0,73 / +1,25 (C), điểm %.
- Excess nhóm có cờ so với không cờ đổi dấu: eval −0,32 / −1,46 / +0,23; inner −0,17 / +0,11 / −1,58.
- **Quyết định: không thêm cờ vào head 1 dưới dạng nào.** Giữ dữ kiện rủi ro cho head 2.
- Khoảng 90 KTC đã được đọc; Bp1–3 và tác động trực tiếp thêm sau lần chạy đầu.

### 7.9. Kết luận chung

- Tin **không thêm khả năng dự báo chiều 5 phiên** cho LightGBM ở dạng đếm, nội dung LLM, embedding hay tin trong ngày.
- Tin có cơ sở định lượng cho **head 2**: giải thích biến động vừa xảy ra, IC 0,08–0,10.
- Model cuối MHQc vẫn giữ 18 cột độ phủ tin (số đếm, tỷ lệ, cờ), nhưng **không có** cột nội dung `nl_*` của Phase 7, cờ rủi ro `f_risk_*` / `n_legal_art`, đặc trưng `f_news_*` hay embedding. `[KL-file: New_method_training/Seperate_task/models/MHQc_{final,live}/manifest.json, đã tìm theo tên cột]`
  - `MHQc_final` 79 cột: macro 23, tech 22, media 18, tab 6, trade 6, cal 3, sector 1.
  - `MHQc_live` 65 cột: tech 22, media 18, macro 15, trade 6, cal 3, sector 1.
- **Chưa thử:** model đọc thẳng từng bài (attention trên `news_items`) theo kết luận Phase 7; trần tín hiệu thấp (IC khoảng 0,03 trên 16% mẫu).
- **Đặc trưng số của Phase 7 giữ như cổng, tức còn sổ lệnh / khối ngoại**, chưa phải `no_ob` (`15_tin_tuc_cho_head1.md`). Phép so là tương đối với `base`.

---

## 8. Bảng tổng kết và hạn chế

### 8.1. Pipeline hiện tại

| # | Bước | Đầu ra | Công cụ | Trạng thái số |
|---|---|---|---|---|
| 1 | Crawl 3 nguồn, 48 mã | 78.006 link | httpx, regex URL | `[TL]` |
| 2 | Làm sạch DOM | 61.173 bài | LXML + Trafilatura + Regex | `[KL-data]` |
| 3 | Lọc tất định (2020–2026, ≥ 600 ký tự) | 39.397 | Code | `[KL-data]` |
| 4 | LLM Format B | 28 cột, song ngữ | `gemini-3.8-flash-low` | `[KL-data]` |
| 5 | Lịch phiên, luồng thực thể | `effective_trade_date`, `is_company_subject`… | `vn_trading_calendar.py` | `[KL-code]` |
| 6 | Hardening F2–F8 | 119 cột canonical | Code | `[KL-data]` |
| 7 | Sửa nhãn + trọng tài | `*_fixed`, `*_adj` | Luật + Gemini | `[TL]` số; `[KL-data]` cột |
| 8 | Embedding | 1024 chiều | bge-m3 | `[KL-data]` |
| 9 | Gom cụm online | 32.629 cụm | Cosine 0,787; ≤ 36 giờ | `[KL-file]` |
| 10 | NLI đồng thuận | Cờ chất lượng | bge-m3 + DeBERTa | `[KL-data]` |
| 11 | Xuất dữ liệu | Train-ready 20.904; context 4.070; media 32.444 | Code | `[KL-data]` |
| 12 | Theo mẫu | `news_by_sample`, `feat_news`, 3 tin chọn | GT `v6_news`, `v7_feat_news` | `[KL-data]` |
| 13 | Token | 18 cột media; `news_items` | `token_features_v3` | `[KL-data]` |
| 14 | Dùng | Head 1: 18 cột độ phủ tin. Head 2: fact sheet, tin rủi ro | MHQc, LoRA | `[KL-file]` |

### 8.2. Hạn chế đã biết

**Chất lượng nhãn và đánh giá:**
- Chưa có người thật chấm; mọi đánh giá dùng LLM. Người chấm holdout cùng họ với trọng tài. (R22 mục 6)
- `catalyst_type` vẫn sai khoảng 18% trên holdout. `growth_direction` chênh định nghĩa với người chấm.
- Một người chấm (acc5) đọc nhầm 15 bài, còn 85 bài hợp lệ. Hai tài liệu ghi khác nhau về tập nào (mục 9).
- Bộ 200 bài thiên vị V2.
- #68183 (VIC): số nộp ngân sách 203.750 tỷ trích thành LNST, không bắt được. F4 báo động giả 2 ca.

**Trích xuất:**
- Không có cột kỳ báo cáo; lẫn quý, 6 tháng, 9 tháng, lũy kế. (R22)
- Lẫn số kế hoạch với số thực tế; luật tự động bị bỏ vì precision 30%. (LOG#5)
- Rò rỉ số công ty con / bài khuyến nghị (4/40 bài trong kiểm nhanh).

**Dữ liệu:**
- Phủ mã lệch: VCB, BID, CTG rất ít bài 2020–2022. (`AUD/report_integrity.md`)
- Cột `feat_*` là zero-imputation, bắt buộc dùng kèm mask.
- 49 bài TNCK dính sidebar NVL, 367 tiêu đề dùng chung nhiều mã (`AUD/report_integrity.md`).
- Trùng khoá crawl: mã VND trùng ký hiệu tiền tệ, alias "quân đội" của MBB (`AUD/report_semantic.md`).
- Nhãn `growth_direction` lệch dương: positive gấp 3,26 lần negative trên train-ready V2.1. (`AUD/report_temporal.md`)

**Gom cụm và NLI:** mục 4.5, 3.3.

**Thời gian:** mục 6.4.

**Vận hành:**
- Pipeline hằng ngày vẫn luật V2.2. `[KL-file]`
- Khung mẫu GT dừng 16/09/2026. (R24)
- `label_cluster_*` của 36 giờ cuối có thể chưa đủ. (R24)

**Bằng chứng dự báo:**
- Nhiều phép thử trên cùng train + val.
- Test đã bị xem một lần cho tin pháp lý.
- Phase 8 mẫu nhỏ, tập trung vài mã, phân loại theo tiêu đề bằng regex.

---

## 9. Mâu thuẫn giữa các tài liệu (liệt kê, không tự chọn)

Cột cuối ghi số nào khớp dữ liệu nếu tôi kiểm được.

| Chủ đề | Nguồn A | Nguồn B | Kiểm được? |
|---|---|---|---|
| Phase 1 V2 | v2P1: 3.042 ngoài năm + 19.129 < 600 − 395 chồng = 21.776 | `RV2`: 16.326 trước 2020 + 2 sau 2026 + 5.450 < 600 = 21.776 | A khớp từng số `[KL-data]`; B không tái lập được |
| "61.173 bài" | v2P0: "61.173 bài (2020–2026)" | v2P1, dữ liệu: có 2.976 trước 2020 | Có năm ngoài phạm vi `[KL-data]` |
| Số bài dưới 600 ký tự | v2P1, phần đánh giá: 15.281 bài (95,46% là vỏ PDF) | v2P1, bảng kết quả và dữ liệu: 19.129 bài | 19.129 `[KL-data]`; 15.281 không khớp phép trừ nào và không kiểm được |
| 78.006 → 61.173 | v1P2: thành công 99,4% | `BAO_CAO`: 71.987 cào thành công | Không kiểm được |
| Train-ready V1 | v1P9, `BAO_CAO` mục 5, 8: 27.895 (loại 8.153, 3 vòng) | `BAO_CAO` mục 2, 3: 28.321 (loại 7.727, 2 vòng) | 27.895 `[KL-data]` |
| Số cột V1 | `BAO_CAO`: 78 cột và 55 cột; v1 README: 78, 75 | Dữ liệu | 56 `[KL-data]` |
| Quy mô bài V1 theo thời gian | 39.512 (v1P7); 40.120 (benchmark NLI); 58.128 / 58.132 (v1P8); 59.135 (README); 61.173 (v1P9) | | Là mốc khác nhau của quá trình chạy; bản cuối 61.173 `[KL-data]` |
| Năm 2020–2026 trong V1 / V2 | `AUD/report_v1_vs_v2_gold.md`: V1 57.461; V2 38.727 | Dữ liệu: 58.131; 39.397 | Chênh đúng 670 ở cả hai, bằng số dòng định dạng `T` bị parse NaT (`AUD/report_integrity.md`). Đây là suy luận của tôi |
| Vòng lọc Phase 9 V1 | Bảng v1P9: 2.680, 1.446, 426 | Cộng thành phần: 2.693, 1.447, 443 | Không kiểm được (có thể trùng) |
| Ngưỡng độ dài V1 | v1P9 sơ đồ: ≥ 350 | v1P9 bảng: ≥ 600 | Tối thiểu cuối 600 `[TL]` |
| "Dữ liệu sạch" V1 | v1P8: "100% TP, 0% rác" | v1P9: ngay sau đó tìm ra 5 lỗi hệ thống, loại 8.153 bài | Xem 3.3 |
| Ngày tháng V1 | v1P7: phủ 99,98% | v1P9: còn 2.114 bài trước 2020 | Phủ khác đúng phạm vi |
| Khoá Format B | v1P5: `sac_thai_va_tac_dong`, `chu_y_va_rui_ro` | `BAO_CAO`, `prompt_spec.py`: `sac_thai_chien_luoc`, `kenh_truyen_dan_thi_truong` | `prompt_spec.py` `[KL-code]` |
| Số loại sự kiện | v1P5: 12; `BAO_CAO`: 11; worker guide: 14; `prompt_spec.py`: 9 | Dữ liệu: 15 nhãn fixed, 16 nhóm canonical | `[KL-data]` |
| `relevance_scope` | Tài liệu: 5 giá trị (khác nhau giữa các bản) | Dữ liệu còn `multi_company` 8.825 và lẻ `market_wrap` 63, `macro_industry` 2, `pr_marketing` 1 | `[KL-data]` |
| `target_entity_role` | Tài liệu: 5 giá trị | Dữ liệu thêm 1 dòng `target_company_under_action` | `[KL-data]` |
| Đầu vào LLM có bị cắt không | v2P2, `run_shard_agy.py`: không cắt, bài ≥ 8.000 ký tự đi riêng `[KL-code: format_batch_prompt]` | R22 mục 6.4, mục 7.2: chỉ đọc 4.000 ký tự đầu; `DN/v2/script/prompt_spec.py` có `max_content_chars = 4000` | Runner đọc được không cắt, nhưng tôi không xác nhận được toàn bộ 39.397 bài chạy qua đúng nhánh này |
| Số shard | `PHASE_2_DESIGN.md`: 3 shard, 1 bài / request | v2P2: 4 shard, batch động | Bản thiết kế bị thay |
| Số cột V2 | v2P5: 69; R21: 73 | Dữ liệu | 73 `[KL-data]` |
| Cửa sổ `intraday_atc` | `RV2`, v2P5: từ 08:45:01 | `AUD/report_temporal.md`: từ 14:15 phiên trước | B khớp code `[KL-code]` |
| `00:00:00` | R22 mục 8: đã xử lý | Dữ liệu | Chưa `[KL-data]` |
| Năm tương lai trong tóm tắt | `AUD/report_temporal.md`: 1.579 / 1.305 bài | LOG#0: 37 bài, đều là kỳ vọng | Không kiểm được |
| So gom cụm | `RV2`: 24,98% so với 3,3% | | Khác mẫu số, mục 4.2 |
| Chấm mù 339 bài | v2P6: 339 bài | Ba nhóm cộng 140 + 152 + 60 = 352 | Có thể trùng; báo cáo không nói rõ |
| acc5 đọc nhầm 15 bài | R22 mục 6: tập adj | LOG#9: tập general (trong khi cũng ghi acc5 chấm tập adj) | Không kiểm được |
| KTC tin pháp lý train + val | v2P7: −0,93 [−1,46; −0,42] | `catalyst_scan.csv`: −0,93 [−1,42; −0,42] | Có thể do hai lần bootstrap |
| Head 1 Phase 6 | v2P6: −0,002 / −0,003 / −0,004 | `m1.log`: −0,0023 / −0,0030 / −0,0042 | Khớp sau làm tròn |
| Phase 9 lưu ở đâu | LOG#17: chưa đưa lên minipc | Thư mục phase 9 đã có trên minipc | `[KL-file]` |
| Dữ liệu chính thức | README Data_News: V2.2 là bản dùng hiện tại | GT v8+ dùng V2.3; `Project_proposal.md` bảng Data còn ghi v4_1, phần pipeline ghi v4_4 | V2.3, v4_4 `[KL-file]` |

---

## 10. Chưa đọc được / còn thiếu

**Không còn file, nên chưa kiểm được:**
- File thô 78.006 dòng (`news.parquet`): không tìm thấy trên PC1 và minipc.
- `v2/data/news_base_v2.parquet`, `news_filtered_v2.parquet`, `shards/`, `audit_purged_prefilter.csv`: không còn. Phase 1 V2 được kiểm gián tiếp qua V1 enriched cùng 61.173 dòng.
- `DN/v1/News_process/data/` rỗng.
- `Training_model/results/head1_v2/news_llm_features/`: không có trên PC1 và minipc, nên chưa thấy kết quả `news_feats.py --check`.
- `Training_model/HANDOFF_2026-10-21.md`: không thấy.
- `AGENTS.md` (9 failure modes) và `review.md` của repo News cũ: không có trong `NP/`, `DN/`.
- `v2/docs/IMPORT_PROMPT.md`, thư mục `Data_News/daily/` (mã pipeline hằng ngày): không thấy ở `DN/`.
- `GT/scripts/21_risk_facts.py`: không có trong thư mục đó; chỉ thấy `risk_facts.parquet` ở `New_method_training/Seperate_task/b2/h2_facts/data/work_ext/`.
- `preds/` Phase 7 và `raw/` Phase 8 đã xoá trên máy zafkiel (v2P7, v2P8).
- `model_used` của V1 không còn trong file 56 cột.

**Khác máy:**
- `15_tin_tuc_cho_head1.md` và `exp_news_v4/` chỉ có trên minipc, không có trên PC1.
- `exp_text_v2/` trên minipc chỉ còn 2 file `.py`; log, csv, `preds/` chỉ có trên PC1.

**Chưa đọc hết (đã chọn bỏ, vì không có số pipeline):**
- `NP/.../phase_7_*/audit_samples_after_enrichment.md`, `sample_5_processed_articles.md/.json`: chỉ xem tiêu đề, là mẫu bài.
- `offline_enriched_benchmark_report.md`: đọc 70 dòng đầu. `.json` 128 KB: chưa đọc.
- `confirmed_data_anomalies_consensus.csv`, `flagged_rejection_anomalies.csv`: chỉ xem dòng đầu.
- `ARCHITECTURE_BLUEPRINT_MULTITASK_TRANSFORMER.md`: đọc 60 dòng đầu (thiết kế cũ).
- `AUD/_qa_report_acc3.md`, `_log_fragment_*.md`: chưa đọc (đã gộp vào PROCESS_LOG theo R22).
- `DN/v2/data_v2_2/adjudication/` (log, kết quả theo shard), `eval/*/labels/`, `nli_bgem3_*/items.json`: chưa đọc.
- `v7_feat_news.py`: chỉ đọc phần đầu và danh sách tên đặc trưng.
- `flags.py`, `run.py` Phase 9, `events.py`, `event_study.py` Phase 8, `run.py` Phase 7: chưa đọc code, chỉ đọc kết quả.
- Script crawler và extractor V1: chưa đọc code.

**Chưa chạy lại:** không chạy lại LightGBM, event study, hay chấm nhãn nào. Mọi số trong mục 7 là đối chiếu file kết quả, không phải tái lập.
