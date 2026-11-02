# Project Proposal — FinSTAR (FPT Capstone, AI, kỳ 9)

_Last updated: 2026-10-31 by claude-code_

## Overview
- **Topic:** dự báo cổ phiếu đa nguồn (giá, BCTC, BCTN/ESG, tin tức, vĩ mô) cho 48 mã HOSE, kèm lời giải thích tiếng Việt có kiểm chứng.
- **Goal:**
  - Head 1: dự báo cổ phiếu mạnh hơn / yếu hơn thị trường trong 5 phiên tới (sản phẩm hai lớp, quyết định 02/11; nhãn train vẫn có lớp ĐI NGANG dùng khi chấm). Thắng mốc LightGBM có ý nghĩa thống kê (bootstrap khối 5 phiên).
  - Head 2: viết lời giải thích bám dữ kiện, đạt bộ kiểm C1–C7.
  - Chạy test **một lần** khi đóng băng.
- **One-liner:** mỗi ngày, với mỗi mã, model nói "5 phiên tới mã này mạnh hơn / yếu hơn thị trường" và giải thích vì sao bằng tiếng Việt, chỉ dùng dữ kiện có trước 14:45 hôm đó.

## Scope
- **In scope:**
  - Thu thập và xử lý data: OHLCV, BCTC, BCTN/ESG, tin tức, vĩ mô, lưu trên DB `fin_cap` ở minipc.
  - Ground truth: nhãn và lời giải thích.
  - Train head 1 (model chuỗi thời gian so với LightGBM) và head 2 (thang LLM Qwen2.5 0,5B → 7B).
  - Đánh giá, viết báo cáo / paper.
- **Out of scope (hiện tại):**
  - Dự báo 1 ngày (đã cân nhắc 21/10, giữ 5 phiên).
  - Số ESG và số BCTC làm đầu vào head 1. ESG chỉ dùng chữ; BCTC số không qua cổng kiểm.
  - Giao dịch thật / backtest có phí ngoài phép long-short trong `metrics.py`.

## Data
| Source | Location / path | Format / schema | Size | Sensitivity |
|--------|-----------------|-----------------|------|-------------|
| Bảng train chuẩn (khoá đợt này) | `New_method_training/ready_to_train_v4_1.parquet` (+ trên minipc `~/FPT_Capstone/New_method_training/Seperate_task/data/`) | 79.676 dòng × 127 cột, sha256 `b6528a1f…`; nhãn v4 + GT v9 | 300 MB | internal |
| Token features (đầu vào số đã chuẩn hoá) | `…/Seperate_task/data/token_features_v3/`, bản sổ lệnh + khối ngoại lùi 1 phiên `token_features_v3_oblag1/` (sha `d0c512b1…`) | parquet theo `sample_id`: 7 nhóm (tech, trade, esg, media, bctc, macro, cal) + tin + fact | 25 MB / bản | internal |
| Dữ liệu head 1 mới (26/10): tự doanh, thoả thuận, thống kê đặt lệnh, room ngoại (CafeF 2020→nay; tự doanh từ 11/2022), lịch cơ cấu VN30 / ETF, nến 1 phút DNSE (từ 27/07/2026) | `New_method_training/26_10_2026_Data_method/` (`README.md`); bảng ghép `merged/ready_to_train_v4_4_ext.parquet` = v4_4 + 15 cột `ext_*` lùi 1 phiên, sha `4baed21a…` | parquet / csv | khoảng 700 MB | internal |
| DB production | Postgres `fin_cap` trên minipc (`100.82.138.69`), các schema `finstar`, `finstar_gt` (`train_table_v3`, `ground_truth_final`) | SQL | unknown | internal; mật khẩu trong `.env` (secret) |
| BCTC | minipc `~/FPT_Capstone/pc1_upload_20261026/BCTC_Crawler/BCTC_Done/` (khoảng 1.215 PDF, `.md` OCR, parquet đa phương thức; đã xoá khỏi PC1 ngày 26/10) | PDF / md / parquet | khoảng 9 GB | internal |
| Giá, vĩ mô, tin, ESG (crawler cũ) | minipc `~/FPT_Capstone/pc1_upload_20261026/Capstone_Project_FPT/crawler_Data/` (sqlite 73 MB + CSV; PDF 2016–2026 ở `data/raw/pdf/` cùng chỗ) | sqlite / csv | khoảng 100 MB | internal |
| OHLCV PIT + đặc trưng | minipc `~/FPT_Capstone/finstar/ohlcv/` (Vietcap IQ, SSI iBoard), bản chép `Training_model/sources/Data_OHLC/` | csv | khoảng 126 MB | internal |
| Ground truth | minipc `~/FPT_Capstone/pc1_upload_20261026/ground_truth_verify/GT_FINAL/ground_truth_final.parquet` (bản 18/10); GT v9 trên minipc `Data_Folder/Data_GroundTruth/data/` | parquet | 398 MB | internal |
| Danh sách mã | `Stock_universe.json` (48 mã, 10 nhóm, có nhóm 6 mã "survivorship") | json | 2 KB | public |
| Credentials | `.env` ở `BCTC_Crawler/`, `BCTC_Crawler/financial_pipeline/` | env | — | **secret**: không đọc / in ra |

