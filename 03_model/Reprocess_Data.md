# Plan: Xử lý lại dữ liệu FinSTAR trước khi train lại (data v2)

> Lập 19/10/2026. **Trạng thái: CHỜ DUYỆT**, chưa viết code.
> Nguồn: `process_phases/08_db_fin_cap_4_module.md` (F2), `07_goi_du_lieu_moi_v1.md` (F1), `04_baseline_3_fold_va_embedding.md` (B2/B3), `REVIEW_GT_FINAL_AND_TRAINING.md` §2.
> **Độ phức tạp:** Trung bình–lớn. Khoảng 3–4 ngày CPU, làm song song khi GPU chạy A5.

## 1. Tóm tắt

- **Vì sao:** mọi model hiện chỉ đoán được biến động (FLAT). Không model nào có tín hiệu chiều đứng vững trên val. Một phần nguyên nhân nằm ở dữ liệu đầu vào cho head 1:
  - đặc trưng mức tuyệt đối không dừng;
  - mask không mang thông tin;
  - ESG phủ lệch giữa train và val;
  - đặc trưng chưa được chuẩn hoá theo mặt cắt ngày, trong khi nhãn lại là excess so với trung vị 48 mã.
- **Làm gì:** dựng **bộ đặc trưng v2** từ GT + DB `fin_cap` (chỉ đọc), khoá theo `sample_id`, chia rõ phần cho head 1 (dự báo) và phần cho head 2 (giải thích). Kèm một file xác suất **out-of-fold** của LightGBM để T1 dùng theo kiểu stacking.
- **Không làm:**
  - không sửa nhãn, `explanation_vi`, `kich_ban`;
  - không ghi vào DB;
  - không fit bất cứ thứ gì trên test;
  - không dựng T1+.

## 2. Yêu cầu (diễn đạt lại)

1. **Head 1 chỉ nhận đầu vào có tín hiệu đã đo được** (module thị trường), xử lý đúng chuẩn: tương đối, dừng, chuẩn hoá theo ngày, mask thật, không rò.
2. **Head 2 nhận dữ kiện chữ sạch** từ tin tức, BCTC, ESG. Mỗi dữ kiện có nguồn và độ tin cậy thời điểm.
3. **Mọi bước có kiểm chứng tự động:**
   - kiểm PIT;
   - quét rò rỉ đơn biến;
   - LightGBM 3 fold so cặp với `t0b_fair` (bootstrap khối 5 ngày).
4. **Kết quả là một gói có version:** `data_v2/` gồm parquet, `spec.json` và manifest sha256. T0, T1 và các script đánh giá đọc được qua `finstar_train/data.py`.

## 3. Nguyên tắc chung (áp cho mọi phase)

| # | Nguyên tắc | Lý do |
|---|---|---|
| N1 | Quy ước thời điểm: **biết dữ liệu hết phiên t, vào lệnh tại giá đóng cửa t**. Nhãn tính `adj_close[t+5]/adj_close[t] − 1` (đã kiểm: khớp 90%, chỉ 6 dòng lệch > 2 điểm %) | Thống nhất với GT; ghi vào luận văn như một giả định |
| N2 | Mọi scaler, ngưỡng winsorize và PCA **fit trên phần train của fold đó**, không dùng val/test | Tránh rò phân phối |
| N3 | Mask: **1 = có dữ liệu, 0 = thiếu**, ở mọi nhóm | Hiện ESG đang ngược cực (1 = thiếu) |
| N4 | Đánh giá theo 3 fold (2023, 2024, val), cách 5 phiên. Luật nhận một nhóm: ΔAUC chiều hoặc ΔMCC có CI > 0 trên ≥ 2/3 fold | Giống F1 |
| N5 | Không đọc nhãn hay explanation của split test ở bất kỳ bước nào | Quy tắc D3 |
| N6 | DB chỉ đọc (`set_session(readonly=True)`), không in `.env` | Quy tắc dự án |
| N7 | **T1 và baseline dùng cùng đầu vào số.** Mỗi bảng so sánh phải ghép đúng cặp: T1 với T0b (cùng có giá trị mức), T1-fair với t0b_fair (cùng bỏ mức + mã cổ phiếu) | Đã kiểm code (19/10): T1 hiện nhận `tab_0` (log giá), `tab_2` (log khối lượng), `macro_0/3/5/7` (Brent, DXY, US10Y, USDVND); mã cổ phiếu chỉ có trong chữ của fact sheet. t0b_fair bỏ 6 cột này và có mã dạng categorical |

