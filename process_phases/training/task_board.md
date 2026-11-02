# Task board FinSTAR training (lập 19/10/2026)

Nguồn: `PLAN_TRAINING.md`, `PLAN_PC1_T0_T1.md` §6.4, `REVIEW_GT_FINAL_AND_TRAINING.md` §4–5.
Tổng hợp theo giai đoạn (đã kết luận): `process_phases/README.md`.
Trạng thái: `[x]` xong · `[~]` đang làm · `[ ]` chưa làm · `[-]` bỏ.
Quy tắc chung:
- **Không chạm test** trước task D3.
- Mọi so sánh dùng bootstrap cặp **theo khối 5 ngày**.
- Chỉ được viết "dự báo chiều" khi AUC UP/DOWN có khoảng tin cậy không chứa 0,5.

## Mốc thời gian

| Ngày | Việc |
|---|---|
| 19/10 | A1–A4, B1–B3, E1 |
| 20/10 | Cổng G1 → A5 (run2b), C1 |
| 21–24/10 | C2–C6 (ablation, 3 fold, T2, T4 thử rẻ), E2–E3 |
| 25–28/10 | D1–D2, E4 |
| 29/10–01/11 | D3 (test một lần), D4 viết |

---

## 0. Đã xong

| ID | Task | Output | Kết luận |
|---|---|---|---|
| [x] P0 | Gói `finstar_train/` + 16 test pytest | `finstar_train/`, `tests/` | Nền chung cho T0/T1 |
| [x] T0 | Baseline T0a/T0b/T0c | `runs/preds_t0{a,b,c}.parquet`, `runs/t0/report_val.md` | T0b MCC 0,112 trên val, là ngưỡng cho T1 |
| [x] T1-run1 | Train chung head 1 + head 2, 2 epoch | `runs/t1/run1/`, `runs/preds_t1_run1.parquet`, `gen_val.parquet` | MCC 0,073, **thua** luật biến động 1 đặc trưng (0,097, xem B2). Head 2: title_ok 0,98 |
| [x] R1 | Rà soát GT + DB + phân tích run1 | `REVIEW_GT_FINAL_AND_TRAINING.md` §5 | MCC đến từ FLAT/biến động. Chưa model nào có tín hiệu chiều đứng vững |

---

## A. GPU, PC1 (5060 Ti): head 1 → head 2

### [x] A1. Nhánh μ = 0 trong `train_t1.py` (xong 19/10 14:05)
- **Input:** `t1/train_t1.py`, `PLAN_PC1_T0_T1.md` §6.4 (bảng "Code cần sửa").
- **Việc:** khi `--mu 0`:
  - `load_split(..., with_targets=False)`;
  - gọi `model(b, with_lm=False)`;
  - bỏ bước đo `val_lm`.
  - `run_overnight.ps1` nhận `param($run, $trainArgs)`; predict dùng `--gen-val 0`.
- **Output:** code sửa; `pytest tests` vẫn pass.
- **Xong khi:** chạy thử `--limit 500 --max-steps 40 --mu 0` không lỗi, nhanh hơn run1 khoảng 2 lần.
- **Quyết định sau:** chưa nhanh hơn thì kiểm lại `max_len` (chuỗi phải dừng ở DECISION) rồi mới chạy A3.
- **Kết quả:**
  - `train_t1.py`: `use_lm = mu > 0`. Khi μ = 0 thì train load `with_targets=False`, không load val_lm, gọi `model(b, with_lm=False)`, log `val_lm: null`.
  - `run_overnight.ps1`: nhận `-run`, `-trainArgs` (chuỗi), `-genVal`; log ra `runs/t1/<run>_{overnight,train,predict}.log`.
  - Chạy thử `smoke2` (800 mẫu, 40 bước, bs 16): VRAM 4,3 GB, khoảng 5,9 mẫu/giây; run1 là 3,2.
  - Run thật đạt 7,7 mẫu/giây, **nhanh gấp 2,4 lần run1**. pytest: 17 test pass.
  - **Lỗi đã sửa:** `Start-Process -ArgumentList` làm mất dấu `"` bên trong, `trainArgs` chỉ còn `--mu` (exit 2 lúc 14:10). Đổi sang `-EncodedCommand`.

### [x] A2. Soft token thứ 9: 15 đặc trưng OHLCV (xong 19/10 14:05)
- **Input:**
  - `features.ohlcv_features` (ret_1/5/10/20/59, vol_20/60, range_5/20, gap_1, dist_high/low, volz_1/5, vol_trend);
  - `t1/model_t1.py` (`NumEncoder`, `N_SOFT`).
- **Việc:**
  - Thêm cờ `--feat-token`. Mean/std chỉ tính trên train và lưu vào run dir.
  - `N_SOFT = 9`, thêm `mlp(15)`.
  - **Không** đưa giá trị mức (tab_0, tab_2, macro mức).
- **Output:** code; thêm 1 test: vị trí DECISION đúng khi `N_SOFT = 9`; logit không đổi khi đổi `kich_ban` (test rò nhãn).
- **Xong khi:** pytest pass; chạy thử 40 bước không lỗi.
- **Quyết định sau:** không có.
- **Kết quả:**
  - Cờ `--feat-token`. `NumEncoder(feat=True)` thêm `BatchNorm1d(15) → MLP`; `n_soft = 9` là thuộc tính, thay cho hằng số `N_SOFT`.
  - Chuẩn hoá dùng running mean/var của **BatchNorm** (chỉ học trên train, lưu luôn trong `heads.pt`), nên không cần file thống kê riêng.
  - `predict_t1.py` đọc `feat_token` từ `config.json` của run.
  - Test mới `test_feat_token_shifts_decision_and_keeps_no_leak` pass.
  - **2 lỗi chạy thử bắt được:**
    1. 59.889 mẫu train cắt theo khối 800 sinh ra **1 batch chỉ 1 mẫu**, BatchNorm sẽ crash giữa đêm. `length_batches` giờ bỏ batch 1 mẫu (mất 1 mẫu mỗi epoch).
    2. `predict_head1` trả model về `train()` trước bước sinh lời giải thích. `gen_val` giờ gọi `model.eval()`.

### [~] A3. run2a rồi run2c (đang chạy từ 19/10 14:15, pid 26512)
- **Input:** A1, A2. GPU rảnh (không còn tiến trình python lạ, ví dụ pid 25048).
- **Lệnh:**
  - run2a: `--mu 0 --epochs 1 --evals-per-epoch 8 --bs 16 --accum 1`
  - run2c: như run2a, thêm `--feat-token`
- **Output:** `runs/t1/run2a/`, `runs/t1/run2c/`, `runs/preds_t1_run2{a,c}.parquet`, log.
- **Xong khi:** log có `PREDICT exit=0` cho cả hai.
- **Quyết định sau:** sang cổng **G1**.
- **Đang chạy:** mỗi run 3.744 bước (1 epoch, bs 16) và 8 lần chấm val; train khoảng 2,1 giờ, tổng cả hai khoảng 5 giờ, xong khoảng 19:30–20:00.
  - Theo dõi: `runs/t1/run2a_overnight.log`, `runs/t1/run2a/log.jsonl` (run2c tương tự).
  - Dừng: `Stop-Process -Id 26512`, rồi dừng tiến trình python con.
- **Kết quả run2a (16:08, 19/10): SỤP, không hợp lệ cho G1.**
  - CE train đứng ở 1,098–1,099 (= ln 3, đoán đều 3 lớp) từ bước ~475 tới 2.800/3.744. Run1 (μ = 1) cùng giai đoạn: CE 1,088–1,093.
  - 5 lần eval (bước 468–2.340) đều đoán **một lớp duy nhất** (khi toàn UP, khi toàn FLAT, khi toàn DOWN); MCC 0,000 hoặc −0,027; logloss 1,0986–1,1003. Run1 ở bước 935 đã có MCC 0,054 với dự báo trộn lớp.
  - `best.json` = bước 468 (toàn UP, MCC 0). Rank-IC vẫn ≠ NaN ở 4/5 lần eval, nên đầu hồi quy còn biến thiên; chưa biết lớp phân loại có còn tín hiệu theo AUC hay không.
  - Đọc lại code μ = 0 (`text.encode` → `dec_pos`, `T1.forward`, cộng loss khi `lm_loss=None`): chưa thấy lỗi. Nghi vấn: bỏ loss LM thì LoRA lr 2e-4 trôi vào trạng thái suy biến (loss LM đóng vai trò chính quy hoá).
  - Chấm AUC trên snapshot `runs/t1/run2a_snap/` (bản sao checkpoint bước 468) **thất bại khi chạy song song với train**: `OSError: The paging file is too small (os error 1455)`, máy không đủ RAM/pagefile để nạp 2 model cùng lúc.
- **Quyết định:**
  - run2a không tính vào G1 (một run sụp không chứng minh "LLM không thêm gì").
  - run2c (cùng μ = 0, cùng lr) sẽ sụp tương tự nên **đã huỷ**. Người dùng dừng chuỗi pid 26512 lúc ~16:15 (run2a dừng ở bước ~2.800, run2c chưa bắt đầu).
- **Chấm `run2a_snap` (checkpoint bước 468), `runs/t1/run2a_snap/report_val.md`:**

  | | MCC | AUC FLAT | AUC chiều [CI] | ρ | Rank-IC [CI] (t) | Logloss |
  |---|---|---|---|---|---|---|
  | run2a bước 468 | 0,000 (toàn UP) | 0,534 | 0,538 [0,490; 0,591] | 0,30 | 0,070 [−0,013; 0,160] (1,31) | 1,1003 |
  | run1 | 0,072 | 0,606 | 0,489 [0,441; 0,533] | 0,52 | −0,023 | — |
  | T0b | 0,112 | 0,634 | 0,525 [0,482; 0,570] | 0,88 | 0,064 (1,20) | 1,0850 |

  - Kết luận: **sụp thật ở đầu phân loại.** Xác suất gần đều nên argmax luôn một lớp, và AUC FLAT chỉ 0,534, thua run1. Không phải lỗi chọn ngưỡng.
  - Đầu hồi quy vẫn có Rank-IC ngang T0b, nhưng CI chứa 0 nên không kết luận được gì.
- **Chẩn đoán lỗi code hay siêu tham số (16:25–16:45):**
  - Lệnh: `--run diag_init_lowlr --init run1 --mu 0 --lr-lora 2e-5 --lr-head 1e-4 --limit 3000 --eval-limit 2000 --evals-per-epoch 4 --epochs 1 --bs 16`. Output: `runs/t1/diag_init_lowlr/`, log `runs/t1/diag_init_lowlr.log`.
  - Kết quả (2.000 mẫu val, 188 bước):

    | Bước | 0 (INIT) | 47 | 94 | 141 | 188 |
    |---|---|---|---|---|---|
    | MCC | 0,077 | 0,075 | 0,071 | 0,066 | 0,068 |
    | Recall F/D/U | 0,69/0,08/0,36 | 0,68/0,12/0,34 | 0,66/0,08/0,39 | 0,71/0,10/0,30 | 0,71/0,11/0,30 |

  - CE train 1,07–1,10, dự báo vẫn trộn lớp, không sụp. MCC giảm nhẹ (0,077 → 0,068) nhưng nằm trong nhiễu của tập 2.000 mẫu.
  - **Kết luận: đường code μ = 0 không có lỗi.** run2a sụp do lr LoRA 2e-4 khi không còn loss LM giữ biểu diễn. Phát hiện cho luận văn: loss LM (head 2) đóng vai trò chính quy hoá cho head 1.