## Pipeline / Architecture
1. Thu thập:
   - BCTC: `BCTC_Crawler/financial_pipeline/main.py`, `process_bctc.py` (OCR bằng Qwen2.5-VL qua Ollama, kiểm cân đối kế toán, ngày công bố PIT).
   - Giá / tin / vĩ mô: crawler trên minipc.
2. Nạp DB: `BCTC_Crawler/scripts/sync_parquet_to_database.py`, cùng pipeline trên minipc → `fin_cap`.
3. Ground truth:
   - Pipeline `Data_GroundTruth/scripts/` (01–19) trên minipc.
   - Lớp 2 (viết lời giải thích) chạy gemini-3.8-flash-low qua Antigravity trên máy zafkiel, sau đó kiểm C1–C7.
4. Bảng train:
   - Gói v3 của nhóm → nhãn v4 (`Training_model/data_v4/build_labels_v4.py`, `package_v4.py`).
   - v4_1 (GT v9 cho mẫu đổi nhãn, `code_v4/gt_v9/19_patch_train_v4.py`).
   - Token lùi 1 phiên: `data_v4/lag_ob_v4.py`.
   - **Bản dùng cuối: v4_4** (GT v12, `code_v4/gt_v12/28_patch_train_v4_4.py`, sha256 `d1d3f1b7…`).
5. Train:
   - Head 1: LightGBM (`data_v4/gate_v4.py`) và chuỗi thời gian (`FinSTAR_data_v4/baseline/code/head1_exp2/neural2.py` + `encoders/`).
   - Head 2: `Training_model/h2/train_h2.py` (`h2/train_h2_resume.py` = cùng code + checkpoint để chạy tiếp).
   - T1 cũ: `t1/train_t1.py`.
   - **Model cuối (28/10):** head 1 = MHQc (`New_method_training/Seperate_task/laptop_head1_xs/`, bản live `MHQc_live` 65 cột); head 2 = LoRA `q15b_ck1872` (Qwen2.5-1.5B, train xong 1 epoch). Tổng hợp: `BAO_CAO_CHINH.md`.
6. Đánh giá:
   - Head 1: `metrics.py` của gói + `Training_model/finstar_train/report.py` (bootstrap khối 5 phiên).
   - Head 2: `Training_model/t1/eval_head2.py` (C1–C7, từ chối, ROUGE-L).
7. Đóng băng → test một lần → viết (`Final_Capstone/01_literature_review/paper/`, `Final_Capstone/04_report/`).
8. Live benchmark (từ 22/10): head 1 lúc 21:00 trên PC1, head 2 chạy ngay sau đó từ phiên 02/11 (task 06:30 giữ làm dự phòng) (`New_method_training/Seperate_task/b2/`), niêm phong 07:30 trên minipc (`~/lb_runner/live_benchmark`, PROTOCOL §8).

```
crawl (BCTC/OHLCV/tin/ESG/vĩ mô) -> fin_cap (Postgres, minipc) -> GT (nhãn + lời giải thích) -> ready_to_train_v4_4 + token_features
  -> head 1 (MHQc, LightGBM 5 kỳ hạn) --preds--> head 2 (Qwen2.5-1.5B LoRA, kịch bản theo nhãn dự báo) -> metrics / eval_head2 -> test 1 lần -> live benchmark
```

