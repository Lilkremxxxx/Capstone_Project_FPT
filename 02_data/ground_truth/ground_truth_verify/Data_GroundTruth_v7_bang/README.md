# Ground truth (FinSTAR)

## Bản đồ thư mục: bắt đầu từ đây

**Đọc gì (theo thứ tự):**

| File | Để làm gì |
|---|---|
| `VI_DU_TANG1.md` | **Xem ví dụ** thuyết minh tầng 1 của 8 mẫu (đọc để tự kiểm tra) |
| `TANG1_QUY_TAC.md` | Tầng 1 chọn feature nào, viết thế nào, bỏ gì và vì sao |
| `GROUND_TRUTH_PLAN_V7.md` | Bàn giao: trạng thái, quyết định đã chốt, việc tiếp theo |
| `README.md` (phần dưới) | Ground truth v6 (bản đã nạp DB) |
| `SPEC_V7_FEATURES.md` | Chuẩn kỹ thuật cho người viết module feature |

**Kết quả chính (chỉ 3 file cần quan tâm):**

| File | Là gì |
|---|---|
| `data/ground_truth_v6.parquet` | v6 hoàn chỉnh (cũng có trên DB `finstar_gt.ground_truth_v6`) |
| `data/work/gt_layer1.parquet` | **v7 tầng 1**: thuyết minh theo modality + toàn bộ dữ kiện (`facts_all_json`) |
| `data/snapshot_20261017/` | Bản chụp DB làm đầu vào cho mọi thứ (không sửa) |

**Còn lại trong `data/work/` là file trung gian**, sinh tự động, có thể xoá và chạy lại:

| Nhóm | File |
|---|---|
| Khung mẫu (chung) | `skeleton.parquet` |
| Trung gian của v6 | `tech_bctc_by_sample`, `news_by_sample`, `esg_by_sample`, `ground_truth_v6` (bản làm việc) |
| Feature v7 theo modality | `feat_ohlcv`, `feat_market`, `feat_news`, `feat_bctc`, `feat_esg`, `feat_memory` |
| Phụ trợ v7 | `memory_episodes` (biến cố quá khứ), `bctc_filings_v7` (BCTC theo kỳ), `esg_evidence_clean` (trích dẫn ESG đã lọc), `sbv_policy_rate_events` (lãi suất NHNN) |

**Các thư mục khác:** `scripts/` (code, đánh số theo thứ tự chạy: `00`–`07`; `v6_*`, `v7_*` là module theo modality), `tests/` (pytest), `audit/` + `reports/` (kiểm toán và nhật ký của worker), `data/db_specs/` (cấu hình nạp DB), `worker_prompts/` (prompt giao cho worker agy).

---

# Ground truth v6

> **Làm tiếp / bàn giao:** đọc `GROUND_TRUTH_PLAN_V7.md` (trạng thái, quyết định đã chốt, danh mục feature v7, việc tiếp theo).

Tập train cho model Transformer đa phương thức, đa nhiệm: head 1 dự báo hướng (UP/FLAT/DOWN) và excess return 5 phiên, head 2 sinh lời giải thích.
Bản v6 xây trên `train_ready_v5` của module BCTC: **giữ nguyên nhãn, split và input số**, làm lại phần text (prompt + lời giải thích) và ghép thêm News V2.2 và ESG v32.

- Database: `finstar_gt.ground_truth_v6` (79.676 dòng × 96 cột, khóa `sample_id`).
- File: `data/ground_truth_v6.parquet`, checksum và kết quả kiểm định trong `data/GT_V6_MANIFEST.json`.
- Snapshot đầu vào cố định: `data/snapshot_20261017/` (chụp từ DB lúc 15:38 ngày 17/10/2026, sha256 trong `SNAPSHOT_MANIFEST.json`).

## Thay đổi so với v5

| Vấn đề ở v5 | Số liệu | v6 |
|---|---|---|
| Giá trong prompt/giải thích là giá điều chỉnh ngược của vnstock (lộ chia tách/cổ tức tương lai, sai sự thật). Ví dụ VIC 12/03/2025: v5 ghi 24,05 nghìn, thực tế 48.100 | 91,7% mẫu train lệch > 1% | Giá thô của phiên t từ `ohlcv_daily` (giá tham chiếu, khối lượng, khối ngoại) |
| Tin tức lấy từ News V1 (trước khi lọc nhiễu). Ví dụ: tin "Vinpearl nộp hồ sơ niêm yết" gán cho VIC, nhưng ở V2.2 tin này bị loại vì là bài điểm thị trường chung | 155k lượt bài/52k mẫu so với 108k/41,7k của V2.2 | News V2.2, cửa sổ 5 phiên, đăng trước 14:15 ngày t (mốc quyết định 14:45) |
| Có câu chứa số mồ côi, không rõ chỉ tiêu ("Số liệu tăng trưởng ghi nhận: 19.0%") | | Mỗi tin là một câu tóm tắt có ngày, nhóm xúc tác và `[SRC: News_<id>]`; số liệu kèm provenance trong `news_facts_json` |
| Trụ cột ESG luôn ghi "chưa có snapshot ESG" | 79.676/79.676 dòng | As-of báo cáo thường niên đã xác minh ngày công bố: có ở 62.717 mẫu (78,7%), khớp 100% bảng `esg_daily_asof_strict_v32` |
| Kết luận là 1 trong 3 câu cố định theo nhãn | 3 câu | Liệt kê tín hiệu hỗ trợ và rủi ro rút ra từ dữ liệu tại t, rồi nêu kịch bản theo nhãn; khi dữ liệu không ủng hộ hướng của nhãn thì nói thẳng "chưa có tín hiệu rõ ràng" |
| Trụ cột kỹ thuật chỉ nhắc lại giá phiên | | Thêm lợi suất 20 phiên, khoảng cách tới MA20, RSI(14), khối lượng so với 20 phiên trước, khối ngoại ròng |

