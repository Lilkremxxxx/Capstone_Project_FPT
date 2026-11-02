# Plan chi tiết PC1: T0 baseline rồi T1 FinSTAR (bản 2 tuần)

> Lập ngày 18/10/2026. Bổ sung cho `PLAN_TRAINING.md` (phần PC1).
> Lịch dự kiến: thứ Hai 19/10 đến Chủ nhật 01/11/2026.

## Tiến độ (cập nhật 19/10/2026 11:40)

- [x] Phase 0: `finstar_train/` (data, features, metrics, report, text, heads) + 16 test pytest (`python -m pytest tests`).
- [x] Phase 1 / cổng A: `runs/t0/report_val.md`. Trên val: T0b (LightGBM) MCC +0,112 [+0,080; +0,142], Rank-IC +0,064 [−0,018; +0,148] (t 1,20) (bootstrap khối 5 ngày từ 19/10; bản cũ theo ngày: MCC [+0,089; +0,132], t 2,67 là quá lạc quan vì nhãn chồng nhau); T0c MCC +0,035; T0a 0. **Ngưỡng cho T1 là T0b.**
- [x] Cổng B: chạy thử 500 mẫu ổn (không NaN, LM loss giảm). Batch 8 × tích luỹ 2: 3,4 mẫu/giây, VRAM 5,2 GB (batch 16 không nhanh hơn).
- [ ] **Lần chạy 1** (`run1`, 2 epoch, 7.487 bước, khoảng 10,5 giờ) chạy bằng `t1/run_overnight.ps1`: train -> `predict_t1.py`. Đến 11:25 đã ở bước 6.825 (91%). Val MCC tốt nhất **0,072** (bước 2805, đã lưu), thấp hơn T0b 0,112; Rank-IC âm. **Đã bỏ force shutdown** (user yêu cầu 19/10): bản đang chạy vẫn gọi lệnh tắt máy, nhưng một tiến trình canh (`cancel_shutdown.ps1` trong scratchpad) sẽ huỷ nó, và cách huỷ này đã được thử. Trong `run1_overnight.log`, dòng `SHUTDOWN` sẽ có dòng `SHUTDOWN CANCELLED by watcher` ngay sau. Log: `runs/t1/run1_train.log`, `run1_predict.log`, `run1_overnight.log`. Kết quả: `runs/t1/run1/report_val.md`, `runs/t1/run1/gen_val.parquet`, `runs/preds_t1_run1.parquet`.
- [ ] Lần chạy 2: xem §6.4.
- [ ] Chưa làm: `eval_head2.py` (C1–C7, số liệu bám đầu vào, ROUGE-L, bge-m3), ablation, chạy test một lần.

## 0. Các ý đã chốt

| Mục | Quyết định |
|---|---|
| Máy | PC1, RTX 5060 Ti 16 GB, Windows 11, RAM 15,8 GB |
| Env | `conda activate finstar`: torch 2.11+cu128, Unsloth 2026.10.6, transformers 5.17, peft 0.21, trl 1.15, lightgbm 4.7. **Cài gói mới luôn ghim** `torch==2.11.0+cu128` |
| Phạm vi | T0 (baseline), sau đó T1. **T1 chỉ bắt đầu khi T0 có bảng kết quả trên val kèm khoảng tin cậy** |
| Mặt nạ head 2 | `head2_mask` (train 59.634, val 5.304, test 13.930) |
| Encoder chữ | Không dùng FinBERT. FinBERT chỉ có tiếng Anh, còn T1 để Qwen đọc thẳng `fact_sheet_vi`. bge-m3 (Ollama) chỉ dùng để chấm head 2 |
| Đã kiểm | Cổng Unsloth cho T1 **đạt**: `inputs_embeds` có soft token, hidden tại DECISION, backward qua LoRA và projector, VRAM 3,6 GB ở batch 2 × 906 token |

## 1. Dữ liệu (đã đọc từ parquet)