## Tech stack
- **Ngôn ngữ, thư viện:** Python 3.11 (conda env `finstar` trên PC1), PyTorch 2.11 cu128, transformers 5.17, peft 0.21, Unsloth 2026.10 (PC1, PC2), LightGBM 4.7, pandas 3, pyarrow 26, scikit-learn, pytest.
- **Dữ liệu và hạ tầng:** PostgreSQL (`fin_cap`), SQLite, Ollama (Qwen2.5-VL 7B, bge-m3), Antigravity CLI (Gemini) cho ground truth.
- **Viết:** LaTeX cho paper.
- **Máy:**

  | Máy | GPU | RAM | Ghi chú |
  |---|---|---|---|
  | PC1 | 5060 Ti 16 GB | 16 GB | |
  | PC2 | 5060 Ti 16 GB | 32 GB | |
  | Laptop | 4060 8 GB | 32 GB | |
  | Máy 3050 | 3050 4 GB | 8 GB | |
  | minipc | | | Hub DB và data, Tailscale |
  | zafkiel | | | Chạy LLM sinh ground truth |

## How to run
```
# PC1, từ Training_model/
C:/Users/NhatBang/.conda/envs/finstar/python.exe -m pytest tests
python data_v4/build_labels_v4.py ; python data_v4/package_v4.py ; python data_v4/gate_v4.py
python h2/train_h2.py --run h2/<tên> --model Qwen/Qwen2.5-0.5B --limit 30000
python t1/eval_head2.py --run h2/<tên>
# máy khác: $env:FINSTAR_PARQUET = "<...>\Seperate_task\data\ready_to_train_v4_1.parquet"
# việc từng máy: New_method_training/Seperate_task/task.md
```

## Status & current phase
Current phase: 02_test_mot_lan_va_viet — see `Process_phases/README.md`. Báo cáo chính (model cuối head 1 + head 2): `BAO_CAO_CHINH.md`. Chi tiết các giai đoạn train trước đó: `Training_model/process_phases/` (01–14).

## Open questions / Challenges
<!-- ponytail ultra pushback lands here: parts the need does not justify, unclear scope, risky assumptions -->
- **Task board bị trùng chỗ:**
  - Hiện có `Training_model/task_board.md` (chi tiết train), `New_method_training/task_board.md` (gói data v4) và `Herdr_Orches/TASK_BOARD.md` (T01–T11).
  - `task_board.md` và `Process_phases/` ở thư mục gốc chỉ làm **mục lục** và trỏ tới các board đó, không chép lại chi tiết. Nếu không thì sẽ có 3 nơi lệch nhau.
- **Thư mục trùng / cũ chiếm nhiều GB:** _đã dọn 26/10 (T-014)_. PC1 chỉ giữ bộ đang làm; minipc `~/FPT_Capstone` là kho chung, phần chép từ PC1 nằm ở `pc1_upload_20261026/`. Còn lại trên PC1: `BCTC_minipc` (3 MB), `BCTC_Crawler/.git/lfs` (8,4 GB, repo còn thay đổi chưa commit), cache model `Capstone/Huong3/.cache`. Ghi chú cũ bên dưới giữ để đối chiếu:
  - `BCTC_minipc` (bản chép của BCTC_Crawler).
  - ~~`Capstone` (7,2 GB cache HuggingFace)~~. Sửa 26/10: `Capstone/Huong3/.cache/huggingface` (13 GB) là `HF_HOME` **đang dùng** (Qwen2.5-3B, Qwen2.5-1.5B, bge-m3). Không phải bản trùng; chỉ xoá từng model không còn cần.
  - Danh sách gợi ý dọn chi tiết (26/10): nhóm A (an toàn), B (bản cũ), C (giữ) — xem Work log `Process_phases/01_tach_head_4_may.md` ngày 2026-10-26.
  - `Capstone_Project_FPT` (repo gốc cũ; `crawler_Data` có thể là bản duy nhất).
  - `ground_truth_verify/Data_GroundTruth`, `_V2`, `_v7_bang` (3 bản gần giống nhau, mỗi bản 1,3–1,6 GB).
  - `_backup`, `unsloth_compiled_cache`.
  - File rác `25` ở thư mục gốc (log pip do lệnh `>=25` không có ngoặc kép).

  **Không xoá gì khi người dùng chưa xác nhận từng mục** (Rule 0).
