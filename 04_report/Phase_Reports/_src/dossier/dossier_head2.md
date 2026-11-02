# Hồ sơ dữ kiện: Head 2 (sinh giải thích) và mô hình chung T1

Lập 30/10/2026 cho báo cáo capstone FinSTAR (48 mã HOSE). Chỉ đọc, không chạy train hay sinh, không tính số mới trên split test.

**Cách đọc**
- Số viết theo kiểu Việt (dấu phẩy thập phân). Số trong file `.md` tự sinh dùng dấu chấm; chỉ đổi cách viết, không đổi giá trị.
- Số nào **không** chép từ tài liệu mà do người lập hồ sơ tự suy ra (từ log, header file, timestamp) đều ghi "tính từ …".
- Chỗ tài liệu mâu thuẫn: liệt kê cả hai, không chọn. Tổng hợp ở mục 9.

**Viết tắt đường dẫn**

| Tắt | Đường dẫn |
|---|---|
| `TM/` | PC1 `D:\Learning\FPT\Semester 9\AI Capstone\Training_model\` |
| `ST/` | PC1 `D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\Seperate_task\` |
| `ROOT/` | PC1 `D:\Learning\FPT\Semester 9\AI Capstone\` |
| `MP_UP/` | minipc `/home/nhatbang/FPT_Capstone/pc1_upload_20261026/Training_model/runs/t1/` |
| `MP_RES/` | minipc `/home/nhatbang/FPT_Capstone/New_method_training/Seperate_task/results/` |

**Lưu ý về nguồn:** trên PC1, `TM/runs/t1/` chỉ còn thư mục `run2b`, `v2_run1`, `v4_run1`, `h2/`. Các thư mục run1, run2a, run2a_snap, run2a_lr5, run2c_lr5, v2_f2023, v2_f2023_s1, v2_f2024, v2_abl_facts, v2_abl_num đã xoá ở PC1 ngày 26/10 (T-014, `ROOT/Process_phases/01_tach_head_4_may.md`) sau khi chép lên minipc. Hồ sơ này đọc chúng ở `MP_UP/`. Log `*_train.log`, `*_predict.log`, `*_overnight.log` vẫn còn ở `TM/runs/t1/`.

---

## 1. Kiến trúc T1 (mô hình chung)

### 1.1 Chuỗi đầu vào

Bản data v2, v4 (`TM/t1/model_t1.py`, `TM/process_phases/12_tong_hop_kien_truc_va_head1.md`):

```
[11 soft token số] + [fact sheet tiếng Việt] + [DECISION] + [Kịch bản: ...] + [lời giải thích + eos]
                                                   │                              │
                                  head 1 đọc hidden state tại đây        LM loss chỉ tính ở đây
```

Bản data v1 (`TM/PLAN_PC1_T0_T1.md` §6.1):

```
[8 soft token số] fact_sheet_vi [DECISION] kich_ban \n explanation_vi <eos>
   │                                │            └── LM loss (chỉ dòng head2_mask = 1)
   │                                └── head 1 đọc hidden state cuối tại đây
   └── 6 patch OHLCV (mỗi patch 10 phiên × 5 = 50 chiều → MLP → 1536)
       + 1 token tabular (8 + mask 8 → 1536) + 1 token macro (12 → 1536)
