# Rà soát `ground_truth_final` + DB `fin_cap` và hướng train FinSTAR

> 19/10/2026. Chỉ đọc DB (`readonly`), không sửa GT, không chạm tập test.
> Nguồn: `PLAN_TRAINING.md`, `PLAN_PC1_T0_T1.md`, `finstar_gt.ground_truth_final`, toàn bộ 6 schema của `fin_cap`, Proposal (chỉ mục 5.2–5.3 kiến trúc/đánh giá), `ground_truth_verify/REVIEW_GROUND_TRUTH.md` (rà soát 18/10, không lặp lại ở đây).
> Script phân tích nằm trong scratchpad của phiên: `a1.py` (hồ sơ dữ liệu), `a2.py` (thí nghiệm LightGBM 3 fold).

## 0. Kết luận ngắn

1. **"Tín hiệu" head 1 hiện có gần như toàn bộ là dự đoán FLAT (biến động), không phải chiều.** T0b đạt MCC 0,112 trên val, nhưng AUC UP-vs-DOWN (trên mẫu không FLAT) chỉ 0,50–0,53, còn AUC FLAT-vs-còn-lại là 0,57–0,65. Tiêu chí "MCC > 0" trong plan đã đạt được bằng một mô hình chỉ đoán biến động, nên nó không chứng minh khả năng dự báo xu hướng.
2. **Val (6 tháng, 114 ngày) là một fold dễ.** Cùng cấu hình T0b: MCC 0,048 (2023), 0,052 (2024), 0,112 (val 2025H1). Chọn checkpoint/λ/μ chỉ trên val sẽ khớp theo một chế độ thị trường.
3. **Dữ liệu cần sửa trước khi train tiếp** (rẻ, không phải dựng lại GT): bỏ đặc trưng *mức tuyệt đối* (giá, khối lượng, DXY, USDVND, Brent, US10Y), sửa mask, thêm định danh mã/ngành cho baseline, đổi cách chọn mô hình sang 3 fold thời gian.
4. **T1 run1** (đang chạy): MCC val tốt nhất 0,072 ở epoch 0,75, thấp hơn T0b; Rank-IC ≤ 0 gần như suốt quá trình; LM loss vẫn giảm trong khi MCC dao động → nên chuyển sang **train 2 pha** ngay ở run 2.

## 1. DB `fin_cap`: kiểm kê

| Schema | Bảng chính (số dòng) | Dùng trong GT final? | Ghi chú |
|---|---|---|---|
| `finstar_gt` | `ground_truth_final` (79.676 × 120), `_v6`, `_v7`, `sbv_policy_rate_events` | **Chuẩn** | v6/v7 là nguồn ghép, không cần đọc riêng |
| `finstar` | `ohlcv_daily` (81.264 × 45), `features_daily` (21 đặc trưng), `features_explain` (12), `macro_daily` (47 cột), `macro_series`, `macro_events`, `labels`, `annual_summary`, `dim_stock` | Một phần: OHLCV vào `ohlcv_window`; `features_*` chỉ dùng để sinh dữ kiện chữ | **33 cột `features_daily` + `features_explain` không có trong vector số** (khối ngoại, sổ lệnh, beta, size, RSI, MACD…) |
| `bctc` | `train_ready_v5` (79.676), `train_ready_meta` (scaler) | v5 là nguồn của nhãn + vector số | **Không có bảng chỉ tiêu BCTC dạng số** (Proposal nhắc `financial_reports_quarterly`, không có trên DB này) |
| `news` | `news_articles` / `news_articles_input` (20.764 × ~100), `news_context` (4.070), `news_media_attention` (32.444), **`news_embeddings` (39.397 × 768)** | Một phần: dữ kiện chữ + 17 cột `media_*` | `news_embeddings` chưa được dùng ở đâu |
| `esg` | `*_v32`: registry 283, `daily_asof_strict/estimated` 76.001, evidence corpus 2.202 | Có: khoảng 35 cột `esg_*` | |
| `public` | `stocks`, `stock_prices_vnstock`, `stock_ohlc` (chỉ từ 2023), `macro_indicators`, `esg_addon`, `esg_metrics_yearly`… | Không | Bản cũ/legacy, không dùng để train |