- **Head 1 có rất ít tín hiệu:** trên nhãn v4, LightGBM có AUC UP/DOWN 0,578 / 0,522 / 0,518 (2023 / 2024 / val). Model chuỗi thời gian khó vượt LightGBM. Hoà thì ghi đúng là hoà.
- **Đọc nhãn v4 không có ngưỡng ±1%:** nhãn v4 là vượt/kém trung vị cùng ngày của 48 mã. FLAT nghĩa là chênh lệch nhỏ so với độ dao động riêng của mã, tính theo `sigma_idio60` và k = 0,2707 (fit trên train). Không có ngưỡng ±1% cố định nữa.
- **Sổ lệnh và khối ngoại lúc 14:45:** số liệu chỉ công bố sau giờ đóng cửa. Model cuối chỉ dùng biến thể `no_ob` hoặc `ob_lag1`. Số cùng ngày chỉ đo được bằng cron chụp bảng giá từ nay về sau.
- **Hai vấn đề thời điểm dữ liệu, phát hiện 31/10, quyết định 02/11 (T-046): giữ số test, không chấm lại, ghi rõ trong mọi báo cáo:**
  - 6/8 cột `mt_*` lấy giá Mỹ cùng ngày, nhìn trước tối đa một phiên Mỹ. MHQc 79 cột (bản chấm test) có các cột này; `MHQc_live` không có. Chưa đo riêng; gián tiếp dev MHQc_live − MHQc −0,0019 [−0,0059; +0,0025].
  - Fact sheet head 2 tính khối ngoại cộng dồn 5 / 20 phiên gồm cả phiên t: 8,5% fact sheet train + val; room ngoại phiên t 11,0%. Không ảnh hưởng head 1.
- **Chưa xong:**
  - Scaler token theo từng fold: chờ nhóm gửi `build_token_features.py`. k của nhãn giữ cố định.
  - Đối chiếu 20 trích dẫn ESG/BCTN với PDF: chưa làm.
- **Số liệu ESG quản trị trong fact sheet sai khá nhiều (T-009, 26/10):** 25/66 ý sai (38%) trên 20 dòng mẫu, nhất là số thành viên / tỷ lệ độc lập / tỷ lệ nữ / tỷ lệ tham dự HĐQT; cờ GRI/SDGs và trích dẫn đúng. Chưa sửa; nếu sửa thì phải trích lại từ PDF rồi dựng lại fact sheet và GT (`New_method_training/Seperate_task/checks/T009_esg_citations.md`).
- **Lỗi đơn vị BCTC còn mở:** các cột `*_ty_vnd` trong `BCTC_Crawler/bctc_multimodal_dataset.parquet` lẫn đơn vị ở 281/1.226 dòng (`BCTC_Crawler/Lỗi dữ liệu BCTC lẫn đơn.txt`). Head 1 không dùng BCTC số. **Đã kiểm 26/10 (T-013):** số BCTC trong fact sheet head 2 lấy từ Vietcap API, khớp API 98–100%, không có số lệch đơn vị; chỉ đoạn trích MD&A chưa kiểm.
- **Code `Training_model` không có git;** bản đồng bộ trên minipc là bản chép tay. Ba thư mục `.git` (BCTC_Crawler, Capstone_Project_FPT, Final_Capstone) trỏ cùng remote `github.com/Lilkremxxxx/Capstone_Project_FPT`. Từ 02/11/2026: nhánh `main` là bản cuối để nộp (T-050); code `Training_model`, `New_method_training` trong đó là bản chụp, bản đang chạy vẫn ở thư mục gốc.
- **Herdr T05** (4 kỳ KDH) chưa được chấp nhận, vì worker gán cứng số liệu. Trạng thái hiện tại: unknown.