- **Chạy lại (người dùng duyệt "bắt đầu phần 2a, 2c trước"; A5 chưa xếp hàng):** chuỗi pid **31552**, bắt đầu 16:42 ngày 19/10.
  - run2a_lr5: `--mu 0 --epochs 1 --evals-per-epoch 8 --bs 16 --accum 1 --lr-lora 5e-5`, gen-val 0. Chỉ đổi lr LoRA so với run2a; lr head giữ 1e-3.
  - run2c_lr5: như trên, thêm `--feat-token`.
  - Output: `runs/t1/run2{a,c}_lr5/`, log `runs/t1/run2{a,c}_lr5_{overnight,train,predict}.log`, `runs/preds_t1_run2{a,c}_lr5.parquet`, `report_val.md` trong thư mục run.
  - Khởi động ổn: 7,8 mẫu/s, VRAM 4,3 GB, ETA train ~2,1 h. Dự kiến run2a_lr5 xong ~19:00, run2c_lr5 xong ~21:30.
  - Kiểm sụp: lần eval đầu (bước 468, ~17:00). Nếu lại toàn một lớp hoặc logloss ≈ 1,0986 thì dừng chuỗi (`taskkill /T /F /PID 31552`, người dùng chạy) và xếp A5 từ run1.
  - Dừng: `taskkill /T /F /PID 31552`.
  - **Eval 1 run2a_lr5 (bước 468, 17:05):** MCC 0,021, recall F/D/U 0,00/0,00/1,00 (gần như toàn UP), logloss 1,0966, Rank-IC 0,049, macro-F1 0,174.
    - So run2a cùng bước: MCC 0,000, logloss 1,1003, toàn UP. Logloss hơi dưới ln 3 (đúng hướng) nhưng **chưa phân biệt được "chưa học" với "sụp"**. CE train cũng không phân biệt được: run2a chỉ dính 1,0986 từ khoảng bước 950.
    - Advisor: **chưa kill**. Mốc quyết định là eval 2 (bước 936, epoch 0,25), so được trực tiếp với run1 bước 935 (MCC 0,054, recall 0,17/0,006/0,89) và run2a bước 936 (MCC −0,027, toàn UP).
    - **Tiêu chí ở bước 936:**
      - mọi recall lớp không phải UP < 0,05 **và** MCC < 0,03 → sụp, kill chuỗi 31552, chuyển A5 từ run1;
      - có recall lớp không phải UP ≥ 0,05 **và** MCC ≥ 0,03 → chạy tiếp;
      - ở giữa → chờ thêm eval 3 (bước 1.404).
    - **Lưu ý khi viết luận văn:** bài chẩn đoán hạ **cả** lr LoRA (2e-5) lẫn lr head (1e-4), còn lần chạy lại chỉ hạ lr LoRA (lr head vẫn 1e-3). Nếu run2a_lr5 sụp thì chỉ được viết "run2a sụp ở lr LoRA 2e-4 / lr head 1e-3, fine-tune lr nhỏ từ run1 thì không sụp". **Không** được viết "bắt buộc phải có loss LM", vì lr head chưa được thử riêng.
  - **Eval 2 run2a_lr5 (bước 936, 17:20):** MCC **0,053**, recall F/D/U 0,657/0,000/0,431, logloss 1,0929 (giảm tiếp), Rank-IC 0,028, macro-F1 0,289.
    - Đạt tiêu chí "chạy tiếp" (recall FLAT 0,657 ≥ 0,05, MCC ≥ 0,03). Ngang run1 cùng bước (0,054), trong khi run2a cũ ở bước này là −0,027.
    - **Quyết định: không sụp, để chạy hết chuỗi.**
    - Chưa đoán DOWN lần nào (recall 0). Run1 cùng bước cũng chỉ 0,006.
    - **Eval 3 (bước 1.404):** MCC **0,0715**, recall F/D/U 0,87/0,21/0,03, đã bắt đầu đoán DOWN. MCC ngang mức tốt nhất của run1 (0,072), nhưng đang dồn sang đoán FLAT.
    - Còn lại: chờ eval 4–8, rồi report_val (~19:00).
    - 17:55: người dùng "ok bạn cứ làm đi" sau F1, nên **tiếp tục theo dõi** run2a_lr5 → run2c_lr5 rồi chấm cổng G1. Mở rộng `--feat-token` bằng tech_ob vẫn chờ Q1.
    - 19:11: run2a_lr5 **train xong** (exit 0); đang predict/report. MCC eval theo bước 468→3744: 0,021 / 0,053 / **0,0715** / 0,056 / 0,042 / 0,058 / 0,048 / 0,059. Best = bước 1.404 (recall F/D/U 0,87/0,21/0,03, logloss 1,0949). Sau bước 1.404 không tăng nữa, logloss đi ngang ~1,09–1,11. **Không sụp** nhưng đỉnh 0,0715 < bvol 0,097, gần như chắc **trượt G1** (chờ report_val để chốt).
    - 19:12: tác vụ nền chờ run2a_lr5 bị Claude Code dừng vì máy thiếu RAM (không phải lỗi run). Chuỗi GPU pid 31552 vẫn chạy; run2c_lr5 sẽ tự bắt đầu sau predict. Chưa bật lại tác vụ chờ.
    - 19:22: người dùng "ok bật tác vụ theo dõi đi": bật lại tác vụ chờ (chờ DONE của run2a_lr5, rồi kiểm config run2c_lr5). Lúc này run2a_lr5 đang predict (bắt đầu 19:11).
    - 19:27: run2a_lr5 **PREDICT exit 0**, `report_val.md` có. Chuỗi tự chuyển sang run2c_lr5 (config đúng: `feat_token: true`, lr_lora 5e-5, lr_head 1e-3, μ 0). Đã đặt tác vụ chờ lần eval đầu của run2c_lr5 để kiểm sụp.
    - **Kết quả run2a_lr5 (val, checkpoint bước 1.404):** MCC **0,0714** [0,032; 0,106]; Macro-F1 0,272; AUC FLAT 0,594; AUC chiều 0,482 [0,438; 0,526]; MCC chiều −0,046; ρ 0,524; Rank-IC −0,012 [−0,052; 0,038]; logloss 1,0949; recall F/D/U 0,869/0,205/0,026. So cặp với t0b: ΔMCC −0,041 [−0,088; −0,007]*, ΔAUC chiều −0,044 [−0,109; 0,025].
    - **Chấm (phần run2a của G1):** trượt. MCC < bvol 0,097; không hơn run1 (0,072, ΔMCC ≈ 0) nên giả thuyết "loss LM lấn át head 1" **không được ủng hộ**; kém t0b có ý nghĩa; không có tín hiệu chiều (CI AUC chiều chứa 0,5). ρ 0,52 < 0,7: p_flat không chỉ là biến động, nhưng phần còn lại cũng không ra chiều.
    - 19:47: run2c_lr5 eval 1 (bước 468): MCC −0,010, toàn DOWN (recall F/D/U 0/1/0), logloss 1,0994. Cùng trạng thái "chưa học" như run2a_lr5 ở bước 468 (0,021, toàn UP, 1,0966), sau đó run2a_lr5 đã tự hồi. **Chưa kill**; áp lại tiêu chí của advisor ở bước 936 (~20:05): mọi recall không phải lớp đoán toàn bộ < 0,05 và MCC < 0,03 thì hỏi advisor rồi kill.
    - 20:05: run2c_lr5 eval 2 (bước 936): MCC 0,000, **toàn UP** (recall F/D/U 0/0/1), logloss 1,0975. Đạt tiêu chí kill. CE train bước 500–950: TB 1,0996, nhỏ nhất 1,0957 (≈ ln 3, đứng yên); run2a_lr5 cùng đoạn TB 1,0982, nhỏ nhất 1,0872. Lật toàn DOWN → toàn UP giữa 2 eval là dấu hiệu xác suất gần đều.
    - **Hỏi advisor (20:06):** đồng ý kill. Ghi đúng: "run2c_lr5 (μ = 0, lr 5e-5, feat-token) chưa học được sau 2/8 eval nên kill", **không** ghi "feat-token không giúp" (câu hỏi feat-token còn bỏ ngỏ; điều này ảnh hưởng cả kế hoạch tech_ob/Q1 vốn đi qua `--feat-token`).
    - **Chấm G1:** run1 0,072, run2a_lr5 0,071, đều ≤ bvol 0,097 → dòng 3 bảng G1: **dừng tune head 1 bằng LLM**; luận văn ghi "LLM không thêm gì so với GBM ở head 1". **A5 khởi tạo từ run1** (không phải run2a_lr5 dù MCC ngang): run1 có head 2 đã học (val_lm 0,3825), head 2 của run2a_lr5 chưa train; A5 dùng μ = 0,5. A5 không dùng `--feat-token`.
    - Chưa làm: bootstrap cặp run2a_lr5 với run1 (để ở pha C).
    - Kế tiếp khi GPU rảnh: chạy thử 40 bước `--fold 2023` và `--ablate facts` → xếp A5 qua đêm: `--init run1 --mu 0.5 --lr-lora 5e-5 --lr-head 1e-4 --epochs 1`.
    - 20:55: chuỗi **chưa bị kill** (người dùng chưa chạy taskkill), run2c_lr5 ở bước 2.275/3.744. Eval 3 (1.404): MCC 0,024, recall F/D/U 0,55/0/0,49, logloss 1,0985; eval 4 (1.872): MCC 0,033, recall 0,22/0,83/0, logloss 1,0978. Vẫn lật lớp, logloss ≈ ln 3: chưa học. Còn ~1 h train + ~15 phút predict; G1 không đổi (dù kết quả cuối thế nào cũng khó vượt 0,097).
    - 20/10 sáng (đọc log): run2c_lr5 **tự học muộn**. Eval 5 (2.340): MCC 0,079, recall F/D/U 0,76/0,37/0, logloss 1,0959; eval 6 (2.808): **MCC 0,097**, recall 0,77/0/0,38, logloss **1,0889** (thấp nhất trong mọi run T1), `best.json` = bước 2.808. Log dừng ở bước 3.100 lúc 21:27 19/10, không có dòng TRAIN exit, không chạy predict (tiến trình chết giữa chừng, không rõ lý do). **Sửa ghi nhận lúc 20:06:** kill ở bước 936 là quá sớm, token đặc trưng chưa bị bác. G1 không đổi: 0,097 là điểm chọn trên val (tốt nhất trong 6 eval, lạc quan), vẫn ≤ bvol 0,097 và < T0b 0,112; cần predict để có CI + AUC chiều.
  - Sau khi GPU rảnh:
    1. Chấm `run2a_snap` (`predict_t1.py --run run2a_snap --gen-val 0`), đọc AUC FLAT / AUC chiều / ρ.
    2. Nếu sụp thật: test ngắn `--init run1 --mu 0 --lr-lora 2e-5 --lr-head 1e-4 --limit 3000 --eval-limit 2000 --evals-per-epoch 4`. Nếu MCC rơi về 0 ngay ở lr nhỏ thì là lỗi code; nếu giữ khoảng 0,05–0,08 thì là siêu tham số, chạy lại run2a'/run2c' với lr-lora nhỏ.
    3. Dự phòng: nếu tới khoảng 17:00 μ = 0 vẫn chưa ổn, lấy run1 làm mốc head 1 và chạy A5 (`--init run1 --mu 0.5 ...`) qua đêm.

### Cổng G1 (sáng 20/10): chọn checkpoint head 1
Đọc report mới (B1) cho run1, run2a, run2c, T0b, T0b-fair (B2), luật biến động (B2).

| Kết quả | Quyết định |
|---|---|
| run2c: MCC val > bvol (0,097) **và** spearman(p_flat, −range_20) ≥ 0,7 | Head 1 chốt = run2c. A5 khởi tạo từ run2c |
| run2a hơn rõ run1 (ΔMCC có khoảng tin cậy > 0), run2c không thêm gì | Nguyên nhân là LM lấn át. A5 khởi tạo từ run2a |
| Cả hai vẫn ≤ 0,097 (không hơn luật biến động) | **Dừng tune head 1 bằng LLM.** Luận văn ghi "LLM không thêm gì so với GBM ở head 1". A5 khởi tạo từ checkpoint tốt nhất |
| Bất kỳ run nào có AUC UP/DOWN với khoảng tin cậy > 0,5 | Ghi nhận "có tín hiệu chiều". Kiểm lại trên 3 fold (C3) trước khi tin |

### [x] A4. Cờ `--init <run>` cho train 2 pha (xong 19/10 14:08)
- **Input:** `PLAN_PC1_T0_T1.md` §6.4 (`peft.set_peft_model_state_dict` + `heads.pt`).
- **Output:** code; log in ra số key LoRA đã load, phải bằng số tham số LoRA.
- **Xong khi:** chạy thử `--init runs/t1/run1 --max-steps 40`; MCC val ở bước 0 khớp với run1.
- **Quyết định sau:** không có. Làm trong ngày 19–20/10 để kịp A5.
- **Kết quả:**
  - `init_from()` dùng `set_peft_model_state_dict` + `heads.pt`. Assert số tensor LoRA trong file bằng số tham số `lora_` của model (392 = 392). Khi có `--init` thì in `INIT_EVAL` trước khi train.
  - Chạy thử `smoke3 --init run1 --mu 0.5`: MCC val ở bước 0 = **0,07218650**, khớp từng chữ số với `best.json` của run1. val_lm 0,389 (run1: 0,3825). Đường LM khi μ > 0 vẫn chạy.
  - Cờ nhận **tên run** trong `runs/t1/`, ví dụ `--init run2c`. Run khởi tạo phải cùng `--feat-token` với run gốc, sai thì `load_state_dict` báo lỗi.

