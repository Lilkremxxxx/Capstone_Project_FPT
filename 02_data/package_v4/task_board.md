# Task board: data v4 (New_method_training)

> Tạo 21/10/2026. Theo dõi việc làm data v4 = data v3 của nhóm + nhãn head 1 làm lại.
> Ký hiệu: `[x]` xong · `[~]` đang làm · `[ ]` chưa làm.
> Chi tiết, số đo: `README.md` (cùng thư mục), `Training_model/process_phases/14_de_xuat_nhan_v4.md` §7, task F4–F5 trong `Training_model/task_board.md`.

## A. Đã xong (21/10)

### [x] A1. Kiểm data v3 của nhóm
- **Input:** `FinSTAR_data_v3_2026-10-21` (minipc), DB `finstar_gt.train_table_v3`.
- **Kết quả:**
  - v3 chỉ đổi phần tin tức (gom cụm bằng bge-m3; GT v8 viết lại 6.974 lời giải thích).
  - Nhãn và excess giống hệt bản cũ: 0/79.676 dòng khác.
  - Vì vậy các lỗi nhãn vẫn còn:
    - FLAT ±1% gần như chỉ đo "mã ít dao động" (35,6 → 17,9% theo vol20).
    - Đếm 5 dòng thay vì 5 phiên.
    - Giá vnstock.
    - Scale tính cả test.

### [x] A2. Đọc góp ý của ChatGPT (`FinSTAR_Mixed_Frequency_Multimodal_Transformer_Report.docx`)
- **Lấy:**
  - Lưu thêm `label_abs_5d` (giá tăng/giảm tuyệt đối) làm cột phụ.
  - Thử BCTC dạng "vừa công bố".
  - Không đưa lời giải thích vào head 1.
- **Bỏ:**
  - "So với VN-Index": sai, mốc là trung vị 48 mã.
  - Làm tin trước.
  - Thử lại ESG/BCTC số.
- **Nhãn tuyệt đối không làm nhãn chính:** 62% mẫu cùng chiều với số đông mã cùng ngày, và val chỉ có 114 ngày.

### [x] A3. Khoá nguồn
- Gói v3 → `Training_model/FinSTAR_data_v3_2026-10-21/`, sha `d09dd785…` khớp manifest.
- `Data_OHLC` → `Training_model/sources/Data_OHLC/`, `ohlcv_daily.csv` sha `d82a1fc4…` khớp manifest.

### [x] A4. Làm nhãn v4: `Training_model/data_v4/build_labels_v4.py`
- **Output:** `labels_v4.parquet`, sha `d216bccc…`. Chạy 2 lần ra cùng sha.
- **Luật:**
  - Giá `adj_close_pit`.
  - 5 phiên theo lịch sàn.
  - Mốc = trung vị cùng ngày của mẫu hợp lệ.
  - FLAT khi |excess| < k × σ_riêng 60 phiên × √5, với k = 0,2707.
- **Số đo:**
  - FLAT train theo vol20: 26,5 / 26,7 / 27,4 / 26,8 / 25,3%.
  - 7,2% nhãn đổi.
  - 995 dòng `head1_mask = 0`: đầu 2020, cộng 35 dòng có phiên ngừng giao dịch.
  - Scale chỉ trên train = 4,337.

### [x] A5. Đóng gói `Training_model/FinSTAR_data_v4/`: `data_v4/package_v4.py`
- **Output:** bảng 127 cột, sha `c809100c…`.
- **Nội dung:**
  - `kich_ban` gán lại theo nhãn mới.
  - `head2_mask` 79.331 → 73.691 (tắt các mẫu đổi nhãn).
  - `metrics.py` của gói chỉ chấm `head1_mask = 1`.

### [x] A6. Sửa code train
- **Đã sửa:**
  - `finstar_train/data.py`: mặc định đọc v4, bỏ `head1_mask = 0`, giữ đúng cách chia fit/inner của baseline.
  - `heads.py`: scale đọc từ manifest, đã kiểm ra đúng 4,3367.
  - `t1/train_t1.py`: hồi quy trên cột đã cắt ±15.
  - `exp_text_v2/lgbm_text.py`: sửa đường dẫn.
  - `tests/test_data.py`: số dòng mới.
- **23/23 test qua.**

