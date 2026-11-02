# Data sẵn sàng train: FinSTAR v4 (21/10/2026)

Data v3 của nhóm (tin tức đã làm sạch, ground truth v8) + **nhãn head 1 làm lại** (v4).
Lý do, số đo và bảng so sánh: `Training_model/process_phases/14_de_xuat_nhan_v4.md` §7, và `01_THAY_DOI_DU_LIEU_V4.md` trong thư mục này.

## 1. Các file

| File | Là gì |
|---|---|
| `ready_to_train_v4.parquet` | Bảng train: 79.676 dòng × 127 cột. sha256 `c809100c7eef287b…` (= `Training_model/FinSTAR_data_v4/data/finstar_train_table_v4.parquet`) |
| **`ready_to_train_v4_1.parquet`** | **Bản nên dùng (21/10 tối).** = v4 + 5.656 lời giải thích viết lại cho mẫu đổi nhãn (GT v9). sha256 `b6528a1f00781f48…`. Nhãn, đầu vào số, schema giống hệt v4; chỉ khác 9 cột lời giải thích / audit ở 5.656 dòng đó. `head2_mask` 79.322 dòng |
| `ready_to_train_v4_1.manifest.json` | sha256, số mẫu viết lại theo split / nguồn, luật `head2_mask` mới |
| `code_v4/gt_v9/` | Script GT đã dùng cho B1 (chạy trong `Data_GroundTruth/scripts/`) |
| `ready_to_train_v4.manifest.json` | sha256, tham số nhãn (k, scale), số dòng theo split, luật `head2_mask` |
| `token_features_v3/` | Đặc trưng số đã chuẩn hoá (giữ nguyên của nhóm). Ghép với bảng theo `sample_id` |
| `metrics.py` | Bộ chấm chung, đã trỏ sang `ready_to_train_v4_1.parquet` (nhãn giống hệt v4); chỉ chấm dòng `head1_mask = 1` |
| `finstar_tokens.py` | Đọc token features thành tensor (của nhóm) |
| `01_THAY_DOI_DU_LIEU_V4.md` | Thay đổi v3 → v4 |
| `task_board.md` | Việc đã xong (A1–A9) và chưa làm (B1–B9), kèm cách làm |

**Không có bản CSV:** bảng có cột mảng (`ohlcv_window` 60 × 5, `tabular_safe_vector`...) và văn bản dài nhiều dòng. Ghi ra CSV sẽ phải biến các cột này thành chuỗi, nặng gấp nhiều lần và dễ lỗi khi đọc lại. Dùng parquet.

## 2. Dùng thế nào

- Train trên `split == 'train'` **và** `head1_mask == 1`. Chọn cấu hình trên `val`. Test chỉ chấm một lần cuối. Bỏ 2 đoạn `embargo_*`.
- **Head 1:**
  - Nhãn `label_direction`: −1 FLAT, 0 DOWN, 1 UP (mã hoá như cũ). FLAT = |excess| < 0,2707 × `sigma_idio60` × √5.
  - Hồi quy: `excess_return_5d_clip` (điểm %, cắt ±15), co giãn bằng `excess_scale_train` = 4,3367 trong manifest.
- **Head 2:** chỉ học lời giải thích ở dòng `head2_mask == True`: **79.322 dòng trong v4_1** (v4: 73.691, vì ở v4 các mẫu đổi nhãn bị tắt do tiêu đề lời giải thích còn theo nhãn cũ; v4_1 đã viết lại, xem mục 3, việc 1).
- **Không đưa vào đầu vào:** `label_*`, `excess_*`, `forward_return_5d`, `explanation_vi`, `kich_ban`, `nguoc_kich_ban`, `gt_*`, `audit_*`, `head2_mask`, `head1_mask`, `label_end_date`.
- **Mốc so sánh mới** (LightGBM chỉ số, 5 seed, cùng chia fold, nhãn v4): MCC 0,064 / 0,018 / 0,029 (2023 / 2024 / val); AUC lên/xuống 0,578 / 0,522 / 0,518. **Không so MCC với số cũ trên nhãn v2/v3.**
- Trong repo: `Training_model/finstar_train/data.py` đã mặc định đọc v4_1, `heads.py` đọc scale từ manifest.

## 3. Những việc CHƯA xử lý