| | Giá trị |
|---|---|
| Kích thước | 79.676 dòng × 120 cột, 48 mã, 1.671 ngày |
| Train | 2020-01-02 → 2024-12-31 (59.889 dòng) |
| Val | 2025-01-09 → 2025-06-30 (5.358 dòng) |
| Test | 2025-07-08 → 2026-09-16 (13.959 dòng) |
| Embargo | `embargo_1` 2025-01-02..08 và `embargo_2` 2025-07-01..07. **Không dùng** |
| Nhãn | `-1 FLAT, 0 DOWN, 1 UP`. Train: 26,5 / 36,2 / 37,3%. **Val lệch**: 32,8 / 32,2 / 35,1% |
| `excess_return_5d` | trung bình 0,45, độ lệch chuẩn 4,59, min −37,6, max +56,3: đuôi dày, nên dùng Huber |
| `ohlcv_window` | 60×5, **đã chuẩn hoá**: giá tương đối so với close cuối, cột 5 là volume đã z-score |
| `macro_tabular` (12), `tabular_feature_vector` (8) | đã chuẩn hoá, gần z-score |
| `nguoc_kich_ban` | 30,9% số dòng |
| `selected_facts_json` | 6 dữ kiện; mỗi dữ kiện có `direction` (+/−), `salience`, `lens`, `modality` |

## 2. Trả lời: 5 hướng dùng chung một khung có tốt không?

**Nên dùng chung phần "hợp đồng" (contract). Không nên dùng chung phần train.**

| Dùng chung (bắt buộc) | Lý do |
|---|---|
| `data.py`: đọc parquet, giải mã mảng, `LABEL_MAP`, split, mặt nạ | 4 máy cùng một cách chia và cùng một ánh xạ nhãn. Lệch một chỗ là mọi so sánh vô nghĩa |
| `metrics.py`: macro-F1, MCC, IC, bootstrap theo ngày, bootstrap cặp | Mọi hướng được chấm cùng một thước đo |
| Định dạng `preds_<hướng>.parquet` | Bộ đánh giá chỉ đọc file dự đoán, không cần biết model là gì |
| `text.py`: ghép `fact_sheet_vi + [DECISION] + kich_ban + explanation` | T1, T2, T3b sinh lời giải thích từ cùng một prompt nên so sánh được |
| `eval_head2.py` | Chấm C1–C7 và số liệu bám đầu vào giống nhau cho mọi hướng |
| `heads.py`: MLP head 1 + loss (CE có trọng số + Huber) | T1, T3a, T4 dùng chung, khác nhau ở phần encoder |

| Không dùng chung | Lý do |
|---|---|
| Vòng lặp train / class `Trainer` chung | T0 là `fit` của LightGBM; T1 là vòng lặp tự viết với Unsloth và 3 loss; T2 là SFT 9B QLoRA; T3a là LSTM nhỏ; T4 là PhoBERT. Gộp lại thì config phình to, nhiều nhánh `if`, và lỗi ở một hướng làm hỏng cả hướng chính T1 |
| File config chung cho mọi hướng | Mỗi hướng một script với tham số dòng lệnh là đủ |

Tóm lại: **chung dữ liệu, thước đo, prompt và định dạng đầu ra; riêng phần model và train**. 3 máy còn lại chỉ cần copy `finstar_train/` và `requirements-lock.txt`.

## 3. Cấu trúc thư mục

