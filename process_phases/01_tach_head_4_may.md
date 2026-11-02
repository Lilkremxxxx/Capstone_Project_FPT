# 01 — Tách head, chia train 4 máy (data v4_1)

**Status:** done | **Started:** 2026-10-21 | **Ended:** 2026-10-28

## Goal
- Head 1 (chuỗi thời gian, so với LightGBM) và head 2 (thang LLM 0,5B → 7B) được train riêng trên 4 máy, cùng data khoá ở `ready_to_train_v4_1`.
- Chọn head 1 cuối theo AUC UP/DOWN + IC trên 3 fold, chọn cỡ LLM cho head 2.
- Đóng băng và chạy test một lần.

## Scope
- **In:**
  - nhãn v4 5 phiên;
  - biến thể `no_ob` / `ob_lag1` cho sổ lệnh và khối ngoại;
  - head 2 chỉ dùng chữ (fact sheet đã có ESG/BCTN/BCTC MD&A);
  - chấm bằng `metrics.py` + `eval_head2.py`.
- **Out:**
  - dự báo 1 ngày;
  - số ESG và số BCTC cho head 1;
  - viết lại lời giải thích để tăng độ phủ ESG;
  - train chung T1 thêm nữa.

## Tasks
T-001 … T-015 (`../task_board.md`)

## Work log
- 2026-10-21 [claude-code] Đóng gói v4 (nhãn vượt/kém trung vị cùng ngày, FLAT theo `sigma_idio60`) và chạy cổng LightGBM. MCC giảm do mất lối tắt "ít biến động → FLAT"; AUC/IC không đổi. Why: nhãn cũ đo biến động thay vì chiều.
- 2026-10-21 [nhóm] Làm GT v9: viết lại 5.656 lời giải thích → `ready_to_train_v4_1` (sha `b6528a1f…`). Why: tiêu đề cũ theo nhãn v3.
- 2026-10-21 [claude-code] Kiểm độc lập v4_1: chỉ 9 cột lời giải thích đổi, chỉ ở mẫu đổi nhãn. Chuyển code train sang v4_1. Why: khớp data hiện tại.
- 2026-10-21 [claude-code] T1 `v4_run1` train xong lúc 22:08. Head 1 vẫn không học (CE ≈ ln 3), head 2 có `inner_lm` 0,341. Dừng trước khi predict theo yêu cầu người dùng. Why: chứng cứ để tách head.
- 2026-10-21 [claude-code] Tạo `Seperate_task/` (data hardlink + `task.md` cho 3 máy) và đồng bộ code `Training_model` + bộ kiểm C1–C7 lên minipc. Why: 4 máy cùng lấy một bản.
- 2026-10-21 [claude-code] Viết `h2/train_h2.py` (chỉ dùng chữ, chạy được cả khi không có Unsloth, sinh theo lô) + `tests/test_h2.py`. Why: thang model trên mọi máy.
- 2026-10-21 [claude-code] Viết `data_v4/lag_ob_v4.py` → `token_features_v3_oblag1`: 8 cột lấy số của phiên t−1, 55 dòng không có phiên trước. Why: sổ lệnh / khối ngoại lúc 14:45 chưa công bố (phương án a).
- 2026-10-21 [claude-code] Cài bang-skill, dựng `Project_proposal.md`, `task_board.md`, `Process_phases/`, khối quy tắc trong `CLAUDE.md` + `AGENTS.md`. Why: người dùng yêu cầu.
- 2026-10-22 [claude-code] `pytest tests` 26/26 qua trên v4_1. Bắt đầu T-005 qua đêm: chạy thử 3B, rồi bậc 3 `h2/q3b`. T-007 (predict) vẫn chờ. Why: người dùng bảo "bắt đầu chạy đi".
- 2026-10-22 [claude-code] Chạy thử 3B qua: `inner_lm` 0,61 sau 30 bước, VRAM 8,3 GB, tiêu đề 8/8, 4 s/mẫu.
  - `q3b` chết lúc 02:43 (bước khoảng 640), vì Unsloth đo sai VRAM còn trống. Sửa bằng `UNSLOTH_CE_LOSS_TARGET_GB=2` trong `h2/run_h2.ps1`, rồi chạy lại từ đầu lúc 02:46.
  - Bản chết được **chép** sang `runs/t1/h2/q3b_crash1/`, không xoá gì. Why: run 3B tự dừng giữa chừng.
- 2026-10-22 [claude-code] `h2/q3b` xong lúc 07:42.
  - `inner_lm` tốt nhất 0,3462.
  - 200 mẫu val: C1–C7 đạt 99,5%, C3 100%, tiêu đề 100%, ROUGE-L 0,426, 4,5 s/mẫu.
  - Cao hơn các run T1 cũ (92,5–96,5%), nhưng mẫu và nhãn không hoàn toàn giống. So công bằng phải chờ đủ thang model.
  - Why: bậc 3 của T-005.
- 2026-10-22 [claude-code] Người dùng: tập trung vào head 1, thử các model chuỗi thời gian thay LightGBM. PC1 nhận T-001 và T-002.
  - Code mới:
    - `head1/neural_v4.py`: encoder của nhóm, fold và cách chấm giống `gate_v4`, dừng sớm theo AUC trên inner.
    - `head1/lgbm_v4.py`: LightGBM so cặp, cùng đầu vào.
    - `head1/compare_v4.py`: ΔAUC kèm khoảng tin cậy bootstrap khối 5 phiên.
  - LightGBM bản `all` tái lập đúng mốc 0,578 / 0,522 / 0,518.
  - LightGBM bỏ esg/bctc: `no_ob` 0,581 / 0,515 / 0,497, `ob_lag1` 0,579 / 0,523 / 0,500.