| # | Việc | Vì sao cần | Cần gì / cách làm | Ai, máy nào |
|---|---|---|---|---|
| 1 | ~~Viết lại 5.656 lời giải thích của mẫu đổi nhãn~~ **XONG 21/10 → `ready_to_train_v4_1.parquet`** (C1–C7 99,7%; chi tiết B1 trong `task_board.md`). Nội dung cũ: (train 4.144, val 513, test 944; 55 mẫu ở embargo thì không cần) | Lời giải thích v3 có tiêu đề và kịch bản theo nhãn cũ. Hiện chúng bị tắt (`head2_mask = False`), nên head 2 thiếu khoảng 7% mẫu | (1) Cho pipeline GT (`Data_Folder/Data_GroundTruth/scripts/` trên minipc) đọc nhãn từ `labels_v4.parquet` thay vì nhãn v5; (2) chạy `16_l2_rerun_prep.py` chỉ cho 5.656 `sample_id` này; (3) `13_l2_run_fast.py` (Gemini qua Antigravity); (4) `12_l2_audit.py` → `15_finalize.py --fix-requests` → chạy lại 13 → `14_l2_pack.py` → `15_finalize.py` → `17_build_final.py`; (5) chạy lại `Training_model/data_v4/package_v4.py`, bỏ luật tắt `head2_mask` cho các mẫu đã viết lại | **Máy zafkiel** (tài khoản agy). Khoảng 1 giờ chạy LLM (v7 chạy khoảng 21 nghìn mẫu/giờ) |
| 2 | **Nhóm duyệt v4 làm nhãn chính** | Mọi số MCC cũ (LightGBM 0,107, các run T1, luật biến động 0,097) không so được với v4 | Đọc bảng so sánh ở `process_phases/14_...` §7: MCC giảm vì mất lối tắt "ít dao động → FLAT"; AUC/IC không đổi | Cả nhóm |
| 3 | Chữ ESG / BCTN cho head 2 | Hướng 2 đã chọn: ESG chỉ dùng chữ | `public.esg_addon` (strategy / business_plan / risk_factors) có `available_at` rỗng: lấy mốc từ `esg.esg_report_registry_v32.effective_session` (strict). Trước khi dùng, đối chiếu 20 đoạn với PDF (sợ bịa số như `full_summary_content` của BCTC). Sau đó sửa `06_layer1.py` / `08_selector.py` và viết lại lời giải thích (như việc 1, nhưng cho nhiều mẫu hơn) | Đợt sau; LLM trên zafkiel |
| 4 | Dùng cờ `limit_lock_t` khi tính lãi/lỗ long-short | 4% mẫu đóng cửa ở trần/sàn: không mua/bán được ở giá đó | Thêm 1 điều kiện lọc trong phần long-short của `metrics.py` | CPU, nhỏ |
| 5 | Scaler token và k fit theo từng fold | Hiện fit trên cả train 2020–2024, nên fold 2023/2024 hơi được nhìn trước (val/test không ảnh hưởng) | Fit lại k và scaler trên phần trước năm Y cho fold Y. Cần code tạo token của nhóm (`build_token_features.py`), máy này không có | Nhóm data |
| 6 | Train T1 đầy đủ trên v4 và so với mốc LightGBM v4 | Mới chạy thử 500 mẫu (đường chạy ổn; chưa nói được gì về head 1) | `t1/train_t1.py --run v4_run1` (khoảng 6 giờ / epoch trên PC1), rồi `predict_t1.py` + `metrics.py` | PC1 (5060 Ti) |
| 7 | Nạp bảng v4 vào DB `fin_cap` (ví dụ `finstar_gt.train_table_v4`) | Hiện DB chỉ có v3 | Nạp 1 bảng (đọc-ghi DB, chưa làm vì chưa được yêu cầu) | Cần người dùng đồng ý |
| 8 | Đẩy code + tài liệu lên minipc | Quy ước: chỉ đẩy khi xong và được xác nhận | `data_v4/*.py`, `finstar_train/*.py`, `process_phases/14_...`, task board | Chờ người dùng |
| 9 | Kiểm riêng các dòng cuối của ITA (ngừng giao dịch 25/09/2024) và câu hỏi Q1 (sổ lệnh / khối ngoại có thật sự có lúc 14:45 không) | Còn mở từ trước | Q1 chặn việc dùng `obi5`, `szr5`, `hit_up5`, `hit_dn5` | Nhóm data |

## 4. Dựng lại từ đầu

```bash
cd Training_model
python data_v4/build_labels_v4.py   # cần sources/Data_OHLC (sha d82a1fc4…) + FinSTAR_data_v3_2026-10-21 (sha d09dd785…)
python data_v4/package_v4.py        # -> FinSTAR_data_v4/ (sha bảng c809100c…)
python data_v4/gate_v4.py           # cổng LightGBM, khoảng 30 phút
```