## Changelog
| Date | Agent | Area (topic/scope/data/pipeline) | Change | Why |
|------|-------|----------------------------------|--------|-----|
| 2026-11-02 | claude-code | all | Nhánh `main` thành bản cuối theo trình tự literature → data → model → report, có `main.py` chạy lại model không cần DB; chuỗi chạy thật không đổi | người dùng yêu cầu dọn thư mục, T-050 |
| 2026-10-21 | claude-code | all | Initial proposal from repo scan | bang-skill bootstrap |
| 2026-10-26 | claude-code | data | `Capstone/Huong3/.cache` là HF_HOME đang dùng, không phải cache trùng; thêm trỏ tới danh sách dọn | quét dung lượng toàn thư mục |
| 2026-10-26 | claude-code | data | BCTC PDF, `crawler_Data`, `GT_FINAL` chuyển sang minipc `~/FPT_Capstone/pc1_upload_20261026/` (md5 khớp), xoá khỏi PC1; minipc là kho chung | người dùng: "để minipc làm cái storage chung" |
| 2026-10-26 | claude-code | data | Thêm nguồn head 1: CafeF (tự doanh, thoả thuận, thống kê đặt lệnh, room), lịch cơ cấu chỉ số / ETF, nến 1 phút DNSE; ghép vào v4_4 thành 15 cột `ext_*` (`26_10_2026_Data_method/`) | research: đổi model không tăng metric, cần thêm thông tin riêng theo mã |
| 2026-10-26 | claude-code | pipeline | Live benchmark: hệ `team` head 1 = `MHQc_live` (MHQc bỏ 14 cột `tab_*` / `mt_*` không còn nguồn sau 23/09; dev −0,0017, đạt luật không-kém-hơn) + hiệu chỉnh xác suất 3 lớp; head 2 = LoRA q15b ck800. Pipeline phiên mới `New_method_training/Seperate_task/b2/`, PROTOCOL §8, chạy bù từ 22/10, lịch PC1 21:00 | người dùng chọn làm b2 trước; `MHQc_final` không dựng được cho phiên mới |
| 2026-10-27 | claude-code | pipeline | Head 2 cho phiên live: fact sheet dựng lại trên minipc (`b2/h2_facts`), sinh trên PC1 (`b2/gen_live_h2.py`, LoRA ck800, lô 8 trong từng phiên, bộ kiểm chứng E3); 141 mẫu 22–26/10 đạt C1–C7 97,9%. Chưa dùng trong benchmark (chờ duyệt §8) | hoàn tất hệ `team` cho live benchmark |
| 2026-10-27 | claude-code | pipeline | Đóng băng + test một lần xong (`Training_model/runs/FROZEN.md`, `report_test.md`): head 1 MHQc AUC test 0,520 [0,497; 0,544] (laptop 25/10); head 2 LoRA ck800 C1–C7 97,3% trên 1.000 mẫu test. Hạn chế: luật nhãn head 1 (argmax xác suất hiệu chỉnh) không ra DOWN, nên test head 2 không có kịch bản giảm (val có: 79/79 đạt) | bước 7 của pipeline (đóng băng → test → viết) |
| 2026-10-27 | claude-code | pipeline | **Đính chính dòng trên:** "luật nhãn head 1 không ra DOWN" là sai. Lỗi đặt tên cột trong `b2/calibrate.py` làm p_down/p_flat đổi chỗ: head 1 thật ra không bao giờ ra FLAT, và mọi "FLAT" trong `team.json` live / kịch bản test head 2 lần 1 thực ra là DOWN (T-032) | phát hiện khi trả lời câu hỏi về đầu ra head 1 |
| 2026-10-27 | claude-code | pipeline | Test head 2 lần 2 (kịch bản đúng sau khi sửa T-032, người dùng duyệt): C1–C7 97,4% trên 1.000 mẫu (DOWN 451 / UP 549), val A0_fix 97,5%; head 1 trên live và test chỉ ra DOWN / UP (không ra FLAT) | số chính thay cho lần 1 (97,3%, kịch bản đổi chỗ) |
| 2026-10-28 | claude-code | pipeline | Head 2 live đổi từ LoRA ck800 sang `q15b_ck1872` (cùng run q15b chạy tiếp tới hết 1 epoch trên PC1, chọn theo inner): val 99,5% (ck800 97,5%), live 188 mẫu 98,9% (97,3%); không có số test (97,4% là của ck800). PROTOCOL §8, từ phiên 28/10. Chỉ giữ dự đoán mã so với thị trường: bỏ "giá của chính mã" (T-033) và model thị trường (T-034); head 1, data v4_4, GT không đổi | người dùng chọn 28/10 |
| 2026-10-30 | claude-code | pipeline | Head 2 live chạy ngay sau head 1 lúc 21:00 từ phiên 02/11, task 06:30 giữ làm dự phòng; không đổi model; PROTOCOL §8 (T-039) | PC1 hay tắt qua đêm nên head 2 lỡ phiên 28, 29/10 |
| 2026-10-31 | claude-code | data | Ghi nhận 2 vấn đề thời điểm dữ liệu: `mt_*` dùng giá Mỹ cùng ngày (MHQc 79 cột), khối ngoại phiên t trong fact sheet head 2; chưa đổi dữ liệu hay model, chờ quyết (T-046) | phát hiện khi tổng hợp báo cáo phase (T-045) |
