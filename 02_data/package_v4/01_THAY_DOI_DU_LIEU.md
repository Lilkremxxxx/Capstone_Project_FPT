# Thay đổi dữ liệu v3 và v4

_Gộp ngày 02/11/2026 từ 2 file cùng loại; nội dung giữ nguyên._

## v3

_File cũ: `01_THAY_DOI_DU_LIEU_V3.md`_

## Dữ liệu train FinSTAR v3: đã sửa gì và vì sao

> 21/10/2026. Thay cho gói `FinSTAR_data_v2_2026-10-19`. **Từ giờ dùng bản v3.**
>
> Tóm tắt: phần **tin tức** được làm sạch lại.
> - Gom cụm tin mới bằng embedding bge-m3, nên hết chuyện 3 tin được chọn cho một mẫu bị trùng sự kiện.
> - NLI tiếng Việt cũng dùng bge-m3.
> - Ground truth dựng lại thành **v8**.
>
> **Nhãn, split, cột số và giá giữ nguyên.** Chỉ các cột tin / lời giải thích đổi.

### 1. Nội dung folder

| File | sha256 (16 ký tự đầu) | Ghi chú |
|---|---|---|
| `data/finstar_train_table_v3.parquet` (+ `.manifest.json`) | `d09dd785c6b2513d` | 79.676 dòng × 120 cột, cùng cột, cùng thứ tự dòng với v2 |
| `data/token_features_v3/token_features.parquet` | `3630bc72ab05ce70` | Đặc trưng số đã chuẩn hoá, 1 dòng / `sample_id` |
| `data/token_features_v3/news_items.npz` | `fbfda80a06340255` | 21.389 bài (News V2.4): embedding **bge-m3 1024 chiều** (v2: BKAI 768), loại tin, chiều, số liệu |
| `data/token_features_v3/token_spec.json` | | Tên cột, scaler (fit trên train), vocab, sha256 nguồn |
| `metrics.py`, `finstar_tokens.py`, `encoders/` | | Như v2, đường dẫn trỏ sang v3 |
| `baseline/` | | Baseline LightGBM của v2 (xem mục 4) |

- **Split:** train 59.889 / embargo_1 235 / val 5.358 / embargo_2 235 / test 13.959.
- **Nhãn:** `label_direction` −1 FLAT, 0 DOWN, 1 UP.
- Ghép hai file theo `sample_id`.

### 2. Đã sửa gì

1. **Gom cụm tin** (News V2.3, `News/v2/README_V2_3.md`):
   - bge-m3, ngưỡng 0,787, bỏ luật chặn ghép theo nhóm loại tin.
   - F1 nhận cặp tin cùng sự kiện tăng từ 0,66 lên 0,77 (đo trên 420 cặp, hai model chấm, kappa 0,89).
   - Bản cũ bỏ sót gần một nửa số cặp, vì LLM gán loại tin khác nhau cho cùng một sự kiện.
2. **NLI tiếng Việt** dùng bge-m3 thay BKAI. Bộ lọc cũ loại 220 bài "hữu ích", nhưng chấm mù cho thấy khoảng 87% số đó là tin thật; bản mới không loại bài nào. Kho tin train-ready: 20.764 → 20.904.
3. **Ground truth v8** (`GroundTruth/reports/GT_NEWS_V2_3_REBUILD.md`):
   - 3 tin được chọn đổi ở 6.564 mẫu; đoạn thuyết minh tin đổi ở 12.560 mẫu.
   - Đầu vào tầng 2 đổi ở **6.974 mẫu**. Chỉ những mẫu này được viết lại lời giải thích. 72.702 mẫu còn lại giữ nguyên lời giải thích v7, vì đầu vào giống hệt.
   - 99,6% lời giải thích đạt kiểm duyệt C1–C7 (như v7).

### 3. Cột đổi so với v2 (số dòng đổi, so theo giá trị)

| Nhóm | Cột |
|---|---|
| Tin của mẫu | `news_all_article_ids` 617, `news_n_articles_5s` 617, `news_catalyst_types` 617, `news_selected_article_ids` 6.564, `media_max_cluster_size_so_far` 1.866, `media_max_minutes_since_first_article` 1.801 |
| Thuyết minh tầng 1 | `gt_news_vi` 12.560, `gt_sector_vi` 673, `gt_memory_vi` 465, các `n_facts_*`, `facts_all_json` (phần lớn chỉ đổi `sal_pct`) |
| Đầu vào và mục tiêu head 2 | `fact_sheet_vi` 6.974, `l2_input_json` 6.974, `explanation_vi` 6.974, `head2_mask` 27 (79.331 dòng, v2: 79.334), `extra_word_not_in_facts` 799 |
| Token features | nhóm `media` (16.709 dòng), `news_idx` (chỉ số trỏ vào danh sách bài mới), các cột `fact_*` |