- 2026-10-22 [claude-code] Lưới neural xong: 324 run, khoảng 1 giờ. `runs/head1/compare.md`.
  - Model neural tốt nhất trên `ob_lag1` (GRU, LSTM, `groups_only`) có AUC TB 3 fold khoảng 0,537, so với LightGBM 0,534: **hoà**.
  - So cặp với LightGBM:
    - neural không thắng có ý nghĩa ở 2023/2024, và thua có ý nghĩa ở 2023 trong 7/12 cấu hình `ob_lag1`;
    - ở fold val, neural cao hơn +0,04–0,05 nhưng khoảng tin cậy chứa 0.
  - Đọc chuỗi giá (LSTM/GRU) không hơn `groups_only`. `ob_lag1` hơn `no_ob` khoảng 0,02.
  - Ghép 50/50 LSTM + LightGBM: 0,586 / 0,520 / 0,538 (TB 0,548). Không fold nào thua có ý nghĩa, nhưng cũng chưa thắng có ý nghĩa.
  - **Chọn đúng luật (theo AUC trên inner)**: model được chọn là TCN `cls` `ob_lag1` (inner 0,5645), AUC chấm TB 0,510 < LightGBM 0,534. Các dòng GRU/LSTM ở trên là chọn sau khi nhìn kết quả chấm. Phép ghép 50/50 cũng chọn sau khi nhìn kết quả chấm, nên chỉ là thăm dò.
  - Có 108 phép so cặp. "Thắng" lẻ của iTransformer `cls_heavy` `ob_lag1` trên val ([+0,001; +0,093]) là 1/36, đúng mức tình cờ.
  - `best_epoch` trung vị 4 (LSTM/GRU 3). Chưa thử lr khác.
  - Số dòng fold: F2023 31.128 / 3.648 / 11.712; F2024 41.928 / 4.800 / 11.686; Fval 52.728 / 5.926 / 5.358.
  - Why: người dùng hỏi "dùng LSTM thay LightGBM được không".
- 2026-10-26 [claude-code] `/init`: thêm vào `CLAUDE.md` (sau khối bang-skill, không sửa quy tắc) phần lệnh chạy, kiến trúc `Training_model` và luật chống rò dữ liệu. `AGENTS.md` giữ nguyên nên giờ khác `CLAUDE.md`. Why: người dùng yêu cầu.
- 2026-10-26 [claude-code] Xoá `AGENTS.md` và `GEMINI.md` ở thư mục gốc (người dùng xác nhận "Xoá cả hai"). Từ nay chỉ dùng `CLAUDE.md`. `GEMINI.md` bị xoá mà chưa đọc.
- 2026-10-26 [claude-code] Đọc `AI_AGENT_TUTOR.md` + quét dung lượng toàn thư mục (khoảng 46 GB), gợi ý dọn, chưa xoá gì.
  - A (an toàn, khoảng 1,5 GB): file `25`, 2 thư mục `unsloth_compiled_cache`, `__pycache__`/`.pytest_cache`, checkpoint chạy thử `runs/t1/smoke*`, `v4_smoke500`, `diag_init_lowlr`, `h2/smoke_3b`, `h2/q3b_crash1` (giữ log).
  - B (bản cũ, khoảng 5,8 GB): `FinSTAR_data_v2_2026-10-19`, `FinSTAR_train_data_v1`, `ground_truth_verify/Data_GroundTruth` + `_V2`, `_backup`, `BCTC_minipc`, checkpoint T1 cũ, `ready_to_train_v4.parquet`, bản trùng `slide-design-skill` trong `Herdr_Orches/.agents`, `AI_AGENT_TUTOR.md`.
  - C (giữ): `Capstone/Huong3/.cache` (HF_HOME đang dùng), `BCTC_Crawler/.git/lfs` 8,4 GB (4.597 thay đổi chưa commit), `BCTC_Done`, `Capstone_Project_FPT/data/raw/pdf` (420 PDF 2016–2026, khác bộ 1.215 PDF của BCTC_Done), `FinSTAR_data_v3_2026-10-21` (đầu vào `build_labels_v4`), `exp_text_v2`, `Data_GroundTruth_v7_bang` (bộ chấm C1–C7), `GT_FINAL`.
- 2026-10-26 [claude-code] Xoá nhóm A (người dùng: "ok xóa nhóm A đi"): `25`, 2 thư mục `unsloth_compiled_cache`, 42 `__pycache__`/`.pytest_cache`, `runs/t1/{smoke, smoke2, smoke3, smoke_a5, smoke_ablate, smoke_fold, smoke_v2, v4_smoke500, diag_init_lowlr}`, `h2/smoke_3b`, `h2/q3b_crash1/lora` (giữ log + json). `runs/` 3,4 → 2,0 GB. Các file `runs/t1/*.log` của run chạy thử vẫn giữ. `Capstone_Project_FPT/.pytest_cache` không xoá được (Permission denied), để nguyên.
- 2026-10-26 [claude-code] T-022: nạp tài liệu vào Knowledge_OS (minipc), project `capstone-project`, bằng web upload (`/tmp/kos_upload.py` trên minipc), tên file = đường dẫn đổi `/` thành `--`.
  - minipc `~/FPT_Capstone`: 389/389 file .md `ready` (bỏ 46.768 file OCR BCTN thô); 1 file có 2 ký tự backspace nên upload bản sao đã lọc. Thêm 12 note `_TOMTAT--<nhóm>.md`.
  - PC1 thư mục gốc: 470/470 file `ready`, tiền tố `PC1--` (bỏ 2.673 file OCR BCTC và file skill của agent; giữ cả bản cũ `_backup`, GT V1/V2/v7, `runs`). Thêm 8 note `PC1--_TOMTAT--<nhóm>.md`, mỗi note có bảng "Thử nghiệm và kết quả" (tổng khoảng 320 dòng) để viết báo cáo.
  - Kiểm qua MCP `search_knowledge` ra đúng file và note. Không dùng sync API vì nó từ chối khi hàng chờ GPU đủ 100 việc. Why: người dùng muốn lưu mọi thử nghiệm, kể cả bản cũ, để viết báo cáo.
