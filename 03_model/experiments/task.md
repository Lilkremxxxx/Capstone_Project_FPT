# Việc của 3 máy: PC2, laptop 4060, máy 3050 (cập nhật 21/10/2026 tối)

> **Cập nhật 30/10:** file này là kế hoạch 21/10, giữ làm lịch sử. Head 1 đã chốt MHQc, head 2 chốt Qwen2.5-1.5B ck1872 (`BAO_CAO_CHINH.md`). Việc còn mở của các máy: PC2 T-035 (không ưu tiên); T-003, T-010 của máy 3050 đã huỷ. Xem `task_board.md` ở thư mục gốc.

**Hướng:** head 1 = model chuỗi thời gian, so với LightGBM. Head 2 = LLM viết lời giải thích, thử **thang cỡ model** từ nhỏ đến lớn, mỗi máy một bậc:

| Bậc | Model | Máy |
|---|---|---|
| 1 | Qwen2.5-0.5B | 3050 |
| 2 | Qwen2.5-1.5B | laptop 4060 |
| 3 | Qwen2.5-3B | PC1 (không thuộc file này) |
| 4 | Qwen2.5-7B, 4-bit | PC2 |

Hai head nối với nhau chỉ qua file dự đoán, nên các máy chạy song song, không phải chờ nhau. Nhãn: **5 phiên**, như cũ.

## Chuẩn bị chung (cả 3 máy)

1. **Lấy từ minipc** (`ssh nhatbang@100.82.138.69`), giữ nguyên tên thư mục:
   - `~/FPT_Capstone/Training_model/` → `<thư mục làm việc>/Training_model/` (chỉ code).
   - `~/FPT_Capstone/ground_truth_verify/Data_GroundTruth_v7_bang/scripts/` → `<thư mục làm việc>/ground_truth_verify/Data_GroundTruth_v7_bang/scripts/`. Chỉ máy 3050 cần, để chấm head 2.
   - `~/FPT_Capstone/New_method_training/Seperate_task/data/` → bất kỳ đâu (khoảng 370 MB).
   - `~/FPT_Capstone/New_method_training/Seperate_task/results/baselines/preds_t0_lgbm_v4.parquet` → `Training_model/runs/`.
2. **Môi trường:** giống PC1 để kết quả so được với nhau.
   - Python 3.11, torch 2.11 cu128, transformers 5.17, peft 0.21, pandas 3.0, pyarrow 26, scikit-learn 1.9, lightgbm 4.7, safetensors, `rouge-score`, pytest.
   - **Chỉ PC2** cài thêm `unsloth` (2026.10.x) và `bitsandbytes`. Hai máy kia chạy transformers + PEFT; script tự nhận ra máy có Unsloth hay không.