```
Training_model/
  finstar_train/            # phần dùng chung cho 5 hướng
    __init__.py
    data.py                 # load_split(), decode arrays, LABEL_MAP, KICH_BAN_BY_LABEL, save_preds()/check_preds()
    features.py             # đặc trưng OHLCV + đặc trưng từ dữ kiện (T0, T3a)
    metrics.py              # head1_report(), bootstrap theo ngày, paired_bootstrap()
    text.py                 # build_prompt(): fact_sheet + [DECISION] + kich_ban + explanation
    heads.py                # Head1 (MLP 3 lớp + hồi quy), head1_loss()
    eval_head2.py           # C1–C7, số liệu bám đầu vào, ROUGE-L, bge-m3, tiêu đề khớp nhãn
  t0_baseline.py            # T0a/b/c → preds_t0*.parquet
  t1/
    model_t1.py             # soft-token encoder + Qwen LoRA + heads
    train_t1.py
    predict_t1.py           # head 1 (chỉ prefix tới DECISION) + head 2 (sinh theo nhãn dự báo)
  tests/                    # pytest, theo mẫu ground_truth_verify/Data_GroundTruth_v7_bang/tests/test_v7_bang.py
  runs/                     # đầu ra: preds_*.parquet, checkpoint, report (không đưa vào git)
  requirements-lock.txt     # pip freeze của env finstar
```

## 4. Phase 0: phần dùng chung (ngày 1, 19/10)

| Việc | Chi tiết | Kiểm |
|---|---|---|
| `data.py` | Đọc parquet, `json.loads` 4 cột mảng (`ohlcv_window`, `tabular_feature_vector`, `tabular_mask_vector`, `macro_tabular`). `LABEL_MAP = {-1: 0 FLAT, 0: 1 DOWN, 1: 2 UP}` (một chỗ duy nhất). Bỏ `embargo_*` | test: số dòng mỗi split khớp manifest; `sample_id` không trùng; mảng đúng shape; sha256 parquet khớp `GT_FINAL_MANIFEST.json` |
| `KICH_BAN_BY_LABEL` | Bảng `nhãn → chuỗi kich_ban`, rút từ dữ liệu. Khi suy luận sẽ lấy kịch bản theo nhãn dự báo | test: mỗi nhãn có đúng **1** chuỗi `kich_ban` (nếu không thì phải sửa thiết kế) |
| `metrics.py` | macro-F1, MCC 3 lớp, accuracy và accuracy của lớp đa số, log-loss, IC và Rank-IC (Spearman) của `pred_excess`. Bootstrap 1.000 lần, **lấy mẫu lại theo ngày**, khoảng tin cậy 95%. `paired_bootstrap(A, B)` cho hiệu MCC/IC giữa hai hướng | test trên dữ liệu giả: dự đoán đúng hết thì MCC = 1; ngẫu nhiên thì khoảng tin cậy chứa 0 |
| Định dạng dự đoán | `sample_id, split, p_flat, p_down, p_up, pred_excess, explanation`. Tổng xác suất bằng 1 | `check_preds()` báo lỗi nếu sai |
| `requirements-lock.txt` | `pip freeze` của env `finstar` | |

## 5. Phase 1: T0 baseline (ngày 2, 20/10). Cổng A

Chạy trên CPU, mỗi model mất vài giây đến vài phút.

| Baseline | Đầu vào | Đầu ra |
|---|---|---|
| **T0a** | Lớp đa số của train (UP) và xác suất bằng tỷ lệ các lớp ở train | `preds_t0a.parquet` |
| **T0b** | LightGBM: tabular (8) + mask (8) + macro (12) + khoảng 15 đặc trưng OHLCV (lợi suất 1/5/10/20/60 phiên, độ biến động 20/60, biên độ cao–thấp, z-score và xu hướng khối lượng, khoảng cách tới đỉnh/đáy 60 phiên). Một model phân loại (trọng số lớp, dừng sớm theo val) và một model hồi quy cho `excess_return_5d` | `preds_t0b.parquet` |
| **T0c** | Logistic trên đặc trưng dữ kiện: số dữ kiện + và − (tổng có trọng số `salience`), tách theo `lens` và `modality` | `preds_t0c.parquet` |

- **Cổng A:** có `runs/t0/report_val.md` gồm bảng T0a/b/c trên **val**, kèm khoảng tin cậy. Chưa chạy test.
- Nếu T0b hoặc T0c có MCC trên val > 0 với khoảng tin cậy không chứa 0, đó là ngưỡng T1 phải vượt. Nếu không, ngưỡng là T0a.