- 2026-10-26 [claude-code] T-026: bật worker GPU Knowledge_OS trên PC1 (`D:\Learning\Agent4me`). Sửa 2 chỗ khi chạy, không sửa `.env`: Ollama đọc `D:\ollama\models` không thấy qwen3.5 nên chạy Ollama riêng cổng 11435 với `OLLAMA_MODELS` = thư mục C:; `.env` ghi `qwen2.5:7b` (chưa cài) nên ép `LLM_MODEL=qwen3.5:9b`. Lần đầu bị timeout embedding 30 s (nạp model lần đầu), 1 job mất 1 lượt thử. Job đầu xong 222 s (74 chunk; tóm tắt + 10 entity + 6 relation + vector 1024 chiều), lưu ở trạng thái unverified. Chạy nền bằng `scratchpad/run_kos_worker.ps1`, log `%TEMP%\kos_worker.log`. Why: người dùng yêu cầu chạy worker.
- 2026-10-26 [claude-code] T-026 tăng tốc (người dùng: "bật 2 luồng ollama và tăng attention"). Đo trên cùng tài liệu: thinking bật 68,9 s / 4.442 token, tắt 32,7 s / 2.106 token, JSON vẫn đúng. qwen3.5 không cho chạy song song trong 1 Ollama ("architecture does not currently support parallel requests"), nên chạy 2 worker (`win-rtx5060ti-01/02`) dùng chung 1 Ollama + flash attention + KV q8_0. Sửa `D:\Learning\Agent4me` (chưa commit): `ollama_service.py` thêm `think: False`; `job_executor.py` lọc kết quả LLM theo luật server (bỏ quan hệ có đầu không nằm trong entities, cắt độ dài) vì lần chạy đầu 10/13 job bị 422. Sau sửa: 11/11 job xong trong 4 phút, 0 lỗi. 11 job `failed` cũ cần retry tay khi hàng chờ dưới 100.
- 2026-10-26 [claude-code] T-014: minipc là kho chung, chỉ dọn ở PC. So md5 PC ↔ minipc.
  - Đã có y hệt trên minipc (xoá ở PC được): `FinSTAR_data_v2`, `FinSTAR_data_v3`, `FinSTAR_train_data_v1` (zip, CRC khớp), `New_method_training/ready_to_train_v4{,_1}.parquet`, `Data_GroundTruth_V2` + `Data_GroundTruth` (trừ `l2_full` 31 MB và vài file code).
  - Minipc chưa có → đang chép bằng tar qua ssh vào `~/FPT_Capstone/pc1_upload_20261026/` (giữ đường dẫn, không ghi đè): `BCTC_Done`, PDF + `crawler_Data` của `Capstone_Project_FPT`, `Training_model/runs`, `Data_GroundTruth_v7_bang/data`, `_backup`, `GT_FINAL`, `phrase_emb.npz`, phần thiếu của 2 thư mục GT. Chưa xoá gì ở PC; xoá sau khi kiểm md5 và người dùng xác nhận.
  - Chép xong 14:00 (17 GB, khoảng 3 phút). Kiểm md5: 18.533/18.533 file khớp, không thiếu file nào. Vẫn chưa xoá ở PC.
  - Người dùng: "ok xoa" → xoá ở PC cả 3 nhóm: `FinSTAR_data_v2/v3`, `FinSTAR_train_data_v1`, `ready_to_train_v4{,_1}.parquet`, `Data_GroundTruth` + `_V2`, `_backup`, `GT_FINAL`, `Data_GroundTruth_v7_bang/data` (giữ `scripts/`), `phrase_emb.npz`, 10 checkpoint T1 cũ, `BCTC_Crawler/BCTC_Done`, `Capstone_Project_FPT/data/raw/pdf` + `crawler_Data`. Ổ D: còn trống 124 GB. Sau khi xoá: `pytest tests` 26/26 qua, `t1/eval_head2.py` vẫn import được. Lấy lại: `~/FPT_Capstone/pc1_upload_20261026/` (nhóm 2–3) và `~/FPT_Capstone/` (nhóm 1) trên minipc.
- 2026-10-26 [claude-code] Research "dữ liệu nào tăng metric head 1" → `research/2026-10-26_data_tang_metric_head1.md`. Đã kiểm lại kết quả của agent: nguồn ThongKeDL đã có trong `obi5`/`szr5`. Cả nhóm sổ lệnh + khối ngoại chỉ thêm +0,003 đến +0,007 AUC (§10, compare.md). Đề xuất: crawl tự doanh + thoả thuận (CafeF), tự thu dữ liệu trong phiên từ nay; giữ 3 lớp, thêm cờ độ chắc / từ chối. Chưa chạy gì. Why: người dùng hỏi hướng dữ liệu thay vì kiến trúc.
- 2026-10-26 [claude-code] T-023/T-025/T-015 (3 agent) → `New_method_training/26_10_2026_Data_method/`.
  - CafeF 48 mã 2020→nay: tự doanh từ 11/2022, thoả thuận, thống kê đặt lệnh, room. 74 phút, 0 lỗi, close khớp bảng train 99,8%.
  - Lịch cơ cấu VN30 / ETF: 2.102 dòng; HOSE chính thức từ 11/2021; FTSE / MarketVector chưa xác minh.
  - Nến 1 phút DNSE: cổ phiếu từ 27/07/2026; VNDirect, TCBS, SSI chặn.
  - Kéo `ready_to_train_v4_4` từ minipc (sha khớp), `merge_ext.py` ghép 15 cột `ext_*`, lùi 1 phiên bằng as-of nghiêm ngặt (có assert).
  - Đã sửa 2 cột: tự doanh chia cho khớp + thoả thuận; chênh giá thoả thuận chỉ tính khi ≥ 1 tỷ.

  Chưa train. Lịch chụp 14:46 chờ người dùng đồng ý. Why: người dùng yêu cầu crawl theo ưu tiên và ghép vào v4_4.
- 2026-10-26 [claude-code] T-015: đặt cron trên minipc `46 14 * * 1-5` → `Seperate_task/26_10_2026_Data_method/intraday/run_snapshot.sh` (venv `finstar`). Chạy thử 18:12 OK: 49 mã, `dnse_4.parquet`. Sửa `backfill_dnse.py` để tự tìm `Stock_universe.json` ở thư mục cha, vì minipc sâu hơn PC1 một cấp. Why: người dùng chọn minipc vì máy chạy 24/7.
- 2026-10-26 [claude-code] Thang head 2, chấm cùng `t1/eval_head2.py` (200 mẫu val, C1–C7). Mỗi bản chấm trên đúng bảng nó train: 1,5B trên v4_4, 3B / 7B trên v4_1. Nếu chấm 1,5B trên v4_1 thì lệch fact sheet, nên cả lời giải thích chuẩn cũng chỉ đạt 92,5%.

  | Bậc | Bước | `inner_lm` | Đạt C1–C7 | ROUGE-L | bge-m3 cosine |
  |---|---|---|---|---|---|
  | 1,5B (ck800) | 800 / 1.875 | 0,380 | 98,5% | 0,419 | 0,888 |
  | 3B | 1.875 | 0,346 | 99,5% | 0,426 | 0,892 |
  | 7B (4-bit) | 1.875 | 0,333 | 98,0% | 0,426 | 0,889 |

  LoRA 1,5B ck800 chép từ minipc `~/archive_laptop_2026-10-24/.../q15b_ck800/lora/` về PC1 `Training_model/runs/t1/h2/q15b_ck800/lora/`, sha khớp (`adapter_model.safetensors` 88879593…). Model local (LLM, Ollama) chạy trên PC1, không chạy trên minipc.

  Còn thiếu 0,5B (T-003). File ở `Training_model/runs/t1/h2/{q15b_ck800,q7b}/head2_val.md`. Why: việc 2 trong danh sách ưu tiên.