3. **Trỏ tới data** trước mỗi lệnh (PowerShell):
   `$env:FINSTAR_PARQUET = "<đường dẫn>\data\ready_to_train_v4_1.parquet"`.
   Token features tự lấy ở `data\token_features_v3\` cạnh bảng.
4. **Kiểm:** `cd Training_model` rồi `python -m pytest tests`, phải qua hết. Script cũng tự kiểm sha256 của bảng: `b6528a1f00781f485a81dd1174101a41e4bb6fa8a5168ff2231c7a8cb473259c`.
5. **Quy tắc:**
   - Không đụng `split == "test"`.
   - **Cột cấm đưa vào model:**
     - `label_*`, `excess_*`, `forward_return_5d`, `sigma_idio60`;
     - `explanation_vi`, `kich_ban`, `nguoc_kich_ban`, `gt_*`, `audit_*`;
     - `head1_mask`, `head2_mask`, `label_end_date`;
     - mọi cột `raw_*` của bảng (`raw_foreign_buy_val`, `raw_foreign_sell_val` là khối ngoại cuối ngày t);
     - nhóm token `esg`, `bctc`.

     Đầu vào số của head 1 chỉ gồm `ohlcv_window`, `tabular_safe_*` và các nhóm token còn lại.
   - Mọi lựa chọn (epoch, ngưỡng, checkpoint) làm trên **inner**; val chỉ chấm.
   - Báo **mọi** run, kể cả run hỏng hoặc sụp.
   - Gửi kết quả về minipc `~/FPT_Capstone/New_method_training/Seperate_task/results/<máy>/`. Chỉ file nhỏ (preds, log, config, gen); **không** gửi checkpoint.

**Luật chung cho thang head 2** (để so được các bậc với nhau):
- Cùng 30.000 mẫu train (`--limit 30000`, seed 0), 1 epoch, lr 2e-4, LoRA r 16.
- Batch hiệu dụng 16 (`--bs` × `--accum` = 16).
- Checkpoint chọn theo LM loss trên inner.
- Sau khi train, script tự sinh lời giải thích cho **cùng 200 mẫu val** theo nhãn dự báo của LightGBM v4, ghi ra `gen_val.parquet`.
- Mỗi máy chạy thử 500 mẫu trước, để đo tốc độ và VRAM.

---

## Máy PC2: RTX 5060 Ti 16 GB, RAM 32 GB. Head 2 bậc 4 (Qwen2.5-7B, 4-bit)

1. [ ] Cài Unsloth và bitsandbytes, làm phần chuẩn bị chung.
   - **Bắt buộc**, đặt trước mọi lệnh train: `$env:UNSLOTH_CE_LOSS_TARGET_GB = 2`.
   - Nếu không đặt, Unsloth có thể tự dừng giữa chừng với lỗi `No or negligible GPU memory available for fused cross entropy`. PC1 đã bị lỗi này ở bước 640 của run 3B, dù mới dùng 8,6/16 GB.
   - Chạy qua đêm: `Start-Process pwsh -ArgumentList '-NoProfile -File h2\run_h2.ps1 -run h2/q7b -trainArgs "--model unsloth/Qwen2.5-7B --four-bit --limit 30000 --bs 4 --accum 4"' -WindowStyle Hidden`. Script này đã đặt sẵn biến trên và giữ máy không ngủ. Log nằm ở `runs/t1/h2/q7b/`.
2. [ ] **Chạy thử:**
   `python h2/train_h2.py --run h2/smoke_7b --model unsloth/Qwen2.5-7B --four-bit --limit 500 --max-steps 30 --bs 4 --accum 4 --gen-n 8`
   - Ghi lại `samples_per_s`, `vram_gb` (trong log) và tốc độ sinh (s/mẫu).
   - Hết VRAM thì giảm `--bs 2 --accum 8`.
3. [ ] **Chạy thật:**
   `python h2/train_h2.py --run h2/q7b --model unsloth/Qwen2.5-7B --four-bit --limit 30000 --bs 4 --accum 4`
   - Ước khoảng 10–15 giờ. Nếu chạy thử cho thấy quá 15 giờ thì báo lại trước khi chạy.
4. [ ] **Gửi về** `results/pc2/q7b/`: `config.json`, `log.jsonl`, `best.json`, `gen_val.parquet`, và dòng `gen_val:` cuối log (tốc độ sinh).
5. **Xong khi:** có `gen_val.parquet` 200 mẫu, và dòng log báo tỉ lệ tiêu đề khớp nhãn dự báo.

## Laptop: RTX 4060 8 GB, RAM 32 GB. Head 1 chuỗi thời gian, rồi head 2 bậc 2 (Qwen2.5-1.5B)

> **Cập nhật 22/10:** PC1 đã làm xong phần chuyển code head 1 và đang chạy lưới so model (`Training_model/head1/neural_v4.py`, `lgbm_v4.py`, `compare_v4.py`; đã có trên minipc).
> - Laptop **bỏ qua Việc 1** và làm **Việc 2 (head 2, 1.5B) ngay**.
> - Việc 1 bên dưới giữ lại để tham khảo, không chạy lại.

### Việc 1. Head 1 chuỗi thời gian (PC1 đã nhận, không chạy trên laptop)

Code có sẵn của nhóm: `FinSTAR_data_v4/baseline/code/head1_exp2/neural2.py` + `encoders/` (gru, lstm, tcn, patchtst, itransformer, groups_only). Lấy từ minipc `~/FPT_Capstone/FinSTAR_data_v3_2026-10-21/` (cùng code).

1. [ ] **Sửa `bakeoff_v2x.load_data` / `neural2.py` để chạy trên v4_1:**
   1. Đọc `ready_to_train_v4_1.parquet` + `token_features_v3`. Hiện code đọc cứng `finstar_train_table_v2.parquet`.
   2. Bỏ dòng `head1_mask = 0`.
   3. Hồi quy dùng `excess_return_5d_clip` (thay cho cắt ±20).
   4. Chia fold **giống `Training_model/finstar_train/data.py::select_rows`**:
      - inner = 10% ngày cuối của phần gốc;
      - fit kết thúc 5 phiên trước inner;
      - fold Y = train trước năm Y, chấm trên năm Y, bỏ 5 phiên đầu.

      Tự kiểm fold val: fit **52.728**, inner **5.926**, val **5.358** dòng.
   5. Bỏ nhóm token `esg` và `bctc`.
   6. Biến thể sổ lệnh + khối ngoại. Các cột liên quan: `obi5`, `szr5` (thống kê đặt lệnh cả ngày) và khối ngoại (`fnet5`, `fown`, `fown_chg20`, `m_foreign`, `foreign_net_share`, `foreign_gross_share`). Các số này là bản cuối ngày, lúc 14:45 chưa công bố. Chạy 2 biến thể:
      - **`no_ob`**: bỏ hẳn 8 cột trên.
      - **`ob_lag1`**: giữ 8 cột nhưng lấy số của phiên t−1. Dùng thư mục token `data/token_features_v3_oblag1/` (sha `d0c512b1…`), bằng cách đặt `$env:FINSTAR_TOKENS = "<đường dẫn>\data\token_features_v3_oblag1\token_features.parquet"`. Các cột còn lại giống hệt bản gốc.

      **Model cuối chọn từ một trong hai biến thể này.** Không dùng bản token gốc (số cùng ngày). `hit_up5` / `hit_dn5` không đổi, vì giá đóng cửa đã có lúc 14:45.
   7. Ghi preds mỗi fold một file `preds_<model>_<F2023|F2024|Fval>.parquet`:
      - cột `sample_id, split, p_flat, p_down, p_up, pred_excess`;
      - xác suất theo thứ tự FLAT, DOWN, UP;
      - chỉ chứa dòng chấm của fold.
2. [ ] **Bakeoff:** encoder `groups_only, gru, tcn, patchtst, itransformer` × head `cls, cls_heavy` × 3 fold × seed 0–2 × 2 biến thể (`no_ob`, `ob_lag1`). Khoảng 180 run, mỗi run vài phút.
3. [ ] **2 cấu hình tốt nhất** (trung bình 3 fold, theo AUC UP/DOWN rồi IC; MCC chỉ là phụ):
   - chạy 5 seed, lấy trung bình 5 seed;
   - chỉnh nhiệt độ softmax trên inner (log-loss).
4. [ ] **Gửi về** `results/laptop/head1/`: mọi file preds, cùng `summary.csv` (model, biến thể, fold, seed, MCC, AUC UP/DOWN, IC, log-loss).
- **Mốc phải thắng** (LightGBM nhãn v4, 2023 / 2024 / val):
  - MCC 0,064 / 0,018 / 0,029;
  - AUC UP/DOWN 0,578 / 0,522 / 0,518.

  Trên nhãn cũ, code này chỉ **hoà** LightGBM. Hoà vẫn là kết quả, ghi đúng như vậy.

### Việc 2. Head 2 bậc 2

1. [ ] Chạy thử:
   `python h2/train_h2.py --run h2/smoke_15b --model Qwen/Qwen2.5-1.5B --limit 500 --max-steps 30 --bs 4 --accum 4 --gen-n 8`
2. [ ] Chạy thật:
   `python h2/train_h2.py --run h2/q15b --model Qwen/Qwen2.5-1.5B --limit 30000 --bs 4 --accum 4`
   - Hết VRAM thì dùng `--bs 2 --accum 8`.
3. [ ] Gửi về `results/laptop/q15b/` như PC2.

## Máy 3050: RTX 3050 4 GB, RAM 8 GB. Mốc LightGBM, head 2 bậc 1 (Qwen2.5-0.5B), chấm head 2

RAM chỉ 8 GB: **chạy từng việc một**, không chạy LightGBM cùng lúc với train LLM.

1. [ ] **Mốc LightGBM 3 fold:** `Training_model/data_v4/gate_v4.py`, sửa nhỏ:
   - ghi preds **cả 3 fold** (hiện chỉ ghi `Fval`), cùng định dạng file như laptop;
   - dùng cùng tập đặc trưng với laptop: bỏ `esg`/`bctc`, rồi chạy 2 biến thể `no_ob` và `ob_lag1` (đặt `FINSTAR_TOKENS` như laptop). Thêm 1 lần chạy với token gốc, chỉ để đo chênh lệch do dùng số cùng ngày;
   - 5 seed.

   Gửi về `results/3050/lgbm/`. Laptop dùng các file này để so cặp.
2. [ ] **Head 2 bậc 1:**
   - Chạy thử: `python h2/train_h2.py --run h2/smoke_05b --model Qwen/Qwen2.5-0.5B --limit 500 --max-steps 30 --bs 2 --accum 8 --gen-n 8`.
   - Chạy thật: `--run h2/q05b --limit 30000 --bs 2 --accum 8` (giữ `--model Qwen/Qwen2.5-0.5B`).
   - Gửi về `results/3050/q05b/`.
3. [ ] **Chấm head 2 cho mọi bậc**, khi file `gen_val.parquet` của PC1 / PC2 / laptop về:
   - Đặt từng file vào `Training_model/runs/t1/h2/<tên run>/`.
   - Chạy `python t1/eval_head2.py --run h2/<tên run>`. Bộ kiểm C1–C7 dùng đúng bộ đã dựng GT; thêm `--emb` nếu bật Ollama bge-m3.
   - Ghi `results/leaderboard_head2.md`, mỗi bậc một dòng:
     - % đạt C1–C7;
     - % bị từ chối;
     - ROUGE-L;
     - % tiêu đề khớp;
     - tốc độ sinh (s/mẫu);
     - thời gian train.
4. [ ] **Bảng head 1** `results/leaderboard_head1.md`: mọi file preds của laptop và LightGBM, chấm bằng `Training_model/finstar_train/report.py`.
   - So cặp với LightGBM cùng biến thể, bootstrap khối 5 phiên.
   - Ghi MCC, AUC UP/DOWN [CI], IC [CI] cho 3 fold.