## 4. Pattern dùng lại

| Loại | Nguồn | Pattern |
|---|---|---|
| Đọc dữ liệu | `finstar_train/data.py:37` `load()`, `:48` `array()` | Đọc parquet GT theo cột và split, giải mã mảng |
| Lọc head 2 | `finstar_train/data.py:24` `BAD_HEAD2` | Tắt `head2_mask` cho 3 dòng tiêu đề kép |
| Đặc trưng | `finstar_train/features.py:26` `numeric_features(df)` | Hàm thuần nhận df, trả DataFrame |
| Ghép gói phụ theo sample_id | `t0_token_scan.py:22` `load_tokens(sample_ids)` | `set_index("sample_id").loc[ids]` + cột `mk_*` |
| Kết nối DB | `t0_news_emb.py:24` `connect()` | Đọc `.env`, `readonly=True` (chạy bằng `C:\ProgramData\anaconda3\python.exe`, vì env finstar không có psycopg2) |
| Đánh giá nhóm | `t0_folds.py` `token_sets()`, `gbm()`, so cặp `metrics.bootstrap(d, other=bd)` | `--tag`, `--models fair+<nhóm>` |
| Test | `tests/test_data.py` (pytest, fixture `df` trong `conftest.py`) | Assert hình dạng, split, ánh xạ nhãn |

## 5. File cần tạo hoặc sửa

| File | Hành động | Lý do |
|---|---|---|
| `prep_v2/extract_db.py` | Tạo | Kéo bảng thô từ `fin_cap` ra parquet cục bộ (một lần, chỉ đọc) |
| `prep_v2/market.py` | Tạo | Đặc trưng thị trường v2 (phase 1) |
| `prep_v2/text_facts.py` | Tạo | Kiểm và gắn cờ dữ kiện tin, BCTC, ESG cho head 2 (phase 2–4) |
| `prep_v2/oof_t0.py` | Tạo | Xác suất OOF của LightGBM cho stacking (phase 6) |
| `prep_v2/build.py` | Tạo | Ghép các phần, viết `data_v2/` + `spec.json` + manifest |
| `finstar_train/data.py` | Sửa | Thêm `load_v2(sample_ids, groups)` theo mẫu `load_tokens` |
| `t0_folds.py` | Sửa | Thêm model `v2`, `v2+<nhóm>` để chấm gói |
| `t0_token_scan.py` | Sửa nhẹ | Cho quét được `data_v2` (tham số đường dẫn) |
| `tests/test_data_v2.py` | Tạo | Test PIT, mask, không dùng test khi fit, hình dạng |
| `task_board.md`, `process_phases/09_*.md` | Cập nhật | Theo quy tắc ghi chép |

## 6. Các phase

### Phase 0: Khoá hợp đồng dữ liệu (0,5 ngày)

**Task 0.1. Trích bảng thô ra parquet cục bộ** (`prep_v2/extract_db.py`)
- **Action:** đọc `finstar.ohlcv_daily`, `features_daily`, `features_explain`, `macro_daily`, `news.news_articles` (bỏ cột `content` cho nhẹ), `news_media_attention`, `esg.esg_daily_asof_strict_v32`, `esg_report_registry_v32`, `esg_evidence_corpus_v32`. Ghi `data_v2/raw/*.parquet` kèm `extract_manifest.json` (thời điểm, số dòng, sha).
- **Mirror:** `connect()` trong `t0_news_emb.py`.
- **Validate:** số dòng khớp với kiểm kê F2 (ví dụ ohlcv 81.312, news 20.764).