## 6. Phase 2: T1 (ngày 3–10, 21/10–28/10)

### 6.1 Chuỗi đầu vào

```
[8 soft token số] fact_sheet_vi [DECISION] kich_ban \n explanation_vi <eos>
   │                                │            └── LM loss (chỉ dòng head2_mask = 1)
   │                                └── head 1 đọc hidden state cuối tại đây
   └── 6 patch OHLCV (mỗi patch 10 phiên × 5 = 50 chiều → MLP → 1536)
       + 1 token tabular (8 + mask 8 → 1536) + 1 token macro (12 → 1536)
```

- `[DECISION]` **dùng lại một special token có sẵn** trong từ vựng Qwen2.5 (một token dành riêng chưa dùng). Không thêm token mới, vì thêm token phải resize embedding và train embedding mới, không hợp với LoRA.
- Causal mask đảm bảo hidden tại DECISION không nhìn thấy `kich_ban` và lời giải thích. Đây là chỗ chống rò nhãn.
- Độ dài: phần chữ p99 = 884 token, tối đa 1.019 token; cộng 8 soft token thì `max_len = 1.040`.

### 6.2 Loss và siêu tham số ban đầu

| | Giá trị đầu | Chỉnh ở lần chạy 2 |
|---|---|---|
| Loss | `CE(trọng số lớp nghịch tần suất) + λ·Huber(excess / 4,59, δ = 1) + μ·LM` | λ ∈ {0,25; 0,5; 1}, μ ∈ {0,5; 1} |
| `nguoc_kich_ban` | trọng số LM = 1 | 0,5 |
| LoRA | r = 16, α = 32, dropout 0, 7 lớp linear, gradient checkpointing của Unsloth | |
| Learning rate | LoRA 2e-4; projector và head 1e-3; cosine, warmup 3% | |
| Batch | batch hiệu dụng 16 (batch thật đo ở ngày 4, dự kiến 4–8, gom theo độ dài) | |
| Epoch | 2, chọn checkpoint theo **MCC trên val** | |
| Đánh giá val | mỗi 0,25 epoch, **chỉ head 1** (forward tới DECISION, nhanh) | |
| DataLoader | `num_workers = 0` (Windows) | |

### 6.3 Các bước

| Ngày | Việc | Kiểm / cổng |
|---|---|---|
| 3 (21/10) | `text.py`, collate trả vị trí DECISION, `heads.py` | test **rò nhãn**: đổi `kich_ban` hoặc lời giải thích thì logit head 1 không đổi (model nhỏ, dữ liệu giả). Test vị trí DECISION đúng sau khi thêm soft token |
| 4 (22/10) | `model_t1.py`, `train_t1.py`. Chạy thử 500 mẫu × 100 bước | **Cổng B:** loss giảm, không NaN; đo mẫu/giây và VRAM ở batch 4/8. Thời gian 1 epoch lớn hơn 10 giờ thì giảm còn 1 epoch hoặc lấy mẫu cân theo nhãn và năm |
| 5–7 (23–25/10) | **Lần chạy 1** (2 epoch, chạy qua đêm). Song song viết `eval_head2.py` | Kiểm `eval_head2.py` trên lời giải thích **tham chiếu** của val: C1–C7 phải đạt gần 100% (vì `head2_mask` = `audit_ok`) |
| 8 (26/10) | Chấm lần chạy 1 trên val; so với T0 bằng bootstrap cặp | Quyết định chỉnh gì ở lần chạy 2. Nếu LM loss lấn át CE thì train 2 pha: head 1 trước, sau đó LoRA cho head 2 |
| 9–10 (27–28/10) | **Lần chạy 2** | Chọn lần chạy tốt nhất theo MCC trên val |

### 6.4 Lần chạy 2: tăng trọng số head 1 (lập 19/10)

**Chẩn đoán từ run1** (số trong `runs/t1/run1/log.jsonl`):

