# 02. Baseline T0 và T1 run1 (18–19/10)

**Mục tiêu:** có ngưỡng so sánh (T0) và một lượt train đầu của model chính T1.

## Đã làm
- **P0:** gói `finstar_train/` (data, features, metrics, report, text) + 16 test pytest.
- **T0:**
  - T0a: luôn đoán UP;
  - T0b: LightGBM 43 đặc trưng số;
  - T0c: TF-IDF trên fact sheet.
  - Output: `runs/preds_t0{a,b,c}.parquet`, `runs/t0/report_val.md`.
- **T1 run1:** Qwen2.5-1.5B + LoRA r16 (Unsloth, bf16).
  - Kiến trúc: 8 soft token số (6 patch OHLCV + tab + macro), token `[DECISION]`, head 1 (3 lớp + Huber excess), head 2 (sinh lời giải thích).
  - Cấu hình: 2 epoch, μ = 1, bs 8 × accum 2, lr LoRA 2e-4, lr head 1e-3.
  - Thời gian: ~10 h, 3,2 mẫu/s.
  - Output: `runs/t1/run1/`.

## Kết quả trên val (bootstrap khối 5 ngày)

| | MCC [CI] | AUC FLAT | AUC chiều [CI] | ρ(p_flat, −range_20) | Rank-IC (t) |
|---|---|---|---|---|---|
| T0b | 0,112 [0,080; 0,142] | 0,634 | 0,525 [0,482; 0,570] | 0,88 | 0,064 (1,20) |
| T0c | 0,035 [0,004; 0,064] | 0,544 | 0,487 | 0,16 | −0,017 |
| T1 run1 | 0,073 [0,046; 0,096] | 0,606 | 0,489 [0,441; 0,533] | 0,52 | −0,023 |

- So cặp T1 − T0b: ΔMCC [−0,081; −0,002], T1 kém T0b nhưng sát ngưỡng có ý nghĩa.
- Quỹ đạo eval của run1: MCC tốt nhất 0,072 ở epoch 0,75; sau đó dồn về đoán FLAT (recall FLAT 0,8–0,9). Loss LM vẫn giảm.
- Head 2: title_ok 0,98. Kết quả chấm chi tiết ở giai đoạn 05.

## Kết luận
- T1 run1 **thua T0b** và về sau còn thua cả luật biến động 1 đặc trưng (0,097, xem giai đoạn 04).
- **Chưa model nào có tín hiệu chiều đứng vững.**
- Head 2 đã dùng được, nên vấn đề nằm ở head 1. Hướng tiếp: train 2 pha, thêm đặc trưng OHLCV tính sẵn, đánh giá trên 3 fold.

## Bài học
- Trước đây t của Rank-IC là 2,67 vì tính bootstrap theo ngày, quá lạc quan. Sau khi chỉnh cho nhãn chồng nhau còn 1,20 (giai đoạn 03).