### [x] A5. run2b: bật head 2 sau khi head 1 đã học (đêm 20/10)
- **Input:** checkpoint chọn ở G1; A4.
- **Lệnh:** `--init <G1> --mu 0.5 --lr-lora 5e-5 --lr-head 1e-4 --epochs 1`
- **Output:** `runs/t1/run2b/`, `gen_val.parquet`, preds.
- **Xong khi:** `PREDICT exit=0`.
- **Quyết định sau:**
  - MCC giảm so với checkpoint gốc (ΔMCC có khoảng tin cậy < 0): head 1 lấy từ checkpoint gốc, head 2 lấy từ run2b. Khi suy luận dùng 2 adapter.
  - Không giảm: dùng run2b cho cả hai head.
  - So run1 với run2b chính là bảng **CH3**.
- **Kế hoạch đêm 20/10 (người dùng giao lúc 01:34, chạy tự động tới 10:00, không hỏi lại; advisor review ở mỗi điểm quyết định):**
  1. ~01:50: predict run2c_lr5 (bước 2.808, `--gen-val 0`) → MCC + CI, AUC chiều.
  2. Chạy thử đúng cấu hình A5: `--run smoke_a5 --init run1 --mu 0.5 --lr-lora 5e-5 --lr-head 1e-4 --bs 16 --accum 1 --limit 3000 --eval-limit 2000 --max-steps 40` → kiểm `--init` + nhánh LM, đo VRAM và mẫu/giây; từ đó chọn `--epochs` để train xong trước ~08:20.
  3. A5 (`run2b`) chạy tách khỏi terminal bằng `Start-Process pwsh ... run_overnight.ps1 -run run2b -genVal 200`, `--bs 16 --accum 1`. **Không** dùng `--feat-token` (nạp `--init` chặt ở `train_t1.py:127` sẽ lỗi; và trộn 2 biến vào một run). Hiệu ứng token đặc trưng đo riêng ở bước 4.
  4. Trong lúc A5 train (CPU): bootstrap cặp khối 5 ngày run2c_lr5 với run2a_lr5 (hai run chỉ khác `--feat-token`) và với bvol. Một seed, chọn tốt nhất trong 6 eval: ghi đúng phạm vi.
  5. Theo dõi eval của A5. Luật kill: recall các lớp không chiếm đa số < 0,05 **và** MCC < 0,03 ở ≥ 2 eval liên tiếp **và** val_lm không giảm → hỏi advisor rồi mới kill.
  6. Sau predict A5 (~09:00): nếu GPU rảnh, chạy thử 40 bước `--fold 2023` và `--ablate facts`.
  - **Không làm đêm nay:** T1-fair (cần viết `--drop-level`, thuộc F3 Task 1.1 chưa duyệt), mọi code data v2 (F3). Không mở số liệu test.
  - 01:48 predict run2c_lr5: MCC **0,096 [0,066; 0,128]**, AUC chiều 0,492 [0,448; 0,527], recall F/D/U 0,77/0/0,38, logloss 1,0889. ΔMCC vs t0b −0,017 [−0,043; +0,013] (không thua có ý nghĩa, lần đầu với T1). Token đặc trưng: run2a_lr5 − run2c_lr5 = −0,024 [−0,077; +0,021] → chưa có bằng chứng. Ngang bvol (+0,002 [−0,033; +0,035]). G1 giữ, A5 không đổi. Chi tiết `process_phases/09_dem_20_10_a5.md`.
  - 01:55 smoke_a5 đạt (init run1 OK, val_lm 0,3599 → 0,3583, VRAM 6,8 GB). **01:56 chạy A5 = run2b**, pid pwsh 31632 (lần 1 pid 20116 lỗi quoting `-Command`, chạy lại bằng `-File` lúc 01:57), `--init run1 --mu 0.5 --lr-lora 5e-5 --lr-head 1e-4 --bs 16 --accum 1 --epochs 1 --evals-per-epoch 8`, `-genVal 200`. Dự kiến train xong ~07:30, predict ~08:20.
  - 02:45–04:00 eval run2b: MCC 0,069 / 0,070 / 0,070; val_lm 0,3825 (init) → 0,372 → 0,3693 → 0,3676. **04:05 phát hiện:** checkpoint chỉ lưu khi MCC tăng, không lưu bước cuối → head 2 của run2b (và của run1: 0,3825 so với 0,3553 cuối) không phải bản tốt nhất. Không kill (advisor). Đã sửa `train_t1.py` (lưu `last/`) + `predict_t1.py` (`--run <run>/last`) cho run sau, chưa thử GPU.
  - 07:29 train xong (eval cuối MCC 0,085, val_lm 0,3630; bước cuối cũng là best nên không mất gì). 08:17 PREDICT exit 0. **Head 1:** MCC 0,086 [0,059; 0,106], AUC chiều 0,480 [0,423; 0,531]; so run1 ΔMCC +0,013 [−0,012; +0,035] (không giảm), so t0b −0,026 [−0,066; +0,007]. **Head 2:** đạt C1–C7 92,5% (run1 92,5%), từ chối E3 5,5%, đạt trên phần giữ 97,9%, ROUGE-L 0,421 (run1 0,431): ngang run1. **Kết luận A5: run2b là checkpoint T1 cho cả hai head**; train 2 pha không hại, không cải thiện rõ.
  - 08:18 chuỗi chạy thử bị dừng vì RAM thấp (không tự chạy lại). `--fold 2023` vẫn chạy xong, `last/` được ghi đúng. Chưa chạy: `--ablate facts`, predict `smoke_fold/last`. Tổng kết sáng: `process_phases/09_dem_20_10_a5.md`.
  - 08:51–08:52 (người dùng cho chạy): `--ablate facts` 40 bước đạt (20 mẫu/s, VRAM 3,3 GB, `last/` có số eval); predict `smoke_fold/last` đạt (`preds_t1_smoke_fold_last.parquet`). Nhánh code C2/C3 sẵn sàng.

---

## B. CPU / 3050: đánh giá và baseline

### [x] B1. Sửa `finstar_train/report.py` + `metrics.py` (xong 19/10 14:45)
- **Input:** `metrics.bootstrap`, `report.table`; code phân tích ở §5.1 của review.
- **Việc:**
  - Bootstrap theo khối 5 ngày (tham số `block = 5`), áp cho mọi khoảng tin cậy và cả bootstrap cặp.
  - Thêm cột: AUC FLAT/còn lại, AUC UP/DOWN (trên mẫu không FLAT), MCC UP/DOWN, spearman(p_flat, −range_20).
  - t của Rank-IC chia cho √5.
- **Output:** code; `runs/t0/report_val.md`, `runs/t1/run1/report_val.md` sinh lại; thêm test cho block bootstrap (`block = 1` phải ra đúng kết quả cũ).
- **Xong khi:**
  - pytest pass;
  - với `block = 5`, khoảng tin cậy ΔMCC(T1 − T0b) ≈ [−0,082; −0,004];
  - khoảng tin cậy Rank-IC của T0b chứa 0.
- **Quyết định sau:** từ đây mọi report dùng `block = 5`. Sửa câu "t 2,67" trong `PLAN_PC1_T0_T1.md`.
- **Lưu ý:** file dùng chung với session PC1, cần báo trước khi sửa.
- **Kết quả:**
  - `metrics.HORIZON = 5`; `bootstrap(..., block=5)` là bootstrap khối liền nhau, `block=1` trùng đúng cách cũ (có test).
  - `point()` thêm `auc_flat`, `auc_dir`, `mcc_dir`; `rank_ic_t` chia √5. Bootstrap thêm CI cho `auc_dir`.
  - `report.table(..., block=5)` thêm bảng **Tách MCC** (AUC FLAT, AUC chiều [CI], MCC chiều, ρ(p_flat, −range_20)) và cột ΔAUC chiều; CLI có `--block`.
  - pytest: **19 test pass** (thêm `test_block_1_is_plain_day_bootstrap`, `test_block_bootstrap_is_wider_when_days_are_correlated`).
  - Đã sinh lại `runs/t0/report_val.md` và `runs/t1/run1/report_val.md`; bản cũ giữ ở `*_dayboot.md`. Đã sửa câu "t 2,67" trong `PLAN_PC1_T0_T1.md`.
  - **Số mới trên val (khối 5 ngày):**

    | | MCC [CI] | AUC FLAT | AUC chiều [CI] | MCC chiều | ρ | Rank-IC [CI] (t) |
    |---|---|---|---|---|---|---|
    | T0b | 0,112 [0,080; 0,142] | 0,634 | 0,525 [0,482; 0,570] | +0,030 | 0,88 | +0,064 [−0,018; +0,148] (1,20) |
    | T0c | 0,035 [0,004; 0,064] | 0,544 | 0,487 [0,450; 0,520] | −0,015 | 0,16 | −0,017 (−0,39) |
    | T1 run1 | 0,073 [0,046; 0,096] | 0,606 | 0,489 [0,441; 0,533] | −0,032 | 0,52 | −0,023 (−0,57) |

  - So cặp T1 − T0b: ΔMCC [−0,081; −0,002] (vẫn kém, sát), **ΔRank-IC [−0,211; +0,021] giờ chứa 0** (theo ngày từng là có ý nghĩa), ΔAUC chiều [−0,105; +0,028].
- **Quyết định:** từ nay mọi report dùng khối 5 ngày (mặc định). Chưa model nào có AUC chiều với CI > 0,5.

### [x] B2. Baseline mới, 3 fold (2023, 2024, val 2025H1, gap 5 phiên) (xong 19/10 14:35)
- **Input:** `t0_baseline.py`, `features.numeric_features`, cột ticker + ngành.
- **Việc:**
  - B-vol: luật range_20 < phân vị q (chọn trên train) → FLAT, còn lại → UP.
  - B-mom: dấu của ret_5 / ret_20.
  - **T0b-fair:** bỏ tab_0, tab_2 và macro mức; thêm ticker và ngành (categorical).
- **Output:**
  - `runs/preds_bvol.parquet`, `runs/preds_bmom.parquet`, `runs/preds_t0b_fair.parquet` (val);
  - `runs/t0/report_folds.md`: bảng 3 fold với MCC, AUC FLAT, AUC UP/DOWN, Rank-IC.
- **Xong khi:** B-vol trên val khớp §5.1. **Đính chính:** §5.1 ghi 0,075 là sai (lỗi closure trong script tính tay: dùng ngưỡng của vòng lặp cuối). Số đúng là **0,097**, kiểm bằng `metrics.mcc` và sklearn.
- **Quyết định sau:**
  - T0b-fair thay T0b làm **ngưỡng chính** cho T1.
  - Nếu T0b-fair < T0b trên cả 3 fold thì giữ cả hai trong bảng và ghi rõ T0b dùng giá trị mức (rủi ro trôi phân phối trên test).
- **Kết quả** (`t0_folds.py` → `runs/t0/report_folds.md`, `runs/t0/folds.csv`, `runs/preds_{bvol,bmom,t0b_fair}.parquet`; chạy CPU khoảng 8 phút):

  | Fold | bvol | bmom | t0b | t0b_fair |
  |---|---|---|---|---|
  | 2023 MCC | 0,086 | 0,068 | 0,048 | **0,096** |
  | 2024 MCC | 0,023 | 0,040 | 0,052 | **0,061** |
  | val MCC | 0,097 | 0,072 | **0,112** | 0,072 |
  | **TB MCC** | 0,069 | 0,060 | 0,071 | **0,076** |
  | AUC chiều 2023 / 2024 / val | 0,520 / 0,492 / 0,515 | 0,499 / 0,502 / 0,488 | 0,504 / 0,494 / 0,525 | **0,555 / 0,546** / 0,477 |
  | Rank-IC (t) 2023 / 2024 / val | — | ≈ 0 | 0,044 (1,5) / −0,017 / 0,062 (1,1) | **0,075 (2,3) / 0,083 (2,5)** / 0,000 |

  - **t0b_fair là model duy nhất có tín hiệu chiều với khoảng tin cậy không chứa 0,5:** fold 2023 [0,528; 0,581], fold 2024 [0,513; 0,584]; Rank-IC t > 2 ở cả hai fold. **Nhưng mất hẳn ở val** (AUC 0,477, Rank-IC 0).
  - Val 2025H1 khác 2 năm trước: T0b (có giá trị mức) thắng ở val nhưng thua ở 2023 và 2024. Luật biến động cũng thắng ở val (0,097).
  - Động lượng/đảo chiều đơn giản (bmom) không có tín hiệu chiều ở fold nào.