- 2026-10-26 [claude-code] Người dùng chọn: (1) idea "nhiều LightGBM + Transformer kết hợp cho head 1" làm theo phương án A (T-030), vì nó trùng §44 bậc 3, bước đã không qua điều kiện đặt trước; (2) head 2 của `team.json` dùng q15b ck800, ghi PROTOCOL §8; (3) cho phép ghi sha256 vào PROTOCOL §8 sau khi b2 kiểm khớp (T-027).
- 2026-10-26 [claude-code] T-027 b2 (pipeline cho phiên mới), phần head 1 → `New_method_training/Seperate_task/b2/`.
  - `build_live_features.py` chạy trên minipc, dựng 62 cột từ `finstar.*` + `news.*` bằng scaler đóng băng. So với token train 01/08–16/09: 61/62 cột khớp (sai lệch ≤ 2,4e-7). Riêng `news_n_articles_5s` lệch 0,5% dòng (DB thiếu vài bài so với snapshot). Cột lịch khớp toàn bộ lịch sử.
  - 14 cột (`tab_*`, `mt_*`) không có nguồn cho phiên mới → `MHQc_live` (65 cột), luật ghi trước "không kém hơn quá 0,005": TB −0,0017, ĐẠT (`eval_mhqc/RESULTS.md`).
  - Train cuối `models/MHQc_live` (manifest sha `8b4aa713…`).
  - T-028 hiệu chỉnh xác suất (`calibrate.py`, fit F2023 + F2024, chấm Fval): log-loss 1,0815 so với 1,0870 của mốc tỷ lệ lớp. Đúng 41,1% so với 37,9%. Giữ 10% dòng tự tin nhất: đúng 47,0%. Nhãn = lớp có xác suất cao nhất, nên chỉ ra UP / FLAT.
  - `team.json` 22, 23, 26/10 đã sinh trên PC1 (`b2/team_predictions/`), **chưa** đưa vào live benchmark.
  - `fown` / `fown_chg20` thiếu ở 16, 23, 26/10 trong DB → NaN. Tin 26/09–21/10 không có trong DB → `news_n_articles_5s` đếm thiếu cho 22–23/10.
  
  Chờ người dùng duyệt: đổi sang MHQc_live, `seal_backfill.py`, nơi chạy hằng ngày. Head 2 cho phiên mới (dựng prompt / fact sheet) chưa làm.
- 2026-10-26 [claude-code] Người dùng duyệt cả 3 việc trên.
  - PROTOCOL §8 (minipc `lb_runner`) ghi sha MHQc_live / calib / LoRA ck800, lý do đổi, các chỗ dữ liệu thiếu. Commit `b724a1d` kèm code `team/` và `seal_backfill.py`.
  - Chạy bù `team.json` 22 và 23/10 (dòng ledger mới, hash cũ kiểm lại khớp; `e0961a3`, `cd35999`).
  - `team.json` 26/10 đặt sẵn để `seal.py` niêm phong lúc 07:30.
  - Lịch PC1 `FinSTAR_TeamDaily` 21:00 T2–T6 (`b2/run_daily.ps1`; chạy thử 26/10 ra đúng sha cũ).
  - Why: việc 1 trong danh sách ưu tiên; live benchmark là cách chấm sạch duy nhất còn lại cho head 1.
- 2026-10-26 [claude-code] T-029 ablation head 1 (`New_method_training/Seperate_task/ablation/`, luật ghi trước).
  - **Rò rỉ:** cùng model và cột, chấm đúng AUC 0,546 / đúng 36%; chia ngẫu nhiên 0,877 / 59%; thêm lợi suất t+1 0,745; bỏ purge 0,540.
  - **Bỏ từng nhóm khỏi MHQc (chênh AUC TB):** PRICE −0,027, FLOW −0,012, MACRO −0,005, CAL −0,004, NEWS −0,001, SECTOR +0,000 (giúp 2023–2024, hại 2025).
  - Không đổi model. Why: việc 4, đủ bảng ablation cho luận văn.
- 2026-10-26 [claude-code] T-030 phương án A, bước A0: LoRA q15b_ck800 + 2 dòng thêm (xác suất MHQc_live, ý kiến 5 nguồn) vào fact sheet, 200 mẫu val.
  - Không đạt luật ghi trước: C1–C7 98,0% → 89,0%; C7 trên mẫu ngược kịch bản 94% → 37%; nhắc mô hình 40,5%; không đổi giọng theo độ chắc.
  - Head 2 giữ fact sheet gốc. Đã thêm `--fact-extra` vào `h2/train_h2.py`; `t1/eval_head2.py` chấm theo fact sheet đã đưa vào model. Why: việc 5.
- 2026-10-26 [claude-code] T-027, fact sheet head 2 cho phiên mới (agent, minipc, chỉ CPU) → `Seperate_task/b2/h2_facts/`.
  - Cách làm: nối snapshot 21/10 với dữ liệu DB đến t (tin lọc như V2.3, cắt 14:15); khung dữ liệu cũ + 47 mã × mọi phiên 17/09 → t; chạy lại đúng chuỗi module v7 / v11 / v12.
  - Nghiệm thu trên 79.676 dòng cũ: `fact_sheet_vi` và `l2_input_json` khớp 100%; `sal_pct` giữ nguyên.
  - Dựng lại 22, 23/10 chỉ với dữ liệu đến ngày đó ra y hệt, nên không dùng dữ liệu tương lai.
  - Hằng ngày: `./build_day.sh <t>`, khoảng 7 phút.
  - Dữ liệu cũ / thiếu: BCTC giữ bản cuối của v5; sự kiện rủi ro HOSE đến 02/10; ESG v32.
- 2026-10-26 [claude-code] T-009 xong (agent, chỉ đọc; tải lại 19 PDF, sha khớp registry) → `Seperate_task/checks/T009_esg_citations.md`.
  - Dòng ESG quản trị trong fact sheet sai 25/66 ý (38%). Nặng nhất: số thành viên HĐQT, tỷ lệ độc lập, tỷ lệ nữ, tỷ lệ tham dự họp. Lý do: đếm sai thời điểm, và tự tính tỷ lệ tham dự.
  - Trích dẫn nguyên văn, cờ GRI/SDGs đúng. Mốc thời gian đúng.
  - Head 2 dựa vào fact sheet, nên đây là sai ở nguồn dữ kiện; C3 không bắt được loại lỗi này.
  - Chưa sửa dữ liệu. Ghi là hạn chế và câu hỏi mở. Why: việc 6.