### [x] A7. Cổng kiểm nhãn bằng LightGBM: `data_v4/gate_v4.py`
Cùng đặc trưng, cùng chia fold, chỉ khác nhãn (2023 / 2024 / val):

| | Nhãn cũ | Nhãn v4 |
|---|---|---|
| Luật "ít dao động → FLAT", MCC | 0,082 / 0,008 / 0,077 | 0,020 / −0,030 / 0,034 |
| LightGBM, MCC | 0,094 / 0,046 / 0,106 | 0,064 / 0,018 / 0,029 |
| LightGBM, AUC lên/xuống | 0,572 / 0,524 / 0,519 | 0,578 / 0,522 / 0,518 |
| LightGBM, IC | 0,111 / 0,026 / 0,010 | 0,126 / 0,031 / 0,003 |

- **Kết luận:**
  - MCC cũ phần lớn là lối tắt "ít dao động → FLAT".
  - Khả năng đoán chiều không đổi.
  - Chỉ năm 2023 có tín hiệu chiều rõ.
- **BCTC "vừa công bố":** không giúp ở 3/3 fold → đóng hẳn hướng BCTC số cho head 1.

### [x] A8. T1 chạy thử 500 mẫu trên v4 (`Training_model/runs/t1/v4_smoke500`)
- Chạy hết không lỗi, VRAM khoảng 5 GB.
- Huber 0,75 → 0,40; LM 1,34 → 0,57.
- CE đứng ở mức ln 3. Với 500 mẫu thì chưa kết luận gì về head 1; mục đích chỉ là kiểm đường chạy.

### [x] A9. Đưa data vào thư mục này
- `ready_to_train_v4.parquet` (= bảng v4) + manifest + `token_features_v3/` + `metrics.py` (đã trỏ sang file mới và thử đọc được) + `finstar_tokens.py` + `01_THAY_DOI_DU_LIEU_V4.md` + `README.md`.
- Không có CSV, vì bảng có cột mảng và văn bản dài.

## B. Chưa làm

### [x] B1. Viết lại 5.656 lời giải thích của mẫu đổi nhãn (máy zafkiel, xong 21/10 tối)
- **Kết quả:** `ready_to_train_v4_1.parquet` (sha `b6528a1f…`) + manifest. Bảng v4 giữ nguyên, không ghi đè.
  - `head2_mask`: 73.691 → **79.322** (v3: 79.331). 5.631/5.656 mẫu viết lại được bật lại; 25 mẫu còn tắt (24 dùng khuôn, 1 quá 960 token).
  - 5.656 mẫu viết lại: đạt C1–C7 **99,7%** (l2 5.550, l2_retry 82, template 24). Tiêu đề khớp nhãn v4: 5.656/5.656.
  - So từng ô với v4: chỉ 9 cột lời giải thích / audit đổi (`explanation_vi`, `explanation_source`, `audit_ok`, `audit_failed`, `n_words`, `nguoc_kich_ban`, `n_tokens_explanation`, `extra_word_not_in_facts`, `head2_mask`), và chỉ ở 5.656 mẫu đổi nhãn; 0 ô khác ở các dòng còn lại. Nhãn, đầu vào số, schema: giống hệt.
  - Kiểm tay 15 mẫu ngẫu nhiên (đủ 4 kiểu đổi nhãn): số liệu đúng dữ kiện; mẫu ngược kịch bản có câu thừa nhận. Quét tên riêng không có trong dữ kiện: 1 lỗi ("Dragonfly Capital" thay vì "Dragon Capital", FRT_20250521), đã sửa tay ở file gốc, ghi trong `MANUAL_FIXES.log`. Lỗi nhẹ còn lại: đôi khi dùng từ ngoài dữ kiện ("thoái vốn", 5,6% mẫu viết lại, cờ `extra_word_not_in_facts`).