- **Quyết định:**
  1. Theo luật đã đặt (T0b-fair không thua T0b ở cả 3 fold): **T0b-fair là baseline chính trên 3 fold**. Trên riêng val, ngưỡng so sánh vẫn là T0b (0,112) và bvol (0,097).
  2. Cổng G1 sửa: run2a/run2c phải **> bvol 0,097 trên val**, nếu không thì LLM thua luật 1 đặc trưng.
  3. **C3 (T1 trên 3 fold) thành bắt buộc**, vì val khác hẳn 2 fold kia; kết luận chỉ dựa trên val sẽ sai.
  4. Hướng đáng thử tiếp: tín hiệu chiều của t0b_fair đến từ mã cổ phiếu (categorical) cộng với việc bỏ giá trị mức → T1 có thể cần token mã cổ phiếu (đã có tên mã trong fact sheet).

### [x] B3. Thử rẻ cho CH2: embedding chữ → LightGBM (xong 19/10 14:40)
- **Input:**
  - `finstar.news_embeddings` (768 chiều) trong DB `fin_cap` (chỉ đọc);
  - hoặc bge-m3 trên `fact_sheet_vi`;
  - cấu hình T0b-fair.
- **Output:** `runs/t0/report_text_emb.md`: T0b-fair so với T0b-fair + embedding (PCA 32), trên 3 fold.
- **Xong khi:** có bảng.
- **Quyết định sau:**
  - AUC UP/DOWN có khoảng tin cậy > 0,5 trên ≥ 2 fold: mở **C5** (T4 PhoBERT fine-tune).
  - Không: bỏ T4 fine-tune. CH2 trả lời bằng bảng này cộng ablation C2.
- **Kết quả:**
  - `t0_news_emb.py`: đọc DB read-only, đủ 20.592/20.592 bài có embedding. Trung bình theo mẫu rồi PCA 32 (fit trên train, giữ 65,3% phương sai) → `runs/t0/news_emb_pca32.parquet`. Mẫu có tin: train 47,5%, val 58,9%, test 61,9%.
  - `t0_folds.py --models t0b_fair t0b_fair_emb --tag text_emb` → `runs/t0/report_text_emb.md`:

    | Fold | MCC fair → +emb | AUC chiều fair → +emb | Rank-IC fair → +emb |
    |---|---|---|---|
    | 2023 | 0,096 → 0,096 | 0,555 → 0,554 | 0,075 → 0,080 |
    | 2024 | 0,061 → 0,062 | 0,546 → 0,548 | 0,083 → 0,079 |
    | val | 0,072 → 0,086 | 0,477 → 0,486 | 0,000 → −0,005 |
    | TB | 0,076 → 0,081 | 0,526 → 0,530 | 0,053 → 0,051 |

  - **Đính chính điều kiện:** "AUC chiều có CI > 0,5 trên ≥ 2 fold" không đo đúng thứ cần đo, vì t0b_fair **không có** embedding cũng đã đạt (fold 2023, 2024). Điều kiện đúng: **ΔAUC chiều do thêm embedding** > 0. Kết quả Δ ≈ 0 ở cả 3 fold.
- **Quyết định:** embedding tin tức **không cộng thêm tín hiệu chiều** → **đóng C5** (không fine-tune PhoBERT). CH2 về tin tức trả lời bằng bảng này; phần còn lại của CH2 là ablation fact sheet trong C2.

---

## F. Gói dữ liệu mới `FinSTAR_train_data_v1` (giao 19/10 17:40)

### [x] F1. Đánh giá gói dữ liệu mới có nâng chất lượng không (xong 19/10 ~17:50; tech_ob chờ Q1)
- **Yêu cầu của người dùng:** "tạm dừng mọi task hiện tại… đọc toàn bộ trong folder FinSTAR_train_data_v1… bản data mới đỡ sạn hơn… phân tích chi tiết xem có nâng cao được chất lượng lên không".
  - "Tạm dừng" được hiểu là ngừng việc của mình: đã dừng tác vụ chờ run2a_lr5.
  - Run GPU (chuỗi pid 31552) **vẫn chạy**, vì train không tạm dừng được và kill thì mất tiến độ. F1 chỉ dùng CPU.
- **Input:** `FinSTAR_train_data_v1/FinSTAR_train_data_v1/`:
  - `README.md`: kiến trúc T1+;
  - `data/finstar_train_table.parquet`: 120 cột;
  - `data/token_features_v1/`: `token_features.parquet` 79.676 × 29, `news_items.npz`, `token_spec.json`;
  - `finstar_tokens.py`;
  - `tests/`.
- **Kết quả bước 1 (17:45):**
  - **Bảng train chính giống hệt dữ liệu đang dùng.** Cùng 79.676 `sample_id`, cùng 120 cột. 0 khác biệt ở `split`, `label_direction`, `excess_return_5d`, `fact_sheet_vi`, `explanation_vi`, `kich_ban`, `head2_mask`, `nguoc_kich_ban`, `audit_ok`. `ohlcv_window`, `tabular_*`, `macro_tabular` lệch 0,0 trên 3.000 mẫu ngẫu nhiên. Manifest ghi nguồn sha `de6fba35…`, đúng file PC1 đang dùng; chỉ khác cách lưu mảng.
  - ⇒ Nhãn, head 2 và đầu vào hiện tại **không có gì được "làm sạch" thêm**. Phần mới duy nhất là **`token_features_v1`**: 7 nhóm số (tech 22, trade 6, esg 31, media 18, bctc 8, macro 27, cal 3, kèm mask), id mã/ngành/lịch, tin theo từng bài (embedding 768 + loại/chiều/tuổi/11 số liệu), dữ kiện theo từng dòng (`fact_*`).
  - Test của gói: **22 pass, 1 skip** (test cần bảng nguồn).
- **Bước 2 (đang làm):**
  - quét rò rỉ đơn biến (IC với excess, AUC FLAT theo fold);
  - LightGBM 3 fold: t0b_fair so với t0b_fair + từng nhóm nguồn, bootstrap cặp khối 5 ngày.
  - **Luật chấp nhận:** một nhóm chỉ được coi là có thêm tín hiệu khi ΔAUC chiều hoặc ΔMCC có CI > 0 trên ≥ 2/3 fold.
- **Cần kiểm thời điểm:** `trade.*` và `foreign*` là số liệu cả phiên t, trong khi `prediction_at` là 14:45; khối ngoại cả ngày công bố sau giờ đóng cửa (câu hỏi Q1). Các bộ đếm media trong phiên cũng cần kiểm.
- **Kết quả bước 2a, quét rò rỉ** (`t0_token_scan.py` → `runs/t0/token_scan.csv`, 115 cột): không cột nào tốt đến mức đáng ngờ. Mạnh nhất là `szr5`, IC 0,057 / 0,033 / 0,032 / 0,117 (train < 2023 / 2023 / 2024 / val), cùng dấu ở mọi đoạn. `beta60` đổi dấu giữa 2023 và 2024. `vol20` và `bbw` chỉ lặp lại tín hiệu biến động.
- **Kết quả bước 2b, LightGBM 3 fold** (`t0_folds.py --tag tokens` → `runs/t0/report_tokens.md`, `runs/t0/tokens.csv`, log `runs/t0/tokens.log`; khoảng 35 phút CPU). t0b_fair tái lập đúng số B2 (2023: 0,096).

  | Nhóm thêm vào t0b_fair | MCC TB 3 fold | AUC chiều TB | Fold có Δ CI > 0 (ΔMCC hoặc ΔAUC chiều) | Đạt luật ≥ 2/3? |
  |---|---|---|---|---|
  | (gốc t0b_fair) | 0,076 | 0,526 | — | — |
  | **tech_ob** (obi5, szr5, hit_up5, hit_dn5) | 0,083 | **0,540** | 2023 ΔMCC +0,012; 2024 ΔAUC +0,009; val ΔAUC **+0,027** | **Đạt (3/3)** |
  | macro_new (15 cột macro mới) | 0,085 | 0,530 | 2023 ΔMCC +0,015 | Không (1/3) |
  | foreign | 0,079 | 0,529 | val ΔMCC +0,012 (cận dưới 0,000) | Không (1/3) |
  | all (135 cột) | 0,081 | 0,525 | không fold nào; Rank-IC 2024 **giảm** −0,054* | Không |
  | tech_long, trade_px, media, bctc, cal | 0,074–0,083 | 0,524–0,530 | không | Không |
  | esg | 0,071 | 0,518 | 2023 **giảm** (ΔAUC −0,030*) | Không, có hại |

  - Val sau khi thêm tech_ob: AUC chiều 0,477 → **0,504 [0,454; 0,548]**, vẫn chưa có tín hiệu chiều trên val.
  - **Lưu ý thống kê:** luật được xét theo từng nhóm. Nếu nhóm thật ra không có tác dụng, xác suất nó "đạt ≥ 2/3 fold" do may mắn là khoảng 3%, nên trong 10 nhóm có khoảng 25% khả năng một nhóm nào đó đạt nhờ may. Vì thế macro_new và foreign (chỉ 1/3) bị loại là đúng. Còn tech_ob đạt 3/3: khả năng do may chỉ khoảng 0,1%, nên đây là kết quả vững.
  - **Độ lớn chưa chắc:** IC val của `szr5` (0,117) gấp 3–4 lần các đoạn khác, nên mức tăng lớn nhất trên val (+0,027) dựa vào một cột có hành vi bất thường trên val. Chỉ khẳng định được **dấu nhất quán**; trên val vẫn chưa có tín hiệu chiều.
  - **Thời điểm của tech_ob chưa rõ:** `obi5` / `szr5` là "trung bình 5 phiên" của sổ lệnh (theo `Final_Capstone/.../Data.md` §3.5), không ghi có tính phiên t hay không và lấy ảnh chụp lúc nào. `test_leak.py` của pipeline chỉ chứng minh dùng dữ liệu ≤ t, không chứng minh có sẵn lúc 14:45. ⇒ **Thêm tech_ob vào câu hỏi Q1.**
- **Quyết định F1:**
  1. Gói mới **không làm sạch** nhãn hay head 2. Nó chỉ thêm đầu vào số cho head 1.
  2. Thêm cả gói (fair+all) **không nâng chất lượng**: ΔMCC có CI chứa 0 ở cả 3 fold, Rank-IC 2024 còn giảm. ESG làm xấu đi.
  3. **Không dựng T1+** (25–35 soft token, kế hoạch 4 tuần), vì LightGBM cho thấy phần thông tin thêm hầu như không có tín hiệu.
  4. Phần duy nhất đáng dùng là **tech_ob, 4 cột**. Cách ghép rẻ nhất: mở rộng `--feat-token` từ 15 lên 19 cột (+ mask), đọc `token_features.parquet` theo `sample_id`, chạy 1 run khoảng 2 h. **Chỉ làm sau khi nhóm trả lời Q1** (sổ lệnh có sẵn lúc 14:45 không). Chưa làm tối nay.
  5. Đưa bảng này vào CH1/CH2 trong luận văn: "thêm nhiều nguồn số không đồng nghĩa với thêm tín hiệu chiều".
- **Trạng thái:** [x] phần phân tích; còn chờ Q1 cho tech_ob.

