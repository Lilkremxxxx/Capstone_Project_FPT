# Chuyển giao Ground Truth v6/v7 sang minipc

Bản chuyển giao ngày 18/10/2026. Thư mục này nằm ở `~/FPT_Capstone/Data_Folder/Data_GroundTruth/` trên minipc. Nó gồm toàn bộ phần đã xử lý trong session làm ground truth: pipeline, tài liệu, báo cáo và data.

## Đọc theo thứ tự

1. `README.md`: sơ đồ thư mục và mô tả v6.
2. `GROUND_TRUTH_PLAN_V7.md`: tài liệu chính, ghi mọi quyết định và các mốc cập nhật theo giờ.
3. `TANG1_QUY_TAC.md`: quy tắc tầng 1, danh mục feature theo modality, bộ chọn dữ kiện (mục 7).
4. `GOC_NHIN_XUNG_QUANH.md`: góc nhìn "xung quanh" (ngành, thị trường).
5. `SPEC_V7_FEATURES.md`: hợp đồng kỹ thuật của các module feature.
6. Ví dụ: `VI_DU_TANG1.md`, `VI_DU_TANG2.md` (chạy thử), `VI_DU_TANG2_FULL.md` (lần chạy toàn bộ).
7. `reports/`: kiểm toán nhãn (A1), kiểm toán rò rỉ v7 (A2), chất lượng dữ liệu ESG, kiểm duyệt tầng 2 (L2_PILOT, L2_FULL).

`DB_CATALOG.md` mô tả các schema trong `fin_cap`. `db_ops/roles.sql` mới là **đề xuất**, chưa áp dụng.

## Trạng thái khi chuyển giao (18/10 khoảng 10:00)

| Phần | Trạng thái | Ở đâu |
|---|---|---|
| Snapshot dữ liệu nguồn | Xong (17/10) | `data/snapshot_20261017/` |
| Ground truth v6 | Xong, đã nạp DB | `data/ground_truth_v6.parquet`, `finstar_gt.ground_truth_v6` |
| Feature v7 (7 module) | Xong, 57/57 test đạt, kiểm toán rò rỉ đạt | `data/work/feat_*.parquet` |
| Tầng 1 (7 đoạn diễn giải theo quy tắc) | Xong | `data/work/gt_layer1.parquet` |
| Bộ chọn dữ kiện (≤ 6 ý, 3 góc nhìn) | Xong | `data/work/gt_selected.parquet` |
| Tầng 2 (LLM tổng hợp) | **Đang chạy**: khoảng 60.000 / 79.676 mẫu lúc 10:00, dự kiến xong khoảng 13:00 ngày 18/10 | `data/work/l2_full/out/`, `out_p/` |
| `finstar_gt.ground_truth_v7` | Chưa làm (chờ tầng 2 xong) | |

Đây là **bản đang làm**: `l2_outputs.parquet` chưa đủ mẫu. Khi tầng 2 chạy xong, file này sẽ được gộp lại và gửi lại.

### Tầng 2 trong bản chuyển giao (`data/work/l2_full/`)

Bộ chạy ghi mỗi lô 10 mẫu thành một file JSON để có thể chạy tiếp khi bị ngắt, nên tổng cộng có khoảng 16.000 file. Bản chuyển giao chỉ giữ dạng đã gộp, tạo bằng `scripts/14_l2_pack.py`:

| File | Nội dung |
|---|---|
| `l2_requests.parquet` | Mỗi mẫu một dòng: mã, phiên, kịch bản, cờ `nguoc_kich_ban`, `du_kien_json` (6 ý đầu vào) |
| `l2_outputs.parquet` | Mỗi mẫu đã viết một dòng: `giai_thich`, cùng lô gốc (`src_dir`, `src_file`) |
| `audited.parquet` | Kết quả kiểm duyệt C1–C7 (`12_l2_audit.py`) |
| `runs_out.tsv`, `runs_out_p.tsv`, `run*.log` | Log từng lời gọi và tiến độ |
| `samples.parquet` | Thứ tự ưu tiên chạy (val → test → embargo → train) |

`data/work/l2_pilot.tar.gz` chứa các lần chạy thử (300 mẫu, so sánh model). Các thư mục lô gốc chỉ giữ trên máy chạy agy.

## Chạy lại trên minipc

- Python cần pandas, pyarrow, pytest; tokenizer `Qwen/Qwen2.5-1.5B` chỉ dùng để đo độ dài.
- Chạy từ thư mục này với `PYTHONPATH=scripts`, ví dụ `PYTHONPATH=scripts pytest -q tests`.
- Mọi đường dẫn trong script đều tương đối (qua `scripts/common.py`).
- `scripts/pg.sh` ban đầu viết để chạy psql qua ssh. Trên minipc thì chạy thẳng psql trong container `postgres`, sau khi nạp `~/FPT_Capstone/.env`.
- Nạp DB: `scripts/04_db_load.py data/db_specs/<spec>.json`. Script chỉ tạo bảng mới và từ chối ghi đè bảng đã có.
- Tầng 2 (`13_l2_run_fast.py`) cần lệnh `agy-as` và các tài khoản agy trên máy của Bằng (zafkiel), nên không chạy được trên minipc. Đầu ra của nó (JSON) thì dùng được ở bất cứ đâu.

## Lưu ý quan trọng

- **Không đặt bảng mới trong schema `finstar`.** Cron OHLC (`pg_import.py`, 18:00 và 20:00 các ngày thứ 2–6) chạy `DROP SCHEMA finstar CASCADE`. Mỗi module có schema riêng: `news`, `esg`, `bctc`, `finstar_gt`.
- Thư mục `data/` khớp mẫu `data/` trong `.gitignore` của repo, nên parquet không bị commit nhầm.
- Các lỗi dữ liệu ESG được chấp nhận là hạn chế, không sửa nguồn; chi tiết trong `reports/ESG_DATA_QUALITY.md`.