**Task 0.2. Spec + quy ước**
- **Action:** viết `data_v2/spec.json`: tên nhóm, cột, kiểu, mask, nhóm dành cho head 1 hay head 2, nguồn bảng, quy ước PIT (N1), cực tính mask (N3).
- **Validate:** test đọc spec và khớp cột parquet.

### Phase 1: Module thị trường cho head 1 (1,5 ngày, quan trọng nhất)

**Task 1.1. Bỏ đặc trưng mức tuyệt đối**
- **Action:**
  - bỏ `tab_0` (log close), `tab_2` (log volume), và các mức macro `brent, dxy, us10y, usdvnd`, `*_level`, `e5ron92_price`, `do005s_price`, `policy_rate_refi` (dạng mức);
  - thay bằng thay đổi tương đối (ret 5/20, z-score cuốn chiếu 252 phiên theo mã).
- **Bằng chứng:** REVIEW §2.4, bộ E1 cho MCC TB 3 fold 0,071 → 0,081; usdvnd trôi train → test 0,22 → 2,23.
- **Validate:** quét trôi phân phối: |mean train − mean val| / std train < 0,5 cho mọi cột còn giữ.
- **Áp cho cả T1 (N7):** T1 đọc cùng bộ v2 này, không đọc thẳng `tabular_feature_vector`/`macro_tabular`. Cách rẻ để có số ngay, trước khi xong data v2: cờ `--drop-level` trong `train_t1.py` đặt 6 chiều mức bằng 0 kèm mask = 0, cộng token mã cổ phiếu; chạy 1 run (~2 h) để có cặp T1-fair với t0b_fair.

**Task 1.2. Kiểm giá điều chỉnh trong đặc trưng**
- **Action:** kiểm `ohlcv_window` và `features_daily.ret5` dùng `close` hay `adj_close_pit` (ret5 khớp logret của close thô ở mức 0,89). Tính lại các đặc trưng giá từ `adj_close_pit` để ngày GDKHQ (chia cổ tức, thưởng cổ phiếu) không thành cú "sập giá" giả.
- **Validate:** đếm số ngày |ret1 thô − ret1 điều chỉnh| > 3 điểm % trước và sau khi sửa. Sau khi sửa phải bằng 0 trong đặc trưng.

**Task 1.3. Chuẩn hoá theo mặt cắt ngày (cross-sectional)**
- **Action:** với mỗi đặc trưng giá, sổ lệnh và khối ngoại, thêm phiên bản **rank theo ngày** trên 48 mã (0–1, giữa = 0,5). Nhãn là excess so với trung vị 48 mã, nên đặc trưng tương đối trong ngày khớp đúng với cái cần đoán.
- **Validate:** LightGBM `v2_cs` so cặp với `t0b_fair`, theo luật N4.

**Task 1.4. Sổ lệnh và khối ngoại (tech_ob, foreign): hai phiên bản**
- **Action:**
  - (a) bản gốc, cửa sổ kết thúc ở phiên t (đã kiểm: tương quan 1,000);
  - (b) bản **lùi 1 phiên** (kết thúc ở t−1), không phụ thuộc Q1.
  - Chấm cả hai. Nếu (b) giữ được ≥ 2/3 fold thì dùng (b) làm mặc định, và Q1 không còn chặn.
- **Validate:** ΔAUC chiều (a) so với (b) trên 3 fold; ghi vào board.

**Task 1.5. Định danh mã và ngành**
- **Action:** thêm `ticker_id` (48) và `sector_id` (7) dạng categorical cho LightGBM, embedding cho T1.
- **Bằng chứng:** t0_fair có tín hiệu chiều ở 2023/2024 nhờ mã cổ phiếu + bỏ mức.