- 2026-10-26 [claude-code] T-013 xong (chạy trên minipc).
  - Tách 45.933 con số BCTC trong fact sheet v4_4 (LNST, doanh thu thuần, tổng thu nhập hoạt động, LCTT kinh doanh), đối chiếu Vietcap API cùng mã / quý.
  - Khớp ±2% ở 98,1–100%; 0 số lệch ≥ 30 lần → lỗi đơn vị OCR `*_ty_vnd` **không** lọt vào fact sheet (fact sheet dùng số API).
  - Chưa kiểm số trong đoạn trích MD&A. Why: việc 6.
- 2026-10-26 [claude-code] `ready_to_train_v4.parquet` / `v4_1.parquet` trên PC1 bị agent xoá lúc 14:52. Người dùng xác nhận không ảnh hưởng nhiều. Bản trên minipc vẫn còn đủ (v4 → v4_4).

## Decisions
| Decision | Why | Alternatives rejected |
|----------|-----|-----------------------|
| Nhãn chính v4, 5 phiên | Nhóm duyệt; 1 ngày không làm data nhỏ đi, phải viết lại 79 nghìn lời giải thích, T+2 nên khó giao dịch | Dự báo 1 ngày; nhãn ±1% cũ |
| Tách head 1 / head 2, nối qua file preds | T1 chung: head 1 sụp 2/5 run, không học trên v4; head 2 học tốt | Tiếp tục train chung T1 |
| Head 2 = thang Qwen2.5 0,5B / 1,5B / 3B / 7B, cùng 30.000 mẫu, cùng 200 mẫu val | Người dùng muốn thử SLM → LLM; so sánh công bằng | Mỗi máy một cấu hình khác nhau |
| Head 2 chỉ dùng chữ | `v2_abl_num`: bỏ số thì `inner_lm` vẫn ngang | Giữ soft token số |
| ESG/BCTN giữ như v4_1 | Đã có trong 43% fact sheet (55% khi có báo cáo hiệu lực) | Viết lại khoảng 28 nghìn mẫu để tăng độ phủ |
| Sổ lệnh / khối ngoại: `no_ob` hoặc `ob_lag1` | Số cuối ngày, lúc 14:45 chưa công bố; không có ảnh chụp lịch sử | Dùng số cùng ngày |
| Head 2 trên test: 1.000 mẫu ngẫu nhiên | Sinh hiện mất khoảng 10 giây/mẫu | Toàn bộ 13.930 mẫu |
| k nhãn cố định, scaler theo fold | k theo fold làm nhãn và lời giải thích khác nhau giữa các fold | Fit k theo fold |

## Outputs
- `New_method_training/ready_to_train_v4_1.parquet` (+ manifest).
- `New_method_training/Seperate_task/{task.md,data/,results/}`, trên cả PC1 và minipc.
- `Training_model/h2/train_h2.py`, `Training_model/data_v4/lag_ob_v4.py`, `tests/test_h2.py`.
- `runs/t1/v4_run1/` (checkpoint T1 cuối).
- `New_method_training/26_10_2026_Data_method/` (26/10): dữ liệu head 1 mới + bảng ghép. Chi tiết ở mục dưới.

### Dữ liệu head 1 mới (26/10/2026): crawl gì, như nào

**Vì sao.** Research (`research/2026-10-26_data_tang_metric_head1.md`): đổi model không tăng metric, nên cần thêm thông tin **riêng theo từng mã**, dễ lấy, có trước 14:45. Số chung cả thị trường (lãi suất, S&P, VN30F…) bị trừ hết khi tính nhãn vượt trung vị. Thống kê đặt lệnh của CafeF đã có sẵn trong `obi5` / `szr5`.

| Nguồn | Lấy gì | Cách lấy | Kết quả |
|---|---|---|---|
| CafeF `GDTuDoanh.ashx` | Tự doanh CTCK theo mã/ngày: KL, giá trị mua / bán / ròng | AJAX nội bộ CafeF, mỗi lần 1 năm (server tự cắt về ≈1 năm), PageSize lớn | 41.467 dòng, 48 mã, **từ 01/11/2022** (CafeF không có trước đó; HOSE công bố từ 17/5/2022) |
| CafeF `PriceHistory.ashx` | Giá chưa điều chỉnh / đã điều chỉnh, KL + GT khớp lệnh, **KL + GT thoả thuận** | như trên, PageSize tối đa 30 → khoảng 9 trang / năm | 80.698 dòng, 2020-01-02 → 2026-10-23 |
| CafeF `ThongKeDL.ashx` | Số lệnh mua / bán, KL đặt mua / bán, cỡ lệnh TB | như trên | 80.915 dòng; khoảng 2% ngày trả toàn 0 → NaN |
| CafeF `GDKhoiNgoai.ashx` | Khối ngoại mua / bán, **room còn lại**, % sở hữu | như trên | 64.785 dòng; 2020–2021 thiếu và trùng nhiều (gộp 3.564 cặp) |
| HOSE `api.hsx.vn` + FTSE / MarketVector / báo | Lịch cơ cấu VN30, VNDiamond, VNFin, FTSE Vietnam (30), MarketVector, VN100, VNX50: ngày công bố, ngày hiệu lực, mã vào / ra, ước tính dòng ETF | 3 agent tìm web; HOSE: so 2 danh sách PDF liên tiếp | 2.102 dòng; chính thức HOSE từ 11/2021; FTSE / MarketVector chưa xác minh |
| DNSE `services.entrade.com.vn/chart-api` | Nến 1 phút 47 mã + VNINDEX / VN30 | Gọi 1 lần lấy hết; VNDirect, TCBS, SSI, VPS, Vietcap, KBS đều chặn | 647 nghìn dòng; cổ phiếu chỉ **từ 27/07/2026** (cửa sổ trượt khoảng 3 tháng) |

**Cách crawl CafeF:** `cafef/crawl_cafef.py`
- 4 tiến trình (1 tiến trình mỗi endpoint), nghỉ 1 giây giữa 2 request, có retry và backoff.
- Cache từng file thô `raw/<endpoint>/<mã>_<từ>_<đến>.json`, nên chạy lại tiếp được từ chỗ dừng.
- Ngày gửi đi dạng MM/dd/yyyy; có kiểm khoảng ngày trả về.
- 336/336 file mỗi endpoint, 0 lỗi, 74 phút.
- Sau đó `build_tables.py` → 4 parquet (đơn vị VND, số cổ phiếu, `available_at`), rồi `check_tables.py`.