Vệ sinh DB, cần ghi rõ trong báo cáo:
- `finstar.labels` có **định nghĩa nhãn và split khác GT** (`y_5d`, `y_5d_rel`, train tới 24/12/2024, 76.095 dòng). Chỉ `ground_truth_final` là chuẩn.
- `news_articles` và `news_articles_input` cùng 20.764 dòng (trùng).
- `public.esg_*` là bản cũ của `esg.*_v32`.

## 2. Những gì cần cải thiện trong dữ liệu final

### 2.1 Nhãn và cách đánh giá (quan trọng nhất)

| Phát hiện | Số liệu | Hệ quả |
|---|---|---|
| FLAT (\|excess\| < 1 điểm %) phụ thuộc biến động | Theo quintile `vol20`, tỷ lệ FLAT: train 35,6% → 17,9%; val 48,4% → 22,5% | Dự đoán FLAT ≈ dự đoán biến động thấp. Đây là nguồn MCC của T0b (recall FLAT 0,81) |
| FLAT phụ thuộc mã | Train: NKG 16%, DXG 18% … ACB 39%, MBB 40% (ngân hàng cao) | Định danh mã/ngành là đặc trưng mạnh cho FLAT. T1 thấy "Mã MSN" trong fact sheet, T0b thì không → baseline chưa công bằng |
| Tỷ lệ FLAT trôi theo năm | 2022: 20,2% → 2024: 34,8% → val 32,8% → test 26–28% | Trọng số lớp fit trên train bị lệch ở val/test; khớp với hiện tượng run1 lật recall (UP 0,89 → FLAT 0,87) |
| Nhãn chồng lấn 5 phiên | `corr(excess_t, excess_t−1)` = 0,82; P(nhãn trùng hôm qua) = 0,66 (nếu độc lập: 0,34) | Số mẫu hiệu dụng ≈ n/5. Không được CV ngẫu nhiên (T3a/T4); mọi fold phải có gap 5 phiên |
| Chiều UP/DOWN gần như ngẫu nhiên | AUC chiều 0,49–0,53 trên 2023/2024/val với mọi bộ đặc trưng đã thử | Phải báo riêng phần "chiều" để không thổi phồng kết quả |

**Đề xuất (không đổi GT):** giữ nhãn 3 lớp, vì lời giải thích đã viết theo nhãn này. Đổi **báo cáo head 1** thành 3 phần:
- (a) FLAT vs không FLAT: AUC. Nói rõ đây là dự báo biến động.
- (b) **UP vs DOWN trên mẫu không FLAT**: AUC, MCC. Đây mới là luận điểm "dự báo xu hướng".
- (c) Rank-IC theo ngày của `p_up − p_down` (hoặc `pred_excess`), t-stat hiệu chỉnh chồng lấn (chia √5) hoặc bootstrap khối theo tuần.
- MCC 3 lớp vẫn giữ để so với Proposal.

**Chọn mô hình bằng 3 fold mở rộng** thay vì chỉ val:
- train < 2023 → đánh giá 2023;
- train < 2024 → đánh giá 2024;
- train đủ → đánh giá val 2025H1.

Mỗi fold bỏ 5 phiên đầu. Test vẫn chạy một lần duy nhất, báo theo quý.

### 2.2 Đầu vào số