Không đổi: nhãn, split, lợi nhuận, `ohlcv_window`, `tabular_safe_*`, các nhóm `tech`, `trade`, `esg`, `bctc`, `macro`, `cal`.

### 4. Lưu ý khi dùng

- **Head 1:** baseline LightGBM của v2 vẫn dùng làm mốc so sánh.
  - Đã kiểm: đổi gom cụm làm ΔMCC ≈ 0 trên cả 3 fold.
  - Nhóm `media` chỉ chiếm 0,28% gain và bỏ đi cũng không đổi kết quả (`Training_model/results/head1_v2/sparse_features/`). Có thể bỏ nhóm này khỏi đầu vào số của head 1.
- **Head 2 / T3b:** train lại trên v3, vì `fact_sheet_vi` và `explanation_vi` đã đổi. Checkpoint cũ không hợp.
- **Nhánh chữ (T4):** `news_items.npz` giờ là bge-m3 1024 chiều; encoder đọc kích thước từ file. Thử nhanh nội dung tin trên LightGBM chưa thấy tác dụng (`Training_model/results/head1_v2/news_llm_features/`).
- **DB (minipc, `fin_cap`):**
  - `finstar_gt.ground_truth_v8` và `finstar_gt.ground_truth_final_v8` (120 cột, như `ground_truth_final`).
  - Tin: `news.*_v2_4`.
  - Bảng final trên DB vẫn giữ `tabular_feature_vector` gốc, slot 0 bị rò rỉ. Train bằng file v3 trong gói này, dùng `tabular_safe_vector`.
- **Khung mẫu vẫn dừng ở 16/09/2026** (bảng v5 của module BCTC). Tin mới sau ngày này (News V2.4) chưa có mẫu đi kèm.

### 5. Dựng lại

```bash
# News V2.3 / V2.4
python News/v2/script/build_embeddings_v2_3.py && python News/v2/script/build_v2_3_recluster.py
python News/v2/script/build_v2_4_merge_daily.py
# Ground truth v8 (GroundTruth/scripts, GT_SNAPSHOT=snapshot_20261021_news_v2_3 GT_WORK=work_news_v2_3)
python 00b_snapshot_news_v2_3.py; for s in v6_news v7_feat_news v7_feat_sector v7_memory 03_assemble 06_layer1 08_selector; do python $s.py; done
python 16_l2_rerun_prep.py; python 13_l2_run_fast.py --req .../requests_p --out .../out_p ...; python 14_l2_pack.py
GT_VERSION=v8 python 15_finalize.py; python 17_build_final.py --version v8
# Bảng train + token features
python Training_model/scripts/make_train_table_v3.py
TF_VERSION=token_features_v3 TF_TABLE=finstar_train_table_v3_full.parquet \
  TF_NEWS_ARTICLES=News/v2/data_v2_4/train_ready_multimodal_news_v2_4.parquet \
  TF_NEWS_EMB=News/v2/data_v2_4/embeddings_bgem3_v2_4.npz python Training_model/scripts/build_token_features.py
```

Mỗi bước có kiểm tái lập:
- Code mới chạy trên đầu vào cũ cho lại đúng kết quả cũ (GroundTruth v7, `ground_truth_final`, `token_features_v2`).
- Script dừng nếu có cột ngoài phạm vi bị đổi.

## v4

_File cũ: `01_THAY_DOI_DU_LIEU_V4.md`_

## Dữ liệu train FinSTAR v4: nhãn head 1 mới trên nền v3

> 21/10/2026. Gói v4 = gói `FinSTAR_data_v3_2026-10-21` của nhóm (tin tức làm sạch, GT v8) + **nhãn head 1 làm lại**.
> Token features, đầu vào số, split, `sample_id` giữ nguyên. Lý do và số đo: `process_phases/14_de_xuat_nhan_v4.md`.

### 1. Vì sao làm lại nhãn

Nhãn v2/v3 (vnstock, ±1 điểm % cố định) có 4 lỗi đo:

| Lỗi | Bằng chứng |
|---|---|
| FLAT gần như chỉ đo "mã ít dao động" | FLAT train theo 5 nhóm vol20 (thấp → cao): 35,6 → 17,9%; theo năm 20–35%; theo mã 16–41% |
| Đếm 5 **dòng**, không phải 5 phiên | 35 mẫu có phiên ngừng giao dịch trong cửa sổ (VND, ACB, DGC, LPB, SHB, VIB khi chuyển sàn) |
| Giá vnstock, không phải giá đúng thời điểm | Ngày 2026-09-16 (cuối test): lệch trung vị 0,71 điểm % so với `adj_close_pit` |
| Hằng số co giãn hồi quy `EXCESS_SCALE = 4,59` | Tính trên toàn bộ dữ liệu, kể cả test |