**Kiểm với bảng train:**
- close khớp 99,8%;
- KL khớp lệnh trong ±1%: 99,7%;
- GT khớp trong ±0,5%: 99,4%.

Lệch dồn vào 19–20/01/2022 và 06/03/2024 ở cả 48 mã (chưa rõ lý do).

**Ghép vào v4_4:** `merge_ext.py`
- Kéo `ready_to_train_v4_4` từ minipc, sha khớp.
- Thêm 15 cột `ext_*` theo `sample_id` → `merged/ready_to_train_v4_4_ext.parquet` (sha `4baed21a…`). 127 cột gốc giữ nguyên từng ô.
- Luật thời điểm:
  - số cuối ngày = phiên CafeF gần nhất **< t** (as-of nghiêm ngặt, có assert), cũ tối đa 15 ngày;
  - sự kiện chỉ số chỉ khi `first_usable_date ≤ t`, bỏ 47 dòng nguồn dự báo (dự báo chỉ thành add / delete khi đúng → biết trước).
- Làm sạch: đặt NaN cho tự doanh ròng > tổng GT (khoảng 20 dòng) và chênh giá thoả thuận > ±15% (88 dòng); thoả thuận < 1 tỷ không tính chênh giá (CafeF làm tròn tới 10 triệu).
- Kiểm độ lùi: `obi5` tự tính lại khớp `obi5` (`ob_lag1`) của nhóm, Spearman 0,99 (lệch 1 phiên thì chỉ còn 0,89).
- Nến 1 phút **không ghép**: chỉ có từ 27/07/2026, nằm trong test và sau đó.

**Thử với model tốt nhất (26/10, `26_10_2026_Data_method/eval_mhqc/`):**
- Luật chốt trước: `RESULTS.md`.
- MHQc chạy lại trên PC1: 0,5642 / 0,5446 / 0,5749, khớp laptop.
- MHQc + 15 `ext_*`: 0,5464 / 0,5380 / 0,5736. Chênh ghép cặp −0,018 [−0,029; −0,009] / −0,007 / −0,001; TB −0,0085, 0/3 fold → **không đạt**.
- Cột mới thêm nhiễu (model chỉ 30–40 cây; tự doanh rỗng ở phần fit F2023). Giữ MHQc. Dữ liệu mới chuyển sang làm dữ kiện cho head 2.

## Issues & risks
- `train_h2.py` chưa chạy trên GPU lần nào; đường transformers + PEFT (laptop, 3050) chưa chạy thử.
- PC1 chỉ có 16 GB RAM: không đọc cả bảng trong lúc train GPU.
- Head 1 có thể chỉ hoà LightGBM. Kết quả trung thực vẫn là kết quả.
- Code `Training_model` không có git; bản trên minipc là bản chép tay.

## Exit criteria / Next phase
- Done when:
  - đủ preds head 1 ba fold (laptop + 3050);
  - đủ 4 bậc head 2 có `gen_val` và đã chấm;
  - đã chọn head 1 + cỡ LLM;
  - có `runs/FROZEN.md`.
- Next: 02_test_mot_lan_va_viet
- 2026-10-27 [claude-code] T-027 head 2 live: sinh 141 lời giải thích (22, 23, 26/10) bằng LoRA ck800 trên PC1, C1–C7 97,9%, bị loại 0%. Sinh theo lô làm chữ phụ thuộc mẫu cùng lô (trộn 3 phiên: chỉ 15/47 trùng) → chốt lô 8 trong từng phiên (chạy lại y hệt); lô 1 lặp lại được nhưng C3 trượt 7/141. Chưa niêm phong, chưa sửa PROTOCOL: chờ người dùng duyệt (`b2/HEAD2_LIVE.md`). Why: PROTOCOL §8 đòi ghi pipeline trước khi dùng.
- 2026-10-27 [claude-code] T-027: người dùng duyệt §8 head 2 + niêm phong bổ sung `team_h2_raw.json` (22, 23, 26/10); DB có 141 lời giải thích. Task head 1 21:00 tối 26/10 thực ra lỗi (pwsh bản Store không có trong PATH của Task Scheduler) → đổi sang đường dẫn đầy đủ, chạy thử OK. Head 2 hằng ngày: cron minipc 06:30 → ssh (khoá chỉ chạy `run_h2_cron.ps1`) → GPU PC1. Why: người dùng chọn minipc hẹn giờ, GPU PC1 sinh.
- 2026-10-27 [claude-code] T-027 lịch head 2: thử minipc ssh sang PC1 (khoá giới hạn) → ssh.exe lồng trong phiên sshd Windows treo (2 lần, cả với `-n`); người dùng chọn task PC1 `FinSTAR_TeamH2` 06:30, chạy thử `-Dry` qua Task Scheduler: mã 0, chữ 26/10 y hệt 47/47. Tạm dừng KOS 5 phút để thử (RAM còn 0,7 GB), đã bật lại. §8 `855452c`.
- 2026-10-27 [claude-code] Dọn theo yêu cầu người dùng ("tất cả chỗ này xóa hết đi"): PC1 xoá 11 thư mục thử head 2 trong `b2/` (`dry*`, `explanations_bs1/bs8/prev`, khoảng 2 MB); minipc xoá `h2_facts/data/snapshot_base` + `work_base` (khoảng 0,8 GB, chỉ dùng cho lần chạy đối chứng; `snapshot_ext`/`work_ext` mà `build_day.sh` cần vẫn giữ), khoá `~/.ssh/pc1_h2(.pub)`, dừng vòng chờ pid 3143382 (treo vì `pgrep -f build_day.sh` tự khớp chính nó).
- 2026-10-27 [claude-code] T-026 chạy lại (người dùng: "ok chạy tiếp đi") 10:28, tạm dừng 10:58–11:04 để thử head 2. Hàng chờ hết khoảng 15h05: 868/880 completed, 12 failed. Tốc độ khoảng 170 tài liệu/giờ với 2 worker. Job lỗi thứ 12 (`PC1--Final Capstone--Capstone Project FPT--README`): server cấp 0 chunk, worker tự chia đoạn (fallback) → server trả 422 vì chunk_id không do server cấp. Đã bỏ fallback trong `Agent4me/worker/job_executor.py` (6 test qua). Bật lại worker bằng code mới 15:14, retry cả 12 job qua `POST /api/v1/worker/jobs/{id}/retry` (`kos_retry.py`, chạy bằng `.venv` của Knowledge_OS).
  - Retry xong 15:19: **880/880 completed**, 0 failed. T-026 chuyển sang Done. Worker vẫn chạy rảnh; Ollama tự giải phóng VRAM khoảng 5 phút sau việc cuối.