| Vấn đề | Bằng chứng | Sửa |
|---|---|---|
| `tabular_feature_vector` **không có chỉ tiêu BCTC nào** | Theo `bctc.train_ready_meta`, 8 chiều = `close, daily_return, volume, news_max_deal_value, news_max_shares_volume, news_yoy_growth_pct, news_dividend_pct, news_7d_count` | Proposal ghi "BCTC 8 chỉ tiêu" trong tabular head. Cần ghi rõ: BCTC chỉ vào mô hình qua dữ kiện chữ, cùng `bctc_age_days`, `bctc_npat_yoy_pct` |
| Đặc trưng **mức tuyệt đối**, không dừng | `tab_0` = log giá đóng cửa, `tab_2` = log khối lượng; macro có mức `brent, dxy, us10y, usdvnd`. Trung bình train → test: close 0 → 0,61; volume 0 → 0,43; usdvnd 0,22 → **2,23** | Bỏ, hoặc đổi sang thay đổi / z-score cuốn chiếu. Thí nghiệm 2.4: bỏ 6 cột này tăng MCC trung bình 3 fold từ 0,071 lên 0,081, tốt hơn ở cả 2023 và 2024 |
| Macro là đặc trưng **theo ngày** | 1.661 vector duy nhất = 1.661 ngày | Nhãn là excess so với trung vị 48 mã, nên macro chỉ giúp đoán tỷ lệ FLAT của ngày (chế độ thị trường), dễ học thuộc theo thời gian. Giữ cho T1, nhưng ablation "bỏ macro" là bắt buộc |
| `tabular_mask_vector` không mang thông tin | 7/8 chiều mask = 1 ở 100% dòng; chiều còn lại = 1 ở 99,94%. Trong khi đó `news_yoy` = 0 ở 77% dòng, `news_div` = 0 ở 94% | Số 0 là điền khuyết âm thầm. Dựng lại mask thật, ví dụ `news_7d_count == 0` → mask nhóm tin = 0 |
| Mask ESG ngược cực tính | `esg_mask_* = 1` nghĩa là **thiếu** (theo `esg_dataset_manifest_v32`), còn `tabular_mask = 1` nghĩa là **có**. 84% dòng có `esg_mask = 1` | Thống nhất một quy ước trong `data.py` trước khi đưa ESG vào soft token |
| Đuôi rất dày | `bctc_npat_yoy_pct`: p1 −95%, p99 1.041%, max 4.799% | Dùng signed-log `sign(x)·log1p(|x|)` nếu đưa vào |
| Độ phủ trôi theo thời gian | Train → test: có báo cáo ESG 71,7% → 100%; có giá trị ESG 53% → 76%; có tin trong 5 phiên 47,5% → 61,9%; `media_has_row` 20,6% → 33,6%; BCTC cũ > 120 ngày 6,7% → 15,4% | "Có tin / có ESG" trở thành đại diện cho năm. Ghi vào hạn chế; ablation BCTC báo riêng nhóm có BCTC mới |
| Dữ liệu có sẵn nhưng chưa dùng | `features_daily` + `features_explain` (33 cột), `news_embeddings` 768 chiều | Là ứng viên, xem 2.4 |

### 2.3 Head 2 (bổ sung cho mục 7 của `REVIEW_GROUND_TRUTH.md`)

- **3 mẫu có tiêu đề kép lọt kiểm duyệt** (`audit_ok = True`, `head2_mask = True`): `GMD_20221013`, `MSN_20240620`, `SHB_20201027`. Ví dụ dòng đầu là "[DỰ BÁO 5 PHIÊN: GIẢM GIÁ / ĐI NGANG / TĂNG GIÁ]", sau đó mới tới tiêu đề đúng. Cách xử lý: tắt `head2_mask` ở 3 dòng này trong loader, và sửa C1 để kiểm tiêu đề ở **dòng đầu**.
- `kich_ban`: mỗi nhãn đúng 1 chuỗi (đạt test của plan).
- `nguoc_kich_ban` theo nhãn: 0% ở FLAT (do cách dựng), 59,9% ở DOWN, 25,4% ở UP. Vì vậy:
  - báo cáo nhóm `nguoc` **riêng theo từng nhãn**;
  - thước đo "tiêu đề khớp nhãn dự báo" phải tính riêng cho FLAT.
- Fact sheet chỉ chứa 6 trong khoảng 29 dữ kiện (`facts_all_json` trung bình 28,8). Bộ chọn không dùng nhãn, nên có thể đưa thêm dữ kiện vào **phần trước DECISION cho head 1** nếu còn ngân sách token (p99 hiện 884/1.024). Không đổi đích head 2.
- Lời giải thích vẫn là "lý lẽ theo nhãn" (đã ghi trong review 18/10). Không dùng nó làm bằng chứng cho dự báo.

### 2.4 Thí nghiệm nhóm đặc trưng (LightGBM, cấu hình T0b, 3 fold, không chạm test)

