# Đóng băng (D1) và luật chấm test một lần (D3): ghi 27/10/2026, trước khi sinh lời giải thích trên test

Người dùng cho chạy (27/10/2026): "ok làm tiếp mấy việc nhẹ và chạy song song cả việc nặng đi kos xong rồi" (việc nặng = T-011).
Sau mốc này không đổi model, tham số, mẫu hay cách chấm. Số test được báo nguyên, kể cả khi xấu. Không có quyết định nào đi sau.

## Head 1: MHQc (đã chấm test, không chạy lại)

- **Model báo cáo:** MHQc 79 cột (`New_method_training/Seperate_task/laptop_head1_xs/`), chấm test một lần trên laptop ngày 25/10/2026 (NHAT_KY_LAPTOP §38, §38b).
  - **AUC UP/DOWN test 0,5202 [0,497; 0,544]**, 13.959 dòng, 297 phiên (08/07/2025 → 16/09/2026).
  - File: minipc `Seperate_task/results/laptop/head1_xs/test_once*.csv`, `preds/MHQc_Ftest.parquet` (sha256 `d988ee38e86282da…`).
- **Bản live:** `MHQc_live` 65 cột + `calib.json`. Sha ghi ở PROTOCOL live benchmark §8. Không có số test riêng; số test báo cáo là của MHQc 79 cột.

## Head 2: LoRA q15b_ck800 (Qwen2.5-1.5B)

- **Model:** `runs/t1/h2/q15b_ck800/lora`. `adapter_model.safetensors` sha256 `88879593fb3ca2db6cb8841c4821961d0c52ea26f1e7e15348f52148e570a120` (giống PROTOCOL §8); `adapter_config.json` `3c8d103e87f10212…`; `config.json` `99d7340b0b3ec988…`.
  - Chọn ck800 thay 3B (99,5%) và 7B (98,0%): người dùng chọn 26/10 vì chạy được trên máy nhỏ. 1.5B ck800 đạt 98,5% trên val (200 mẫu, kịch bản LightGBM).
- **Bảng:** `ready_to_train_v4_4.parquet` sha256 `d1d3f1b74ca66dd8dea50e0b939a5b2372b6b3928a8a163b409aafa727341167` (`data.py` tự kiểm).
- **Mẫu:** `train_h2.gen_split`, split `test`, `head2_mask`, xếp theo `sample_id`, chọn 1.000 dòng bằng `np.random.default_rng(0)`.
- **Kịch bản:** nhãn head 1 = argmax của xác suất MHQc trên test.
  - Điểm: `MHQc_Ftest.parquet`.
  - Hiệu chỉnh: hồi quy logistic 3 lớp như `b2/calibrate.fit`, fit **chỉ** trên điểm ngoài mẫu MHQc F2023 + F2024 + Fval (`eval_mhqc/preds/MHQc_F*.parquet`).
  - Script: `New_method_training/Seperate_task/test_h2/prep_test.py` → `preds_mhqc_test.parquet` (sha256 `2584bca4487fe1ef…`, 13.959 dòng).
  - Đã chạy trước khi file này được ghi xong. Script chỉ đọc điểm test (đã dùng ở §38b) và nhãn dev, không đọc nhãn hay chữ của test.
  - **Nhãn ra trên test: DOWN 0%, FLAT 46,7%, UP 53,3%.** Luật argmax không bao giờ chọn DOWN. Điều này có sẵn trong luật chốt từ 26/10 (eval_mhqc/RESULTS.md), không đổi. Vì vậy test head 2 không có mẫu kịch bản giảm.
- **Sinh:** greedy, max 480 token, repetition_penalty 1,05, lô 8 (`train_h2.generate`), PC1, unsloth 2026.10.6, transformers 5.17.0, torch 2.11.0+cu128.
  - Lô cố định theo thứ tự mẫu seed 0, nên chạy lại trên cùng máy và cùng môi trường cho y hệt chữ (như PROTOCOL §8).
- **Chấm:** `t1/eval_head2.py --split test --emb`.
  - Báo: C1–C7 (`12_l2_audit.py`), bộ kiểm chứng E3 (từ chối, độ phủ), ROUGE-L và bge-m3 so với lời giải thích tham chiếu, C7 trên mẫu ngược kịch bản.
  - Lệnh chạy: `test_h2/run_test.ps1` (đặt `FINSTAR_D3=1` chỉ trong script này).