**Task 1.6. Macro thu gọn**
- **Action:**
  - chỉ giữ lợi suất và độ biến động (`vni_ret5/20`, `vni_vol20`, `vni_dd252`, `fx_ret5/20`, `usd_ret5/20`, `brent_ret5/20`, `spx_ret1/5`) cùng `*_age_days` và mask;
  - đánh dấu là nhóm **theo ngày**;
  - bắt buộc có ablation "bỏ macro".
- **Validate:** v2 với và không có macro, theo luật N4.

**Task 1.7. Mask thật + xử lý đuôi**
- **Action:**
  - mask = 0 khi `flag_no_trade`, sổ lệnh null, khối ngoại null, hoặc không có tin trong cửa sổ (thay cho mask hiện tại toàn 1);
  - đuôi dày: `sign(x)·log1p(|x|)` rồi winsorize p1/p99 theo train của fold.
- **Validate:** test: chỗ mask = 0 thì giá trị = 0; không còn NaN hoặc inf.

**Task 1.8. Gate phase 1**
- **Action:**
  - chạy `t0_folds.py --tag v2 --models t0b_fair v2 v2_cs v2_noMacro v2+tech_ob_t v2+tech_ob_lag`;
  - chạy lại quét rò rỉ (`t0_token_scan.py`) trên v2.
- **Đạt khi:** v2 không thua `t0b_fair` ở fold nào (ΔMCC có CI chứa hoặc > 0), và quét rò rỉ không có cột |IC| > 0,08 ở val.

### Phase 2: Module tin tức (0,5 ngày, chủ yếu cho head 2)

**Task 2.1. Lọc chất lượng dữ kiện tin trong fact sheet**
- **Action:** với `news_selected_article_ids` của từng mẫu, gắn cờ các bài có `is_quality_approved = false`, `is_dom_contaminated`, `is_multi_ticker_digest` (mà mã không phải chủ thể), `feat_sanity_flags` khác rỗng. Đếm số mẫu bị ảnh hưởng.
- **Quyết định:** nếu > 2% mẫu head 2 dùng bài bị cờ thì đề xuất tắt `head2_mask` cho các mẫu đó (không sửa explanation).
- **Validate:** bảng đếm theo split; kiểm lại PIT (đã đạt ở F2: 0 bài sau `prediction_at`).

**Task 2.2. Head 1: không đưa tin vào.** Đã đo 3 lần không có tín hiệu (T0c 0,035; B3 ΔAUC ≈ 0; media 0/3). Chỉ giữ `news_n_articles_5s` làm mask "có tin" cho T1.

**Task 2.3. Vệ sinh nguồn:** chỉ dùng `news_articles`. `news_articles_input` là view trùng; các bảng `*_daily` là phần cập nhật sau ngày GT, không trộn vào train/val.

### Phase 3: Module BCTC (0,5 ngày, cho head 2)

**Task 3.1. Gắn độ tin cậy thời điểm cho dữ kiện BCTC**
- **Action:** thêm cột `bctc_date_quality` ∈ {`verified_pdf`, `provider_consensus`, `none`}. 89% hiện là `provider_consensus`. Head 2 không được viết "công bố ngày X" khi chỉ là ước lượng.
- **Validate:** đếm theo split; kiểm 20 mẫu ngẫu nhiên có câu nói về ngày công bố.

**Task 3.2. Q2: 4.241 dòng train không có BCTC.** Giữ lại kèm mask = 0, không bỏ dòng (bỏ thì lệch phân phối năm, vì đa số là 2020).

**Task 3.3. Head 1:** không thêm chỉ tiêu số. Đã thất bại 2 lần (OCR và API Vietcap, 5 và 20 phiên, FDR). Tuỳ chọn: `bctc_age_days` + `sign·log1p(npat_yoy)` kèm mask, chỉ nếu qua gate N4.