| Dấu hiệu | Số đo | Ý nghĩa |
|---|---|---|
| CE trên **train** | 1,05–1,08 suốt epoch 2; ln 3 = 1,099 | Head 1 gần như đoán ngẫu nhiên ngay trên train: model đang **học chưa đủ**, không phải overfit |
| Logloss trên val | 1,088–1,111 | Ngang mức ngẫu nhiên |
| MCC trên val | 0,054 → **0,072** (0,75 epoch) → 0,066 | Đạt đỉnh sớm rồi dao động; recall FLAT trôi lên 0,80–0,89 |
| Thành phần loss ở bước 6800 | CE 1,06 + 0,5 × Huber 0,17 + LM 0,30 | CE đã là phần lớn nhất. Nhân CE lên 2–3 lần ít khả năng giải quyết vấn đề |
| LM trên val | 0,430 → 0,356, vẫn giảm | Head 2 học tốt |

Chi tiết kỹ thuật: dùng AdamW thì nhân toàn bộ loss với một hằng số gần như không đổi gì. Thứ có tác dụng là tỷ lệ CE : LM trên các tham số dùng chung (LoRA và projector). Vì vậy "tăng trọng số head 1" tương đương "giảm μ". Không cần thêm cờ dòng lệnh mới.

**Thứ tự chạy.** Mỗi lần chạy trả lời một câu hỏi.

| Lần chạy | Cấu hình | Câu hỏi | Thời gian ước tính |
|---|---|---|---|
| **run2a** | `--mu 0 --epochs 1 --evals-per-epoch 8 --bs 16 --accum 1`. Chỉ head 1, chuỗi chỉ tới [DECISION] (khoảng 500 token), không có kịch bản và lời giải thích | Khi không có LM cạnh tranh, head 1 của T1 lên được tới đâu? Trùng với ablation "chỉ head 1" ở §7 nên không phải việc thêm | 1,5–3 giờ |
| **run2b** (nếu run2a đạt) | Train 2 pha: khởi tạo từ checkpoint run2a, bật LM (`--mu 0.5`), LoRA lr 5e-5, head lr 1e-4, 1 epoch | Thêm head 2 vào sau có làm mất phần head 1 đã học không? | khoảng 5 giờ |
| **run2c** (nếu run2a không đạt) | Ghép 43 đặc trưng số của T0b (`features.numeric_features`, đã chuẩn hoá) vào đầu vào Head1 (late fusion) | Soft token có thiếu tín hiệu biến động (`range_5/20`) mà T0b dựa vào không? | **chưa làm**, chỉ quyết định sau run2a |

**Cổng run2a đạt:** CE trên train **rõ ràng thấp hơn 1,05**, **và** MCC trên val ≥ 0,09 (cận dưới khoảng tin cậy của T0b).

- **Đạt:** LM thật sự lấn át head 1. Chạy run2b.
- **Không đạt** (CE vẫn khoảng ln 3, MCC khoảng 0,07): vấn đề không nằm ở trọng số. Chạy run2c.

**Code cần sửa** (sau khi run1 predict xong, vì `predict_t1.py` import từ `train_t1.py`):

| File | Sửa |
|---|---|
| `t1/train_t1.py` | Khi `a.mu == 0`: train dùng `load_split(..., with_targets=False)`, gọi `model(b, with_lm=False)`, bỏ bước đo `val_lm`. Hiện giờ `--mu 0` vẫn mã hoá đủ chuỗi và vẫn tính CE của lm_head, nên không nhanh hơn được (khoảng 5 dòng) |
| `t1/train_t1.py` (cho run2b) | `--init <run_dir>`: sau `get_peft_model`, gọi `peft.set_peft_model_state_dict(lm, safetensors.load_file(<run>/lora/adapter_model.safetensors))` rồi load `heads.pt`. Kiểm số key đã load đúng bằng số tham số LoRA. Không dùng `PeftModel.from_pretrained`, vì đó là đường dùng cho suy luận |
| `t1/run_overnight.ps1` | `param($run = "run1", [string[]]$trainArgs = @())`, thay mọi chỗ ghi cứng `run1`. Với run2a thì predict dùng `--gen-val 0`, vì LoRA chưa học sinh chữ |
| Kiểm | Chạy thử `--limit 500 --max-steps 40 --mu 0` (và `--init` cho run2b) **sau khi** log có dòng `PREDICT exit=`, vì máy chỉ có một GPU |