- **Mốc so (chỉ để đọc):** val `runs/t1/h2/A0_base/head2_val.md`: cùng LoRA, kịch bản MHQc_live, 200 mẫu.
  - C1–C7 98,0%; từ chối 0,5%; ROUGE-L 0,434; bge-m3 0,889; C7 trên mẫu ngược 94,3%.
  - Khác test ở 2 chỗ: model head 1 là MHQc_live, và hiệu chỉnh chỉ fit trên F2023 + F2024.
- **D2 (kiểm script trước khi chạy):** `eval_head2.py` sau khi thêm `--split` và `FINSTAR_OLLAMA` chấm lại `A0_base/gen_val.parquet` (bản chép ở `runs/t1/h2/d2_check/`) ra y hệt `A0_base/head2_val.md`, kể cả bge-m3.

## Sha256 code và đầu vào (16 ký tự đầu)

| File | sha256 |
|---|---|
| `Training_model/h2/train_h2.py` | `e4d601d0e53b1566` |
| `Training_model/t1/eval_head2.py` | `0fb2b83a5692efa8` |
| `ground_truth_verify/Data_GroundTruth_v7_bang/scripts/12_l2_audit.py` | `68b5489375c56a35` |
| `Training_model/finstar_train/text.py` | `05e0b96163bc6105` |
| `Training_model/finstar_train/data.py` | `05bbc1824c42a2ff` |
| `New_method_training/Seperate_task/b2/calibrate.py` | `eca5797f65691418` |
| `New_method_training/Seperate_task/test_h2/prep_test.py` | `0a6ea31952a5766e` |
| `New_method_training/Seperate_task/test_h2/run_test.ps1` | `e3306967b608559a` |
| `eval_mhqc/preds/MHQc_F2023.parquet` / `F2024` / `Fval` | `2a1bdecdbe81c463` / `e28d4702609d92b0` / `c0ea18700f09700b` |

## ĐÍNH CHÍNH 27/10/2026 ~17:20: kịch bản test bị đổi chỗ FLAT ↔ DOWN (lỗi đặt tên cột, phát hiện sau khi chạy)

- **Lỗi:** `b2/calibrate.py` gọi cột 0/1/2 của bộ hiệu chỉnh là `p_down` / `p_flat` / `p_up`. Thực ra lớp 0/1/2 = `label_direction + 1` = **FLAT / DOWN / UP** (`data.LABEL_MAP`: −1 FLAT, 0 DOWN, 1 UP).
  - Kiểm trên Fval: ở nhóm điểm thấp nhất, cột 1 = 0,421, khớp tỷ lệ DOWN thật 0,429. Cột 0 luôn khoảng 0,27, khớp tỷ lệ FLAT.
- **Hệ quả:**
  - `prep_test.py` (và `phuong_an_A/prep.py`, tức val A0_base) đặt P(DOWN) vào `p_flat` và P(FLAT) vào `p_down`. Vì vậy 451 mẫu "FLAT" của test thực ra là các mẫu head 1 dự báo **DOWN**.
  - Câu "luật argmax không bao giờ chọn DOWN" ở trên là **sai**. Đúng ra là: argmax **không bao giờ chọn FLAT** (lớp thiểu số, khoảng 26%).
  - Head 2 vẫn được chấm đúng theo kịch bản nó nhận. Nhưng kịch bản nó nhận không phải "nhãn head 1" như luật ghi. C7 trên mẫu ngược kịch bản chỉ được thử ở UP.
- **Không bị ảnh hưởng:** AUC MHQc §38b (dùng `score`); log-loss / Brier / tỷ lệ đúng của T-028 (cùng chỉ số lớp); hướng so sánh A0_plus với A0_base (hai nhánh cùng lỗi).
- Live benchmark (`team.json` 22, 23, 26/10) cũng dính lỗi này. Xem PROTOCOL §8 khi đã ghi.
- **Chờ người dùng quyết** có chạy lại test head 2 một lần với kịch bản đúng hay không. Số 97,3% bên dưới là **lần 1, kịch bản bị đổi chỗ**.