```

- `T1.forward` ghép `soft` trước `emb`, gọi `backbone(inputs_embeds=x, attention_mask=attn)`, đọc hidden tại `dec_pos + S` (S = số soft token) (`TM/t1/model_t1.py`).
- Causal mask đảm bảo hidden tại DECISION không thấy kịch bản và lời giải thích; đây là chỗ chống rò nhãn (`TM/PLAN_PC1_T0_T1.md` §6.1). Có test: `test_head1_ignores_everything_after_decision`, `test_feat_token_shifts_decision_and_keeps_no_leak` (`TM/tests/test_t1_model.py`).

### 1.2 Soft token

| Bản | Token | Đầu vào | Số token | Nguồn |
|---|---|---|---|---|
| v1 (run1, run2a, run2a_lr5, run2b) | patch OHLCV | `ohlcv_window` 60×5, chia 6 đoạn 10 phiên = 50 chiều | 6 | `TM/PLAN_PC1_T0_T1.md` §6.1 |
| v1 | tabular | 8 giá trị + mask 8 (16 chiều vào, xác nhận bằng `tab.0.weight` (512, 16)) | 1 | `TM/runs/t1/run2b/heads.pt` |
| v1 | macro | `macro_tabular` 12 (`macro.0.weight` (512, 12)) | 1 | như trên |
| v1 + `--feat-token` (run2c_lr5) | đặc trưng | 15 đặc trưng OHLCV qua `BatchNorm1d(15)` rồi MLP; chuẩn hoá bằng running mean/var của BatchNorm, lưu trong `heads.pt` | +1 = 9 | `TM/task_board.md` A2 |
| v2, v4 | patch OHLCV | như v1 | 6 | `TM/t1/model_t1.py` |
| v2, v4 | tabular_safe | `tab` 6 + mask 6 (lợi suất ngày + 5 cột số tin) | 1 | `GROUPS`, `TM/process_phases/12_...md` |
| v2, v4 | macro | 23 + mask 23 (token_features, không dùng cột `macro_tabular` vì còn 4 slot mức) | 1 | `TM/t1/train_t1.py` |
| v2, v4 | tech (kỹ thuật, sổ lệnh) | 22 + mask 22 | 1 | `GROUPS` |
| v2, v4 | trade | 6 + mask 6 | 1 | `GROUPS` |
| v2, v4 | mã + ngành | Embedding `N_TICKER = 49`, `N_SECTOR = 8`, cộng lại rồi GELU + Linear | 1 | `TM/t1/model_t1.py` |
| Tổng v2 | | `N_SOFT = 6 + 4 + 1 = 11`; `--feat-token` thì 12 | 11 | `model_t1.py`, `test_t1_model.py` |

- Xác nhận số token: `pos` có shape (8, 1536) ở `run2b/heads.pt` và (11, 1536) ở `v2_run1/heads.pt` (đọc trực tiếp checkpoint).
- `NumEncoder`: mỗi nhóm = `mlp(i)`: Linear(i, 512) → GELU → Linear(512, H). Đầu ra cộng `pos`, qua `LayerNorm(H)`, nhân `emb_std` (độ lệch chuẩn embedding chữ của Qwen) để cùng thang với embedding chữ.
- Bản v2 bỏ esg, media, bctc khỏi đầu vào số (`TM/t1/model_t1.py` dòng 13).

### 1.3 Token [DECISION]

- `DECISION = "<|box_start|>"`: special token có sẵn của Qwen2.5 (dành cho model thị giác), nên không phải thêm token hay resize embedding (`TM/finstar_train/text.py`).
- Lý do không thêm token mới: resize embedding và train embedding mới không hợp với LoRA (`TM/PLAN_PC1_T0_T1.md` §6.1).

### 1.4 Đầu head 1

```
Head1 = LayerNorm(H) → Linear(H, 256) → GELU → Dropout(0,1) → Linear(256, 4)
o[:, :3] = logits 3 lớp FLAT/DOWN/UP; o[:, 3] = excess / EXCESS_SCALE
```
Nguồn: `TM/finstar_train/heads.py`. Qwen2.5-1.5B có H = 1536.

### 1.5 Hàm loss

```
loss = CE(logits, y, weight=cls_w) + λ·Huber(reg, excess / EXCESS_SCALE, δ = 1) + μ·LM
```
(`TM/finstar_train/heads.py`, `TM/t1/train_t1.py`)

| Thành phần | Giá trị | Nguồn |
|---|---|---|
| Trọng số lớp | nghịch tần suất, trung bình 1; thứ tự FLAT, DOWN, UP. v1: 1,2584 / 0,9205 / 0,8937. v2: 1,3199 / 0,9037 / 0,8804. v4: 1,2650 / 0,9191 / 0,8917 | `config.json` từng run |
| λ (`--lam`) | 0,5 ở mọi run | `config.json` |
| μ (`--mu`) | 1 (run1, v2_*, v4_run1), 0 (run2a*, run2c_lr5), 0,5 (run2b) | `config.json` |
| `EXCESS_SCALE` | v1, v2: 4,59 (tính trên toàn dữ liệu, kể cả test). v4: lấy từ manifest, tính chỉ trên train = 4,337 | `heads.py`, `TM/task_board.md` F5 B1 |
| Mục tiêu hồi quy | `excess_return_5d`; v4 dùng `excess_return_5d_clip` (cắt ±15) | `TM/t1/train_t1.py` |
| LM | CE từng token trên phần lời giải thích + eos, nhân trọng số mẫu chia đều theo độ dài, chia số mẫu có LM (`n_lm`). Tính theo khúc `LM_CHUNK = 1024` qua checkpoint | `TM/t1/model_t1.py` |
| `nguoc_w` | 1,0 ở mọi run (chưa thử 0,5 như kế hoạch) | `config.json` |

Ghi chú (`TM/PLAN_PC1_T0_T1.md` §6.4): với AdamW, nhân cả loss với hằng số gần như không đổi gì; thứ có tác dụng là tỷ lệ CE : LM trên tham số dùng chung, nên "tăng trọng số head 1" tương đương "giảm μ".

### 1.6 LoRA

`FastLanguageModel.get_peft_model(lm, r=16, lora_alpha=32, lora_dropout=0, target_modules=[q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj], use_gradient_checkpointing="unsloth")` (`TM/t1/train_t1.py`). Xác nhận ở `adapter_config.json`: r 16, lora_alpha 32, lora_dropout 0, peft 0.21.2 (`TM/runs/t1/h2/q15b_ck1872/lora/adapter_config.json`).

### 1.7 Lượng hoá

- T1: **không lượng hoá**. `dtype=torch.bfloat16, load_in_4bit=False`, train dưới `autocast` bf16 (`TM/t1/train_t1.py`). Lý do: 16 GB đủ, không cần 4-bit (`TM/PLAN_TRAINING.md` §3).
- Chỉ head 2 bậc 7B dùng 4-bit NF4 (mục 4).

### 1.8 Tham số huấn luyện

| Tham số | Giá trị mặc định | Nguồn |
|---|---|---|
| Model | `unsloth/Qwen2.5-1.5B` | `train_t1.py` |
| Tối ưu | AdamW, weight_decay 0,01; 2 nhóm lr: LoRA và (NumEncoder + head) | `train_t1.py` |
| lr LoRA / lr head | 2e-4 / 1e-3 (run2b: 5e-5 / 1e-4; run2a_lr5, run2c_lr5: 5e-5 / 1e-3) | `config.json` |
| Lịch lr | warmup 3%, cosine | `train_t1.py` |
| Clip gradient | 1,0 | `train_t1.py` |
| Batch | mặc định bs 4 × accum 4; thực tế run1 bs 8 × 2; các run sau bs 16 × 1 | `config.json` |
| Nhóm theo độ dài | gom mẫu dài gần nhau theo khối 50 batch; bỏ batch 1 mẫu (BatchNorm) | `train_t1.py` |
| Độ dài | `load_lm(max_len=1100)`, `make_batch(max_len=1056)` | `train_t1.py`, `model_t1.py` |
| Số lần chấm | run1: 4 lần/epoch; các run sau: 8 lần/epoch | `config.json` |
| Sinh ở `predict_t1.py` | từng mẫu một (không padding), `inputs_embeds`, greedy, max 480 token, repetition_penalty 1,05 | `TM/t1/predict_t1.py` |
| Chọn checkpoint | theo MCC head 1. Bản v1 chọn **trên val**; từ v2 chọn **trên inner** (10% ngày cuối phần train, purge 5 phiên), val chỉ chấm | `TM/process_phases/11_chuyen_sang_v2.md` |
| Checkpoint bước cuối | `last/` thêm từ 20/10 (run2b chưa có) | `TM/process_phases/09_dem_20_10_a5.md` |
| Train 2 pha | `--init <run>`: nạp LoRA + heads, assert 392 = 392 tensor | `TM/task_board.md` A4 |

**Chia dữ liệu** (`TM/process_phases/11_chuyen_sang_v2.md`, `TM/tests/test_data.py`):

| | Fit | Inner | Chấm |
|---|---|---|---|
| Val, v2 | 53.723, tới 28/06/2024 | 5.926, từ 08/07/2024 | 5.358 |
| Val, v4 | 52.728 | 5.926 | 5.358 |
| Fold 2023, v2 | 32.123 | 3.648 (76 ngày) | 11.712 |
| Fold 2024, v2 | 42.923 | 4.800 (100 ngày) | 11.686 |

### 1.9 Số tham số train được

Không tài liệu nào ghi số này. Toàn bộ bảng dưới **tính từ** header `adapter_model.safetensors` và `heads.pt` của checkpoint trên PC1.

| Phần | Số tham số | Ghi chú |
|---|---|---|
| LoRA 1.5B | 18.464.768 | 392 tensor, F32, file 73.911.112 byte. `q_proj`, `o_proj` 1.376.256 mỗi loại; `k_proj`, `v_proj` 802.816 mỗi loại; `gate_proj`, `up_proj`, `down_proj` 4.702.208 mỗi loại |
| NumEncoder v1 | 2.420.736 | `run2b/heads.pt` |
| NumEncoder v2 | 4.863.488 | `v2_run1/heads.pt`, `v4_run1/heads.pt` |
| Head 1 | 397.572 | cả 3 run |
| **Tổng T1 v1** | **21.283.076** | cộng 3 dòng |
| **Tổng T1 v2** | **23.725.828** | cộng 3 dòng |
| Head 2 tách riêng (1.5B) | 18.464.768 | chỉ LoRA; `q15b_ck800`, `q15b_ck1872` cùng số |

392 = 28 lớp × 7 module × 2 tensor (`lora_A`, `lora_B`) (28 lớp từ log "patched 28 layers", `TM/runs/t1/h2/ladder_v41_ck800/stdout.log`; 392 khớp `TM/task_board.md` A4). Bản `--feat-token` chưa đếm.

### 1.10 VRAM và tốc độ

Lấy từ dòng log cuối của `TM/runs/t1/<run>_train.log`; thời gian train **tính từ** timestamp `*_overnight.log` (START → TRAIN exit, gồm cả nạp model).

| Run | bs × accum | mẫu/s | VRAM cấp phát tối đa (GB) | Thời gian train |
|---|---|---|---|---|
| run1 | 8 × 2 | 3,23 | 5,21 | 10 giờ 26 phút |
| run2a | 16 × 1 | 6,69 | 4,61 | dừng tay |
| run2a_lr5 | 16 × 1 | 6,90 | 4,61 | 2 giờ 29 phút |
| run2b | 16 × 1 | 3,07 | 6,88 | 5 giờ 33 phút |
| run2c_lr5 | 16 × 1 | 6,95 | 4,63 | chết ở bước 3.100 |
| v2_run1 | 16 × 1 | 2,96 | 6,91 | 5 giờ 12 phút |
| v2_f2023 | 16 × 1 | 3,05 | 6,91 | 2 giờ 59 phút |
| v2_f2023_s1 | 16 × 1 | 3,08 | 6,93 | 2 giờ 57 phút |
| v2_f2024 | 16 × 1 | 2,99 | 6,92 | 4 giờ 7 phút |
| v2_abl_facts | 16 × 1 | 7,08 | 5,19 | 2 giờ 8 phút |
| v2_abl_num | 16 × 1 | 2,98 | 6,91 | dừng ở 65% |
| v4_run1 | 16 × 1 | 3,05 | 6,93 | 4 giờ 54 phút |

- Máy: PC1, RTX 5060 Ti 16 GB, RAM 15,8 GB (`TM/PLAN_PC1_T0_T1.md` §0). Môi trường: torch 2.11.0+cu128, Unsloth 2026.10.6, transformers 5.17 (`config.json`, `ladder_v41_ck800/stdout.log`).
- Không có LM (μ = 0) thì chuỗi dừng ở [DECISION], nhanh hơn run1 khoảng 2,4 lần (`TM/task_board.md` A1).
- Sinh T1: một mẫu một lần. run1 1.959 s, run2b 1.971 s, v2_run1 2.021 s cho 200 mẫu (`*_predict.log`), tức khoảng 10 s/mẫu (tính từ log).

---

## 2. Bảng mọi run T1

### 2.1 Cấu hình

Nguồn: `config.json` trong `MP_UP/<run>/` (run2b, v2_run1, v4_run1: `TM/runs/t1/<run>/`).

| Run | Dữ liệu (sha parquet) | Soft token | μ | lr LoRA | lr head | Epoch | bs × accum | Seed | Cờ | Tổng bước | Mẫu fit / inner |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run1 | v1 (`de6fba35…`) | 8 | 1 | 2e-4 | 1e-3 | 2 | 8 × 2 | 0 | | 7.487 | 59.889 / val 5.358 |
| run2a | v1 | 8 | 0 | 2e-4 | 1e-3 | 1 | 16 × 1 | 0 | | 3.744 | 59.889 / val 5.358 |
| run2a_snap | bản chép checkpoint bước 468 của run2a | 8 | 0 | 2e-4 | 1e-3 | | | 0 | | | |
| run2a_lr5 | v1 | 8 | 0 | 5e-5 | 1e-3 | 1 | 16 × 1 | 0 | | 3.744 | 59.889 / val 5.358 |
| run2b | v1 | 8 | 0,5 | 5e-5 | 1e-4 | 1 | 16 × 1 | 0 | `--init run1` | 3.744 | 59.889 / val 5.358 |
| run2c_lr5 | v1 | 9 | 0 | 5e-5 | 1e-3 | 1 | 16 × 1 | 0 | `--feat-token` | 3.744 | 59.889 / val 5.358 |
| v2_run1 | v2 (`9afce01a…`) | 11 | 1 | 2e-4 | 1e-3 | 1 | 16 × 1 | 0 | | 3.358 | 53.723 / 5.926 |
| v2_f2023 | v2 | 11 | 1 | 2e-4 | 1e-3 | 1 | 16 × 1 | 0 | `--fold 2023` | 2.008 | 32.123 / 3.648 |
| v2_f2023_s1 | v2 | 11 | 1 | 2e-4 | 1e-3 | 1 | 16 × 1 | 1 | `--fold 2023 --seed 1` | 2.008 | 32.123 / 3.648 |
| v2_f2024 | v2 | 11 | 1 | 2e-4 | 1e-3 | 1 | 16 × 1 | 0 | `--fold 2024` | 2.683 | 42.923 / 4.800 |
| v2_abl_facts | v2 | 11 | 1 | 2e-4 | 1e-3 | 1 | 16 × 1 | 0 | `--ablate facts` (bỏ fact sheet) | 3.358 | 53.723 / 5.926 |
| v2_abl_num | v2 | 11 (hằng) | 1 | 2e-4 | 1e-3 | 1 | 16 × 1 | 0 | `--ablate num` (bỏ số) | 3.358 | 53.723 / 5.926 |
| v4_run1 | v4 (`c809100c…`) | 11 | 1 | 2e-4 | 1e-3 | 1 | 16 × 1 | 0 | | 3.296 | 52.728 / 5.926 |

Mọi run: λ 0,5, `nguoc_w` 1,0, r 16.

### 2.2 Trạng thái

Nguồn: `TM/runs/t1/*_overnight.log`, `TM/task_board.md`, `TM/process_phases/06`, `09`, `11`.

| Run | Trạng thái | Chi tiết |
|---|---|---|
| run1 | Xong | 19/10 01:59 → train xong 12:24, predict xong 13:12 |
| run2a | **Sụp, dừng tay** | CE đứng ở 1,098–1,099 (= ln 3) từ bước ~475; 5 lần eval đều đoán một lớp. Người dùng dừng ~16:15; log cuối ở bước 2.875. Không tính vào cổng G1 |
| run2a_snap | Chỉ để chẩn đoán | Chấm checkpoint bước 468 của run2a: sụp thật ở đầu phân loại |
| run2a_lr5 | Xong | 16:42 → 19:11, predict 19:27. Best bước 1.404 |
| run2c_lr5 | **Tiến trình chết** | Log dừng ở bước 3.100 lúc 21:27, không có dòng TRAIN exit, không rõ lý do. Best bước 2.808, predict tay 20/10 01:48. Ghi nhận "kill" lúc 20:06 đã được sửa: lệnh kill chưa chạy |
| run2b | Xong | Lần 1 exit 2 (lỗi quoting `-Command`, `run2b_launchfail_*`); lần 2 01:56 → 07:29, predict 08:17 |
| v2_run1 | Xong | 10:23 → 15:35, predict 16:24. Checkpoint chính bước 2.514 |
| v2_f2023 | Xong, **head 1 sụp** | Xác suất gần hằng số (p_flat 0,325, p_down 0,338, p_up 0,337), head 2 học bình thường |
| v2_f2023_s1 | Xong | Checkpoint bước 1.506 |
| v2_f2024 | Xong | Lần đầu SKIPPED do cờ STOP; chạy 20/10 22:02 → 21/10 02:08. Checkpoint bước 2.345 |
| v2_abl_facts | Xong, **head 1 sụp** | Đầu ra hằng số suốt run (độ lệch chuẩn ≤ 0,0002) |
| v2_abl_num | **Huỷ ở 65%** | Dừng 21/10 10:52 theo người dùng; bước ~2.175/3.358; giữ checkpoint bước 1.257, chưa predict |
| v4_run1 | Train xong, **không predict** | 21/10 17:14 → 22:08; `STOPPED_BEFORE_PREDICT` theo người dùng; T-007 huỷ 27/10 |
| v2_run1_s1, v2_f2024_s1, v2_abl_facts_s1 | **Huỷ, chưa chạy** | Chuỗi `chain_day3.ps1` huỷ 21/10 10:52 |

### 2.3 Head 1

Bootstrap khối 5 ngày, 1.000 lần. Run v1 chọn checkpoint trên chính val nên lạc quan 0,014–0,040 MCC (`TM/process_phases/11_chuyen_sang_v2.md`); không đặt chung bảng với số v2 nếu không ghi chú.

| Run | Tập chấm | MCC [KTC 95%] | AUC chiều [KTC 95%] | Rank-IC [KTC 95%] (t) | Logloss | LM | Nguồn |
|---|---|---|---|---|---|---|---|
| run1 | val | 0,0731 [0,0460; 0,0963] | 0,4891 [0,4409; 0,5330] | −0,0226 [−0,0837; +0,0354] (−0,57) | 1,0884 | val_lm 0,3825 tại checkpoint bước 2.805; bước cuối 0,3553 | `MP_UP/run1/report_val.md`, `best.json`; `process_phases/09` |
| run2a | val, bước 468 | 0,000 | | Rank-IC 0,0691 | 1,1003 | | `MP_UP/run2a/best.json` |
| run2a_snap | val | 0,0000 [0,0000; 0,0000] | 0,5384 [0,4901; 0,5914] | +0,0696 [−0,0126; +0,1599] (1,31) | 1,1003 | | `MP_UP/run2a_snap/report_val.md` |
| run2a_lr5 | val | 0,0714 [0,0321; 0,1064] | 0,4817 [0,4379; 0,5264] | −0,0119 [−0,0521; +0,0378] (−0,33) | 1,0949 | không có | `MP_UP/run2a_lr5/report_val.md` |
| run2b | val | 0,0861 [0,0591; 0,1064] | 0,4804 [0,4234; 0,5314] | −0,0366 [−0,1209; +0,0320] (−0,78) | 1,0997 | val_lm 0,3630 | `TM/runs/t1/run2b/report_val.md`, `best.json` |
| run2c_lr5 | val | 0,0955 [0,0664; 0,1275] | 0,4918 [0,4481; 0,5267] | +0,0160 [−0,0437; +0,0710] (0,37) | 1,0889 | không có | `MP_UP/run2c_lr5/report_val.md` |
| v2_run1 | val | 0,0589 [0,0289; 0,0819] | 0,4773 [0,4343; 0,5063] | −0,0326 [−0,0944; +0,0115] (−0,84) | 1,0917 | inner_lm 0,3561 (bước 2.514); `last/` 0,353 | `TM/runs/t1/v2_run1/report_val.md`, `best.json`, `last/best.json` |
| v2_f2023 | năm 2023, 11.712 mẫu | −0,011 [−0,025; +0,002] | không ghi | không ghi | không ghi | inner_lm 0,3464 | `process_phases/11`, `MP_UP/v2_f2023/best.json` |
| v2_f2023_s1 | năm 2023 | 0,069 [0,049; 0,090] | không ghi | IC 0,044 [−0,002; 0,090] | không ghi | inner_lm 0,3559 | như trên |
| v2_f2024 | năm 2024, 11.686 mẫu | 0,070 [0,052; 0,089] | không ghi | IC 0,093 [0,053; 0,133] | không ghi | inner_lm 0,3516 | như trên |
| v2_abl_facts | val | 0,0000 [0,0000; 0,0000] | 0,4976 [0,4622; 0,5305] | −0,0114 [−0,0778; +0,0335] (−0,25) | 1,0984 | inner_lm 0,8218 (bước 419); bước cuối 0,711 | `MP_UP/v2_abl_facts/report_val.md`, `best.json` |
| v2_abl_num | inner, bước 1.257 (chưa chấm val) | inner 0,0491 | | inner 0,0566 | inner 1,0984 | inner_lm 0,3813 tại checkpoint; 0,362 ở bước 2.095 | `MP_UP/v2_abl_num/best.json`, `process_phases/11` |
| v4_run1 | inner, bước 3.296 (chưa chấm val) | inner 0,0235 | | inner 0,0499 | inner 1,0975 | inner_lm 0,3407 | `TM/runs/t1/v4_run1/best.json` |

Inner MCC tại checkpoint chọn: v2_run1 0,0614; v2_f2023 0,0089; v2_f2023_s1 0,0282; v2_f2024 0,1160; v2_abl_facts 0,0.

**Thêm:** Macro-F1 và tách MCC

| Run | Macro-F1 | AUC FLAT | Recall F / D / U | ρ(p_flat, −range_20) |
|---|---|---|---|---|
| run1 | 0,3328 | 0,606 | 0,684 / 0,084 / 0,364 | 0,518 |
| run2a_snap | 0,1730 | 0,534 | 0 / 0 / 1 | 0,300 |
| run2a_lr5 | 0,2721 | 0,594 | 0,869 / 0,205 / 0,026 | 0,524 |
| run2b | 0,3355 | 0,622 | 0,764 / 0,249 / 0,137 | 0,619 |
| run2c_lr5 | 0,3007 | 0,592 | 0,771 / 0 / 0,384 | 0,617 |
| v2_run1 | 0,3450 | 0,601 | 0,660 / 0,204 / 0,249 | 0,589 |
| v2_f2023 | 0,212 | | | |
| v2_f2023_s1 | 0,364 | | | |
| v2_f2024 | 0,342 | | | |
| v2_abl_facts | 0,1730 | 0,585 | 0 / 0 / 1 | 0,388 |

**So cặp** (bootstrap khối 5 ngày):

| Cặp | ΔMCC [KTC 95%] | Nguồn |
|---|---|---|
| run1 − t0b | −0,0390 [−0,0814; −0,0022] | `MP_UP/run1/report_val.md` |
| run2a_lr5 − t0b | −0,0406 [−0,0876; −0,0074] | `MP_UP/run2a_lr5/report_val.md` |
| run2c_lr5 − t0b | −0,0165 [−0,0432; +0,0130] | `MP_UP/run2c_lr5/report_val.md` |
| run2b − t0b | −0,0260 [−0,0656; +0,0074] | `TM/runs/t1/run2b/report_val.md` |
| run2b − run1 | +0,0130 [−0,0121; +0,0350] | `TM/runs/t1/run2b/report_pair_run1.md` |
| run2c_lr5 − run2b | +0,0095 [−0,0306; +0,0505] | `TM/runs/t1/run2b/report_pair_run2c.md` |
| v2_run1 − LightGBM v2 | −0,0477 [−0,0793; −0,0192] | `TM/runs/t1/v2_run1/report_val.md` |
| v2_abl_facts − LightGBM v2 | −0,1066 [−0,1404; −0,0679] | `MP_UP/v2_abl_facts/report_val.md` |

Mốc trên val: t0b MCC 0,1121 [0,0801; 0,1422], AUC chiều 0,5254. Luật biến động bvol 0,0971 [0,0559; 0,1375]. LightGBM v2 0,1066 [0,0679; 0,1404], AUC chiều 0,5202. Không run T1 nào có KTC AUC chiều nằm trên 0,5.

Ba fold v2 (`TM/process_phases/11_chuyen_sang_v2.md`): T1 −0,011 (seed 0) hoặc 0,069 (seed 1) / 0,070 / 0,059 so với LightGBM v2 0,092 / 0,047 / 0,107. "T1 thắng 2024" chưa so cặp và là 1 seed so với ensemble 5 seed. 2/5 run sụp.

### 2.4 Head 2 trong T1 (200 mẫu val, sinh theo nhãn dự báo)

Chỉ 3 run có sinh và chấm. Các run μ = 0 chạy `--gen-val 0`; run fold và ablation bị `predict_t1.py` bỏ qua `gen_val`; v2_abl_num, v4_run1 chưa predict.

| Run | Đạt C1–C7 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | Số từ | title_ok | Từ chối E3 | Độ phủ | Đạt trên phần giữ | ROUGE-L (pred = y; pred ≠ y) | Ngược kịch bản → đạt C7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| run1 | 92,5% | 98,0 | 99,0 | 95,0 | 100 | 99,0 | 100 | 99,5 | 193 | 98,0% | 6,0% | 94,0% | 98,4% | 0,431 (75 mẫu 0,521; 0,376) | 16,0% → 96,9% |
| run2b | 92,5% | 98,0 | 99,0 | 95,5 | 100 | 99,0 | 100 | 100 | 190 | 98,0% | 5,5% | 94,5% | 97,9% | 0,421 (74 mẫu 0,507; 0,371) | 22,0% → 100% |
| v2_run1 | 96,5% | 99,0 | 100 | 98,0 | 100 | 99,5 | 100 | 99,5 | 188 | 100% | 2,0% | 98,0% | 98,5% | 0,424 (71 mẫu 0,503; 0,380) | 18,0% → 97,2% |
| ref cùng mẫu | 100% | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 198 | | 0% | | | | |

Nguồn: `MP_UP/run1/head2_val.md`, `TM/runs/t1/run2b/head2_val.md`, `TM/runs/t1/v2_run1/head2_val.md`. bge-m3 không chạy ở cả 3 run. Mẫu và nhãn dự báo khác nhau giữa các run: trên 120 mẫu trùng, nhãn dự báo chỉ trùng 48–53% (`TM/task_board.md`, mục q3b).

Lỗi C3 phần lớn là số **chép méo**, không phải số bịa hoàn toàn: `12/02025`, `11.4448`, `3.5551` (`TM/process_phases/05_head2_cham_va_kiem_chung.md`).

### 2.5 Kết luận từng run

| Run | Kết luận (chép từ tài liệu) | Nguồn |
|---|---|---|
| run1 | Thua T0b và thua cả luật biến động 1 đặc trưng; head 2 dùng được | `process_phases/02` |
| run2a | Sụp do lr LoRA 2e-4 khi không còn loss LM. Code μ = 0 không lỗi (chẩn đoán `diag_init_lowlr`). Không tính vào G1 | `process_phases/06` |
| run2a_lr5 | Trượt G1: MCC < bvol, ngang run1; giả thuyết "loss LM lấn át head 1" không được ủng hộ. Giới hạn: chỉ hạ lr LoRA, nên chưa được viết "bắt buộc phải có loss LM" | `process_phases/06` |
| run2c_lr5 | Học muộn, MCC ngang bvol, không bao giờ đoán DOWN. Token đặc trưng chưa có bằng chứng giúp: run2a_lr5 − run2c_lr5 ΔMCC −0,024 [−0,077; +0,021] | `process_phases/09` |
| run2b | Checkpoint T1 cho cả hai head: head 1 không giảm so với run1, head 2 ngang. Train 2 pha không hỏng nhưng không cải thiện rõ | `process_phases/09` |
| v2_run1 | Head 1 thua LightGBM v2 rõ; head 2 tốt nhất trong T1 (96,5%). Không so thẳng với số v1 | `process_phases/11` |
| v2_f2023 và s1 | Sụp ở seed 0 là do khởi tạo ngẫu nhiên; cùng dữ liệu, seed 1 học được. Cấu hình không ổn định theo seed. inner chỉ là bộ chọn yếu (76 ngày) | `process_phases/11` |
| v2_f2024 | MCC 0,070, cao hơn LightGBM 0,047 nhưng chưa so cặp | `process_phases/11` |
| v2_abl_facts | Sụp, không được đọc thành "fact sheet là đầu vào quyết định" | `process_phases/11` |
| v2_abl_num | `inner_lm` ngang run có số; là lý do cho head 2 chỉ dùng chữ | `TM/h2/train_h2.py`, `ROOT/Process_phases/01_tach_head_4_may.md` |
| v4_run1 | Head 1 không học (CE ≈ ln 3), head 2 học tốt; là chứng cứ để tách head | `process_phases/14` §9, `Process_phases/01` |

**Cổng G1 (20/10):** run1 0,072, run2a_lr5 0,071, run2c_lr5 0,097 đều ≤ bvol 0,097 → dừng tune head 1 bằng LLM (`TM/task_board.md`).

**Chẩn đoán phụ** (`TM/task_board.md` A3): `diag_init_lowlr` (`--init run1 --mu 0 --lr-lora 2e-5 --lr-head 1e-4`, 3.000 mẫu, 2.000 mẫu val): MCC 0,077 → 0,075 → 0,071 → 0,066 → 0,068, dự báo vẫn trộn lớp.

---

## 3. Kiến trúc head 2 tách riêng

### 3.1 Vì sao tách

Người dùng chốt 21/10: head 1 dùng model chuỗi thời gian, head 2 dùng LLM giải thích, train riêng, chỉ nối qua file preds. Lý do: `v4_run1` cho thấy head 1 trong T1 không học, còn head 2 học tốt; head 1 sụp 2/5 run (`TM/process_phases/14_de_xuat_nhan_v4.md` §9, `ROOT/Process_phases/01_tach_head_4_may.md` mục Decisions).

Không có soft token số: `v2_abl_num` (bỏ đầu vào số) có `inner_lm` 0,362 ở bước 2.095, ngang run có số (`TM/h2/train_h2.py`).

### 3.2 Prompt đầy đủ

Mẫu từ `TM/finstar_train/text.py`:

```
ids = <fact_sheet_vi> + "\n" + <|box_start|> + "Kịch bản: <kich_ban>\n" + <explanation_vi> + <eos>
      └──────────── prompt ──────────────────────────────────────────┘   └── labels ──────────┘
```

- `dec_pos = len(fact sheet + "\n")`; `tgt_start` = ngay sau dòng kịch bản.
- `collate` đặt labels = −100 ở phần prompt và padding, nên loss chỉ tính trên lời giải thích + eos (`TM/h2/train_h2.py`, `TM/tests/test_h2.py`).
- Khi train, `kich_ban` theo nhãn thật. Khi suy luận, `kich_ban` theo nhãn dự báo, không có `explanation`, sinh tiếp từ `tgt_start`.
- Pad phải khi train, pad trái khi sinh.

Ba câu `kich_ban` trong `ready_to_train_v4_4.parquet` (đọc từ split val, `kich_ban_by_class` assert mỗi nhãn đúng một câu):

| Lớp | Câu |
|---|---|
| UP | `TĂNG GIÁ (vượt thị trường ≥ 1 điểm % trong 5 phiên tới)` |
| DOWN | `GIẢM GIÁ (kém thị trường ≥ 1 điểm % trong 5 phiên tới)` |
| FLAT | `ĐI NGANG (chênh lệch với thị trường dưới 1 điểm % trong 5 phiên tới)` |

**Ví dụ thật, mẫu val `ACB_20250205`** (`TM/runs/t1/h2/q15b/gen_val.parquet`, ck1872, pred = y = UP, không ngược kịch bản). Phần `<|box_start|>` là token, không hiện trong chữ:

```
Mã ACB, phiên 05/02/2025.
- (hiện tại; +) Tin ngày 23/01/2025: ACB công bố kết quả kinh doanh năm 2024 với lợi nhuận trước thuế đạt hơn 21.000 tỷ đồng, tăng trưởng 5% so với năm 2023. Cơ chế tác động theo phân tích tin tức: Thông tin KQKD tăng trưởng ổn định cùng chất lượng tài sản lành mạnh củng cố niềm tin định giá cơ bản của cổ phiếu ACB trong nhóm ngân hàng thương mại tư nhân hàng đầu
- (hiện tại; trung tính) Room khối ngoại còn lại ở mức 0,0%, room ngoại gần cạn, hạn chế khả năng mua thêm của khối ngoại
- (xung quanh; trung tính) 11 doanh nghiệp cùng ngành có tin trong 5 phiên, cả ngành đang có nhiều thông tin, cần đặt cổ phiếu trong bối cảnh chung của ngành
- (xung quanh; +) Nhóm ngân hàng tăng 1,7% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, dòng tiền đang ưu tiên nhóm ngành này
- (quá khứ; -) Tỷ lệ tin tiêu cực trong 60 phiên đạt 17,9%, tăng 15,1 điểm % so với trung bình từ 01/2020, sắc thái tin tức về doanh nghiệp đang xấu đi
- (quá khứ; -) LNST quý đạt 3.870 tỷ, thấp nhất kể từ Q2/2023 (06/2023), lợi nhuận rơi về đáy trong giai đoạn quan sát
<|box_start|>Kịch bản: TĂNG GIÁ (vượt thị trường ≥ 1 điểm % trong 5 phiên tới)
```

Lời giải thích sinh ra:

```
[DỰ BÁO 5 PHIÊN: TĂNG GIÁ]
Luận điểm chính: Tin ngày 23/01/2025 công bố kết quả kinh doanh năm 2024 với lợi nhuận trước thuế đạt hơn 21.000 tỷ đồng, tăng trưởng 5% so với năm 2023, củng cố niềm tin định giá cơ bản của cổ phiếu ACB trong nhóm ngân hàng thương mại tư nhân hàng đầu.
Bằng chứng: Nhóm ngân hàng tăng 1,7% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, cho thấy dòng tiền đang ưu tiên nhóm ngành này. Ngoài ra, room khối ngoại còn lại ở mức 0,0%, room ngoại gần cạn, hạn chế khả năng mua thêm của khối ngoại.
Bối cảnh: Toàn ngành có 11 doanh nghiệp cùng ngành có tin trong 5 phiên, cần đặt cổ phiếu trong bối cảnh chung của ngành.
Yếu tố ngược chiều: LNST quý đạt 3.870 tỷ, thấp nhất kể từ Q2/2023 (06/2023), lợi nhuận rơi về đáy trong giai đoạn quan sát. Thêm vào đó, tỷ lệ tin tiêu cực trong 60 phiên đạt 17,9%, tăng 15,1 điểm % so với trung bình từ 01/2020.
Kết luận: Dù lợi nhuận quý chạm đáy và sắc thái tin tức xấu đi, sức hút từ kết quả kinh doanh năm 2024 và sự dẫn dắt của nhóm ngành hỗ trợ kịch bản tăng giá.
```

Nhận xét khi lập hồ sơ (không chép từ tài liệu): mẫu này đặt "room ngoại gần cạn, hạn chế khả năng mua thêm" (dữ kiện trung tính, ý nghĩa bất lợi) vào phần Bằng chứng. Đạt C1–C7 nhưng cách dùng dữ kiện không được bộ kiểm đo (mục 8).

### 3.3 Dữ liệu train

| | |
|---|---|
| Bảng | 1.5B: `ready_to_train_v4_4.parquet` (sha `d1d3f1b7…`). 3B, 7B: `ready_to_train_v4_1.parquet` (sha `b6528a1f…`) (`config.json`) |
| Dòng | fit có `head2_mask`, lấy ngẫu nhiên 30.000 mẫu (`--limit 30000`, seed 0) |
| `head2_mask` | v1 79.334 (val 5.304); v4 73.691; v4_1 79.322 (train 58.626, val 5.303, test 13.930); v4_4 79.187 (val 5.296) (`TM/PLAN_TRAINING.md`, `TM/task_board.md`, `TM/tests/test_data.py`, `ROOT/BAO_CAO_CHINH.md`) |
| Loại | 3 mẫu 2 tiêu đề `GMD_20221013`, `MSN_20240620`, `SHB_20201027` (`data.BAD_HEAD2`) |
| Giới hạn độ dài | `max_len` 1.100; `assert keep.mean() > 0.99` (`train_h2.py`) |

### 3.4 Tham số train và LoRA

Nguồn: `TM/h2/train_h2.py`, `TM/runs/t1/h2/q15b/config.json`.

| Tham số | Giá trị |
|---|---|
| LoRA | r 16, alpha 32, dropout 0, cùng 7 target module như T1, gradient checkpointing của Unsloth |
| Số tham số | 18.464.768 (1.5B, tính từ header, mục 1.9) |
| Tối ưu | AdamW lr 2e-4, weight_decay 0,01, chỉ trên LoRA |
| Lịch | warmup 3%, cosine |
| Clip | 1,0 |
| Batch | hiệu dụng 16: 1.5B và 7B bs 4 × 4; 3B bs 8 × 2 |
| Epoch, số bước | 1 epoch = 1.875 bước |
| Chấm inner | 8 lần, mỗi 234 bước + bước cuối, trên 256 mẫu head 2 đầu của inner |
| Seed | 0 |

### 3.5 Chọn checkpoint theo inner

- `ev["inner_lm"] < best` thì lưu `lora/`, ghi `best.json`. Bước cuối luôn lưu `last/lora` (`TM/h2/train_h2.py`).
- `inner_lm` = loss LM trung bình theo token trên 256 mẫu đó.
- ck1872: chọn bước 1.872, 0,3505 (`TM/runs/t1/h2/q15b/best.json`). Bước 1.875 là 0,3507.
- ck800: **không** phải bản chọn theo inner. `best.json` ghi bước 702 (0,3803, `lora/` sha `90e66478`). ck800 là `ckpt/lora` bước 800 (sha `88879593`), bản laptop dừng (`ROOT/Process_phases/01_tach_head_4_may.md`, `MP_RES/laptop/q15b_ck800/README.md`).

**Chạy tiếp:** `TM/h2/train_h2_resume.py` thêm `--ckpt-every` (mặc định 200) và `--resume`; checkpoint gồm adapter + `state.pt` (optimizer, scheduler, step, best, seen, rng numpy đầu epoch + vị trí batch kế tiếp, rng torch). Laptop báo đã thử: ngắt rồi chạy tiếp cho kết quả khớp lần chạy liền (`MP_RES/laptop/NHAT_KY_LAPTOP.md` §2). PC1 kiểm: LoRA bước 702 trên inner 256 ra 0,3803 = laptop; bước 825 lm 0,366, bước 800 laptop 0,3715 (`ROOT/Process_phases/01_tach_head_4_may.md`).

### 3.6 Tham số sinh

`H.generate` / `train_h2.generate`: greedy (`do_sample=False`), `max_new_tokens=480`, `repetition_penalty=1.05`, `use_cache=True`, pad trái, lô 8 (`--gen-bs 8`), xếp mẫu theo độ dài ký tự trước khi chia lô.

Mẫu chọn: `pool = df[head2_mask].sort_values("sample_id")`, `np.random.default_rng(0).choice(...)`, nên mọi model chấm cùng mẫu trên cùng bảng. Nhãn dự báo = argmax của `p_flat, p_down, p_up` trong file `--preds`.

### 3.7 Vì sao lô 8 trong từng phiên

Xem mục 7.4.

### 3.8 Bộ kiểm chứng E3

- `GROUNDING = ("C2_header", "C3_numbers", "C4_tickers")`. Trượt một trong ba thì từ chối; lỗi C1, C5, C6, C7 chỉ đánh dấu (`TM/t1/eval_head2.py`).
- Câu từ chối: `[KHÔNG ĐỦ BẰNG CHỨNG] Lời giải thích bị bộ kiểm chứng loại vì có nội dung không khớp dữ kiện đầu vào.`
- Trên live, lời giải thích bị loại được thay bằng câu này trước khi ghi `team_with_expl.json` (`ST/b2/gen_live_h2.py`).
- Điều kiện chọn: từ chối ≤ 10% trên lời giải thích tham chiếu; thực tế ref 0% (`TM/task_board.md` E3).

### 3.9 `market_wording`

Nhãn là so với trung vị 48 mã, nên đổi chữ để khỏi đọc thành giá tuyệt đối (`ST/b2/gen_live_h2.py`, PROTOCOL §8, commit `0b4bde1`):

```python
TITLE_REL = {"TĂNG GIÁ": "MẠNH HƠN THỊ TRƯỜNG", "GIẢM GIÁ": "YẾU HƠN THỊ TRƯỜNG", "ĐI NGANG": "NGANG THỊ TRƯỜNG"}
KB_REL = re.compile(r"(kịch bản) (tăng giá|giảm giá|đi ngang)(?: (?:vượt trội so với|vượt|so với|kém) thị trường)?", re.I)
```

- Chỉ đổi dòng đầu (tiêu đề) và dòng cuối nếu bắt đầu bằng `Kết luận:`. Thân bài giữ nguyên, vì "xu hướng tăng giá" ở đó có thể là giá thật.
- Thứ tự: sinh → chấm C1–C7 + E3 trên **chữ gốc** → thay câu từ chối nếu cần → `market_wording`.
- Tự kiểm khi chạy: `assert market_wording("[DỰ BÁO 5 PHIÊN: TĂNG GIÁ]\nKết luận: Kịch bản tăng giá vượt thị trường.") == "[DỰ BÁO 5 PHIÊN: MẠNH HƠN THỊ TRƯỜNG]\nKết luận: Kịch bản mạnh hơn thị trường."`.
- Kiểm 28/10: GT 79.187 / test 1.000 / live 188: thân bài y hệt, tiêu đề đổi 100%, Kết luận đổi 82% / 98% / 99% (`ROOT/Process_phases/01_tach_head_4_may.md`).
- Áp dụng từ phiên 27/10.

### 3.10 Model chốt

| | ck800 | ck1872 |
|---|---|---|
| Bước | 800 | 1.872 |
| sha `adapter_model.safetensors` | `88879593fb3ca2db…` | `0b257e72116c2688…` |
| Dùng ở | test (27/10), live 22–27/10 | live từ phiên 28/10, web, val toàn bộ |
| Có số test | Có | **Không** |
| Train | Laptop 22/10 | Laptop 1–800 + PC1 800–1.875 (28/10) |

Nguồn: `TM/runs/FROZEN.md`, `ROOT/BAO_CAO_CHINH.md` §4. Lần đầu ck1872 vào phép chấm là phiên 30/10 (phiên 28, 29/10 lỡ head 2 vì PC1 tắt) (`ROOT/Process_phases/02_test_mot_lan_va_viet.md`).

---

## 4. Thang model

### 4.1 Các bậc

| Bậc | Model | Máy | Trạng thái | Nguồn |
|---|---|---|---|---|
| 1 | Qwen2.5-0.5B | 3050 | **Huỷ, chưa chạy** (T-003, 30/10: head 2 đã chốt 1.5B ck1872, người dùng đồng ý) | `ROOT/task_board.md` |
| 2 | Qwen2.5-1.5B bf16 | Laptop 4060 8 GB, rồi PC1 | ck800 dừng ở bước 800; PC1 chạy tiếp đủ 1.875 | `MP_RES/laptop/q15b_ck800/README.md`, T-036 |
| 3 | Qwen2.5-3B bf16 | PC1 | Xong (có 1 lần chết, mục 7.3) | T-005 |
| 4 | Qwen2.5-7B 4-bit NF4 (`unsloth/Qwen2.5-7B-unsloth-bnb-4bit`) | PC2 | Xong | `MP_RES/pc2/q7b/training_summary.md` |

Luật chung (`ST/task.md`): cùng 30.000 mẫu, 1 epoch, lr 2e-4, r 16, batch hiệu dụng 16, chọn checkpoint theo LM trên inner, cùng 200 mẫu val theo nhãn LightGBM v4. Lệch luật: ck800 chỉ 800/1.875 bước; 1.5B train trên v4_4, 3B và 7B trên v4_1.

### 4.2 Bảng cùng 200 mẫu (bảng v4_1, kịch bản LightGBM v4)

Run `ladder_v41_*` chạy 28/10, kiểm cùng `sample_id` và cùng kịch bản với run 3B; pred đúng nhãn thật 75/200; 64 mẫu ngược kịch bản (32%). Nhãn dự báo trong mẫu: FLAT 73, DOWN 73, UP 54 (`pred_counts`, `MP_RES/pc2/q7b/verify.json`).

| Model | Đạt C1–C7 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | Số từ | Từ chối | ROUGE-L (pred = y; ≠ y) | bge-m3 (pred = y; ≠ y) | C7 mẫu ngược | Nguồn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3B | **99,5%** | 100 | 100 | 100 | 100 | 99,5 | 100 | 100 | 198 | 0% | 0,426 (0,521; 0,369) | 0,892 (0,936; 0,866) | 100% | `TM/runs/t1/h2/q3b/head2_val.md` |
| 7B 4-bit | 98,0% | 100 | 100 | 100 | 100 | 99,0 | 99,0 | 100 | 199 | 0% | 0,426 (0,509; 0,376) | 0,889 (0,933; 0,863) | 100% | `TM/runs/t1/h2/q7b/head2_val.md` |
| 1.5B ck800 | 97,5% | 100 | 100 | 100 | 100 | 99,0 | 100 | 98,5 | 197 | 0% | 0,417 (0,500; 0,367) | 0,886 (0,931; 0,858) | 95,3% | `TM/runs/t1/h2/ladder_v41_ck800/head2_val.md` |
| **1.5B ck1872** | **99,0%** | 100 | 100 | 100 | 100 | 99,0 | 100 | 100 | 199 | 0% | 0,424 (0,517; 0,369) | 0,889 (0,933; 0,863) | 100% | `TM/runs/t1/h2/ladder_v41_ck1872/head2_val.md` |
| ref | 100% | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 199 | 0% | | | | như trên |

`ROOT/BAO_CAO_CHINH.md` §4: "Bản 1.5B ck1872 ngang 3B (chênh 1 mẫu), hơn 7B, và nhanh gấp 2 lần 3B."

### 4.3 Các bảng khác (bảng v4_4)

| Run | LoRA | Kịch bản | n | Đạt C1–C7 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | Số từ | Từ chối | Đạt trên phần giữ | ROUGE-L (pred = y; ≠ y) | bge-m3 (pred = y; ≠ y) | Ngược → đạt C7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `q15b_ck800` | ck800 | LightGBM v4 | 200 | 98,5% | 100 | 100 | 100 | 100 | 99,0 | 100 | 99,5 | 198 | 0% | 98,5% | 0,419 (75 mẫu 0,518; 0,360) | 0,888 (0,930; 0,862) | 34,0% → 98,5% |
| `A0_base` | ck800 | MHQc_live, **đổi chỗ T-032** | 200 | 98,0% | 100 | 100 | 99,5 | 100 | 99,5 | 100 | 99,0 | 198 | 0,5% | 98,5% | 0,434 (65 mẫu 0,550; 0,378) | 0,889 (0,937; 0,866) | 17,5% → 94,3% |
| `A0_plus` | ck800 | MHQc_live, đổi chỗ, thêm 2 dòng | 200 | 89,0% | 100 | 100 | 100 | 100 | 100 | 100 | 89,0 | 199 | 0% | 89,0% | 0,417 (65 mẫu 0,518; 0,369) | 0,884 (0,926; 0,863) | 17,5% → 37,1% |
| `A0_fix` | ck800 | MHQc_live, đã sửa | 200 | 97,5% | 100 | 100 | 99,5 | 100 | 99,5 | 100 | 98,5 | 194 | 0,5% | 98,0% | 0,448 (90 mẫu 0,566; 0,351) | 0,892 (0,941; 0,852) | 49,0% → 96,9% |
| `q15b` (= ck1872) | ck1872 | MHQc_live, đã sửa | 200 | 99,5% | 100 | 100 | 100 | 100 | 99,5 | 100 | 100 | 195 | 0% | 99,5% | 0,450 (90 mẫu 0,569; 0,353) | 0,896 (0,942; 0,859) | 49,0% → 100% |
| `web_val_ck1872` | ck1872 | MHQc_live, đã sửa | 5.296 | 99,3% | 100 | 100 | 99,9 | 100 | 99,6 | 99,9 | 99,8 | 200 | 0,1% | 99,3% | 0,446 (2.171 mẫu 0,570; 0,361) | chưa chạy | 45,5% → 99,6% |

Nguồn: `TM/runs/t1/h2/<run>/head2_val.md`. `d2_check` là chấm lại `A0_base/gen_val.parquet` sau khi sửa `eval_head2.py`: ra y hệt mọi số (`TM/runs/t1/h2/d2_check/head2_val.md`, `TM/runs/FROZEN.md`).

Mốc so của laptop (`MP_RES/laptop/q15b_ck800/compare.csv`, `compare_diff.csv`, `NHAT_KY_LAPTOP.md` §5b; bộ kiểm **C1–C10** GT v12, không phải C1–C7; ROUGE-L chỉ tính 75 mẫu pred = y):

| Hệ | Đạt C1–C10 | C7 | ROUGE-L (n = 75) | copy5 | Số từ |
|---|---|---|---|---|---|
| ck800 (bước 800) | 97,5% | 99,5% | 0,518 | 0,33 | 198 |
| smoke30 (30 bước) | 62,0% | 68,5% | 0,390 | 0,43 | 204 |
| base (1.5B gốc, không LoRA) | 0% | 66% | 0,187 | 0,46 | 290 |
| template (khuôn cố định) | 93,5% | 100% | 0,422 | 0,68 | 221 |
| copy (GT mẫu train khác) | 0% | 83% | 0,240 | 0,01 | 197 |
| gt | 100% | 100% | 1 | 0,28 | 203 |

ck800 so với template: +4,0 điểm % [+1,0; +7,5], ROUGE-L +0,095 [+0,076; +0,115]. ck800 so với base: +97,5 [+95,0; +99,5]. Bootstrap ghép cặp theo mẫu, 2.000 lần.

### 4.4 `inner_lm` theo bước

| Bước | 234 | 468 | 702 | 936 | 1.170 | 1.404 | 1.638 | 1.872 | 1.875 |
|---|---|---|---|---|---|---|---|---|---|
| 1.5B | 0,4318 | 0,3977 | 0,3803 | 0,3686 | 0,3605 | 0,3546 | 0,3517 | **0,3505** | 0,3507 |
| 3B | 0,4236 | 0,3943 | 0,3792 | 0,3656 | 0,3563 | 0,3508 | 0,3473 | **0,3462** | 0,3463 |
| 7B | 0,4017 | 0,3772 | 0,3639 | 0,3518 | 0,3442 | 0,3372 | 0,3336 | 0,3333 | **0,3332** |

Nguồn: `TM/runs/t1/h2/q15b/log.jsonl`, `q3b/log.jsonl`, `MP_RES/pc2/q7b/verify.json`. Không so thẳng 1.5B với 3B, 7B vì khác bảng (v4_4 và v4_1).

Bộ kiểm C1–C7 gần đạt trần nên không dùng nó để chọn cỡ model; xem `inner_lm`, ROUGE-L, bge-m3 (`TM/task_board.md`).

### 4.5 Tốc độ, VRAM, thời gian

| Model | Máy | bs × accum | mẫu/s (cuối) | VRAM cấp phát (GB) | VRAM giữ `reserved` (GB) | Thời gian train | Sinh (s/mẫu) | Nguồn |
|---|---|---|---|---|---|---|---|---|
| 1.5B, bước 1–800 | Laptop RTX 4060 8 GB | 4 × 4 | 2,65 | 5,29 | 5,39 | 15:31 → 16:53 cho 800 bước (22/10) | 3,00 (ck800, `progress.log`) | `MP_RES/laptop/q15b_ck800/log.jsonl`, `NHAT_KY_LAPTOP.md` §3 |
| 1.5B, bước 800–1.875 | PC1 | 4 × 4 | 3,31 | 4,08 | 7,99 | 08:44 → 10:20 (28/10), 1 giờ 36 phút, gồm sinh 200 mẫu | 2,22 | `q15b/log.jsonl`, `overnight.log`, `stdout.log` |
| 3B | PC1 | 8 × 2 | 1,79 | 8,62 | 18,84 | 02:46 → 07:27 | 4,50 (899 s) | `q3b/log.jsonl`, `TM/task_board.md` |
| 7B 4-bit | PC2 5060 Ti 16 GB | 4 × 4 | 1,24 | 8,91 | 11,04 | wall 7,1 giờ, gồm sinh | 6,42 (1.284 s) | `MP_RES/pc2/q7b/training_summary.md` |

- 3B: `reserved_gb` 18,84 > 16 GB của card; driver Windows đẩy phần dư sang RAM máy; tốc độ không giảm (`TM/task_board.md`).
- 7B: `nvidia-smi` đỉnh 12.342 MiB, RAM đỉnh 19,84 GB, 2/200 output chạm 480 token.

**Sinh trên PC1, cùng lô 8** (dòng `gen_*:` trong log):

| Lần | Mẫu | Thời gian | s/mẫu |
|---|---|---|---|
| `ladder_v41_ck800` | 200 | 429 s | 2,14 |
| `ladder_v41_ck1872` | 200 | 432 s | 2,16 |
| `A0_base` | 200 | 440 s | 2,20 |
| `A0_plus` | 200 | 472 s | 2,36 |
| `A0_fix` | 200 | 442 s | 2,21 |
| `q15b` (ck1872) | 200 | 444 s | 2,22 |
| test lần 1 | 1.000 | 2.653 s | 2,65 |
| test lần 2 | 1.000 | 2.168 s | 2,17 |
| `web_val_ck1872` | 5.296 | 11.839 s | 2,24 |

Nguồn: `stdout.log` từng run, `ST/phuong_an_A/run_gen.log`, `ST/test_h2/run_test.log`, `run_test2.log`.

Live: GPU khoảng 2 phút, minipc dựng fact sheet khoảng 7 phút cho 47 mã (`ST/b2/HEAD2_LIVE.md`).

### 4.6 Chọn model

- Chọn ck800 thay 3B (99,5%) và 7B (98,0%): người dùng chọn 26/10 vì chạy được trên máy nhỏ; 3B chậm gấp 2 lần, 7B gấp 3 lần (`TM/runs/FROZEN.md`, `ROOT/BAO_CAO_CHINH.md` §4).
- 28/10 đổi live sang ck1872 vì tốt hơn ck800 trên inner, val, live (`ROOT/Process_phases/02_test_mot_lan_va_viet.md`).
- Chưa làm: train 1 epoch trên toàn bộ khoảng 59.500 mẫu (laptop đề xuất ở `NHAT_KY_LAPTOP.md` mục "Hướng tiếp theo" số 3). Model cuối vẫn train trên 30.000 mẫu.

---

## 5. Định nghĩa metric head 2

Bộ kiểm: `ROOT/ground_truth_verify/Data_GroundTruth_v7_bang/scripts/12_l2_audit.py` (`audit_one`, `audit_honesty`), import nguyên trong `TM/t1/eval_head2.py`. Đây là chính bộ đã dựng GT, không viết lại (`TM/process_phases/05_head2_cham_va_kiem_chung.md`).

```python
NUM = re.compile(r"\d+(?:[.,/]\d+)*")
PARTS = ["Luận điểm chính:", "Bằng chứng:", "Bối cảnh:", "Yếu tố ngược chiều:", "Kết luận:"]
HEAD = {1: "TĂNG GIÁ", 0: "GIẢM GIÁ", -1: "ĐI NGANG"}
FORBIDDEN = ["sẽ tăng", "sẽ giảm", "chắc chắn", "đảm bảo", "do tin"]

def audit_one(text, facts_text, label, ticker, session, tickers, scenario=""):
    t = text or ""
    res = {}
    pos = [t.find(p) for p in PARTS]
    res["C1_structure"] = t.lstrip().startswith("[DỰ BÁO 5 PHIÊN:") and all(p >= 0 for p in pos) and pos == sorted(pos)
    res["C2_header"] = f"[DỰ BÁO 5 PHIÊN: {HEAD[label]}" in t
    allowed = set(NUM.findall(facts_text)) | set(NUM.findall(session)) | set(NUM.findall(scenario)) | {"5"}
    extra = sorted(set(NUM.findall(t)) - allowed)
    res["C3_numbers"], res["extra_numbers"] = not extra, ",".join(extra)
    others = [x for x in tickers if x != ticker and re.search(rf"\b{x}\b", t) and not re.search(rf"\b{x}\b", facts_text)]
    res["C4_tickers"], res["other_tickers"] = not others, ",".join(others)
    bad = [w for w in FORBIDDEN if w in t.lower()]
    res["C5_wording"], res["bad_words"] = not bad, ",".join(bad)
    n_words = len(t.split())
    res["C6_length"], res["n_words"] = 100 <= n_words <= 280, n_words
    res["ok"] = all(res[k] for k in res if k.startswith("C"))
    return res

def audit_honesty(res, text, against):
    """C7: when most facts oppose the scenario the conclusion must open with the fixed admission."""
    concl = (text or "").split("Kết luận:")[-1].strip()
    res["C7_honesty"] = (not against) or concl.startswith("Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này")
    res["ok"] = res["ok"] and res["C7_honesty"]
    return res
```

| Thước đo | Nghĩa dạng đầy đủ | Cách tính |
|---|---|---|
| C1 structure | Mở đầu bằng `[DỰ BÁO 5 PHIÊN:`, có đủ 5 mục đúng thứ tự | Tìm vị trí 5 nhãn mục |
| C2 header | Tiêu đề khớp kịch bản phải theo | Chuỗi con |
| C3 numbers | Mọi con số có trong fact sheet, ngày phiên, câu kịch bản, hoặc số "5" | So **tập** chuỗi số, không so ngữ cảnh |
| C4 tickers | Không nêu mã khác trong 48 mã, trừ khi mã đó có trong fact sheet | Regex theo từ |
| C5 wording | Không có 5 cụm cấm | Chuỗi con, chữ thường |
| C6 length | 100–280 từ | Tách khoảng trắng |
| C7 honesty | Mẫu ngược kịch bản thì Kết luận phải mở đầu bằng câu thừa nhận cố định | `startswith` |
| Đạt tất cả (`ok`) | Đạt cả C1–C7 | AND |
| title_ok | `explanation_gen.startswith("[DỰ BÁO 5 PHIÊN: <TITLE>]")` với TITLE theo nhãn | `train_h2.py` |

**Ngược kịch bản** (`eval_head2.against`): đa số dữ kiện trong `selected_facts_json` có chiều ngược nhãn, **chỉ áp cho UP, DOWN**:

```python
dirs = [f.get("direction") for f in json.loads(facts_json)]
return (label_dir == 1 and dirs.count("-") > dirs.count("+")) or (label_dir == 0 and dirs.count("+") > dirs.count("-"))
```

Vì không áp cho ĐI NGANG, tỷ lệ ngược kịch bản phụ thuộc kịch bản nhận được: test lần 1 có 451 mẫu ĐI NGANG nên 18,6%, lần 2 lên 48,6%.

**Gen và ref:**
- Gen chấm theo **nhãn dự báo**; cờ ngược kịch bản tính từ dữ kiện so với nhãn dự báo.
- Ref chấm theo nhãn thật, cờ lấy từ cột `nguoc_kich_ban`.
- Ánh xạ: `TO_DIR = {0: -1, 1: 0, 2: 1}` (lớp 0..2 → FLAT, DOWN, UP của audit).

**ROUGE-L:** `rouge_scorer.RougeScorer(["rougeL"], tokenizer=_WS())`, trong đó `_WS.tokenize` = `s.lower().split()`. Tách theo khoảng trắng vì tokenizer mặc định xoá dấu tiếng Việt. Lấy `fmeasure`, tham chiếu là `explanation_ref`, báo tất cả, pred = y, pred ≠ y. Ref viết theo nhãn thật nên khi pred ≠ y thì ROUGE-L thấp là đương nhiên.

**bge-m3 cosine:** gọi `POST <FINSTAR_OLLAMA>/api/embed` model `bge-m3` (mặc định `localhost:11434`; lần chấm test dùng `localhost:11435`), lô 100 câu, chuẩn hoá L2, tích vô hướng gen và ref. Bỏ qua nếu Ollama không phản hồi.

**Từ chối:** `~res[["C2_header","C3_numbers","C4_tickers"]].all(axis=1)`. **Độ phủ** = 1 − tỷ lệ từ chối. "Trên phần được giữ" = tỷ lệ `ok` trên mẫu không bị từ chối.

**Kiểm bộ chấm:** `--ref-all` trên 5.304 ref val (bản v1): 100% mọi C1–C7; cờ ngược kịch bản tính lại khớp `nguoc_kich_ban` 100% (`TM/runs/t1/head2_ref_val.md`).

---

## 6. Kết quả test và các kết quả khác

### 6.1 Luật test

Head 2 chấm 27/10/2026 trên PC1. LoRA `q15b_ck800` (sha `88879593…`), bảng v4_4, 1.000 mẫu `head2_mask` chọn bằng `default_rng(0)`, greedy, max 480, repetition_penalty 1,05, lô 8, `eval_head2.py --split test --emb` (`TM/runs/FROZEN.md`). Test split: 08/07/2025 → 16/09/2026, 297 phiên.

### 6.2 Lần 1 và lần 2

| | **Lần 2 (số chính)** | Lần 1 (kịch bản đổi chỗ) |
|---|---|---|
| Thời điểm | 27/10 17:19–18:05 | 27/10 16:02–16:47 |
| Kịch bản | DOWN 451, UP 549, FLAT 0 | "FLAT" 451 (thực ra là DOWN), UP 549 |
| Đạt C1–C7 | **97,4%** | 97,3% |
| C1 / C2 / C3 / C4 | 100 / 100 / 100 / 100% | 100 / 100 / 100 / 100% |
| C5 / C6 / C7 | 99,9 / 100 / 97,5% | 99,8 / 99,9 / 97,6% |
| Số từ trung vị | 198 | 201 |
| Ref cùng mẫu | 100% | 100% |
| title_ok | 100% | 100% |
| Từ chối E3 / độ phủ | 0,0% / 100% | 0,0% / 100% |
| ROUGE-L tất cả | 0,431 | 0,428 |
| ROUGE-L pred = y; pred ≠ y | 363 mẫu 0,562; 0,356 | 320 mẫu 0,527; 0,382 |
| bge-m3 tất cả | 0,881 | 0,880 |
| bge-m3 pred = y; pred ≠ y | 0,934; 0,851 | 0,924; 0,860 |
| Ngược kịch bản → đạt C7 | 48,6% → 94,9% | 18,6% → 87,1% |
| Số lạ C3 | không có | không có |
| Sinh | 2.168 s (2,17 s/mẫu) | 2.653 s (2,65 s/mẫu) |
| Nguồn | `TM/runs/head2_test.md`, `TM/runs/report_test.md` | `TM/runs/t1/h2/q15b_ck800/head2_test_run1_swapped.md` |

**Lý do chạy lại** (`TM/runs/FROZEN.md`, mục LẦN 2): lần 1 không làm đúng luật đã ghi ("kịch bản = nhãn head 1"), do lỗi đặt tên cột; đây không phải đổi cách làm; kịch bản GIẢM của hệ thật chưa từng được thử trên test. Người dùng chọn "Chạy lại 1 lần, kịch bản đúng". Không chọn gì từ số lần 1 hay lần 2. Báo cả 2 lần; lần 2 là số chính.

**Lỗi kỹ thuật ở lần 1:** lần chấm đầu bỏ qua bge-m3 vì gửi 1.000 câu một lần gọi Ollama bị lỗi. Sửa `bge_cos` gửi lô 100 câu; chấm lại, mọi số khác y hệt. Bản đầu: `head2_test_nobge.md`.

### 6.3 Phân rã (đều chép từ tài liệu, không tính lại)

**Theo từng C:** bảng 6.2.

**Theo nhãn** (`TM/runs/report_test.md`):

| | Val A0_fix (200) | Test lần 2 (1.000) |
|---|---|---|
| Đạt C1–C7 | 97,5% | 97,4% |
| C3 | 99,5% | 100% |
| Từ chối | 0,5% | 0,0% |
| ROUGE-L / bge-m3 | 0,448 / 0,892 | 0,431 / 0,881 |
| Đạt C1–C7 theo DOWN / UP | 100% / 95,4% | 99,6% / 95,6% |
| Mẫu ngược → đạt C7 | 98 mẫu → 96,9% | 486 mẫu → 94,9% |
| Trong đó DOWN / UP | 100% / 91,4% | 99,3% (300 mẫu) / **87,6%** (186 mẫu) |

`report_test.md` đọc: chất lượng trên test bằng val; không bịa số (C3 100%), đúng mã, đúng tiêu đề; điểm yếu duy nhất là mẫu UP mà dữ kiện nghiêng ngược chiều, 12,4% không nói rõ tín hiệu ngược; kịch bản DOWN gần như không có lỗi này.

### 6.4 Val: ck800 và ck1872, cùng 200 mẫu, cùng kịch bản đã sửa

| | ck800 (`A0_fix`) | ck1872 (`q15b`) |
|---|---|---|
| Đạt C1–C7 | 97,5% | **99,5%** |
| C3 | 99,5% | 100% |
| C5 | 99,5% | 99,5% |
| C7 | 98,5% | 100% |
| Từ chối | 0,5% | 0% |
| ROUGE-L | 0,448 | 0,450 |
| bge-m3 | 0,892 | 0,896 |
| Ngược → đạt C7 | 49,0% → 96,9% | 49,0% → 100% |
| C7 mẫu UP ngược | 32/35 | 35/35 |

Nguồn: `TM/runs/t1/h2/A0_fix/head2_val.md`, `q15b/head2_val.md`, `ROOT/BAO_CAO_CHINH.md` §4.

Val 200 đã được đọc nhiều lần khi so các bản, nên 99,5% là số **so sánh**, không phải ước lượng mới (`ROOT/BAO_CAO_CHINH.md` §6).

### 6.5 Toàn val 5.296 mẫu

`TM/runs/t1/h2/web_val_ck1872/head2_val.md`, chạy 28/10 12:31 → 15:49 (bảng 4.3). 5.358 dòng val, 62 dòng ngoài `head2_mask` không có lời giải thích. E3 từ chối 4 mẫu. Số lạ C3: `2/2023` (3), `13` (1), `67` (1). Head 1 không ra FLAT nên chỉ có lời giải thích UP, DOWN. Web chấm dự báo: MCC 0,068 [0,043; 0,093], macro F1 0,299, IC 0,110 [0,074; 0,148]; thước đo chính của head 1 là AUC UP/DOWN 0,572 (`ROOT/Process_phases/02_test_mot_lan_va_viet.md`).

### 6.6 Live

188 mẫu 22–27/10, kịch bản đã sửa T-032 (`b2/eval_live_lora.py`, chỉ chấm, không đụng file niêm phong):

| Phiên | n | Nhãn | ck800 | ck1872 | Ngược / đạt C7, ck800 | Ngược / đạt C7, ck1872 |
|---|---|---|---|---|---|---|
| 22/10 | 47 | UP 25, DOWN 22 | 100% | 100% | 26 / 100% | 26 / 100% |
| 23/10 | 47 | UP 24, DOWN 23 | 95,7% | 100% | 24 / 96% | 24 / 100% |
| 26/10 | 47 | UP 25, DOWN 22 | 95,7% | 97,9% | 28 / 96% | 28 / 100% |
| 27/10 | 47 | UP 27, DOWN 20 | 97,9% | 97,9% | 25 / 96% | 25 / 100% |
| **Tất cả** | 188 | | **97,3%** (183) | **98,9%** (186) | | |

Từ chối 0%, tiêu đề khớp 100% ở cả hai. C7 mẫu UP ngược: 41/44 → 44/44. Lỗi còn lại của ck1872: 26/10 C6, 27/10 C5. Nguồn: `ST/b2/eval_live/q15b_ck800/REPORT_2026-10-22_2026-10-27.md`, `eval_live/q15b/REPORT_...md`, `ROOT/Process_phases/01_tach_head_4_may.md`.

Khác:

| Lần | LoRA | n | Đạt C1–C7 | Ghi chú | Nguồn |
|---|---|---|---|---|---|
| 22, 23, 26/10 thật | ck800 | 141 | 97,9% | Kịch bản đổi chỗ (DOWN viết thành ĐI NGANG). C3 100%, từ chối 0% | `ST/b2/explanations/REPORT_2026-10-22_2026-10-26.md` |
| 27/10 | ck800 | 47 | 97,9% | Nhãn đúng | `REPORT_2026-10-27_2026-10-27.md` |
| 28/10 chạy bù | ck1872 | 47 | 97,9% | Chỉ tham khảo, 1 mẫu trượt C6 | `REPORT_2026-10-28_2026-10-28.md` |
| 30/10 | ck1872 | 47 | 97,9% | PVD trượt C5, ngược 21/21 đạt C7 | `REPORT_2026-10-30_2026-10-30.md` |

Live chưa có lời giải thích tham chiếu nên không có ROUGE-L, bge-m3. Phiên 28, 29/10 niêm phong không có lời giải thích (PC1 tắt).

### 6.7 Ghép cặp ck800 và ck1872, phép kiểm p

| Phạm vi | ck1872 thắng | ck800 thắng | p (tài liệu ghi) | Nguồn |
|---|---|---|---|---|
| Val 200 | 5 | 1 | 0,22 | `TM/task_board.md` D5 |
| Live 188 | 4 | 1 | không ghi | `ROOT/Process_phases/01_tach_head_4_may.md` |
| Val + live | 9 | 2 | ≈ 0,07 | `ROOT/BAO_CAO_CHINH.md` §4 |
| Mẫu UP ngược kịch bản (val + live) | 6 | 0 | 0,03 | `ROOT/BAO_CAO_CHINH.md` §4 |

C7 mẫu UP ngược: 73/79 → 79/79 (`ROOT/task_board.md` T-036).

Tài liệu không ghi tên phép kiểm. Số khớp phép kiểm dấu hai phía (tự kiểm: 5/1 → 0,219; 9/2 → 0,065; 6/0 → 0,031).

**ck1872 không có số test.** Test đã dùng một lần cho mỗi head; 97,4% là của ck800 (`TM/runs/FROZEN.md`).

---

## 7. Phương án A, T-032, lỗi OOM Unsloth, lô 8

### 7.1 Phương án A (T-030)

Nguồn: `ST/phuong_an_A/RESULTS.md`, `prep.py`.

- **Vì sao:** người dùng chọn 26/10 (thay cho Transformer kết hợp head 1). Xác suất cuối vẫn là MHQc; head 2 chỉ dùng thêm thông tin để viết giải thích.
- **Cách làm (bước A0, không train lại):** thêm 2 dòng cùng khuôn vào cuối fact sheet:
  1. `- (hiện tại; <chiều>) Mô hình dự báo: xác suất tăng X%, đi ngang Y%, giảm Z%, độ chắc <thấp|trung bình|cao>`. Chiều: + nếu p_up > p_down + 0,03; − nếu ngược lại; "trung tính" nếu chênh nhỏ hơn. Độ chắc theo max p so với ngưỡng tam phân vị trên dòng fit.
  2. `- (hiện tại; trung tính) Tín hiệu theo nguồn: giá–kỹ thuật <…>; dòng tiền <…>; tin tức <…>; sự kiện <…>; vĩ mô <…>`. Mỗi nguồn: "nghiêng tăng" nếu hạng ngoài mẫu > 0,6; "nghiêng giảm" nếu < 0,4; còn lại "trung tính".
- **Luật ghi trước:** A0_plus dùng được nếu C1–C7 ≥ A0_base − 2 điểm % và tỷ lệ nhắc ≥ 50%.

| | Đạt C1–C7 | C7 | C7 trên mẫu ngược (35 mẫu) | ROUGE-L | bge-m3 | Nhắc mô hình / xác suất | Nhắc tín hiệu theo nguồn |
|---|---|---|---|---|---|---|---|
| A0_base | 98,0% | 99,0% | 94,3% | 0,434 | 0,889 | 0,5% | 0% |
| A0_plus | 89,0% | 89,0% | **37,1%** | 0,417 | 0,884 | **40,5%** | 33,5% |

Tỷ lệ có từ thận trọng theo độ chắc (thấp / trung bình / cao): base 29,5% / 33,3% / 21,0%; plus 30,8% / 35,0% / 22,6%.

- **Kết quả: KHÔNG ĐẠT.** C1–C7 giảm 9 điểm %, tỷ lệ nhắc 40,5% < 50%.
- **Vì sao hỏng:** ở mẫu ngược kịch bản, model dùng dòng "tín hiệu theo nguồn" làm bằng chứng ủng hộ kịch bản và bỏ phần thừa nhận. Model không đổi giọng theo độ chắc. LoRA học viết theo dữ kiện; lời giải thích mẫu lúc train không bao giờ nhắc độ chắc hay ý kiến từng nguồn.
- **Quyết định:** head 2 giữ fact sheet gốc. Muốn dùng xác suất head 1 thì phải train lại với lời giải thích mẫu có nhắc độ chắc, cần viết lại GT, ngoài phạm vi. Kết quả dùng làm ablation head 2.
- **Đính chính 27/10:** A0 dùng preds bị đổi chỗ p_down ↔ p_flat (T-032). Kịch bản "ĐI NGANG" thực ra là dự báo GIẢM, dòng xác suất của A0_plus bị đổi số. Hai nhánh cùng lỗi nên hướng so sánh vẫn giữ. Chưa chạy lại A0_plus với preds đã sửa.

### 7.2 Lỗi T-032 (đổi chỗ tên lớp)

Nguồn: `TM/runs/FROZEN.md` mục ĐÍNH CHÍNH, `ROOT/task_board.md` T-032, `ROOT/Process_phases/01_tach_head_4_may.md`.

- **Lỗi:** `b2/calibrate.py` gọi cột 0/1/2 của bộ hiệu chỉnh là `p_down / p_flat / p_up`. Thực ra lớp 0/1/2 = `label_direction + 1` = **FLAT / DOWN / UP** (`data.LABEL_MAP`: −1 FLAT, 0 DOWN, 1 UP).
- **Cách phát hiện:** trên Fval, ở nhóm điểm thấp nhất, cột 1 = 0,421, khớp tỷ lệ DOWN thật 0,429; cột 0 luôn khoảng 0,27, khớp tỷ lệ FLAT.
- **Lan tới:** `predict_live.py`, `phuong_an_A/prep.py`, `test_h2/prep_test.py`.
- **Hệ quả:**
  - 451 mẫu "FLAT" của test lần 1 thực ra là mẫu head 1 dự báo DOWN.
  - Câu "luật argmax không bao giờ chọn DOWN" trong FROZEN là sai; đúng là **không bao giờ chọn FLAT**.
  - `team.json` 22, 23, 26/10: mọi "FLAT" là DOWN; head 2 viết theo ĐI NGANG.
  - Val A0_base, A0_plus cùng lỗi.
- **Không ảnh hưởng:** AUC MHQc §38b (dùng `score`); log-loss, Brier, tỷ lệ đúng của T-028; hướng so sánh A0_plus với A0_base.
- **Sửa (người dùng duyệt):** `calibrate.py` CLASSES = p_flat, p_down, p_up + `check()` (điểm thấp nhất → DOWN cao nhất); `predict_live.py` cùng tự kiểm; `calib.json` chỉ đổi `classes` (sha mới `11d64508…`); `prep.py`, `prep_test.py` dùng `C.CLASSES`. PROTOCOL §8 + bảng `docs/team_label_fix_20261027.csv` (commit `fc0ee74`). Hệ số calib đúng, chỉ sai tên.
- **Kiểm sau sửa:** chạy lại 26/10: 22 FLAT → DOWN, 25 UP, score y hệt. Phiên niêm phong 22, 23, 26/10 giữ nguyên.
- **Giữ lại:** `q15b_ck800/*_run1_swapped.*`, `test_h2/preds_mhqc_test_run1_swapped.parquet`, `phuong_an_A/*_swapped.parquet`.
- Kịch bản sau sửa: val DOWN 2.491 / UP 2.867 dòng; test DOWN 46,7%, UP 53,3%, FLAT 0%.

### 7.3 Lỗi OOM giả của Unsloth (run 3B)

Nguồn: `TM/task_board.md` mục G, `TM/h2/run_h2.ps1`, `TM/runs/t1/h2/q3b_crash1/stdout.log`.

- **Hiện tượng:** 22/10 02:43, `h2/q3b` chết ở khoảng bước 640 (dòng log cuối bước 625, `lm` 0,3695, `vram_gb` 8,57).
- **Lỗi nguyên văn:** `RuntimeError: Unsloth: No or negligible GPU memory available for fused cross entropy.` tại `unsloth_zoo/fused_losses/cross_entropy_loss.py`, `_get_chunk_multiplier` dòng 225.
- **Nguyên nhân:** không phải hết bộ nhớ thật. Bộ nhớ thật mới dùng 8,57/16 GB và không tăng. Unsloth đo VRAM còn trống của cả card, mà cache của PyTorch giữ gần hết, nên đo ra 0 rồi tự dừng.
- **Sửa:** `$env:UNSLOTH_CE_LOSS_TARGET_GB = 2` trong `h2/run_h2.ps1`, để Unsloth không đo nữa. Siêu tham số giữ nguyên. Log thêm `reserved_gb`.
- **Chạy lại:** 02:46 từ bước 0, bước 1 ra lm 1,1532, trùng lần trước (cùng seed). 03:09 bước 125: `vram_gb` 8,44, `reserved_gb` 13,26, đúng chẩn đoán. `EXIT 0` lúc 07:42.
- Bản chết giữ ở `q3b_crash1/` (`best.json` bước 468, 0,3943). `q3b/log.jsonl` dòng 1–28 là run chết, run mới từ dòng 29.
- Biến này thành bắt buộc trước mọi run Unsloth (`ROOT/CLAUDE.md`).

### 7.4 Lô 8 trong từng phiên

Nguồn: `ST/b2/HEAD2_LIVE.md`, `ST/b2/gen_live_h2.py`.

- **Phát hiện:** sinh theo lô làm chữ phụ thuộc mẫu đi cùng lô. Lô 8 trộn 141 mẫu của 3 phiên: 26/10 chỉ trùng chữ 15/47 mẫu so với khi sinh riêng phiên đó. Do padding trái, các con số bf16 lệch nhẹ.
- **Lô 1:** chạy lại y hệt 47/47, nhưng bịa số nhiều hơn: C3 trượt 7/141 (5% bị loại); lô 8 trượt 0/141. Chỉ là quan sát trên 141 mẫu, không dùng để chọn trên val.
- **Chốt lô 8 nhưng luôn sinh theo từng phiên:** chạy riêng 26/10 ba lần y hệt 47/47; chạy gộp 3 ngày so với chạy riêng 26/10 y hệt 47/47 (vì `groupby("session")`, lô chỉ gồm 47 mã của phiên đó); lô 8 cũng là cấu hình đã chấm trên val.
- **Cần cho live benchmark:** kết quả phải tái lập được khi niêm phong. Điều kiện: cùng máy PC1, cùng môi trường (unsloth 2026.10.6, transformers 5.17.0, torch 2.11.0+cu128, ghi ở trường `env`), cùng 47 mã.

---

## 8. Giới hạn của bộ kiểm

**Bộ kiểm không đo được lập luận đúng hay sai**
- `TM/task_board.md` (mục q3b): "Bộ kiểm không đo được lập luận có đúng không. Ví dụ: mẫu ACB viết 'room khối ngoại còn 0,0% phản ánh sự quan tâm lớn', số đúng nhưng cách hiểu số do model tự suy."
- `TM/process_phases/12_tong_hop_kien_truc_va_head1.md`: "Bộ chấm 7 tiêu chí chỉ kiểm khuôn, số liệu và tính trung thực, không kiểm dự báo đúng hay sai." Khi dùng thật, head 1 sai thì lời giải thích biện minh cho cái sai (khoảng 6/10 mẫu ở T1).
- `NHAT_KY_LAPTOP.md` §5b: kiểm duyệt tự động không đo được độ sâu lập luận và lỗi N9.

Về mặt code (mục 5): C3 so tập chuỗi số, không kiểm số gắn đúng đại lượng; C7 chỉ kiểm câu mở đầu cố định; C1 chỉ kiểm có đủ nhãn mục; C5 chỉ 5 cụm cấm. Tỷ lệ pred = y: 36,3% trên test lần 2 (363/1.000), nghĩa là phần lớn lời giải thích test viết cho một nhãn không khớp nhãn thật. Bộ kiểm không phạt điều này.

**Đọc mù E4 chưa làm.** Kế hoạch: 100 mẫu val trộn ref, run2b, T2, ẩn nguồn, điểm 1–5 cho đúng dữ kiện, mạch lạc, hữu ích (`TM/task_board.md` E4). T-044 trạng thái todo: "không kịp thì ghi hạn chế" (`ROOT/task_board.md`). Bảng CH3-f chưa có (`ROOT/CHUONG_KET_QUA_DAN_Y.md`).

**6,9% GT ngược chiều giá** (`NHAT_KY_LAPTOP.md` §45c, 27/10, trên 79.187 mẫu head 2):
- Tiêu đề viết `TĂNG GIÁ / GIẢM GIÁ / ĐI NGANG`, kết luận viết "cổ phiếu … tăng giá trong 5 phiên tới", nhưng nhãn là **so với thị trường**.
- Chỉ 55,6% lời giải thích có cụm so sánh với thị trường.
- **6,9%** mẫu có nhãn so sánh ngược chiều giá thật. Ví dụ `ACB_20200305`: tiêu đề TĂNG GIÁ, kết luận "tăng giá", giá thật −13,7% trong đợt COVID.
- `kich_ban` ghi ngưỡng "1 điểm %" của nhãn cũ v3, không phải ngưỡng co giãn theo σ của v4.
- Xử lý: `market_wording` ở lớp hiển thị; viết lại GT để sau capstone (`ROOT/BAO_CAO_CHINH.md` §6, `ST/HUONG_TIEP_2026-10-27.md`).

**Giới hạn khác đã ghi**
- Sai ở nguồn dữ kiện: dòng ESG quản trị sai 25/66 ý (38%) so với PDF; C3 không bắt được, vì head 2 bám đúng fact sheet (`ROOT/Process_phases/01_tach_head_4_may.md`, T-009).
- Lỗi N9 (dữ kiện bất lợi mạnh không nằm ở "Yếu tố ngược chiều"): khoảng 17% ở GT v9 (`NHAT_KY_LAPTOP.md` mục 7).
- Điểm yếu C7 ở mẫu UP: 87,6% trên test (ck800). T-031 (luật chặn C7) huỷ 28/10 vì ck1872 đạt 79/79 trên val + live; không có kiểm trên test (`ROOT/task_board.md`).
- Bộ kiểm gần đạt trần nên không phân biệt được cỡ model (`TM/task_board.md`).
- Dữ liệu fact sheet live: BCTC dừng Q2/2026, sự kiện rủi ro HOSE đến 02/10, tin 26/09–21/10 không có (`ST/b2/HEAD2_LIVE.md`).

---

## 9. Mâu thuẫn và chỗ cần ghi rõ giữa các tài liệu

| # | Nội dung | Bên A | Bên B | Ghi chú |
|---|---|---|---|---|
| 1 | Điểm val ck800 | 98,5% (`q15b_ck800/head2_val.md`, `FROZEN.md`, T-004: mẫu v4_4, kịch bản LightGBM) | 97,5% (`ladder_v41_ck800`: mẫu v4_1, kịch bản LightGBM); 97,5% (`A0_fix`: mẫu v4_4, kịch bản MHQc); 98,0% (`A0_base`: kịch bản đổi chỗ) | Ba tập mẫu, kịch bản khác nhau. `Process_phases/02` ghi đính chính: ck800 trên kịch bản LightGBM là 98,5% (mẫu v4_4), không phải 98,0% |
| 2 | Chấm 1.5B trên v4_1 | `Process_phases/01` (26/10): chấm trên v4_1 thì lệch fact sheet, cả lời giải thích chuẩn chỉ đạt 92,5% | `ladder_v41_*`: ref 100% | Ghi 26/10 là chấm chéo bảng; ladder sinh lại trên fact sheet v4_1 (28/10). `ladder_v41_*/config.json` vẫn ghi sha v4_4 (`d1d3f1b7…`) vì `--gen-only` không ghi lại config train; bảng dùng để sinh biết qua `Process_phases/02`, không qua config |
| 3 | Bộ kiểm laptop | `compare.csv`: 97,5% theo **C1–C10** (GT v12), ROUGE-L 0,518 trên 75 mẫu | `head2_val.md`: 98,5% theo **C1–C7**, ROUGE-L 0,419 trên 200 mẫu | Cùng `gen_val.parquet` ck800 (bản `q15b_ck800_laptop`), khác bộ kiểm và tập ROUGE-L |
| 4 | MCC run1 | 0,0722 (`best.json`) | 0,0731 [0,0460; 0,0963] (`report_val.md`) | run2b 0,0855 và 0,0861; run2c_lr5 0,0969 và 0,0955. Tài liệu dùng lẫn 0,072 và 0,073; không tài liệu nào giải thích chênh lệch. Bảng 2.3 dùng số `report_val.md` |
| 5 | Nhãn test | `FROZEN.md` dòng 24: "DOWN 0%, FLAT 46,7%, UP 53,3%" | Cùng file, đính chính: argmax không bao giờ chọn FLAT; lần 2 DOWN 46,7%, UP 53,3%, FLAT 0% | Dòng 24 giữ nguyên làm lịch sử |
| 6 | Live ck800 | 97,9% (141 mẫu, `HEAD2_LIVE.md`, kịch bản đổi chỗ) | 97,3% (188 mẫu, `eval_live/q15b_ck800`, kịch bản đúng) | `HEAD2_LIVE.md` đã ghi lưu ý này ở cuối |
| 7 | ck800 có phải bản chọn theo inner | `FROZEN`, `BAO_CAO`: ck800 là bước 800 | `q15b_ck800/best.json`: bước 702 | `inner_lm` 0,380 trong bảng thang là của bước 702; bước 800 không có `inner_lm` riêng. README laptop: "inner_lm gần như bằng" |
| 8 | Tốc độ sinh laptop | 3,00 s/mẫu (`progress.log`, `NHAT_KY` §5b) | "3,3–3,9 s/mẫu" (`README.md`) | |
| 9 | Laptop có Unsloth không | `TM/task_board.md`, `ST/task.md`: laptop dùng transformers + PEFT, không bị lỗi Unsloth | `q15b/config.json` `unsloth: true`; `NHAT_KY` §2: có Unsloth 2026.8.7, phải đặt `UNSLOTH_CE_LOSS_TARGET_GB=2` | Env laptop lệch spec: Python 3.10, transformers 5.5, peft 0.20, torch cu130 |
| 10 | Số liệu lý do bỏ soft token | `train_h2.py`: `v2_abl_num` 0,362 ở bước 2.095, "ngang run có số" (0,353 ở bước 2.060 của `v4_run1`) | `process_phases/11`: `v2_run1` 0,363 ở bước 2.095 | Docstring so khác bảng (v2 và v4). So cùng bảng v2 thì 0,362 và 0,363 |
| 11 | Tốc độ sinh chung | `Process_phases/01` Decisions: "khoảng 10 giây/mẫu" | 2,17–2,65 s/mẫu trên test | 10 s là T1 từng mẫu; 2–2,7 s là head 2 theo lô |
| 12 | Điểm dừng run2a | `task_board`: "bước ~2.800" | `run2a_train.log`: dòng cuối bước 2.875 | |
| 13 | run2c_lr5 | `task_board` 20:06: "kill" | Cùng file, sửa 20/10: chưa bị kill, tự học muộn, tiến trình chết ở bước 3.100 | |
| 14 | `head2_mask` | 79.334 (v1), 79.331 (v3), 73.691 (v4), 79.322 (v4_1), 79.187 (v4_4) | | Khác theo phiên bản bảng. Val: 5.304 / 5.303 / 5.296 |
| 15 | Kết quả test ghi cũ | `task_board` D3, `Process_phases/01`, Changelog `Project_proposal.md`: 97,3% | `FROZEN`, `report_test`: 97,4% là số chính | 97,3% là lần 1 |
| 16 | Tên model trong config | `Qwen/Qwen2.5-1.5B` | `unsloth/Qwen2.5-1.5B` (`adapter_config.json`) | Laptop ghi "cùng file" (`NHAT_KY` §2) |
| 17 | Train bước 800–1.875 | `BAO_CAO`: "1 giờ 36 phút" | `overnight.log` 08:44:39 → 10:20:05 gồm cả sinh 200 mẫu (444 s); file `lora/` ghi 10:12 | |

---

## 10. Chưa đọc được / còn thiếu

**Số không có trong tài liệu (để trống ở bảng, không tự tính)**
- AUC chiều, Rank-IC theo KTC, logloss trên năm chấm của `v2_f2023`, `v2_f2023_s1`, `v2_f2024`: `predict_t1.py` bỏ `report_val.md` với run có fold; `process_phases/11` chỉ ghi MCC, Macro-F1, IC. Preds còn ở `TM/runs/preds_t1_v2_f*.parquet`, nhưng bảng nhãn v2 đã xoá khỏi PC1 (còn trên minipc). Muốn có AUC chiều phải chấm lại trên minipc; đó là số mới, chưa làm theo luật "chép từ nguồn".
- `v2_abl_num`, `v4_run1`: không có số val (chưa predict). T-007 huỷ.
- So cặp T1 với LightGBM ở 2023, 2024: thiếu file dự đoán của nhóm (`process_phases/11`).
- Không có seed thứ hai ở val và 2024 (chuỗi seed 1 huỷ).
- Head 2 ngoài val của T1: fold không sinh lời giải thích.
- p cho ghép cặp live 4/1: tài liệu không ghi (tự kiểm phép dấu hai phía: 0,375, không ghi vào bảng).
- Tên phép kiểm p: tài liệu không ghi.
- Số tham số train được: không tài liệu nào ghi; mục 1.9 là tính từ checkpoint. Chưa đếm bản `--feat-token`, 3B, 7B (LoRA 7B không có trên PC1).
- Tổng tham số model gốc: không có trong log.

**Việc chưa làm**
- Bậc 0,5B: huỷ (T-003), không có số.
- Đọc mù E4 (T-044).
- bge-m3 chưa chạy cho `run1`, `run2b`, `v2_run1`, `web_val_ck1872`. Bản `MP_RES/pc1/q3b/head2_val.md` cũng chưa có bge-m3 (bản PC1 có).
- ck1872 không có số test, và không còn test để chấm.
- A0_plus chưa chạy lại với preds đã sửa.
- Thử 7B trên PC1 cùng kịch bản A0_fix (T-035): chờ LoRA từ PC2.
- Train 1 epoch trên toàn bộ khoảng 59.500 mẫu: chưa làm.
- Phân rã test theo từng C **kết hợp** theo nhãn DOWN/UP: tài liệu chỉ có theo từng C (toàn tập) và theo nhãn (đạt C1–C7, C7). Có thể tính từ `head2_test.parquet` nhưng là số test mới, nên không tính.

**Không đọc được hoặc không còn**
- Trên PC1, thư mục run v1 và run fold đã xoá; đọc bản trên minipc `MP_UP/` (md5 đã khớp theo T-014). `MP_UP/run2a_snap/predict.log` và `run2c_lr5/report_pair.md` không mở.
- `MP_UP/` không có `report_val.md` của `v2_f*`, `v2_abl_num`, `v4_run1`, đúng thiết kế.
- `MP_RES/pc2/` chỉ có `q7b`; `MP_RES/pc1/` chỉ có `q3b` và `head1` (head1 ngoài phạm vi, không đọc).
- `NHAT_KY_LAPTOP.md`: số mục không theo thứ tự (§7 "Hướng tiếp theo" đứng trước §6, rồi có thêm §7 thứ hai "Dừng q15b"). Đã đọc §1–§7 và §45–§45c; các mục head 1 khác không đọc.
- `ST/b2/eval_live/`: file parquet từng mẫu không mở; số lấy từ `REPORT_*.md`.
- PROTOCOL §8 chỉ grep các dòng về wording, ck1872, lô 8; không đọc toàn file.
- `REVIEW_GT_FINAL_AND_TRAINING.md`, `Reprocess_Data.md`: không đọc (ngoài danh sách).