- 2026-10-27 [claude-code] Việc nhẹ: đóng T-001, T-002, T-004, T-006 (7B đã chấm 26/10: 98,0%), T-028, T-029, T-030, T-026 (KOS xong); huỷ T-007; T-009 giữ lỗi HĐQT làm hạn chế. T-011: head 1 đã chấm test 25/10 trên laptop (§38b, AUC 0,520 [0,497; 0,544]), không chạy lại. Head 2: `Training_model/runs/FROZEN.md` (D1), `eval_head2.py --split` + `FINSTAR_OLLAMA`, D2 chấm lại A0_base y hệt; kịch bản test từ MHQc + hiệu chỉnh fit 3 fold dev (DOWN 0%, FLAT 46,7%, UP 53,3%); sinh 1.000 mẫu test bắt đầu 16:02 (`New_method_training/Seperate_task/test_h2/`).
- 2026-10-27 [claude-code] T-011 xong (D1–D3): `Training_model/runs/FROZEN.md` → test head 2 một lần (1.000 mẫu, LoRA ck800, kịch bản = MHQc test + hiệu chỉnh dev): C1–C7 97,3% (val 98,0%), C3 100%, từ chối 0%, ROUGE-L 0,428, bge-m3 0,880; C7 trên mẫu ngược kịch bản 87,1% (val 94,3%, 35 mẫu). Head 1 dùng số laptop §38b (AUC 0,520 [0,497; 0,544]). Báo cáo `Training_model/runs/report_test.md`. Lỗi kỹ thuật bge-m3 (gửi 1.000 câu một lần) đã sửa, chấm lại y hệt. Thêm T-031 (luật chặn C7, chỉ val), T-032 (luật nhãn không ra DOWN). Phase 01 còn mở: thiếu phần máy 3050 (T-003, T-010). Why: người dùng bảo chạy việc nặng khi KOS xong.
- 2026-10-27 [claude-code] Người dùng bảo force shutdown khi xong. Task 21:00 không chạy bù khi máy tắt (StartWhenAvailable=False), DB chưa có giá 27/10 lúc 16:50 → chạy `b2/finish_20261027.ps1` (16:55): mỗi 15 phút thử head 1 → head 2 phiên 27/10 → kiểm minipc có lời giải thích → `shutdown /s /f`; hạn 23:30, quá hạn vẫn tắt và ghi cần chạy bù (`seal_backfill.py`). Log `b2/finish_20261027.log`. PC1 phải bật tối 28/10 cho task 21:00.
- 2026-10-27 [claude-code] Trả lời người dùng "nhãn so với 48 mã hay so với ngành" (mô tả, chỉ train 2020–2024, không chọn model): trung vị 48 mã giải thích 37,6% biến động lợi suất 5 phiên; trong excess còn lại, phần chung với các mã cùng ngành (Stock_universe, bỏ nhóm distressed) chiếm R² 0,152 (thép 0,43, chứng khoán 0,37, hoá chất 0,33, ngân hàng 0,14, công nghệ-bán lẻ 0,07, BĐS 0,05). Nếu so với trung vị ngành: 31,3% dòng đổi chiều, 14,4% dòng = 0 (ngành 3 mã). Đề xuất giữ nhãn 48 mã; quan hệ giữa các ngành đưa vào đầu vào (đã thử §10, §41: không giúp). Why: người dùng hỏi FPT nên so với ngành công nghệ không.
- 2026-10-27 [claude-code] **Lỗi T-032 (P0):** `b2/calibrate.py` đặt tên lớp 0/1/2 là p_down/p_flat/p_up, nhưng lớp = `label_direction + 1` = FLAT/DOWN/UP. Kiểm Fval: cột 1 ở điểm thấp 0,421 ≈ DOWN thật 0,429. → "FLAT" trong `team.json` 22, 23, 26/10 thực ra là DOWN, head 2 live viết theo kịch bản ĐI NGANG; test head 2 lần 1 + A0_base cùng đổi chỗ (dòng "DOWN 0%" ở trên là sai, đúng là không bao giờ ra FLAT). Đã đính chính FROZEN.md, report_test.md, Project_proposal; dừng `finish_20261027.ps1` lúc 17:20 (27/10 chưa gửi gì). Chờ người dùng duyệt sửa + §8.
- 2026-10-27 [claude-code] T-032 sửa (người dùng duyệt 4 đề xuất): `calibrate.py` CLASSES = p_flat/p_down/p_up + `check()` (điểm thấp nhất → DOWN cao nhất), `predict_live.py` cùng tự kiểm, calib.json chỉ đổi `classes` (sha `11d64508…`); `prep.py`, `prep_test.py` dùng `C.CLASSES`. Chạy lại 26/10 (không gửi): 22 FLAT→DOWN, UP và score y hệt. §8 + bảng tham khảo trên minipc (`fc0ee74`). Code laptop (bakeoff/run_xs) đúng thứ tự nên điểm MHQc và AUC test không bị ảnh hưởng. Test head 2 lần 2 (FROZEN.md "LẦN 2", A0_fix làm mốc val) chạy 17:19, nối `finish_20261027.ps1` (27/10 rồi tắt máy).
- 2026-10-27 [claude-code] T-011 lần 2 xong (17:19–18:05): test head 2 1.000 mẫu kịch bản đúng (DOWN 451 / UP 549) C1–C7 97,4%, C3 100%, từ chối 0%, ROUGE-L 0,431, bge-m3 0,881, C7 mẫu ngược 94,9% (DOWN 99,3%, UP 87,6%); val A0_fix 97,5%. Ghi FROZEN.md, report_test.md, runs/head2_test.md. `finish_20261027.ps1` chạy tiếp từ 18:05 (27/10 → tắt máy).
- 2026-10-27 [claude-code] Hướng tiếp theo 3 ảnh của phiên laptop + kiểm DB (chỉ đọc): GT v4.4 = `ready_to_train_v4_4.parquet` (GT v12) trên minipc từ 22/10, sha trùng PC1, chưa có trong DB (`finstar_gt` tới v4_1); DB không có VN30F / chỉ số châu Á / ETF ngoại. Chốt theo handoff 4.1b: T-033 sản phẩm 2 dự đoán + chữ hiển thị, T-034 model thị trường để sau. `New_method_training/Seperate_task/HUONG_TIEP_2026-10-27.md` (đã chép lên minipc).
- 2026-10-28 [claude-code] Phiên 27/10 chạy bù lúc 00:12–00:22 (PC1 khởi động lại 21:04 tối 27/10 làm `finish_20261027.ps1` dừng; task 21:00 chạy lúc 21:09 lỗi 0x800710E0 vì task đặt LogonType Interactive mà chưa đăng nhập): head 1 UP 27 / DOWN 20 (nhãn đúng sau T-032), head 2 C1–C7 97,9%, 47/47 lời giải thích, gửi minipc trước niêm phong 07:30. `run_h2_cron.ps1` chế độ thật chạy lần đầu, OK. File laptop trên minipc `Training_model_team/runs/t1/h2/q15b/`: `ckpt/lora` sha 88879593 = ck800, `lora/` (bước 702) 90e66478, `ckpt/state.pt` 148 MB; nhưng `Training_model_team/h2/train_h2.py` gửi kèm **không có** `--resume` / `ckpt_every` (giống bản PC1, thiếu `--fact-extra`).
- 2026-10-28 [claude-code] Đổi chữ hiển thị head 2 (người dùng "ok sửa đi", phương án a): `b2/gen_live_h2.py` thêm `market_wording` (tiêu đề + dòng Kết luận → MẠNH HƠN / YẾU HƠN / NGANG THỊ TRƯỜNG, thân bài giữ nguyên, chấm C1–C7 trên chữ gốc). Tự kiểm: GT 79.187 / test 1.000 / live 188: thân bài y hệt, tiêu đề đổi 100%, Kết luận đổi 82% / 98% / 99%. PROTOCOL §8 `0b4bde1`. Sinh lại 27/10 (chưa niêm phong): thân bài và head 1 y hệt, 47/47 tiêu đề mới, đã gửi minipc (sha `4d8cb5a3…`; bản trước giữ ở `team_with_expl_raw_wording.json`). 7B: đã tải `unsloth/Qwen2.5-7B-bnb-4bit`; LoRA 7B chỉ có trên PC2, chờ gửi. `train_h2_resume.py` trên minipc sha `c701a624…`, có `--resume` (chưa chạy).
- 2026-10-28 [claude-code] Phiên 27/10 đã niêm phong 07:38 (`4b58882`): `team.json` sha `4d8cb5a3…`, UP 27 / DOWN 20, 47/47 tiêu đề chữ mới. Người dùng "Chạy đi" → T-036 chạy tiếp q15b của laptop (800 → 1.875) trên PC1: chép `runs/t1/h2/q15b/` từ minipc (ckpt/lora = ck800 `88879593`, lora bước 702 `90e66478`), `h2/train_h2_resume.py` (sha `c701a624…`), launcher `h2/run_resume.ps1` (bảng v4_4 qua `FINSTAR_PARQUET`, vì `data.py` mặc định v4_1; tham số y `config.json`; `--preds` = `preds_mhqc_live_val.parquet` để so thẳng với A0_fix). Kiểm trước: LoRA bước 702 trên inner 256 ra 0,3803 = laptop → dữ liệu/token khớp. 7B (T-035) vẫn chờ LoRA từ PC2 (minipc chưa có).
- 2026-10-28 [claude-code] T-036 xong (10:20, 1h36 trên PC1, 3,3 mẫu/s): q15b chạy tiếp 800 → 1.875 liền mạch (bước 825 lm 0,366; laptop bước 800 0,3715). Inner 0,3686 → 0,3605 → 0,3546 → 0,3517 → **0,3505** (bước 1.872, `lora/` sha `0b257e72…`). Val 200 cùng mẫu + kịch bản A0_fix: C1–C7 99,5% (ck800 97,5%), C7 mẫu ngược UP 35/35 (ck800 91,4%), từ chối 0%, ROUGE-L 0,450, bge-m3 0,896 (Ollama bật tạm ở 11435 rồi tắt). Ghép cặp 5 thắng / 1 thua, p = 0,22. Không dùng test; LoRA live vẫn ck800.
- 2026-10-28 [claude-code] T-036 chấm live (người dùng "Ok làm bước tiếp theo đi"): `b2/eval_live_lora.py` dùng lại `gen_live_h2.main`, chỉ trỏ RUN / LORA_SHA sang run khác, kịch bản = nhãn đã sửa T-032 (`team_label_fix_20261027.csv`), ghi `b2/eval_live/<run>/` (không đụng file live). Kiểm: ck800 chạy lại 27/10 ra y hệt `explanations/2026-10-27.parquet`. 188 mẫu 22–27/10: ck800 97,3% (183), bản chạy hết 98,9% (186); C7 mẫu ngược UP 41/44 → 44/44; ghép cặp 4 thắng / 1 thua. Gộp với val: 9 thắng / 2 thua, C7 ngược UP 73/79 → 79/79. LoRA live vẫn ck800, chờ người dùng quyết §8.
- 2026-10-28 [claude-code] Người dùng chốt chỉ giữ "mã so với thị trường". Kiểm: MHQc 5 kỳ hạn (1–5 phiên) đều là nhãn tương đối (lợi suất mã trừ trung vị 48 mã cùng ngày, `run_mh_ext.labels`; h=5 = `label_direction`), không có đích xu hướng thị trường → không train lại head 1, không đổi data v4_4. GT: `kich_ban` 3 câu đều so với thị trường; VN-Index có trong 43,5% lời giải thích nhưng chỉ làm mốc so sánh / bối cảnh quá khứ (0 câu dự báo VN-Index trong 1.536 câu mẫu) → không làm lại GT. T-033 phần "giá của chính mã" bỏ, T-034 cancelled.
- **Đóng phase 01 (2026-10-28, claude-code):**
  - Đã đạt: chọn head 1 (MHQc, test 0,520 [0,497; 0,544]) và cỡ LLM head 2 (1.5B; 3B / 7B đã chấm), có `runs/FROZEN.md`, test chạy một lần cho cả hai head.
  - Chưa đạt: phần máy 3050 (T-003 bậc 0,5B, T-010 bảng xếp hạng). Đóng vẫn hợp lý vì test đã dùng hết: thêm bậc thang không còn đổi được model đã chọn. Hai task này chuyển sang phase 02 dưới dạng tuỳ chọn, không huỷ.
  - Tổng hợp model cuối: `../BAO_CAO_CHINH.md`. Tiếp theo: `02_test_mot_lan_va_viet.md`.
