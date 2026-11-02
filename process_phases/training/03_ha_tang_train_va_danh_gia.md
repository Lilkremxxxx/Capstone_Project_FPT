# 03. Hạ tầng train 2 pha và đánh giá chặt (19/10, 13:00–14:45)

**Tasks:** A1, A2, A4, E2, B1 trên board.

## Code đã thêm

| Task | Thay đổi | Kiểm chứng |
|---|---|---|
| A1 | `--mu 0`: chuỗi dừng ở `[DECISION]`, không tính LM, không đo val_lm | Nhanh gấp **2,4 lần** run1 (7,7 so với 3,2 mẫu/s), VRAM 4,3 GB |
| A2 | `--feat-token`: soft token thứ 9 = 15 đặc trưng OHLCV qua `BatchNorm1d(15) → MLP`; không đưa giá trị mức | Test `test_feat_token_shifts_decision_and_keeps_no_leak` |
| A4 | `--init <run>`: nạp LoRA (`set_peft_model_state_dict`) + `heads.pt`, assert 392 = 392 tensor | MCC bước 0 = **0,07218650**, khớp từng chữ số với run1 |
| E2 | `data.BAD_HEAD2` loại 3 mẫu tiêu đề kép khỏi `head2_mask` lúc load (không sửa GT) | head2_mask train 59.634 → 59.631 |
| B1 | `metrics.bootstrap(block=5)`, `point()` thêm `auc_flat`/`auc_dir`/`mcc_dir`, t Rank-IC chia √5; `report.table` thêm bảng "Tách MCC" | `block=1` ra đúng kết quả cũ (có test); **19 test pass** |

Thêm sẵn cho giai đoạn sau, đã kiểm trên CPU nhưng chưa chạy trên GPU:
- `--fold 2023|2024` (C3);
- `--ablate facts|num` (C2).

## Lỗi bắt được khi chạy thử
1. 59.889 mẫu chia khối 800 sinh ra 1 batch chỉ có 1 mẫu, khiến BatchNorm crash giữa đêm. Sửa: `length_batches` bỏ batch 1 mẫu.
2. `predict_head1` trả model về `train()` trước bước sinh lời giải thích. Sửa: `gen_val` gọi `model.eval()`.
3. `Start-Process -ArgumentList` làm mất dấu `"` bên trong, `trainArgs` chỉ còn `--mu`. Sửa: chạy qua `-EncodedCommand`.
4. `metrics.frame` bỏ cột `range_20` nên report báo KeyError. Sửa: map `range_20` theo `sample_id` sau bước frame.

## Quyết định
- Từ đây mọi report dùng khối 5 ngày.
- Với khối 5 ngày: CI Rank-IC của T0b chứa 0; ΔRank-IC (T1 − T0b) cũng chứa 0.
- Đã sửa câu "t 2,67" trong `PLAN_PC1_T0_T1.md`.