### [x] F2. Đọc toàn bộ DB `fin_cap`, đề xuất cách xử lý 4 module đầu vào (giao 19/10 ~21:05, xong ~21:40)
- **Yêu cầu:** "bạn đọc toàn bộ database fin_cap thì với các module schema 4 input thì nên xử lý như nào".
- **4 module = 4 schema:** `finstar` (giá/OHLCV + features_daily/explain + macro), `news`, `bctc`, `esg`. `finstar_gt` là đầu ra (GT), `public.*` là bản cũ.
- **Cách làm:** kiểm kê 40 bảng (chỉ đọc), tổng hợp kết quả đã đo (T0, B2, B3, F1), cộng vài kiểm tra point-in-time mà DB trả lời được: sổ lệnh/khối ngoại có dùng phiên t không (thu hẹp Q1), mốc cắt tin, available_at của BCTC, chế độ PIT của ESG, độ trễ macro. Không chạy LightGBM mới, không nạp news_embeddings (RAM thấp). Không chạm test.
- **Output:** bảng theo module + khuyến nghị; `process_phases/08_db_fin_cap_4_module.md`.
- **Kết quả PIT:**
  - Thị trường: obi5, szr5, hit_up5, hit_dn5 có cửa sổ kết thúc ở **phiên t** (tương quan 1,000); fnet5 0,72; ret5 0,89. Nhãn = close[t+5]/close[t] − 1, nên **không rò nhãn**. tech_ob cùng quy ước "biết giá đóng cửa t lúc 14:45" như ohlcv_window.
  - Tin tức: mốc cắt 14:15/08:45; 0 bài sau prediction_at; 0 bài bị cờ lookahead.
  - BCTC: 0 dòng available sau prediction_at; 89% ngày công bố là PROVIDER_CONSENSUS; 4.241 dòng train không có BCTC.
  - ESG: GT = bảng strict (100%); 0 dòng effective sau ngày dự báo; **phủ train 72%, val 100%**; tuổi trung vị 179/265 ngày.
  - Macro: trễ 0–1 ngày (Brent FRED 14 ngày).
- **Khuyến nghị:**
  - Head 1 chỉ dùng module thị trường (LightGBM → xác suất OOF → soft token cho T1). tech_ob dùng được nếu nhóm chấp nhận giả định giá đóng cửa.
  - Tin tức, BCTC, ESG giữ cho head 2 (dữ kiện có kiểm chứng).
  - Bỏ ESG khỏi head 1. Q2: giữ 4.241 dòng kèm mask.
- **Q1 thu hẹp:** dữ liệu sổ lệnh/khối ngoại dùng phiên t giống giá đóng cửa; chỉ còn hỏi giờ công bố của nhà cung cấp.

### [ ] F3. Xử lý lại dữ liệu (data v2) trước khi train lại (giao 19/10 ~22:00, plan **chờ duyệt**)
- **Yêu cầu:** "trước khi đưa vào train model thì hãy xử lý tốt phần data cho tôi trước đã lên plan chi tiết xử lý" (/ecc:plan).
- **Plan:** `Reprocess_Data.md` (8 phase: P0 khoá hợp đồng → P1 thị trường cho head 1 + gate → P2 tin, P3 BCTC, P4 ESG cho head 2 → P5 fold/prior → P6 OOF stacking → P7 đóng gói + test). Khoảng 3–4 ngày CPU (20–23/10), song song với A5 trên GPU.
- **Kiểm thêm khi lập plan:** nhãn dùng `adj_close_pit` (khớp 90%, chỉ 6 dòng lệch > 2 điểm %), nên nhãn đã điều chỉnh sự kiện doanh nghiệp; cần kiểm đặc trưng giá có dùng giá điều chỉnh không (Task 1.2).
- Chưa viết code, chờ người dùng duyệt.
- **19/10 ~22:15, góp ý của người dùng:** "baseline có thể đang được lợi thế về đầu vào" (t0b_fair bỏ mức + có mã, T1 thì không).
  - **Kiểm code: đúng.** T1 nhận `tab_0`, `tab_2`, `macro_0/3/5/7` (`t1/train_t1.py:29`, `model_t1.py:36`); mã cổ phiếu chỉ có trong chữ fact sheet. t0b_fair bỏ 6 cột này (`t0_folds.py:31,88`).
  - **Nhưng không giải thích được việc T1 thua T0b trên val:** T0b dùng đúng đầu vào số như T1 (`features.numeric_features`: "cùng đầu vào số mà T1 thấy") mà vẫn hơn (0,112 so với 0,073). Trên val, giá trị mức còn **giúp** (T0b 0,112 > t0b_fair 0,072); T1 run1 0,073 ≈ t0b_fair 0,072.
  - **Chỗ góp ý đúng và quan trọng:** fold 2023/2024 và test, nơi giá trị mức làm hại (T0b 0,048/0,052 so với t0b_fair 0,096/0,061; USDVND trôi 0,22 → 2,23). So T1 với t0b_fair ở C3 sẽ không công bằng.
  - **Đã thêm vào plan:** N7 (cùng đầu vào, ghép đúng cặp) + ghi chú ở Task 1.1 (cờ `--drop-level` + token mã cho T1, 1 run ~2 h).
- **20/10 ~09:30: nhóm gửi gói `FinSTAR_data_v2_2026-10-19/`; người dùng hỏi "đánh giá theo chuẩn AI engineer, có tốt hơn bộ cũ không".** Kiểm độc lập (script `scratchpad/v2/audit_v2.py`, chỉ đọc, không chạm nhãn test). Chi tiết: `process_phases/10_danh_gia_data_v2.md`.
  - Đúng như mô tả: sha256 khớp; 79.676 dòng, cùng `sample_id` và thứ tự; **118 cột chung giống hệt** (nhãn không đổi); chỉ đổi tabular 8 → 6 slot (bỏ `close`, `volume`; 6 slot còn lại giống hệt v1); token: tech/trade/bctc/cal/tin giống hệt; macro bỏ 12 cột `macro_tabular_*` (có mức) thêm 8 cột thay đổi; ESG bỏ 16 mask ngược cực; media sửa 3 cột ở **79,4% dòng** từng mang giá trị giả (0 hoặc 2,65) nay mask = 0. Mask = 0 thì giá trị luôn = 0.
  - **Hệ quả cho mình:** T1 (mọi run) và T0b đang dùng `tab_0` = mức giá điều chỉnh ngược (rò cổ tức tương lai theo nhóm, IC val −0,137 chủ yếu do mức giá thô) và `tab_2` (mức volume: IC val +0,124 nhưng train dao động −0,147…+0,103). Phải chuyển T0/T1 sang v2. v2 đã làm phần lớn F3 P1 (1.1, 1.6, 1.7) và một phần P4.
  - **Còn tồn tại trong v2:** macro vẫn có cột trôi (policy_recent_change +1,17 SD, usd_vol20 +0,89, vni_dd252 +0,76); baseline của gói vẫn đưa ESG (18 cột) vào dù chính gói khuyên không; `esg_delta_independent_board_ratio` IC val 0,083 ngoài mọi nửa năm train (phủ 23%); `szr5` IC val 0,108 > mọi nửa năm train (0,018–0,082) → phụ thuộc giả định 14:45 (Q1); scaler fit trên cả train 2020–2024 (nhìn trước nhẹ ở fold 2023/2024); chỉ 2/98 cột cùng dấu IC ở cả 10 nửa năm train.
  - **Kết luận:** v2 tốt hơn về **độ đúng** (bỏ 1 cột rò, bỏ mức, sửa giá trị giả, mask thống nhất, có giao thức baseline trung thực + 3 fold), **không** tốt hơn về tín hiệu (MCC trong nhiễu, IC LightGBM val −0,006). Khuyến nghị: dùng v2 làm nguồn duy nhất; F3 thu hẹp còn phần v2 chưa làm.
- **20/10: người dùng chốt "chỉ dùng V2".** Plan chuyển sang v2 (chờ "làm đi"):
  - **Phát hiện:** bảng v2 **vẫn còn cột `macro_tabular`** (12 slot, có 4 mức Brent/DXY/US10Y/USDVND); v2 chỉ làm sạch nhóm token `macro`. T1 phải lấy macro từ `token_features_v2`, không từ bảng. Cần báo lại nhóm.
  - Bước 0 (CPU): kiểm chéo `metrics.py` của gói với `report.py`; kiểm giá trong `fact_sheet_vi` là giá thô hay giá điều chỉnh ngược; chép baseline gói thành `runs/preds_t0_lgbm_v2.parquet`.
  - Bước 1 (code): loader v2 + join token theo `sample_id`; T1 đầu vào = OHLCV + tabular_safe 6 + token macro 23 + tech 22 + trade 6 + token mã/ngành, bỏ esg/media/bctc khỏi head 1; **chọn checkpoint trên inner** (10% ngày cuối train, purge 5 phiên), val chỉ chấm một lần; test nhỏ.
  - F3 thu hẹp: Task 1.1/1.6/1.7 và phần mask của P4 đã do v2 làm. Còn: token mã (gộp vào bước 1), tech_ob t−1 (Q1), OOF stacking (hoãn), dòng thiếu BCTC.
  - Lịch GPU: 20→21 T1v2 chạy chung μ 0,5 (không 2 pha: A5 cho head 2 ngang run1); 21 so với LightGBM v2 + chấm head 2 + C1; 21→22, 22→23 C3 fold 2023/2024; 23→24 C2 ablation; 24→25 seed 2; 25–28 E4 trên checkpoint v2; 28 D1; 29 D3.
- **20/10 sáng: người dùng "bắt đầu làm từ bước 0 và 1" (quyết theo đề xuất). Xong 10:21.** Chi tiết `process_phases/11_chuyen_sang_v2.md`.
  - Bước 0: `metrics.py` của nhóm và `report.py` khớp (run2b 0,0861; baseline 0,1066; Δ −0,0205); fact sheet không ghi giá cụ thể (chữ an toàn); `runs/preds_t0_lgbm_v2.parquet` = mốc mới.
  - Bước 1: `data.py` (v2 mặc định, `tokens()`, `select_rows()` fit/inner/val khớp giao thức nhóm: 53.723/5.926; F2023 32.123/76 ngày/11.712; F2024 42.923/100 ngày/11.686), `model_t1.py` (11 soft token, có token mã/ngành, bỏ esg/media/bctc), `train_t1.py` (chọn checkpoint trên inner), `predict_t1.py`. 23/23 test qua; chạy thử GPU 40 bước + predict đạt.
  - Script cũ đọc v1 (`t0_baseline.py`, `t0_folds.py`, `t0_token_scan.py`, `features.numeric_features`): **legacy**, chỉ chạy với `FINSTAR_PARQUET`/`FINSTAR_MANIFEST` trỏ về v1. Checkpoint run1/run2b không nạp được vào model v2.
  - **v2_run1 (10:23–16:24, μ 1, lr 2e-4, 1 epoch, chọn trên inner):** head 1 val MCC **0,059 [0,029; 0,082]**, AUC chiều 0,477; so LightGBM v2 ΔMCC **−0,048 [−0,079; −0,019]** (thua rõ), thấp hơn bvol 0,097. Head 2: đạt C1–C7 **96,5%** (run1/run2b 92,5%), tiêu đề 100%, C3 98%, bộ kiểm chứng loại 2%. Không so thẳng với số cũ (chọn trên val). Chi tiết `process_phases/11_chuyen_sang_v2.md`.
  - **C3 v2 fold 2023 (16:25–19:33, cùng cấu hình):** head 1 **không học** (xác suất gần hằng số, toàn đoán 1 lớp ở mọi lần chấm), MCC năm 2023 **−0,011 [−0,025; +0,002]** so LightGBM v2 0,092. Head 2 học bình thường. Fold 2024: tạm dừng theo người dùng (cờ `runs/t1/STOP`).
  - 22:02 chạy `v2_f2024` (người dùng "tiếp tục chạy"). 23:16 đặt chuỗi C2 chờ sau f2024: `v2_abl_facts` → `v2_abl_num` (cùng cấu hình, xong ~09:30).
  - **C3 v2 fold 2024 (xong 02:18):** MCC **0,070 [0,052; 0,089]**, IC 0,093 (LightGBM v2: 0,047). **Tổng 3 fold T1: −0,011 / 0,070 / 0,059 (TB 0,039) so LightGBM 0,092 / 0,047 / 0,107 (TB 0,082)**: T1 thắng 1/3 năm, kém ổn định. 02:18 `v2_abl_facts` bắt đầu.
  - 02:25 advisor: fold 2023 chỉ 1 seed → thêm `v2_f2023_s1` (seed 1) trước `v2_abl_num`. Chuỗi mới `chain_night2.ps1` (pid 2176); chuỗi cũ bỏ abl_num nhờ STOP tạm. Dự kiến: abl_facts ~04:00, f2023_s1 ~07:30, abl_num ~12:30.
  - 04:28 `v2_abl_facts` (bỏ fact sheet): head 1 **sụp** (đầu ra hằng số, MCC val 0) → không đọc thành "fact sheet quan trọng".
  - **07:35 `v2_f2023_s1` (seed 1, cùng dữ liệu): MCC năm 2023 0,069 [0,049; 0,090]**, seed 0 sụp (−0,011). **Kết luận: train head 1 không ổn định theo seed (2/5 run sụp)**. Liệt kê đủ mọi run, không chọn seed đẹp: TB mọi run 0,047–0,053, run không sụp 0,066, LightGBM 0,082 (5 seed, 0 sụp). Chờ seed 1 ở val/2024 để quyết. 07:35 `v2_abl_num` bắt đầu (~12:40).
  - 07:38 xếp hàng `chain_day3.ps1` (pid 19204) sau abl_num: `v2_run1_s1` → `v2_f2024_s1` → `v2_abl_facts_s1` (seed 1, xong ~00:30 22/10). Dừng bằng `runs/t1/STOP`.
  - **10:52 dừng tất cả theo người dùng** (nhóm làm lại data ground truth): `v2_abl_num` dừng ở 65%, giữ checkpoint bước 1.257 (inner 0,049, chưa predict); chuỗi seed 1 huỷ, chưa chạy. GPU trống.