| Bộ | Số cột | MCC 3 lớp (2023 / 2024 / val) | TB MCC | TB AUC FLAT | TB AUC chiều | TB MCC chiều | TB Rank-IC |
|---|---:|---|---:|---:|---:|---:|---:|
| E0 = T0b hiện tại | 43 | 0,048 / 0,052 / 0,112 | 0,071 | 0,596 | 0,508 | 0,012 | 0,019 |
| E1 = E0 bỏ 6 cột mức | 37 | 0,075 / 0,068 / 0,101 | 0,081 | 0,599 | 0,515 | 0,013 | 0,028 |
| E2 = E0 + `features_daily/explain` | 76 | 0,056 / 0,069 / 0,127 | 0,084 | 0,608 | 0,526 | 0,033 | 0,042 |
| E3 = E2 + media + ESG + BCTC | 128 | 0,045 / 0,061 / 0,125 | 0,077 | 0,608 | 0,517 | 0,020 | 0,022 |
| **E4 = E3 bỏ mức + bỏ macro** | 114 | 0,080 / 0,066 / 0,118 | **0,088** | 0,607 | **0,531** | **0,044** | **0,045** |

Đọc kết quả:
- Mọi bộ đều có AUC chiều ≈ 0,5 ở 2023/2024; chỉ val 2025H1 lên 0,56–0,57. Phần cải thiện về chiều **chưa ổn định** qua các fold.
- Bỏ đặc trưng mức và macro (E4) cho kết quả trung bình tốt nhất và ít phụ thuộc fold nhất → đây là hướng sửa dữ liệu đúng.
- Media + ESG + BCTC dạng số (E3) không giúp thêm so với E2 → giữ cho ablation CH2, không kỳ vọng tăng điểm.
- Mỗi bộ chỉ chạy 1 seed, chưa có khoảng tin cậy. Bảng này dùng để chọn hướng, không phải kết quả để báo cáo.

### 2.5 Cần nhóm xác nhận (câu hỏi, chưa phải kết luận)

- `raw_foreign_*` và `features_daily.fnet5/obi5` là số liệu **cuối phiên t**, còn `prediction_at` là 14:45. Dữ liệu khối ngoại / sổ lệnh của cả ngày có thật sự có lúc 14:45 không? Nếu không, phải lùi 1 phiên trước khi đưa vào mô hình.
- 4.241 dòng train không có BCTC (`bctc_filing_id` null, chủ yếu năm 2020). Có loại các dòng này khỏi ablation BCTC không?

## 3. Đối chiếu Proposal (kiến trúc) với plan hiện tại

| Proposal 5.2–5.3 | Plan / code hiện tại | Khoảng trống |
|---|---|---|
| Nhị phân P(UP), BCE, MCC | 3 lớp + Huber cho `excess_return_5d` | Hợp lý; cần một đoạn giải thích việc chuyển đổi trong luận văn |
| Qwen2.5-1.5B-**Instruct**, QLoRA 4-bit | `unsloth/Qwen2.5-1.5B` **base**, LoRA bf16 | Ghi rõ lý do (base cho LM loss sạch hơn, bf16 vừa VRAM) |
| 6 patch OHLCV + token BCTC/macro/ESG/news (tên + giá trị + tuổi + mask) | 6 patch + 1 token tabular (8) + 1 token macro (12) | **Thiếu ESG Tier-2, news scalar, tuổi dữ liệu**; mask tabular không mang thông tin |
| Văn bản MD&A, BCTN, tóm tắt tin có nguồn | Fact sheet 6 dữ kiện có `source_span` | Hợp lý (đã đo: số liệu bám đầu vào 99,65%) |
| DECISION ở cuối prefix; giải trình sinh sau nhãn dự báo | Giống | — |
| Bộ kiểm chứng sau sinh + **từ chối, có đo độ phủ** | Chỉ có chấm C1–C7 (`eval_head2.py` chưa viết) | **Thiếu cơ chế từ chối và thước đo độ phủ.** Làm bản đơn giản: chặn khi số không bám fact sheet hoặc tiêu đề lệch nhãn dự báo |
| Baseline: lớp đa số/động lượng, Logistic, XGBoost, LSTM, **PatchTST**, mã hoá văn bản + XGBoost | T0a/b/c, T3a (LSTM/GRU/TCN), T4 | Thiếu **động lượng** và **PatchTST** |
| CH1: giá gốc / giá điều chỉnh / lợi suất | Chưa có hướng nào | Hiện chỉ có một biểu diễn. Dựng thêm từ `finstar.ohlcv_daily` (`close`, `adj_close_pit`, `log_return`) cho T3a (rẻ) |
| CH2: giá trị tăng thêm của BCTC/BCTN/tin | Ablation bỏ chữ / bỏ số / bỏ từng lens | Cần ablation **theo modality** (bctc, news, esg…), không chỉ theo lens |
| CH3: đa nhiệm vs đơn nhiệm / pipeline rời | T1 vs T3 | Cần thêm T1 với **μ = 0** (đơn nhiệm, cùng kiến trúc) |
| 8 GB VRAM, p95 < 500 ms | T1 dùng 5,2 GB khi train | Đạt dễ; đo độ trễ của phần head 1 (chỉ prefix tới DECISION) |
| Đánh giá cuốn chiếu + CI theo thời gian | 1 val + bootstrap theo ngày | Đổi sang 3 fold như mục 2.1 |