**Lưu ý khi chọn:** 8 lần chấm mỗi epoch thì thiên lệch do chọn theo val còn lớn hơn run1. So các lần chạy bằng bootstrap cặp trong `report_val.md`. Nếu khoảng tin cậy của ΔMCC so với T0b không chứa 0 thì ghi "kém hơn có ý nghĩa", không ghi "ngang nhau".

## 7. Phase 3: đánh giá và test (ngày 11–14, 29/10–01/11)

| Ngày | Việc |
|---|---|
| 11 (29/10) | **Ablation rẻ**: 2 lần chạy chỉ head 1, 1 epoch, chuỗi chỉ tới DECISION (khoảng 500 token nên nhanh hơn nhiều): (a) bỏ soft token số, (b) bỏ fact sheet |
| 12 (30/10) | Sinh lời giải thích theo **nhãn dự báo** trên val (500 mẫu) để kiểm; bắt đầu sinh trên test (dùng hàm sinh nhanh của Unsloth, chạy qua đêm). Nếu sinh 13.930 mẫu mất hơn 12 giờ thì lấy mẫu phân tầng 3.000 dòng |
| 13 (31/10) | **Chạy test đúng một lần** cho T0a/b/c và T1: bảng head 1 kèm khoảng tin cậy, bootstrap cặp T1 − T0; bảng head 2: C1–C7, số liệu bám đầu vào, ROUGE-L, bge-m3, tiêu đề khớp nhãn, báo riêng nhóm `nguoc_kich_ban` |
| 14 (01/11) | Đọc mù 100 mẫu; đo độ trễ suy luận và VRAM; viết `runs/REPORT_PC1.md` |

## 8. Rủi ro

| Rủi ro | Mức | Cách giảm |
|---|---|---|
| T1 không thắng T0 | Cao | Đã đặt tiêu chí bằng khoảng tin cậy và bootstrap cặp từ đầu. Nếu không thắng thì báo cáo như một kết quả thật |
| Val (6 tháng, lệch nhãn) chọn checkpoint không đại diện cho test (14 tháng) | Trung bình | Báo cáo theo từng quý trên test; không chỉnh tham số theo test |
| Một epoch quá 10 giờ | Trung bình | Cổng B ở ngày 4 |
| LM loss lấn át head 1 | Trung bình | Chỉnh μ hoặc train 2 pha |
| Sinh lời giải thích cho test quá lâu (không có vLLM trên Windows) | Trung bình | Lấy mẫu phân tầng 3.000 dòng |
| xformers 0.0.35 lệch với torch 2.11 | Thấp | Nếu lỗi attention thì gỡ xformers, Unsloth sẽ dùng SDPA |
| `pip install` sau này kéo torch bản CPU | Thấp | Luôn dùng constraint ghim torch |

## 9. Tiêu chí hoàn thành

- [ ] `runs/t0/report_val.md` có trước khi viết bất kỳ code T1 nào (cổng A).
- [ ] `preds_t0a/b/c.parquet` và `preds_t1.parquet` trên test, đạt `check_preds()`.
- [ ] Bảng head 1 trên test: MCC, macro-F1, IC kèm khoảng tin cậy và bootstrap cặp T1 − T0.
- [ ] Bảng head 2: C1–C7, số liệu bám đầu vào, ROUGE-L, bge-m3, đọc mù 100 mẫu, nhóm `nguoc` riêng.
- [ ] Ablation bỏ số và bỏ chữ cho head 1.
- [ ] VRAM và độ trễ suy luận của T1 trên 16 GB.