- **Cách làm (GT v9 = GT v8 + nhãn v4), script trong `code_v4/gt_v9/`:**
  1. `18_labels_v4_work.py`: thư mục `work_labels_v4` = work của v8, chỉ thay nhãn trong `skeleton` / `ground_truth_v6` bằng nhãn v4.
  2. `16_l2_rerun_prep.py` (`GT_L2_BASE` = L2 của v8): so request mới với v8, ra đúng 5.656 mẫu đổi `kich_ban` (fact sheet không đổi).
  3. `13_l2_run_fast.py` trên acc2/4/5/6 (566 batch, 23 phút) → `14` → `15 --fix-requests` (106 mẫu, acc1/2/6) → `14` → `15` (GT_VERSION=v9) → `17_build_final.py --version v9` → `19_patch_train_v4.py`.
  - GT v9 đầy đủ trên minipc: `Data_Folder/Data_GroundTruth/data/ground_truth_v9.parquet`, `ground_truth_final_v9.parquet`.

<details><summary>Kế hoạch ban đầu</summary>

- **Vì sao:** lời giải thích v3 có tiêu đề và kịch bản theo nhãn cũ, nên các mẫu này đang bị tắt (`head2_mask = False`). Head 2 thiếu khoảng 7% mẫu.
- **Số mẫu:** train 4.144, val 513, test 944. 55 mẫu nằm ở embargo, không cần viết.
- **Cách làm** (pipeline GT có sẵn trên minipc, `Data_Folder/Data_GroundTruth/scripts/`):
  1. Cho bước skeleton của pipeline đọc nhãn từ `Training_model/data_v4/labels_v4.parquet` thay vì nhãn v5.
  2. `16_l2_rerun_prep.py`, chỉ cho 5.656 `sample_id` có `label_direction != label_v3_old` và `head1_mask = 1`.
  3. `13_l2_run_fast.py`: Gemini qua Antigravity.
  4. `12_l2_audit.py` → `15_finalize.py --fix-requests` → chạy lại 13 → `14_l2_pack.py` → `15_finalize.py` → `17_build_final.py`.
  5. Sửa `Training_model/data_v4/package_v4.py`: lấy lời giải thích mới, bỏ luật tắt `head2_mask` ở các mẫu đã viết lại. Đóng gói lại, chép sang thư mục này.
- **Cần:** máy zafkiel + quota tài khoản agy. Ước tính khoảng 1 giờ LLM (theo tốc độ v7, khoảng 21 nghìn mẫu/giờ; chưa chạy thử).
- **Xong khi:** C1–C7 ≥ 99% trên các mẫu viết lại; `head2_mask` quay về khoảng 79,3 nghìn dòng.
</details>

### [ ] B2. Nhóm duyệt v4 làm nhãn chính
- **Vì sao:** dùng v4 thì mọi số MCC cũ (LightGBM 0,107, các run T1, luật biến động 0,097) thành số cũ, không so được nữa.
- **Cần:** cả nhóm đọc bảng ở A7. Khi báo cáo phải đưa kèm cột AUC và IC, không chỉ MCC.
- **Mốc mới trên val** (LightGBM v4): MCC 0,029, AUC 0,518.

### [ ] B3. Chữ ESG / BCTN cho head 2 (đợt sau)
- **Vì sao:** theo hướng 2, ESG chỉ dùng chữ, không dùng thang điểm tự dựng.
- **Cách làm:**
  1. Nguồn: các đoạn `strategy_text`, `business_plan_text`, `risk_factors_text` trong `public.esg_addon` (283 báo cáo), và các trích dẫn `quality = 'OK'` trong `esg.esg_evidence_corpus_v32`.
  2. `available_at` của `esg_addon` rỗng hết → lấy mốc từ `esg.esg_report_registry_v32.effective_session` (strict).
  3. Đối chiếu 20 đoạn với PDF trước khi dùng (sợ bịa số như `full_summary_content` của BCTC). Thấy bịa thì bỏ BCTN, chỉ giữ trích dẫn ESG.
  4. Sửa `06_layer1.py` / `08_selector.py` để thêm dữ kiện; kiểm ngân sách token ≤ 960.
  5. Viết lại lời giải thích của các mẫu có fact sheet đổi (như B1, nhưng nhiều mẫu hơn).
- **Cần:** zafkiel cho bước LLM.