## 4. Hướng train đề xuất

### 4.1 Việc dùng chung (làm trước, khoảng 1 ngày)

1. `data.py`:
   - bỏ `tab_0`, `tab_2`, `macro_0/3/5/7` (hoặc đổi sang dạng thay đổi);
   - dựng mask tin thật; thống nhất cực tính mask ESG;
   - tắt `head2_mask` ở 3 mẫu tiêu đề kép.
2. `metrics.py`: thêm AUC FLAT, AUC/MCC chiều trên mẫu không FLAT, Rank-IC với t hiệu chỉnh chồng lấn; bootstrap khối theo tuần.
3. Hàm `folds()` cho 3 fold mở rộng có gap 5 phiên. Mọi baseline rẻ chạy trên cả 3 fold.

### 4.2 Baseline (CPU / 3050, vài phút mỗi cái)

| Mã | Mô hình | Mục đích |
|---|---|---|
| B0 (T0a) | Tỷ lệ lớp | Sàn |
| B1 | **Động lượng**: dấu của `ret_20`, hoặc hạng chéo theo ngày | Baseline Proposal yêu cầu |
| B2 | **Chỉ biến động**: LightGBM trên vol/range + mã | Chứng minh phần MCC đến từ FLAT. T1 phải hơn B2 ở phần **chiều** |
| B3 | **T0b-fair**: bộ E4 + one-hot mã/ngành (hoặc `beta60`, `size`) | **Ngưỡng chính** T1 phải vượt |
| B4 (T0c) | Logistic trên chiều của 6 dữ kiện | Chữ ở dạng thô |
| B5 (T3a) | GRU/LSTM + **PatchTST** trên OHLCV; thêm 3 biểu diễn giá (CH1) | Đúng Proposal + trả lời CH1, rẻ |
| B6 (T4 bản rẻ) | Embedding bge-m3 của fact sheet + `news_embeddings` (trung bình các bài trong 5 phiên) → LightGBM cùng đặc trưng B3 | Trả lời CH2 cho chữ mà không cần LLM |

### 4.3 Mô hình chính T1 (PC1)

Run1 cho thấy: MCC val dao động 0,014–0,072, recall lật giữa UP và FLAT, Rank-IC ≤ 0, LM loss vẫn giảm → mục tiêu LM đang chi phối LoRA chung. Đề xuất cho run 2:

