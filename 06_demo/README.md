# 06_demo: mở cho hội đồng xem

Thư mục này dùng khi hội đồng muốn xem code hoặc chạy thử. Nó gồm ba thứ:

- một file chạy thử `demo.py`;
- dữ liệu mẫu nhỏ trong `sample_data/`;
- bảng dưới đây, nối từng mục của luận văn với code thật trong repo.

Code không được chép sang đây. Mọi đường dẫn đều trỏ về đúng file nhóm đã chạy.

## Chạy thử (khoảng 1 phút, không cần database, minipc hay GPU)

```bash
pip install -r ../requirements.txt      # lệnh tokens cần thêm torch: pip install torch
python demo.py                          # chạy tất cả theo thứ tự luận văn
```

| Lệnh | Mục luận văn | Cho thấy |
|---|---|---|
| `python demo.py data --row 124` | §3.1–3.3 | Một dòng bảng train: nhãn, cửa sổ giá 60×5, 7 module dữ kiện, fact sheet, lời giải thích tham chiếu |
| `python demo.py check --tamper` | §3.3.2, §4.3 | Bộ kiểm C1–C7 chạy thật; `--tamper` chèn một con số bịa để thấy C3 bắt lỗi. Mẫu chỉ có bài tham chiếu đã qua kiểm, nên 240/240 là do cách lấy mẫu, không phải điểm của model (model: 97,4% trên test) |
| `python demo.py tokens` | §4.2 | Số đi qua mạng MLP nhỏ thành 11 token × 1536 chiều (trọng số chưa train, chỉ xem kích thước) |
| `python demo.py predict` | §4.4 | LightGBM tính lại 47 mã của phiên 30/10/2026 và khớp với file đã niêm phong |
| `python demo.py explain --ticker HPG` | §5.5 | Lời giải thích đã niêm phong của một mã |
| `python demo.py score` | §5.5 | Bảng điểm live benchmark, bản 26/11/2026 (19 phiên) |

Dòng gợi ý cho `--row`: 0 (KDH 2020, nhãn ĐI NGANG, 3 dữ kiện), 124 (MSN 01/2025, nhãn VƯỢT, 6 dữ kiện).

## Dữ liệu mẫu (`sample_data/`)

| File | Nội dung |
|---|---|
| `sample_train_val.parquet` | 240 dòng của bảng train `ready_to_train_v4_4` (79.676 dòng, 127 cột), bỏ 10 cột `raw_*`. Mỗi tập train và val lấy 40 dòng cho mỗi nhãn, seed 0 |
| `sample_train_val.csv` | Cùng 240 dòng, 11 cột dễ đọc (mã, ngày, nhãn, fact sheet, lời giải thích). Mở bằng Excel |
| `live_scores_20261126/` | Bảng điểm live benchmark chép từ máy chạy thật (minipc) ngày 26/11/2026 |

- Mẫu **không có dòng test hay embargo** (`demo.py` kiểm điều này mỗi lần đọc).
- Các cột `raw_*` (giá gốc của nhà cung cấp) bị bỏ, giống nhánh `dataset`. Cửa sổ giá đã chuẩn hoá `ohlcv_window` vẫn còn.
- Cắt lại mẫu (cần bảng train đầy đủ, chỉ có trên máy của nhóm): `python tools/make_sample.py --parquet <ready_to_train_v4_4.parquet>`.

## Mục luận văn → code

Đường dẫn tính từ thư mục gốc `Final_Capstone/`.

### Chương 3: Dữ liệu