## LẦN 2, ghi trước khi chạy (27/10/2026 khoảng 17:50; người dùng chọn "Chạy lại 1 lần, kịch bản đúng")

- **Vì sao chạy lại:** lần 1 không làm đúng luật đã ghi ("kịch bản = nhãn head 1"). Đây là lỗi đặt tên cột, không phải đổi cách làm.
  - Không chọn gì từ số của lần 1, và cũng sẽ không chọn gì từ lần 2.
  - Kịch bản GIẢM của hệ thật chưa từng được thử trên test.
- **Giống lần 1:** LoRA (sha `88879593…`), bảng v4_4, 1.000 mẫu (`gen_split` seed 0, không phụ thuộc preds), greedy lô 8, max 480, repetition_penalty 1,05, `eval_head2.py` (sha `f9f44991a8edf979`), PC1, cùng môi trường.
- **Chỉ khác:** `preds_mhqc_test.parquet` tạo lại bằng `prep_test.py` đã sửa (sha `78d5a9a0648d1cd1`) và `b2/calibrate.py` đã sửa (sha `36388c57a31ef690`, có `check()`).
  - preds sha `6a2412d24c3bd7c3`.
  - Kịch bản test: DOWN 46,7%, UP 53,3%, FLAT 0% (argmax không bao giờ chọn FLAT).
- **Mốc val để so cho công bằng:** `runs/t1/h2/A0_fix`.
  - Cùng LoRA (bản chép của A0_base, sha `88879593…`) và cùng 200 mẫu val.
  - Kịch bản lấy từ `phuong_an_A/preds_mhqc_live_val.parquet`, tạo lại bằng `prep.py` đã sửa (sha `cab60e036328e574`): DOWN 2.491 / UP 2.867 dòng.
- **Giữ lại lần 1:** `q15b_ck800/{gen_test,head2_test}_run1_swapped.*`, `test_h2/preds_mhqc_test_run1_swapped.parquet`, `phuong_an_A/*_swapped.parquet`.
- **Báo cáo:** báo cả 2 lần. Lần 2 là số chính, vì đúng luật. Lần 1 ghi rõ "kịch bản đổi chỗ".
- **Lệnh chạy:** `test_h2/run_test2.ps1`.

## Chạy (ghi sau)

- **27/10/2026, 16:02–16:47, PC1 (một lần):** sinh 1.000 mẫu, 2.653 s (2,65 s/mẫu), tiêu đề khớp nhãn 100%. `gen_test.parquet` sha256 `8e1a2163316daf1c…`.
- **Chấm:** C1–C7 **97,3%**, từ chối E3 0%, ROUGE-L 0,428, bge-m3 0,880. Mẫu ngược kịch bản 18,6%, trong đó đạt C7 87,1%.
  - Báo cáo: `runs/head2_test.md` (= `runs/t1/h2/q15b_ck800/head2_test.md`, sha `5b903671f367b41f…`). Tổng hợp cả 2 head: `runs/report_test.md`.
- **Lỗi kỹ thuật, đã sửa:** lần chấm đầu bỏ qua bge-m3, vì gửi cả 1.000 câu trong một lần gọi Ollama bị lỗi (200 câu ở val thì chạy được).
  - Sửa `eval_head2.bge_cos` để gửi từng lô 100 câu. `eval_head2.py` sha mới là `f9f44991a8edf979`.
  - Chấm lại thì mọi số khác y hệt. Bản đầu giữ ở `head2_test_nobge.md` / `.parquet`.
  - Không sinh lại, không đổi mẫu hay cách chấm.
- **LẦN 2, 27/10/2026, 17:19–18:05, PC1 (kịch bản đúng, theo luật; đây là số chính):**
  - Val A0_fix (200 mẫu): C1–C7 97,5%, từ chối 0,5%, ROUGE-L 0,448, bge-m3 0,892, ngược kịch bản 49,0% → đạt C7 96,9%.
  - **Test (1.000 mẫu, DOWN 451 / UP 549):** C1–C7 **97,4%**, C3 100%, từ chối 0%, ROUGE-L 0,431, bge-m3 0,881, ngược kịch bản 48,6% → đạt C7 94,9%.
    - Theo nhãn: DOWN 99,6%, UP 95,6%. C7 trên mẫu ngược: DOWN 99,3% (300 mẫu), UP 87,6% (186 mẫu); val UP 91,4% (35 mẫu).
  - `gen_test.parquet` sha `dee1aee738e05da6…`. Báo cáo: `runs/head2_test.md` (bản lần 2).
  - 2.168 s (2,17 s/mẫu).
  - Lần 1 (kịch bản đổi chỗ): 97,3%, giữ ở `*_run1_swapped.*`.