| Thay đổi | Lý do |
|---|---|
| **Pha A: chỉ head 1** (μ = 0), chuỗi chỉ tới DECISION (khoảng 500 token, nhanh gấp khoảng 2 lần), 1 epoch, LR LoRA 5e-5 đến 1e-4 | Run1 đạt đỉnh ở epoch 0,75 rồi giảm; prefix ngắn thì rẻ. Đây cũng là điểm "đơn nhiệm" cho CH3 |
| Thêm 1 soft token **đặc trưng kỹ thuật đã tính sẵn** (khoảng 15 đặc trưng OHLCV của T0b, tùy chọn thêm 33 cột `features_daily/explain`) | T1 hiện phải tự học range/vol từ patch thô, trong khi đó chính là nhóm đặc trưng mạnh nhất của T0b |
| Bỏ đặc trưng mức trong token tabular/macro (như 4.1) | Giảm học thuộc theo thời kỳ |
| Hiệu chỉnh prior (logit adjustment theo tỷ lệ lớp), thay vì chỉ dùng trọng số lớp | Tỷ lệ FLAT trôi 20–35% giữa các năm |
| Chọn checkpoint theo **MCC chiều + Rank-IC**, kiểm thêm trên fold 2024 (chạy prefix nhanh) | Tránh chọn theo chế độ của riêng val |
| **Pha B: head 2**: LoRA adapter riêng (hoặc train tiếp với head 1 đóng băng), μ = 1, trọng số nhóm `nguoc` 0,5 | Head 1 không bị LM kéo lệch. So với run1 (train chung) để trả lời CH3 |
| Tùy chọn: đưa xác suất của B3 vào làm 1 soft token (stacking) | Nếu chiều vẫn ≈ 0,5 thì T1 = "dự báo tốt nhất có thể + giải thích bám nguồn". Cách trình bày này trung thực và bảo vệ được |

Ablation bắt buộc cho bản T1 tốt nhất: bỏ soft token số; bỏ fact sheet; bỏ macro; bỏ từng **modality** trong fact sheet (bctc, news, esg, market…).

### 4.4 Các hướng còn lại (giữ plan, chỉnh ưu tiên)

- **T2 (Qwen3.5-9B, PC2):** vai trò chính là **mức trần chất lượng head 2**; không kỳ vọng thắng ở head 1. Có thể chỉ SFT lời giải thích trên khoảng 10k mẫu, kể cả ở bản 4 tuần.
- **T3b (Qwen2.5-1.5B chỉ chữ, laptop):** model giải thích dùng chung cho pipeline rời (CH3).
- **T4:** làm bản rẻ B6 trước. Chỉ fine-tune PhoBERT nếu B6 cho thấy chữ giúp được phần **chiều** trên ít nhất 2/3 fold.

### 4.5 Tiêu chí thành công (thay mục 7 của plan)

- **Head 1:** T1 hơn B3 (T0b-fair) theo bootstrap cặp ở **MCC chiều hoặc Rank-IC** trên test, khoảng tin cậy không chứa 0. Nếu chỉ hơn ở AUC FLAT thì kết luận là "dự báo biến động", không phải "dự báo xu hướng".
- **Head 2:** như plan (C1–C7, số liệu bám đầu vào, ROUGE-L, bge-m3, đọc mù 100 mẫu), cộng thêm tỷ lệ từ chối và độ phủ của bộ kiểm chứng.
- **CH1/CH2/CH3:** mỗi câu hỏi có ít nhất một bảng so sánh trên 3 fold và trên test.

## 5. Cập nhật 19/10 sau kết quả T1 run1 (chỉ val, test chưa chạm)

### 5.1 Tách MCC thành phần FLAT và phần chiều

Tính từ `runs/preds_t0b.parquet`, `runs/preds_t1_run1.parquet` (val: 5.358 mẫu, 114 ngày).

| | MCC 3 lớp | AUC FLAT/còn lại | AUC UP/DOWN (mẫu không FLAT) | MCC UP/DOWN | Rank-IC (t chỉnh √5) | Spearman(p_flat, −range_20) |
|---|---|---|---|---|---|---|
| Luật 1 đặc trưng: range_20 < phân vị 60% (train) → FLAT, còn lại → UP | **0,097** (đính chính 19/10: bản đầu ghi 0,075 do lỗi closure trong script tính tay; số đúng từ `t0_folds.py`) | 0,556 (luật) / 0,625 (riêng −range_20) | 0,515 | +0,037 | — | 0,66 |
| T0b | 0,112 | 0,634 | 0,525 | +0,030 | +0,064 (1,2) | **0,88** |
| T1 run1 | 0,073 | 0,606 | **0,489** | −0,032 | −0,023 (−0,6) | 0,52 |
| Trung bình T0b + T1 | 0,089 | | | | | |