| Mục | Việc | Code |
|---|---|---|
| §3.1–3.2 | Giá OHLCV và vĩ mô | `02_data/ohlcv_macro/README.md`, job hằng ngày `02_data/finstar/daily.py` |
| §3.1–3.2 | Báo cáo tài chính (BCTC) | `02_data/bctc/BCTC_Process/README.md`, `02_data/bctc/process_bctc.py` |
| §3.1–3.2 | Tin tức | `02_data/news/README.md`, `02_data/news/scripts/` |
| §3.1–3.2 | Báo cáo thường niên và ESG | `02_data/bctn_esg/Phase_Process/` |
| §3.3.1 | Nhãn tương đối (so với trung vị 48 mã, ngưỡng đi ngang theo biến động từng mã) | `02_data/package_v4/code_v4/build_labels_v4.py` |
| §3.3.2 | 7 module dữ kiện (không LLM, không nhìn nhãn) | `02_data/ground_truth/h2_facts/scripts/v7_feat_*.py`, `v7_memory.py` |
| §3.3.2 | Đổi dữ kiện thành câu tiếng Việt (tầng 1) | `02_data/ground_truth/h2_facts/scripts/06_layer1.py` |
| §3.3.2 | Bộ chọn tối đa 6 dữ kiện | `02_data/ground_truth/h2_facts/scripts/08_selector.py` |
| §3.3.2 | Gemini viết lời giải thích (tầng 2) | `02_data/ground_truth/h2_facts/scripts/10_l2_requests.py`, `13_l2_run_fast.py` |
| §3.3.2 | Bộ kiểm C1–C7 | `02_data/ground_truth/ground_truth_verify/Data_GroundTruth_v7_bang/scripts/12_l2_audit.py` |
| §3.3.2 | Chốt bản ground truth | `02_data/ground_truth/h2_facts/scripts/15_finalize.py`; toàn bộ chuỗi: `02_data/ground_truth/h2_facts/README.md` |
| §3.4 | Đặc trưng và đóng gói bảng train | `02_data/package_v4/code_v4/package_v4.py`, `02_data/package_v4/finstar_tokens.py` |
| §3.5 | Chia tập, inner split, purge, cột cấm | `03_model/finstar_train/data.py`, `02_data/package_v4/code_v4/gate_v4.py` |

### Chương 4: Phương pháp

| Mục | Việc | Code |
|---|---|---|
| §4.2 | Transformer đa nhiệm: 11 token số (`NumEncoder`), special token, đầu dự báo | `03_model/t1/model_t1.py`, `03_model/finstar_train/text.py`, `03_model/finstar_train/heads.py` |
| §4.2, §4.5 | Train Transformer đa nhiệm (một hàm loss gồm 3 phần) | `03_model/t1/train_t1.py` |
| §4.3 | Bộ giải thích chỉ đọc chữ (Qwen2.5-1.5B + LoRA) | `03_model/h2/train_h2.py`; chấm: `03_model/t1/eval_head2.py` |
| §4.4 | LightGBM 5 tầm dự báo, train lại theo quý (walk-forward) | `03_model/experiments/laptop_head1_xs/run_rolling.py`; bản đóng băng cho live: `train_final.py` cùng thư mục |
| §4.4 | Hiệu chỉnh xác suất, chạy dự báo live | `03_model/live/calibrate.py`, `03_model/live/head1_model.py`, `03_model/live/predict_live.py` |
| §4.6 | Thước đo, block bootstrap | `03_model/finstar_train/metrics.py` |
| §4.7 | Chuỗi chạy hằng ngày và web | `03_model/live/run_daily.ps1`, `03_model/live/gen_live_h2.py`, `05_web/docs/PLAN.md` |

### Chương 5: Kết quả

| Mục | Việc | Code |
|---|---|---|
| §5.2 | Transformer làm dự báo: dự báo trên test | `03_model/t1/predict_t1.py` |
| §5.2 | So mạng nơ-ron chuỗi thời gian (LSTM, GRU, TCN, PatchTST, iTransformer) với mốc LightGBM cùng đầu vào | `03_model/head1/neural_v4.py`, `03_model/head1/lgbm_v4.py`, `03_model/head1/compare_v4.py` |
| §5.3 | Chấm bộ giải thích bằng C1–C7 | `03_model/t1/eval_head2.py` |
| §5.4.3–5.4.4 | Bỏ từng nhóm đầu vào (ablation) và minh hoạ rò rỉ (chia ngẫu nhiên so với chia theo thời gian) | `03_model/experiments/ablation/run_ablation.py`, kết quả `RESULTS.md`, `leak.csv` |
| §5.5 | Live benchmark: niêm phong bằng hash, chấm điểm | `03_model/live_benchmark/PROTOCOL.md`, `seal.py`, `score.py` |
| Toàn bộ | Bộ test | `03_model/tests/` (chạy: `python ../main.py test`) |

## Lưu ý khi trình bày

- Bộ kiểm C1–C7 đo hình thức và việc chép số đúng từ fact sheet, không đo lập luận đúng hay sai (§6.2).
- Lệnh `tokens` chỉ cho thấy kích thước. Trọng số của Transformer đa nhiệm không được đưa vào repo.
- Lệnh `score` dùng bản 26/11 (19 phiên). Luận văn chốt ở 13 phiên. Cả hai đều dưới 40 phiên nên chỉ mô tả, chưa kết luận.
- Trên nhánh `source`, `03_model/live_benchmark/` đã là bản chép từ minipc ngày 27/11 (19 phiên), nên `../main.py score` và `demo.py score` cho cùng số.