- **21/10 chiều: thử "thêm chữ (không tin) có giúp dự báo không"** (`exp_text_v2/`, LightGBM 5 seed, 3 năm, bge-m3 HF). Tự tái lập LightGBM v2 chỉ số: 0,092 / 0,047 / 0,107. Thêm dấu / con số / vector bge-m3 / tất cả: **12/12 phép so CI chứa 0** (lớn nhất +0,011 [−0,001; +0,024] ở val với vector, 2 năm kia âm nhẹ). Kết luận: chữ hiện có không thêm tín hiệu chiều; tiềm năng còn lại là tin tức mới. Chi tiết `process_phases/13_them_chu_vao_lightgbm.md`.

### [~] F4. Làm lại data: GT phần số cho head 1 + hướng chữ cho head 2 (giao 21/10, đề xuất **chờ duyệt**)
- **Yêu cầu:**
  - Đọc `Data_Folder` (minipc), toàn bộ schema DB `fin_cap` và cấu trúc data trên máy này.
  - Đề xuất cách làm GT phần số.
  - Chọn giữa: (1) làm lại toàn bộ data số; (2) giữ số có sẵn, bỏ ESG số, thêm chữ ESG/BCTC/BCTN, bỏ tin.
  - Trả lời: chia mẫu theo ngày có hợp với BCTC theo quý/năm không.
- **Output:** `process_phases/14_de_xuat_nhan_v4.md`.
- **Số đo (21/10):**
  - v2 token, tỷ lệ ô = 0:
    - esg 0,70; media 0,89.
    - bctc chỉ 1 số thật; đổi ~75 phiên/lần (648 bộ / 59.889 dòng train).
    - tech/trade/macro đầy đủ.
  - Ngưỡng FLAT ±1 điểm %: FLAT train theo 5 nhóm vol20 là 35,6 → 17,9%.
  - Ngưỡng theo dao động riêng 60 phiên (k = 0,271):
    - Theo nhóm vol20: 26,5 → 25,3%.
    - Theo năm: 24,9–28,6%. Theo mã: 22–31%.
  - Lời giải thích GT dùng dữ kiện tin ở 87% mẫu train.
  - `public.esg_addon.available_at` rỗng toàn bộ.
- **Đề xuất:**
  - Hướng 2. Nhãn v3 theo bảng mục 3 của file 13: giá PIT, 5 phiên theo lịch + `head1_mask`, ngưỡng FLAT theo dao động riêng, scale fit trên train, cờ trần/sàn, mã hoá DOWN = 0 / FLAT = 1 / UP = 2.
  - Phải sinh lại lời giải thích GT không có tin.
- **Chưa làm:** chưa code, chưa đo MCC/IC với nhãn mới. → Đã làm ở F5.

### [~] F5. Nhãn v4 trên nền data v3 của nhóm (giao 21/10 chiều; xong B0–B3, còn T1 chạy thử)
- **Yêu cầu:**
  - Nhóm ra `FinSTAR_data_v3_2026-10-21` + DB `finstar_gt.train_table_v3`: "kiểm tra lần cuối và lên plan".
  - Đọc góp ý của ChatGPT (`New_method_training/...Report.docx`).
  - Nhãn chính = vượt/kém thị trường; phần LLM viết lại lời giải thích để sau.
  - Plan đã duyệt: `C:\Users\NhatBang\.claude\plans\ok-v-y-th-gi-elegant-beaver.md`.
- **Kiểm v3:** chỉ đổi tin (gom cụm bge-m3, GT v8 viết lại 6.974 lời giải thích). Nhãn và excess giống hệt `ground_truth_final` (0/79.676 dòng khác), nên các lỗi nhãn ở F4 vẫn còn.
- **ChatGPT:**
  - Lấy: lưu `label_abs_5d` làm cột phụ; thử BCTC dạng sự kiện một lần.
  - Bỏ: "so với VN-Index" (sai: mốc là trung vị 48 mã); làm tin trước; thử lại ESG/BCTC số. Nhãn tuyệt đối: 62% mẫu cùng chiều với số đông mã cùng ngày, val chỉ 114 ngày.
- **B0:** chép gói v3 về `Training_model/` (sha `d09dd785…` khớp) và `Data_OHLC` về `sources/` (`d82a1fc4…` khớp). File đề xuất đổi số 13 → 14 (trùng số với `13_them_chu_vao_lightgbm.md`).
- **B1:** `data_v4/build_labels_v4.py` → `labels_v4.parquet` (`d216bccc…`, chạy 2 lần ra cùng sha).
  - k = 0,2707.
  - FLAT train theo vol20: 26,5 / 26,7 / 27,4 / 26,8 / 25,3%.
  - 7,2% nhãn đổi; 995 dòng `head1_mask = 0` (train, đầu 2020 + 35 dòng ngừng giao dịch).
  - Scale chỉ trên train = 4,337.
- **B3:** `data_v4/package_v4.py` → `FinSTAR_data_v4/` (bảng `c809100c…`, 127 cột).
  - `kich_ban` gán lại theo nhãn mới.
  - `head2_mask` 79.331 → 73.691.
  - `metrics.py` của gói chỉ chấm mask = 1.
  - Code sửa: `data.py` (mặc định v4, bỏ mask = 0 sau khi tính mốc fit/inner), `heads.py` (scale từ manifest), `train_t1.py` (mục tiêu cắt ±15), `lgbm_text.py` (đường dẫn), `tests/test_data.py`.
  - **23/23 test qua.**
- **B2 (cùng đặc trưng, chỉ khác nhãn, 2023 / 2024 / val):**
  - LightGBM MCC: v3 0,094 / 0,046 / 0,106 → v4 0,064 / 0,018 / 0,029.
  - Luật biến động: 0,082 / 0,008 / 0,077 → 0,020 / −0,030 / 0,034.
  - AUC lên/xuống: 0,572 / 0,524 / 0,519 → 0,578 / 0,522 / 0,518. IC: 0,111 / 0,026 / 0,010 → 0,126 / 0,031 / 0,003.
  - BCTC sự kiện: ΔMCC chứa 0 ở 3/3 fold; ΔIC val −0,036 [−0,064; −0,010] → **đóng BCTC số**.
- **Kết luận:**
  - MCC cũ phần lớn là lối tắt "ít dao động → FLAT"; nhãn v4 bỏ được nó, khả năng đoán chiều giữ nguyên.
  - Chiều chỉ có tín hiệu rõ ở năm 2023 (AUC 0,58, khoảng tin cậy không chứa 0,5).
  - Fold val trên v4: LightGBM dừng sau 1–15 cây.
  - Chi tiết `process_phases/14_de_xuat_nhan_v4.md` §7.
- **T1 chạy thử 500 mẫu trên v4 (21/10 16:34, `runs/t1/v4_smoke500`, 62 bước):** chạy hết không lỗi, VRAM khoảng 5 GB. Huber 0,75 → 0,40; LM 1,34 → 0,57. CE đứng ở khoảng 1,10 (≈ ln 3), các lần chấm cuối gần như toàn UP. Với 500 mẫu thì chưa kết luận được gì về head 1; mục đích chỉ là kiểm đường chạy.
- **21/10, theo yêu cầu "cập nhật file ready_to_train … vào New_method_training, list những thứ chưa xử lý":** `New_method_training/ready_to_train_v4.parquet` (= bảng v4, sha `c809100c…`) + manifest + `token_features_v3/` + `metrics.py` (trỏ sang file mới, đã thử đọc) + `README.md` (cách dùng + 9 việc chưa xử lý). Không ghi CSV (cột mảng, văn bản dài).
- **21/10 17:00–17:30 ("làm luôn đi"):**
  - B4 xong: long-short trong `finstar_train/metrics.py` bỏ mã khoá trần/sàn; test mới; 24/24 test qua.
  - Mốc v4 cho T1: `runs/preds_t0_lgbm_v4.parquet`, `runs/preds_bvol_v4.parquet`; `predict_t1.py:81` trỏ sang.
  - B6 đang chạy: `v4_run1`, cấu hình như `v2_run1`, bắt đầu 17:14, pid 18704. Dự kiến không vượt LightGBM v4 (MCC val 0,029).
    - 20:42, bước 2.400/3.296: CE head 1 đứng ở ≈ ln 3, MCC inner ≤ 0,015. Head 2 `inner_lm` giảm 0,424 → 0,353.
    - Checkpoint best (theo MCC) là bước 824.
    - Người dùng muốn train xong thì dừng, chỉ predict khi họ bảo: đã huỷ pid 12428. Bước canh pid 21000 dừng pwsh 18704 và `predict_t1.py` ngay khi thấy `TRAIN exit=`.
  - B1 xong (nhóm làm, GT v9): `ready_to_train_v4_1.parquet` (sha `b6528a1f…`), head2_mask 73.691 → 79.322.
    - Đã chép vào `FinSTAR_data_v4/data/finstar_train_table_v4_1.parquet`. `data.py` mặc định đọc v4_1. `test_data.py`: head2 58.626 / 5.303 / 13.930.
    - Kiểm độc lập: chỉ 9 cột lời giải thích đổi, chỉ ở 5.656 mẫu đổi nhãn; tiêu đề khớp nhãn v4.
    - pytest `test_data` chưa chạy: RAM còn khoảng 3 GB khi T1 train. `v4_run1` vẫn là run trên v4.
  - B8: đẩy docs + `code_v4/` lên minipc `New_method_training/`, sha khớp.
  - Board riêng: `New_method_training/task_board.md`.
- **Còn lại:**
  - Viết lại khoảng 5,5 nghìn lời giải thích của mẫu đổi nhãn (zafkiel, `16_l2_rerun_prep.py`).
  - Nhóm duyệt việc dùng v4 làm nhãn chính.
  - Đẩy code + docs lên minipc.

## C. Ablation và các máy khác (21–24/10)

### [ ] C1. Chốt cấu hình T1 (sau A5)
- **Input:** report của run1, run2a/b/c.
- **Output:** 1 dòng trong `PLAN_PC1_T0_T1.md`: cấu hình chốt + lý do.
- **Quyết định sau:** cấu hình này dùng cho C2, C3 và D3.

### [~] C2. Ablation theo nguồn (CH2), μ = 0, mỗi run khoảng 1,5–3 giờ (code xong, chờ C1)
- **Input:** cấu hình C1.
- **Việc:** (a) bỏ fact sheet, chỉ giữ soft token; (b) chỉ fact sheet, bỏ soft token.
- **Output:** `runs/t1/abl_nofacts/`, `runs/t1/abl_notoken/` + bảng.
- **Quyết định sau:** nguồn nào bỏ đi mà ΔMCC có khoảng tin cậy chứa 0 thì luận văn ghi "chưa thấy giá trị gia tăng".
- **Đã chuẩn bị (19/10):**
  - `train_t1.py --ablate facts`: fact sheet rỗng, chuỗi chỉ còn soft token + [DECISION].
  - `--ablate num`: mọi mảng số (và token đặc trưng) bằng 0, soft token chỉ còn hằng số.
  - `predict_t1.py` đọc `ablate` từ `config.json` và bỏ gen_val. pytest 19 pass; kiểm `text.encode` với fact sheet rỗng.