Bootstrap theo khối 5 ngày (vì nhãn 5 phiên chồng nhau), 1.000 lần:
- ΔMCC (T1 − T0b): [−0,082; −0,004]. Khoảng vẫn không chứa 0, nhưng sát.
- Rank-IC T0b: [−0,020; +0,151]. **Chứa 0.**
- AUC UP/DOWN T0b: [0,484; 0,575]. **Chứa 0,5.**

Kết luận:
- T0b gần như là "mô hình biến động": p_flat tương quan 0,88 với −range_20.
- T1 run1 (0,073) **thua** một luật 1 đặc trưng (0,097) và chưa học được biến động (tương quan chỉ 0,52).
- **Chưa model nào có tín hiệu chiều hoặc xếp hạng đứng vững** khi tính đúng việc nhãn chồng nhau. Con số t = 2,67 trong report hiện tại là quá lạc quan.

### 5.2 Giữ / đổi so với mục 4

| Mục | Quyết định | Lý do |
|---|---|---|
| Train 2 pha, 3 fold, metric tách 3 phần, B3 T0b-fair | **Giữ** | Số ở 5.1 càng ủng hộ |
| Cổng run2a "CE < 1,05 và MCC val ≥ 0,09" | **Đổi** | Học riêng biến động là đủ qua cổng. Thêm: MCC ≥ 0,09 **và** spearman(p_flat, −range_20) ≥ 0,7; hướng: AUC UP/DOWN có CI khối 5 ngày không chứa 0,5 thì mới được gọi là "dự báo chiều" |
| run2c chỉ chạy khi run2a trượt | **Đổi: chạy cả hai liền nhau** | Bằng chứng nghiêng về biểu diễn đầu vào hơn là LM lấn át: CE train ~1,06 suốt 2 epoch; patch giá thô dao động ±0,15–0,4 trong khi biên độ ngày ~0,02–0,03. run2a và run2c trả lời 2 câu hỏi khác nhau, và cặp này chính là bảng CH1 (patch thô vs đặc trưng tính sẵn) |
| run2c: ghép 43 đặc trưng | **Sửa nhẹ** | Dùng 15 đặc trưng OHLCV và các tỷ lệ, bỏ các giá trị mức (tab_0, tab_2, macro mức) như E1/E4 |
| Stacking T0b + T1 | **Bỏ** | Trung bình chỉ đạt 0,089 < T0b; tương quan pred_excess 0,047, cả hai đều không có tín hiệu chiều |
| Chỉnh λ cho Rank-IC | **Hạ ưu tiên** | Tín hiệu chiều ≈ 0 ở mọi model, chỉnh λ không tạo ra tín hiệu |
| `eval_head2.py` | **Nâng lên ưu tiên số 1, chạy CPU song song với GPU** | Head 2 run1: title_ok 0,98 (200 mẫu), độ dài 193 vs 200 từ, nội dung dùng dữ kiện trong fact sheet. Đây là phần kết quả luận văn dựa vào được |
| T2 9B | Chỉ đo trần chất lượng head 2 | |
| T4 PhoBERT fine-tune | Chỉ làm nếu embedding → LightGBM cho AUC UP/DOWN có CI không chứa 0,5 | |
| `report.py` | Thêm bootstrap theo khối 5 ngày, cột luật biến động, 3 cột tách MCC | |

### 5.3 Cách viết kết quả head 1 trong luận văn (đề xuất)

"Dự báo chiều 5 phiên trên VN mid/large cap: không model nào (LightGBM, Qwen + LoRA) vượt ngẫu nhiên có ý nghĩa sau khi tính chồng nhãn. Phần MCC dương đến từ dự báo biến động (FLAT), có thể dùng làm tín hiệu 'không giao dịch'." Đây là kết quả âm nhưng trung thực. Nó đi kèm head 2 sinh giải thích có kiểm chứng.