**Task 3.4. Kiểm số trong lời giải thích:** chạy `eval_head2.py` (C1–C7 + số bám fact sheet) trên train để liệt kê mẫu có số BCTC không bám fact sheet. Đề xuất tắt `head2_mask` cho các mẫu đó.

### Phase 4: Module ESG (0,5 ngày)

**Task 4.1. Bỏ ESG khỏi head 1**
- **Lý do:** gần như hằng số theo mã (mỗi năm đổi một lần, tuổi trung vị 6–9 tháng); phủ train 72% còn val 100%; làm xấu fold 2023 (ΔAUC −0,030*).
- **Validate:** ghi kết quả ablation vào luận văn (CH2) thay vì dùng làm đầu vào.

**Task 4.2. Thống nhất cực tính mask** theo N3. Hiện `esg_mask_* = 1` nghĩa là thiếu (theo manifest v32).

**Task 4.3. Head 2:** chỉ giữ dữ kiện ESG có `evidence_id` trỏ tới `esg_evidence_corpus_v32` với `validation_status` đạt. Gắn `verified` hoặc `estimated` theo `pit_mode_used` (GT đang dùng strict, nên phần này chủ yếu để ghi rõ).

### Phase 5: Nhãn và giao thức đánh giá (0,25 ngày, không đổi GT)

**Task 5.1. File định nghĩa fold**
- **Action:** `data_v2/folds.parquet` (sample_id → fold_2023 / fold_2024 / val; vai trò train/eval/gap).
- **Mirror:** `t0_folds.py` và `train_t1.py --fold`.
- **Validate:** không có sample nào vừa train vừa eval trong cùng fold; gap ≥ 5 phiên.

**Task 5.2. Tỷ lệ lớp theo fold:** lưu prior FLAT/DOWN/UP của từng phần train để dùng logit adjustment (FLAT trôi 20% → 35%). Chỉ dùng prior của train, không dùng val/test.

### Phase 6: Xác suất OOF cho stacking (0,5 ngày)

**Task 6.1. OOF theo thời gian, có purge**
- **Action:**
  - LightGBM trên v2 (cấu hình thắng ở phase 1);
  - train chia 5 khối theo thời gian; mỗi khối dự báo bằng model train trên các khối còn lại, bỏ 5 phiên ở mỗi biên;
  - val/test dự báo bằng model train trên toàn bộ train.
- Xuất `data_v2/oof_t0.parquet`: `p_flat`, `p_down`, `p_up`, `pred_excess`.
- **Validate:**
  - MCC của OOF trên train phải thấp hơn hoặc gần MCC val, không được cao bất thường;
  - test assert: không dòng nào được dự báo bởi model đã thấy chính nó.
- **Lưu ý:** dùng k-fold có purge (không phải expanding) để năm 2020 cũng có OOF. Rò phân phối giữa các khối nhỏ hơn rò nhãn; ghi điều này vào hạn chế.

### Phase 7: Đóng gói và kiểm chứng (0,5 ngày)

**Task 7.1.** `prep_v2/build.py` → `data_v2/features_v2.parquet` (khoá `sample_id`), `spec.json`, `MANIFEST.json` (sha256 của GT nguồn `de6fba35…` và của từng file).

**Task 7.2. Test `tests/test_data_v2.py`:**
- `sample_id` trùng 100% với GT (train + val + test);
- mask polarity (N3);
- không có NaN/inf;
- scaler chỉ fit trên train (lưu thống kê và so sánh);
- PIT: các cột sổ lệnh bản `_lag` kết thúc ở t−1 (lặp lại phép kiểm tương quan 1,000 của F2);
- `oof_t0` không tự dự báo chính nó.

**Task 7.3.** `finstar_train/data.py::load_v2()`, T1 nhận thêm token OOF (cờ `--stack`). Phần code T1 làm sau khi duyệt plan, nằm trong board A/C, không thuộc plan này.