### [~] C3. T1 chốt trên 3 fold (2 đêm) (code xong, chờ C1)
- **Input:** cấu hình C1; split fold như B2.
- **Output:** `runs/t1/fold_2023/`, `runs/t1/fold_2024/` + bảng 3 fold cạnh T0b-fair.
- **Quyết định sau:** chỉ claim T1 hơn T0b-fair nếu hơn trên ≥ 2/3 fold **và** ở val.
- **Đã chuẩn bị (19/10):**
  - `train_t1.py --fold 2023|2024`: train = split train trước năm Y (2023: 36.011 dòng, tới 30/12/2022; 2024: 47.963 dòng), chấm = 09/01/Y → hết năm Y (2023: 11.760; 2024: 11.686).
  - `predict_t1.py`: run có fold chỉ predict năm của fold, bỏ report val và gen_val. pytest 19 pass.
  - Chưa chạy thử trên GPU vì GPU đang train run2a. Chạy thử 40 bước trước khi xếp hàng chạy thật.
  - Còn thiếu: đưa preds fold của T1 vào bảng `t0_folds` để so cùng giao thức.

### [ ] C4. T2 Qwen 9B QLoRA (PC2): chỉ head 2
- **Input:** `head2_mask`, `fact_sheet_vi`, kich_ban.
- **Output:** `runs/t2/gen_val.parquet`.
- **Quyết định sau:** E3 cho thấy 9B hơn rõ 1,5B thì ghi làm "trần chất lượng". Không dùng 9B cho head 1.

### [-] C5. T4 PhoBERT fine-tune (laptop): đóng 19/10 theo B3 (embedding tin không cộng thêm tín hiệu chiều)
- **Output:** `runs/preds_t4.parquet`.
- **Quyết định sau:** đưa vào bảng CH2.

### [ ] C6. T3a LSTM / PatchTST trên OHLCV (laptop): baseline cho CH1
- **Input:** `ohlcv_window` (60×5).
- **Output:** `runs/preds_t3a.parquet`, cùng report 3 fold.
- **Quyết định sau:** cùng với run2a/run2c tạo thành bảng CH1 (patch thô qua LLM / đặc trưng tính sẵn / chuỗi qua LSTM).

---

## D. Chốt và test

### [x] D1. Đóng băng (28/10)
- **Input:** C1–C6, E3.
- **Output:** `runs/FROZEN.md`: danh sách model, checkpoint, commit/hash file, ngưỡng.
- **Quyết định sau:** sau mốc này không đổi cấu hình nữa.
- **27/10 xong:** head 1 = MHQc (test đã chấm 25/10 trên laptop, §38b), head 2 = LoRA q15b_ck800; sha code + đầu vào trong `runs/FROZEN.md`.

### [x] D2. Chuẩn bị script test
- **Output:** 1 lệnh chạy predict + report + eval_head2 trên test cho mọi model trong `FROZEN.md`.
- **Xong khi:** chạy thử trên val ra đúng số cũ.
- **27/10 xong:** `New_method_training/Seperate_task/test_h2/run_test.ps1`; `t1/eval_head2.py` thêm `--split`, `FINSTAR_OLLAMA`; chấm lại `A0_base` ra y hệt (`runs/t1/h2/d2_check/`).

### [x] D3. Chạy test **một lần** (29/10)
- **Output:** `runs/report_test.md`, `runs/head2_test.md`.
- **Quyết định sau:** không có. Báo cáo đúng số, kể cả âm.
- **27/10 xong (16:02–16:47, PC1):**
  - Head 2 1.000 mẫu: C1–C7 97,3% (val 98,0%), C3 100%, từ chối 0%, ROUGE-L 0,428, bge-m3 0,880, C7 trên mẫu ngược kịch bản 87,1%.
  - Head 1 dùng số §38b (AUC 0,520 [0,497; 0,544]).
  - Lần chấm đầu bỏ qua bge-m3 (lỗi kỹ thuật: gửi 1.000 câu một lần) → sửa gửi lô 100, chấm lại: số khác y hệt.

### [x] D5. Sau test (chỉ val): q15b chạy hết 1 epoch (T-036, 28/10, PC1)
- **Làm gì:** chạy tiếp checkpoint 800 của laptop tới 1.875 (`h2/train_h2_resume.py` + `h2/run_resume.ps1`, bảng v4_4, tham số y `config.json`); chọn checkpoint theo inner.
- **Output:** `runs/t1/h2/q15b/` (bản sao `minipc:Training_model_team/runs/t1/h2/q15b_pc1_full/`).
- **Kết quả:**
  - Inner tốt nhất 0,3505 ở bước 1.872 (`lora/` sha `0b257e72…`; ck800 bước 702 là 0,3803).
  - Val 200, cùng mẫu và kịch bản A0_fix: C1–C7 99,5% (ck800 97,5%); C7 mẫu ngược UP 35/35 (32/35).
  - Ghép cặp 5 thắng / 1 thua, p = 0,22.
- **Live 188 mẫu 22–27/10** (`b2/eval_live_lora.py`, kịch bản đúng): 98,9% (ck800 97,3%).
- **Đổi LoRA live (28/10, người dùng duyệt):** `runs/t1/h2/q15b_ck1872/` (sha `0b257e72…`), PROTOCOL §8 commit `5f6a12d`, từ phiên 28/10. `gen_live_h2.py` sửa xong chạy lại 27/10 ra y hệt bản chấm thử (47/47).
- **Không có số test** (test đã dùng hết); 97,4% là của ck800. Tổng hợp: `../BAO_CAO_CHINH.md`.

### [ ] D4. Viết kết quả theo 3 trụ (30/10–01/11)
- **Ba trụ:** (1) đánh giá chặt chẽ, tách MCC; (2) lọc theo độ rõ của điểm (tên cũ: FLAT/biến động làm tín hiệu "không giao dịch", đổi 31/10); (3) giải thích có kiểm chứng.
- **Output:** chương kết quả + bảng CH1/CH2/CH3.
- **Dàn ý (29/10):** `../CHUONG_KET_QUA_DAN_Y.md`, gồm bảng nào đã có số, bảng nào cần tính (CH2-a độ phủ trên điểm dev ngoài mẫu; cắt test là số test mới, chờ nhóm quyết), và câu hỏi giữ trụ 2 khi nhãn v4 đổi nghĩa ĐI NGANG.
- **Trạng thái 31/10:** CH2-a trên dev xong (`New_method_training/26_10_2026_Data_method/eval_mhqc/coverage_dev.md`): AUC 0,561 → 0,594 khi giữ 20%, tỷ lệ ĐI NGANG không đổi. CH1-b, CH1-c, CH3-e xong (`../CHUONG_KET_QUA_BANG.md`). Bản nháp chương: `../CHUONG_KET_QUA.md` (T-043 trong `../task_board.md`). Quyết định 31/10 (người dùng): đổi tên trụ 2, không cắt test.

### [~] D6. Vận hành live benchmark (22/10 → khoảng 18/12)
- **Trạng thái 30/10:** 6 phiên đã niêm phong (22–29/10), phiên 30/10 chờ niêm phong 07:30 ngày 02/11.
- **Đã chấm 1 phiên (22/10, chỉ mô tả):** `team` đúng 42,6%, `gemini` 38,3%, `naive_flat` 31,9%, `naive_momentum` 23,4%.
- **Thiếu:** lời giải thích phiên 28, 29/10 (PC1 tắt). Phiên 30/10: head 1 chạy tay 21:34, head 2 ck1872 chạy sớm xong 21:46 (97,9%).
- **Việc mở:** T-039 (đã đổi lịch, chờ chạy thật tối 02/11), T-040 (kiểm ck1872) trong `../task_board.md`. Chi tiết: `../Process_phases/02_test_mot_lan_va_viet.md`.

---

## E. Head 2 (CPU, song song với A–C)

### [x] E1. `eval_head2.py` (xong 19/10, phần bge-m3 còn chờ)
- **Input:** `gen_val.parquet` (`fact_sheet_vi`, `explanation_gen`, `explanation_ref`, `pred`); bộ kiểm C1–C7 của dataset (`ground_truth_verify/`).
- **Việc:**
  - title_ok;
  - C1–C7;
  - mọi con số trong lời giải thích phải có trong fact sheet (dùng skill `vn-financial-number` để chuẩn hoá số);
  - ROUGE-L, bge-m3 cosine, độ dài.
- **Output:** `t1/eval_head2.py`, `runs/t1/run1/head2_val.md`.
- **Xong khi:** chạy trên `explanation_ref` đạt gần 100% C1–C7 (vì `head2_mask` = `audit_ok`).
- **Quyết định sau:** chạy trên ref mà < 95% thì bộ kiểm sai, sửa bộ kiểm trước khi chấm model.
- **Kết quả:**
  - `t1/eval_head2.py` **import đúng** `audit_one` / `audit_honesty` của `12_l2_audit.py` (bộ đã dùng dựng GT), không viết lại.
  - Gen chấm theo **nhãn dự báo**; C7 tính từ chiều dữ kiện so với nhãn dự báo. ROUGE-L tách theo khoảng trắng, vì tokenizer mặc định của `rouge_score` xoá dấu tiếng Việt.
  - **Kiểm bộ chấm** (`--ref-all`, 5.304 ref val): **100%** mọi C1–C7; cờ ngược kịch bản tính lại khớp `nguoc_kich_ban` 100% → `runs/t1/head2_ref_val.md`.
  - **run1** (200 mẫu) → `runs/t1/run1/head2_val.md`, `head2_val.parquet`:

    | | Đạt tất cả | C1 | C2 | C3 số liệu | C4 | C5 | C6 | C7 | Số từ |
    |---|---|---|---|---|---|---|---|---|---|
    | gen run1 | **92,5%** | 98,0% | 99,0% | **95,0%** | 100% | 99,0% | 100% | 99,5% | 193 |
    | ref cùng mẫu | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 198 |

  - ROUGE-L gen vs ref: 0,431 (đúng nhãn 0,521 / sai nhãn 0,376).
  - Số lạ C3 kiểu `12/02025`, `11.4448`, `3.5551`: số chép **méo** từ fact sheet, không phải số bịa hoàn toàn.
  - bge-m3: **chưa chạy**. Máy có bge-m3 trong Ollama nhưng server không chạy. Cờ `--emb` gọi `localhost:11434`; cần `ollama serve` khi GPU rảnh.
- **Quyết định:** head 2 của run1 đã đạt mức dùng được (92,5%). E3 (bộ kiểm chứng + từ chối) sẽ bắt chủ yếu lỗi C3.

### [x] E2. Sửa dữ liệu head 2 (xong 19/10 14:00)
- **Việc:** loại `GMD_20221013`, `MSN_20240620`, `SHB_20201027` (tiêu đề kép) khỏi `head2_mask`, làm trong `data.py` lúc load. **Không** sửa file GT.
- **Output:** 1 dòng code + test.
- **Quyết định sau:** áp dụng từ A5 trở đi.
- **Kết quả:**
  - `data.BAD_HEAD2` cộng thêm bước lọc trong `data.load`. Cả 3 mẫu đều thuộc train, có `audit_ok = True` và là 3 mẫu duy nhất có 2 tiêu đề trong toàn bộ dữ liệu.
  - `head2_mask` train: 59.634 → **59.631**; test trong `test_data.py` đã cập nhật.
  - run1 train trước khi sửa nên vẫn học 3 mẫu này; ảnh hưởng không đáng kể (3/59.634).

### [x] E3. Bộ kiểm chứng + từ chối (theo proposal) (bản 1 xong 19/10)
- **Input:** E1.
- **Việc:**
  - Câu có con số không khớp fact sheet → đánh dấu.
  - Quá ngưỡng → từ chối (trả "không đủ bằng chứng").
- **Output:** `t1/verify_head2.py`; số đo tỷ lệ từ chối và độ phủ trên val cho run1, run2b, T2.
- **Quyết định sau:** chọn ngưỡng sao cho tỷ lệ từ chối ≤ 10% trên lời giải thích tham chiếu.
- **Kết quả:**
  - Không tạo file riêng: `verify()` + `REFUSAL` nằm trong `t1/eval_head2.py`.
  - Luật: **từ chối** khi sai sự thật (C2 tiêu đề, C3 số liệu, C4 mã lạ); lỗi văn phong (C1, C5–C7) chỉ đánh dấu.
  - run1: từ chối **6,0%** (ref: 0%) → độ phủ **94,0%**; trên phần được giữ, đạt tất cả C1–C7 **98,4%** (trước kiểm chứng 92,5%).
- **Quyết định:** dùng luật này cho mọi run head 2 (run2b, T2). Tỷ lệ từ chối trên ref = 0% < 10%, đạt điều kiện.
  - Hướng nâng cấp nếu cần độ phủ cao hơn: bỏ riêng câu có số lạ thay vì từ chối cả lời giải thích. Chưa làm.