### 2. Nhãn v4

- **Giá:** `adj_close_pit` của export `Data_OHLC` (minipc), sha `d82a1fc4…`.
- **5 phiên theo lịch sàn.** Mẫu có phiên ngừng giao dịch ở t..t+5, hoặc chưa đủ 20 phiên lịch sử để đo độ dao động, có `head1_mask = 0`.
- **Mốc:** trung vị `forward_return_5d` cùng ngày của các mẫu hợp lệ. Không dùng VN-Index.
- **FLAT:** |excess| < k × σ_riêng × √5.
  - σ_riêng (`sigma_idio60`) = độ lệch chuẩn 60 phiên của (lợi suất ngày − trung vị cùng ngày), chỉ dùng dữ liệu đến hết t.
  - k = **0,2707**, fit trên train để tỷ lệ FLAT train giữ như cũ (26,5%).
  - k fit trên cả train 2020–2024, nên định nghĩa nhãn của fold 2023/2024 có nhìn trước nhẹ (giống scaler token). Không ảnh hưởng val/test.
- **Mã hoá và đơn vị không đổi:** `label_direction` −1 FLAT / 0 DOWN / 1 UP; lợi nhuận tính bằng điểm %.

Kết quả:
- FLAT train theo 5 nhóm vol20: 26,5 / 26,7 / 27,4 / 26,8 / 25,3%.
- 7,2% nhãn đổi so với v3.
- Tỷ lệ DOWN / FLAT / UP: train 36,1 / 26,5 / 37,3%; val 36,0 / 26,1 / 37,9%.

### 3. Cột trong `finstar_train_table_v4.parquet` (127 cột = 120 của v3 + 7)

| Cột | Ý nghĩa |
|---|---|
| `label_direction`, `excess_return_5d`, `forward_return_5d` | **Bản v4.** Dòng `head1_mask = 0` giữ giá trị v3 để code cũ không gặp NaN; **không dùng** những dòng này |
| `excess_return_5d_clip` | excess cắt ±15 điểm %: mục tiêu hồi quy |
| `sigma_idio60` | Độ dao động riêng (điểm %/phiên) dùng cho ngưỡng FLAT |
| `head1_mask` | 1 = nhãn hợp lệ. 995 dòng = 0, tất cả thuộc train, trước 10/2021 |
| `limit_lock_t` | Đóng cửa ở trần/sàn ngày t (4,0%). Không mua/bán được ở giá đó, nên phải bỏ khi tính lãi/lỗ. **Hiện chỉ là cờ:** chưa có code nào (metrics, cổng) dùng nó |
| `label_abs_5d` | Giá tăng/giảm tuyệt đối ±1% (chỉ lưu, không train; 62% mẫu cùng chiều với số đông mã cùng ngày) |
| `label_v3_old` | Nhãn v3, để so |
| `label_end_date` | Phiên t+5 |

Thay đổi ở head 2:
- `kich_ban` được gán lại theo nhãn v4.
- `head2_mask` = mask v3 **và** (nhãn v4 = nhãn v3), còn 73.691 dòng (v3: 79.331).
- Lý do: lời giải thích v3 có tiêu đề theo nhãn cũ. Muốn dùng lại các mẫu đổi nhãn thì phải viết lại riêng lời giải thích của chúng (khoảng 5,5 nghìn mẫu, `16_l2_rerun_prep.py` → `13_l2_run_fast.py`).

### 4. Dùng

- `finstar_train/data.py` mặc định đọc gói này:
  - Tự bỏ dòng `head1_mask = 0`.
  - Mốc fit/inner tính trên mọi dòng train, giống baseline v2.
- `finstar_train/heads.py`: `EXCESS_SCALE` đọc `labels.excess_scale_train` = **4,3367** (chỉ train, trên cột đã cắt).
- `metrics.py` của gói chỉ chấm dòng `head1_mask = 1`.
- **Không so MCC thẳng với v2/v3**, vì nhãn khác. So trong cùng v4.
- Dựng lại: `python data_v4/build_labels_v4.py && python data_v4/package_v4.py`. Có tự kiểm (sha nguồn, trung vị excess = 0, FLAT theo vol20 lệch ≤ 3 điểm, chạy lại ra cùng sha).