## 7. Thứ tự và phụ thuộc

```
P0 ─► P1 (gate) ─► P6 (OOF) ─► P7 (đóng gói) ─► T1 --stack (GPU)
  └─► P2, P3, P4, P5 (độc lập, chạy song song với P1)
```

| Ngày | Việc | Máy |
|---|---|---|
| 20/10 | P0, P1.1–1.3 | CPU PC1 (GPU chạy A5) |
| 21/10 | P1.4–1.8 (gate), P5 | CPU |
| 22/10 | P2, P3, P4, P6 | CPU |
| 23/10 | P7, test; T1 `--stack` chạy qua đêm | GPU |
| 24–27/10 | C2/C3 trên data v2 | GPU |
| 28/10 | D1 đóng băng (giữ lịch) | — |

## 8. Rủi ro

| Rủi ro | Khả năng | Giảm thiểu |
|---|---|---|
| Data v2 vẫn không tạo tín hiệu chiều (tín hiệu vốn yếu) | **Cao** | Mục tiêu thật của plan là đầu vào **đúng và sạch**, không hứa tăng điểm. Báo kết quả âm trung thực; FLAT làm tín hiệu "không giao dịch" |
| Chọn nhóm đặc trưng quá nhiều lần trên cùng 3 fold (khớp quá mức khi chọn) | Trung bình | Giới hạn khoảng 8 cấu hình ở gate 1.8; ghi số lần thử; test chỉ chạy 1 lần |
| OOF k-fold có rò phân phối giữa các khối | Trung bình | Purge 5 phiên; so MCC OOF với val; ghi vào hạn chế |
| Q1 (giờ công bố sổ lệnh) trả lời "không" | Trung bình | Bản lùi 1 phiên (Task 1.4b) đã chuẩn bị sẵn |
| Tắt `head2_mask` cho mẫu có dữ kiện xấu làm giảm dữ liệu head 2 | Thấp | Chỉ tắt khi > 2% và có danh sách; không sửa explanation |
| Máy thiếu RAM khi kéo bảng tin tức | Trung bình | Bỏ cột `content` và embedding; kéo theo từng khối |
| Lệch lịch D1 28/10 | Trung bình | P2–P4 có thể rút gọn (chỉ gắn cờ); P1 + P6 là phần bắt buộc |

## 9. Tiêu chí hoàn thành

- [ ] `data_v2/` có parquet + `spec.json` + `MANIFEST.json`; `pytest tests/test_data_v2.py` đạt.
- [ ] Gate phase 1: v2 không thua `t0b_fair` ở fold nào; quét rò rỉ sạch.
- [ ] Đã quyết định tech_ob dùng bản t hay bản lùi 1 phiên, có số đo.
- [ ] `oof_t0.parquet` qua test không tự dự báo.
- [ ] Danh sách mẫu head 2 đề xuất tắt (tin bị cờ, số BCTC không bám) cùng tỷ lệ.
- [ ] Ghi vào `task_board.md` (mục F3) và `process_phases/09_reprocess_data_v2.md`.

## 10. Lệnh kiểm chứng (dự kiến)

```bash
C:/ProgramData/anaconda3/python.exe prep_v2/extract_db.py          # chỉ đọc DB
C:/Users/NhatBang/.conda/envs/finstar/python.exe prep_v2/build.py
C:/Users/NhatBang/.conda/envs/finstar/python.exe -m pytest tests/test_data_v2.py -q
C:/Users/NhatBang/.conda/envs/finstar/python.exe t0_folds.py --tag v2 --models t0b_fair v2 v2_cs v2_noMacro v2+tech_ob_t v2+tech_ob_lag
C:/Users/NhatBang/.conda/envs/finstar/python.exe t0_token_scan.py --dir data_v2
```

---
**CHỜ DUYỆT:** làm theo plan này (yes / sửa / bỏ phase nào)?