### [ ] E4. Đọc mù 100 mẫu (25–28/10)
- **Input:** 100 mẫu val trộn ref, run2b và T2, ẩn nguồn.
- **Output:** `runs/head2_blind.csv` với điểm 1–5 cho đúng dữ kiện, mạch lạc, hữu ích.
- **Quyết định sau:** đưa vào D4.

---

## Câu hỏi mở (cần nhóm trả lời, chặn một số task)

| # | Câu hỏi | Chặn |
|---|---|---|
| Q1 | Dữ liệu khối ngoại và sổ lệnh phiên t có thật sự có lúc 14:45 (prediction_at)? Không có thì là rò rỉ. **Cụ thể (F1):** `obi5`, `szr5`, `hit_up5`, `hit_dn5` (nhóm duy nhất có thêm tín hiệu) có tính phiên t không, ảnh chụp sổ lệnh lúc nào? | B2, B3 nếu dùng `features_daily`; **dùng tech_ob trong T1** |
| Q2 | 4.241 mẫu train không có BCTC: giữ (mask) hay bỏ? | C2 |
| Q3 | pid 25048 (khởi động 13:11, 19/10) là của ai? | A3 (cần GPU rảnh) |

## G. Hướng mới 21/10 tối: tách head, chia 4 máy

- Kế hoạch và câu hỏi chốt: `New_method_training/Seperate_task/task.md` (M1–M4, N1–N8, U1–U4).
- Các mục C2–C6 cũ thay bằng M1–M4 trong file đó.
- Lý do: `process_phases/14_de_xuat_nhan_v4.md` §9.
- 21/10 22:00 chốt với nhóm + thang head 2: `process_phases/14_de_xuat_nhan_v4.md` §10. Việc 3 máy kia: `New_method_training/Seperate_task/task.md`.
  - **Việc của PC1:**
    1. Predict `v4_run1/last` sau khi train xong.
    2. `pytest tests`.
    3. Chạy thử `h2/train_h2.py` trên GPU (chưa chạy lần nào).
    4. Bậc 3: `python h2/train_h2.py --run h2/q3b --model unsloth/Qwen2.5-3B --limit 30000 --bs 8 --accum 2`.
  - 22:05 phương án (a) cho sổ lệnh/khối ngoại: `data_v4/lag_ob_v4.py` tạo `Seperate_task/data/token_features_v3_oblag1/` (sha `d0c512b1…`). 8 cột (`obi5`, `szr5`, `fnet5`, `fown`, `fown_chg20`, `m_foreign`, `foreign_net_share`, `foreign_gross_share`) lấy số của phiên t−1 cùng mã. Chỉ 55 dòng không có phiên trước, được đánh dấu thiếu. Tự kiểm: cột khác giữ nguyên, giá trị t = giá trị t−1. `task.md`: head 1 chọn giữa `no_ob` và `ob_lag1`.
  - **22:08 `v4_run1` train xong** (exit 0). Lần chấm cuối, bước 3.296: MCC inner 0,0235, Rank-IC 0,050, logloss 1,0975, `inner_lm` 0,3407. Đây cũng là bước có MCC cao nhất, nên `v4_run1/` và `v4_run1/last/` là cùng một checkpoint.
    - Recall F/D/U 0,006 / 0,52 / 0,51: gần như không đoán FLAT.
    - 22:09 bước canh dừng predict tự động, theo người dùng ("train xong t1 thì dừng").
    - Bước predict tôi đặt sau đó đã kịp mở và bị dừng khi đang nạp model. Không ghi file nào (không có `preds_t1_v4_run1_last.parquet`). GPU trống.
    - **Chưa predict / chấm val**, chờ người dùng bảo.
  - **22/10 (người dùng: "bắt đầu chạy đi … giờ tôi đi ngủ")**: chạy việc 2–4 của PC1, chạy qua đêm. Việc 1 (predict `v4_run1`) vẫn chờ, vì người dùng chưa nói predict.
    - `pytest tests`: 26/26 qua trên v4_1.
    - [x] Chạy thử `h2/train_h2.py --run h2/smoke_3b --model unsloth/Qwen2.5-3B --limit 500 --max-steps 30 --gen-n 8` (00:52–01:08, exit 0). Đây là lần đầu `train_h2.py` chạy trên GPU.
      - `inner_lm` 0,958 → 0,610 sau 30 bước. VRAM tối đa 8,29 GB.
      - Sinh 8 mẫu val: tiêu đề khớp nhãn dự báo 8/8, 4,05 s/mẫu (theo lô 8).
      - Phải tải `unsloth/Qwen2.5-3B` bản gốc (bf16) về `HF_HOME`. Trong cache chỉ có bản Instruct 4-bit, mà thang model dùng bản gốc.
    - 01:10 chạy bậc 3 `h2/q3b` (`--limit 30000 --bs 8 --accum 2`) qua `h2/run_h2.ps1` (chạy tách khỏi terminal, giữ máy không ngủ). Log: `runs/t1/h2/q3b/{stdout,overnight}.log`.
      - 1.875 bước, 1,81 mẫu/s. `inner_lm` 0,4236 (bước 234), 0,3943 (bước 468).
      - **02:43 chết ở khoảng bước 640**: `RuntimeError: Unsloth: No or negligible GPU memory available for fused cross entropy`. Bộ nhớ thật mới dùng 8,57/16 GB và không tăng. Unsloth đo VRAM còn trống của cả card, mà phần cache của PyTorch giữ gần hết, nên đo ra 0 rồi tự dừng.
      - **Sửa**: `h2/run_h2.ps1` đặt `UNSLOTH_CE_LOSS_TARGET_GB=2`, Unsloth không đo nữa (`unsloth_zoo/fused_losses/cross_entropy_loss.py:665`). Siêu tham số giữ nguyên. Log bước có thêm `reserved_gb`.
      - Bản chết giữ ở `runs/t1/h2/q3b_crash1/` (bản chép, có adapter bước 468).
    - [~] 02:46 chạy lại `h2/q3b` từ bước 0, cùng lệnh. Bước 1 ra lm 1,1532, trùng lần trước (cùng seed). Dự kiến xong train khoảng 07:15, sinh 200 mẫu xong khoảng 07:30.
      - Không dừng được run mở nhầm, vì lệnh dừng tiến trình bị chặn, nên run mới ghi vào cùng thư mục `q3b/`.
      - `log.jsonl`: dòng 1–28 là run chết, run mới từ dòng 29. `stdout.log` cũng chứa traceback cũ ở đầu.
    - 03:09, bước 125: lm 0,454, 1,83 mẫu/s, còn khoảng 4,25 giờ. `vram_gb` 8,44 nhưng `reserved_gb` 13,26. Đúng chẩn đoán: cache của PyTorch giữ phần lớn card.
      - Bước canh nền của Claude Code bị hệ thống dừng vì RAM máy thấp (còn 3,5 GB trống). Run train vẫn chạy (pid 14652).
      - Khi người dùng dậy: xem dòng `EXIT` trong `runs/t1/h2/q3b/overnight.log` và dòng `gen_val:` trong `stdout.log`.
    - [x] **`h2/q3b` xong** (train 02:46–07:27, sinh 200 mẫu xong 07:42, `EXIT 0`). Không lỗi lại sau khi sửa.
      - **Train**:
        - `inner_lm` 0,4236 (bước 234) → 0,3792 (702) → 0,3563 (1170) → 0,3473 (1638) → **0,3462** (1872, tốt nhất); bước cuối 0,3463.
        - 1,79 mẫu/s. VRAM thật tối đa 8,62 GB, nhưng `reserved_gb` lên 18,84 > 16 GB của card: driver Windows đẩy phần dư sang RAM máy. Đây là lý do RAM chỉ còn khoảng 3,5 GB trống. Tốc độ không giảm.
      - **Sinh** (val, 200 mẫu cố định seed 0, nhãn dự báo lấy từ LightGBM v4, đúng 75/200 mẫu): tiêu đề khớp nhãn 100%, 4,50 s/mẫu.
      - **Chấm** `t1/eval_head2.py --run h2/q3b` → `runs/t1/h2/q3b/head2_val.md`:
        - **Đạt cả C1–C7 99,5%**. Chỉ 1 mẫu trượt C5 văn phong (`PDR_20250214`). C3 số bám fact sheet 100%, từ chối 0%.
        - ROUGE-L 0,426 (0,521 khi đoán đúng nhãn, 0,369 khi đoán sai). Ngược kịch bản 32%, cả 32% đều đạt C7.
      - So với các run T1 cũ (khác nhãn và khác preds, nên mẫu không hoàn toàn giống): `run1` 92,5%, `run2b` 92,5%, `v2_run1` 96,5% đạt cả C1–C7. ROUGE-L thì ngang nhau (0,42–0,43).
      - **Trên 120 mẫu trùng với run cũ**: C1–C7 q3b 99,2%, `run1`/`run2b` 91,7%, `v2_run1` 97,5%. ROUGE-L ngang (0,421–0,428). Nhãn dự báo chỉ trùng 48–53%.
      - Bộ kiểm C1–C7 gần như đã đạt trần (ref 100%), nên **không dùng nó để chọn cỡ model** được. Để chọn cỡ, nhìn `inner_lm`, ROUGE-L và bge-m3. bge-m3 chưa chạy, vì Ollama không chạy trên PC1.
      - Đã đẩy sang minipc `Seperate_task/results/pc1/q3b/`: `gen_val.parquet` (sha khớp), `head2_val.{md,parquet}`, `best.json`, `config.json` và `log.jsonl` (chỉ run mới, dòng 29 trở đi). Không đẩy adapter.
      - Bộ kiểm không đo được lập luận có đúng không. Ví dụ: mẫu ACB viết "room khối ngoại còn 0,0% phản ánh sự quan tâm lớn", số đúng nhưng cách hiểu số do model tự suy.
    - Đã đẩy `h2/train_h2.py`, `h2/run_h2.ps1` và `Seperate_task/task.md` lên minipc, sha khớp. Phần PC2 trong `task.md` ghi bắt buộc đặt `UNSLOTH_CE_LOSS_TARGET_GB=2` (PC2 cũng dùng Unsloth). Laptop và máy 3050 dùng transformers + PEFT nên không bị lỗi này.
  - **22/10 head 1 chuỗi thời gian** (người dùng: "tập trung vào head 1 … dùng thử các model time series khác … ví dụ LSTM"). PC1 nhận T-001/T-002 thay laptop/3050.
    - Code mới:
      - `head1/neural_v4.py`: encoder của nhóm; fold, nhãn và cách chấm giống `gate_v4`; bỏ esg/bctc; dừng sớm theo AUC trên inner.
      - `head1/lgbm_v4.py`: LightGBM cùng đầu vào, ghi preds cả 3 fold.
      - `head1/compare_v4.py`: ΔAUC so cặp, bootstrap khối 5 phiên.
    - Chạy thử: fold val đúng 52.728 / 5.926 / 5.358 dòng. LightGBM `all` tái lập 0,578 / 0,522 / 0,518.
    - Lưới 324 run (6 encoder × `cls`/`cls_heavy` × 3 fold × 3 seed × `no_ob`/`ob_lag1`/`orig`), khoảng 1 giờ, mỗi run 1–30 giây.
    - **Kết quả (AUC UP/DOWN 2023 / 2024 / val):**
      - LightGBM `ob_lag1`: 0,579 / 0,523 / 0,500.
      - GRU `cls`: 0,558 / 0,513 / 0,539. LSTM `cls_heavy`: 0,562 / 0,508 / 0,539. `groups_only` `cls_heavy`: 0,556 / 0,505 / 0,549.
      - **Hoà về trung bình.** Neural thua ở 2023 (7/12 cấu hình có ý nghĩa). Ở val neural cao hơn khoảng 0,045 nhưng khoảng tin cậy chứa 0.
    - Đọc chuỗi giá không hơn `groups_only`. `ob_lag1` hơn `no_ob` khoảng 0,02. `orig` (số cùng ngày) tốt nhất, nhưng không dùng được.
    - Ghép 50/50 LSTM + LightGBM: 0,586 / 0,520 / 0,538, ΔAUC +0,007 / −0,003 / +0,038 (đều chứa 0).
    - Đã đẩy sang minipc `Seperate_task/results/pc1/head1/` (336 preds, `summary*.csv`, `compare.md`, sha khớp). `task.md`: laptop bỏ Việc 1, sang head 2.