### [x] B4. Dùng cờ `limit_lock_t` khi tính lãi/lỗ long-short (xong 21/10)
- **Vì sao:** 4% mẫu đóng cửa ở trần/sàn ngày t; giá đó không mua/bán được.
- **Đã làm:**
  - Long-short chỉ có trong `Training_model/finstar_train/metrics.py` (hàm `daily`). `metrics.py` của gói không tính long-short.
  - `data.py` đọc thêm cột `limit_lock_t`; `frame()` mang cột đó theo; `daily()` bỏ mã khoá trần/sàn khỏi top/bottom quintile. IC vẫn tính trên mọi mã.
  - Câu chú thích trong `report.py` sửa theo.
  - Thêm test `test_long_short_skips_limit_locked_rows`. **24/24 test qua.**

### [ ] B5. Fit k và scaler token theo từng fold
- **Vì sao:** hiện fit trên cả train 2020–2024, nên fold 2023/2024 hơi được nhìn trước. Val/test không bị ảnh hưởng.
- **Cách làm:** fold Y chỉ fit trên dữ liệu trước năm Y.
- **Cần:** code tạo token của nhóm (`build_token_features.py`); máy này không có. Nhóm data làm.

### [~] B6. Train T1 đầy đủ trên v4 (chạy 21/10 tối, run `v4_run1`)
- **Kết quả dự kiến (ghi trước khi chạy):**
  - Head 1 của T1 nhiều khả năng **không vượt** LightGBM v4 trên val (MCC 0,029, AUC 0,518). Lý do: mọi run T1 v2 đều thua LightGBM, và trên v4 LightGBM chỉ học được 1–15 cây ở fold val.
  - Có thể sụp (CE đứng ở ln 3): 2/5 run v2 ở lr này đã sụp.
  - Một con số thấp **không phải tin mới**.
  - Giá trị chính của run này là head 2 trên nhãn v4 và một mốc T1 trung thực.
- **Cấu hình:** y như `v2_run1` (`--mu 1 --lr-lora 2e-4 --lr-head 1e-3 --bs 16 --accum 1 --epochs 1 --evals-per-epoch 8`) để so được v2 → v4.
- **Mốc so:** `runs/preds_t0_lgbm_v4.parquet`, `runs/preds_bvol_v4.parquet`, do `data_v4/gate_v4.py` ghi. `predict_t1.py:81` đã trỏ sang 2 file này. Đã thử bước báo cáo trên 2 mốc này: chạy được.
- **Đang chạy:** bắt đầu 21/10 17:14, pid pwsh 18704 (`t1/run_overnight.ps1`). Train khoảng 5 giờ, sau đó predict val/test và sinh 200 lời giải thích val.
  - Log: `Training_model/runs/t1/v4_run1_{overnight,train,predict}.log`.
  - Kết quả: `runs/t1/v4_run1/report_val.md`.
  - Tạm dừng chuỗi: tạo file `runs/t1/STOP`. Sụp thì hỏi advisor trước khi dừng.
- **Giữa chừng (20:42, bước 2.400/3.296):**
  - Head 1 không học: CE đứng ở 1,097 ≈ ln 3. MCC inner qua 5 lần chấm lần lượt là 0 / 0,015 / 0 / 0,002 / 0,010; IC inner −0,01 đến 0,05.
  - Head 2 học tốt: `inner_lm` lần lượt 0,424 → 0,397 → 0,375 → 0,364 → 0,353.
  - Checkpoint "best" chọn theo MCC đang là bước 824, khi head 2 còn yếu.
  - **Người dùng (20:45): train xong thì dừng, chỉ predict khi họ bảo.** Đã huỷ bước chờ predict `last` (pid 12428).
    - Đã đặt bước canh (pid 21000, `scratchpad/stop_after_train_v4.ps1`). Thấy dòng `TRAIN exit=` thì nó dừng pwsh 18704 và mọi `predict_t1.py`, rồi ghi `STOPPED_BEFORE_PREDICT` vào overnight log.
    - Khi được bảo predict: `python t1/predict_t1.py --run v4_run1/last --gen-val 200` (head 2 tốt nhất), có thể thêm `--run v4_run1` (best theo MCC).
  - Run này train trên bảng **v4** (head 2 học 73.691 mẫu, chưa có 5.631 lời giải thích viết lại của v4_1). Run sau dùng v4_1.