## SAU TEST (28/10/2026): head 2 chạy live đổi sang `q15b_ck1872`. Không đổi gì ở trên

- **Số test trên đây giữ nguyên và là của ck800.** Test đã dùng hết cho cả hai head, nên bản mới **không có số test**.
- **Model mới:** chính run `q15b` chạy tiếp từ bước 800 tới hết 1 epoch (1.875 bước) trên PC1 (`h2/train_h2_resume.py --resume`, tham số y `config.json`, bảng v4_4). Chọn checkpoint theo inner: bước 1.872, loss 0,3505.
  - `runs/t1/h2/q15b_ck1872/lora/adapter_model.safetensors` sha256 `0b257e72116c2688d8f652f0faf791bf7d6f07618ff1bdea5e79f5a0a9a86c9c`; `adapter_config.json` `d4e79f3383565459…`; `config.json` `428d75566b5ba95f…`.
- **Chỉ có số val và live** (cùng mẫu, cùng kịch bản với ck800): val 200 mẫu 99,5% (ck800 97,5%); live 188 mẫu 22–27/10 98,9% (ck800 97,3%); C7 mẫu UP ngược kịch bản 79/79 (ck800 73/79).
- **Dùng ở đâu:** live benchmark từ phiên 28/10 (PROTOCOL §8). Phiên 22–27/10 vẫn là ck800.
- Báo cáo tổng hợp: `../../BAO_CAO_CHINH.md`.

## Bổ sung 20/11/2026 (sau mốc đóng băng): Transformer T1 chấm test một lần

- **Model so sánh thêm, đặt sau mốc 27/10. Không thay model đã báo cáo (MHQc, ck800/ck1872).**
- **Model:** `v4_run1` (seed 0, checkpoint `last` = tốt nhất theo MCC inner, bước 3.296), cùng `v4_run1_s1` và `v4_run1_s2` (đúng cấu hình `runs/t1/v4_run1/config.json`, chỉ đổi `--seed`; checkpoint chọn theo inner như code sẵn có). Bảng dữ liệu v4 (`FINSTAR_PARQUET` = `finstar_train_table_v4.parquet`, sha `c809100c…`).
- **Cách chấm (đặt trước khi thấy số):** AUC UP/DOWN trên 13.959 dòng test (bỏ FLAT), khoảng tin cậy và so cặp với `MHQc_Ftest.parquet` bằng `paired_boot` (khối 5 phiên) của `run_xs.py`. Điểm xếp hạng = `p_up − p_down`. Báo riêng seed 0 và trung bình điểm xếp hạng các seed. Chấm một lần, báo nguyên số kể cả khi xấu, không chỉnh gì sau khi thấy kết quả.
- Người dùng cho phép ngày 20/11/2026.
- **Thêm 21/11/2026 ~02:10 (trước khi chấm test lần nào):** người dùng thêm `v4_run1_s3` (cùng cấu hình, `--seed 3`), train sau seed 2. Số chính giữ nguyên như trên (seed 0 + trung bình điểm xếp hạng seed 0, 1, 2), chấm khi seed 2 xong. Seed 3 chấm test **riêng** sau khi train xong, báo cả trung bình 4 seed làm số phụ; không đổi số chính. `v4_run1_s2` chạy lại từ đầu lúc 02:05 sau lần dừng tay 00:25 (bản dở: `runs/t1/v4_run1_s2_aborted_20261121_0020`, 3 phút train, không predict). Seed 1 chọn checkpoint inner bước 412 (MCC inner 0 ở 7/8 lần chấm), giữ theo luật.
- **21/11/2026 07:33:** `v4_run1_s3` huỷ theo người dùng sau ~24 phút train (không predict, không chấm test). Số chính giữ nguyên ở `runs/t1/T1_TEST_ONCE.md` (seed 0 + trung bình seed 0, 1, 2). Thư mục dở giữ ở `runs/t1/v4_run1_s3/`.