Giữ nguyên từ v5: `sample_id`, `ticker`, `date`, `split`, `label_direction` (-1 FLAT, 0 DOWN, 1 UP), `excess_return_5d`, `forward_return_5d`, `prediction_at`, `ohlcv_window`, `tabular_*`, `macro_tabular`, metadata `bctc_*`, và trụ cột BCTC (team BCTC đã kiểm toán). Đã kiểm tra trên DB: 79.676/79.676 dòng có `label_direction` và `ohlcv_window` giống hệt `bctc.train_ready_v5`.

## Kiểm định (`reports/v6_audit.json`, `reports/A1_label_audit.md`)

| Kiểm tra | Kết quả |
|---|---|
| A1: mọi số trong lời giải thích đều có trong prompt của cùng dòng (model không bị dạy bịa số) | 0 dòng vi phạm |
| A2: prompt không chứa nhãn | 0 |
| A3: mỗi trụ cột có thẻ `[SRC: ...]` hoặc ghi rõ thiếu dữ liệu | 0 vi phạm |
| Tin tức đăng sau mốc cắt 14:15 ngày t | 0 |
| ESG: `effective_session` ≤ t | 100% |
| Nhãn tái lập độc lập (worker QA): trung vị 48 mã làm benchmark | Khớp 100% với lợi suất của v5; dùng giá PIT `adj_close_pit` thì khớp 99,34% (525 dòng lệch: 496 dòng sát ngưỡng ±1%, 29 dòng thiếu giá t+5) |
| Embargo: nhãn của tập trước không chạm tập sau | 0 vi phạm (train → val, val → test) |
| BCTC: `bctc_available_at` ≤ `prediction_at` | 75.435/75.435 |

Phân bố nhãn (train): DOWN 36,2%, FLAT 26,5%, UP 37,3%. Độ dài (tokenizer Qwen2.5): prompt p50 460 / p99 748; lời giải thích p50 676 / p99 1.012; tổng p99 1.752 token.

## Hạn chế đã biết

- **BCTC cũ:** 7.223/75.435 mẫu (9,6%) dùng BCTC đã công bố hơn 120 ngày trước, nhiều nhất ở VND, KDH, LPB, VPB, SHB. Lý do: v5 chỉ dùng các kỳ có ngày công bố đã xác minh (105 kỳ chưa xác minh). Đây không phải rò rỉ, nhưng thông tin bị chậm.
- Trước tháng 10/2020 chưa có BCTC trong khung (4.241 mẫu ghi "chưa có BCTC").
- 49,2% mẫu không có tin trong 5 phiên. ESG thiếu ở 28,3% mẫu train (giai đoạn 2020–2021).
- 2.567 mẫu không có tín hiệu nào, nên phần kết luận ghi "chưa có tín hiệu rõ ràng".
- Các ngưỡng tín hiệu (lợi suất 20 phiên ±5%, MA20 ±3%, RSI 70/30, khối lượng ≥ 1,5 lần, khối ngoại ≥ 5% giá trị khớp, LNST ±10% YoY) là quy tắc tất định chọn trước, chưa tối ưu trên dữ liệu.

## Chạy lại

```bash
cd GroundTruth/scripts
./00_snapshot.sh 20261017                     # chụp DB (chỉ đọc), tùy chọn
PY=~/miniconda3/envs/capstone/bin/python
PYTHONPATH=. $PY 01_skeleton.py && PYTHONPATH=. $PY 02_tech_bctc.py && PYTHONPATH=. $PY v6_news.py \
  && PYTHONPATH=. $PY v6_esg.py && PYTHONPATH=. $PY 03_assemble.py && PYTHONPATH=. $PY 05_package.py
cd .. && PYTHONPATH=scripts $PY -m pytest -q tests   # 13 test
```

Nạp DB: `04_db_load.py <spec>.json` chạy trên minipc với các spec trong `data/db_specs/`. Script dùng `CREATE TABLE` (không `IF NOT EXISTS`), nên nếu bảng đã có thì dừng và rollback, không ghi đè.

| File | Việc làm | Người viết |
|---|---|---|
| `scripts/00_*` | Snapshot DB → parquet | Claude |
| `scripts/01_skeleton.py` | Khung 79.676 mẫu từ v5 + giá thô | Claude |
| `scripts/02_tech_bctc.py` | Trụ cột 1 (kỹ thuật) + trụ cột 2 (BCTC từ v5) + tín hiệu | Claude |
| `scripts/v6_news.py`, `tests/test_news.py` | Trụ cột 3 (News V2.2) + media attention | worker acc2 (Claude review) |
| `scripts/v6_esg.py`, `tests/test_esg.py` | Trụ cột 4 (ESG v32) + đặc trưng ESG | worker acc4 (Claude review, sửa prompt) |
| `audit/a1_label_audit.py` | Tái lập nhãn, embargo, PIT BCTC | worker acc3 |
| `scripts/03_assemble.py` | Ghép prompt + lời giải thích, kiểm định A1–A3, đếm token | Claude |
| `scripts/04_db_load.py`, `05_package.py` | Đóng gói và nạp DB | Claude |