- **21/10 21:00, chuyển code train sang v4_1:**
  - Bảng: `Training_model/FinSTAR_data_v4/data/finstar_train_table_v4_1.parquet` (sha khớp `b6528a1f…`).
  - `finstar_train/data.py` mặc định đọc v4_1. `tests/test_data.py`: head2 = train 58.626 / val 5.303 / test 13.930.
  - Kiểm độc lập lại trên minipc: chỉ 9 cột lời giải thích / audit đổi, và chỉ ở 5.656 mẫu đổi nhãn. Tiêu đề khớp nhãn ở mọi dòng `head2_mask`, trừ 3 mẫu có 2 tiêu đề (đã bị `data.BAD_HEAD2` loại). Không mẫu nào quá 960 token, không khuôn, không trượt audit.
  - Mỗi nhãn có đúng 1 `kich_ban`. `heads.py` vẫn lấy scale 4,336721 từ manifest v4_1.
  - `metrics.py` (gói này) trỏ sang v4_1. Nhãn hai bản giống hệt, nên chấm ra cùng số.
  - **Chưa chạy pytest `test_data`:** PC1 còn khoảng 3 GB RAM vì T1 đang train. Chạy sau 22:00.
- **Cách làm:** `python t1/train_t1.py --run v4_run1` (khoảng 6 giờ/epoch), rồi `predict_t1.py`, rồi chấm bằng `metrics.py` so với LightGBM v4.
- **Cần:** PC1 (5060 Ti). Nên chờ B2. Chạy trước B1 cũng được (head 2 vẫn học trên 73,7 nghìn mẫu).
- **Lưu ý:** nhớ quy tắc cũ: run sụp phải hỏi advisor trước khi dừng.

### [ ] B7. Nạp bảng v4 vào DB `fin_cap`
- **Vì sao:** DB hiện chỉ có v3 (`finstar_gt.train_table_v3`).
- **Cách làm:** nạp bảng `finstar_gt.train_table_v4`, đọc ngược lại để so số dòng và sha.
- **Cần:** người dùng đồng ý (thao tác ghi DB).

### [x] B8. Đẩy code + tài liệu lên minipc (21/10)
- **Đã đẩy** vào `/home/nhatbang/FPT_Capstone/New_method_training/` (thư mục bạn chép lên lúc 17:02, đã có data):
  - `task_board.md`, `README.md` bản mới.
  - `code_v4/` gồm `build_labels_v4.py`, `package_v4.py`, `gate_v4.py`, `01_THAY_DOI_DU_LIEU_V4.md`. Đây là bản sao để đọc; muốn chạy thì phải đặt vào `Training_model/data_v4/`, vì đường dẫn tính từ `Training_model`.
  - Không đẩy data, không commit git: repo trên minipc đang có thay đổi chưa commit của người khác.
- **Chưa đẩy:** các file đã sửa trong `Training_model` (`finstar_train/data.py`, `heads.py`, `metrics.py`, `report.py`, `t1/train_t1.py`, `t1/predict_t1.py`, `exp_text_v2/lgbm_text.py`, `tests/`), vì minipc không có `Training_model`. Hiện chỉ có trên PC1. Muốn đồng bộ thì người dùng quyết chỗ đặt.
- (Mục cũ:) 
- **Gồm:** `Training_model/data_v4/*.py`, `finstar_train/data.py`, `heads.py`, `t1/train_t1.py`, `exp_text_v2/lgbm_text.py`, `tests/test_data.py`, `process_phases/14_...`, task board. **Không đẩy data.**
- **Cần:** người dùng xác nhận "xong" (theo quy ước).

### [ ] B9. Việc còn mở từ trước
- Kiểm riêng các dòng cuối của mã ITA (ngừng giao dịch 25/09/2024).
- **Q1:** sổ lệnh và khối ngoại của phiên t có thật sự có lúc 14:45 không? Câu này chặn việc dùng `obi5`, `szr5`, `hit_up5`, `hit_dn5`. Nhóm data trả lời.

## C. Thứ tự đề xuất

B2 (duyệt) → B6 (T1 đầy đủ, chạy được ngay) song song với B1 (zafkiel) → B7, B8 → B4 → B3, B5 (đợt sau).

## C. Hướng mới (21/10 tối): tách head 1 chuỗi thời gian / head 2 LLM, chia 4 máy

- Việc theo máy, câu hỏi chốt, data khoá v4_1: `Seperate_task/task.md`. B6 (T1 chung) là run T1 cuối theo hướng cũ.
