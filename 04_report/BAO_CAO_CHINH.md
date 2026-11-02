# Báo cáo chính FinSTAR: model cuối của head 1 và head 2

_Cập nhật 01/11/2026 (claude-code, PC1). Bản chép trên minipc: `~/FPT_Capstone/BAO_CAO_CHINH.md`._

Chi tiết nằm ở: `Training_model/runs/FROZEN.md` (đóng băng, luật test), `Training_model/runs/report_test.md` (số test), minipc `Seperate_task/results/laptop/NHAT_KY_LAPTOP.md` (head 1, §31–§39), PROTOCOL live benchmark §8 (minipc `~/lb_runner/live_benchmark/PROTOCOL.md`).

## 1. Bài toán

Mỗi phiên, với mỗi mã trong 48 mã HOSE (`Stock_universe.json`):
- **Head 1** dự đoán mã sẽ **mạnh hơn hay yếu hơn thị trường** trong 5 phiên tới (sản phẩm hai lớp; nhãn train có thêm lớp ĐI NGANG, xem Hạn chế 2). Chỉ so với thị trường (trung vị 48 mã), **không** dự đoán thị trường chung lên hay xuống (người dùng chốt 28/10).
- **Head 2** viết lời giải thích tiếng Việt bám dữ kiện cho dự đoán đó, qua được bộ kiểm C1–C7.
- Chỉ dùng dữ liệu có trước 14:45 phiên đó.

## 2. Dữ liệu

- **Bảng:** `ready_to_train_v4_4.parquet` (GT v12, `New_method_training/code_v4/gt_v12/28_patch_train_v4_4.py`), sha256 `d1d3f1b74ca66dd8dea50e0b939a5b2372b6b3928a8a163b409aafa727341167`, 79.676 dòng. Có trên PC1 và minipc; chưa nạp vào DB.

  | Phần | Ngày | Số dòng |
  |---|---|---|
  | train | 02/01/2020 → 31/12/2024 | 59.889 |
  | val | 09/01/2025 → 30/06/2025 | 5.358 |
  | test | 08/07/2025 → 16/09/2026 (297 phiên) | 13.959 |
  | embargo (bỏ) | 01–08/01/2025, 01–07/07/2025 | 470 |

- **Nhãn (`label_direction`):** excess = lợi suất 5 phiên của mã − trung vị lợi suất 5 phiên của 48 mã cùng ngày. ĐI NGANG nếu |excess| < 0,270749 × σ × √5 (σ = độ lệch chuẩn 60 phiên của phần lợi suất riêng của mã); ngoài dải: TĂNG nếu excess > 0, GIẢM nếu < 0. Tỷ lệ (train + val + test): TĂNG 37%, GIẢM 36%, ĐI NGANG 27%.
- **Lời giải thích tham chiếu (GT):** 79.187 mẫu `head2_mask`. Câu kịch bản đều nói so với thị trường ("vượt / kém thị trường"). VN-Index chỉ xuất hiện như mốc so sánh hoặc bối cảnh đã xảy ra, không có câu dự báo VN-Index (kiểm 28/10). **Không làm lại GT.**

## 3. Head 1 cuối: MHQc

| | |
|---|---|
| Model | LightGBM, **5 kỳ hạn** (1, 2, 3, 4, 5 phiên tới) × 5 seed, cân lớp, không dùng mã cổ phiếu làm đầu vào |
| Nhãn từng kỳ hạn | đều là so với thị trường: h = 5 dùng `label_direction`; h < 5 cộng dồn excess t+1..t+h, ngưỡng ĐI NGANG × √h (`run_mh_ext.labels`) |
| Điểm | trung bình 5 kỳ hạn của hạng trong ngày của (p_up − p_down), trung bình 5 seed; điểm ∈ [0, 1] |
| Đầu vào | MHQc 79 cột; bản live `MHQc_live` **65 cột**: kỹ thuật 22, giao dịch 6, tin tức 18, vĩ mô 15, lịch 3, ngành 1 (bỏ 14 cột `tab_*`, `macro.mt_*` không còn nguồn sau 09/2026) |
| Xác suất + nhãn (live) | hồi quy logistic 3 lớp trên [s, s², (s − 0,5)·\|s − 0,5\|], fit trên điểm ngoài mẫu 3 fold dev (không test); nhãn = lớp có xác suất cao nhất |
| Hiển thị | UP → **MẠNH HƠN THỊ TRƯỜNG**, DOWN → **YẾU HƠN THỊ TRƯỜNG** |
| Code | `New_method_training/Seperate_task/laptop_head1_xs/` (`run_test_once.py`, `train_final.py`), `b2/predict_live.py`, `b2/calibrate.py` |

**Kết quả (AUC UP/DOWN trên nhãn 5 phiên):**

| Model | Dev F2023 / F2024 / Fval (TB) | **Test, chấm một lần 25/10** [KTC 95%] | IC test |
|---|---|---|---|
| **MHQc** (79 cột) | 0,564 / 0,545 / 0,575 (0,561) | **0,520 [0,497; 0,544]** | 0,029 |
| MHQc_live (65 cột, bản chạy live) | 0,562 / 0,544 / 0,572 (0,560) | không chấm (test đã dùng) | |
| MHc (không train lại theo quý) | (0,560) | 0,522 [0,497; 0,545] | 0,032 |
| A_ob (mốc gốc) | (0,534) | 0,508 [0,483; 0,534] | 0,014 |

- **Đọc:** KTC test chạm 0,5, nên kỹ năng trên test **chưa chứng minh được** (chỉ suýt). Học nhiều kỳ hạn giúp thật: MHQc − Q_nt = +0,014 [+0,002; +0,027].
- Mọi model tụt 0,03–0,04 từ dev sang test; 2 quý cuối 2025 gần như đoán mò, 2026Q1 đạt 0,56.
- Chênh lợi suất nhóm 20% điểm cao nhất − thấp nhất: +0,17 điểm % / 5 phiên (dev gần như cùng cách tính: +0,71), nhỏ hơn phí giao dịch khứ hồi (khoảng 0,4% mỗi chân, nên khoảng 0,8% cho cả mua và bán).
- Đã thử và **không** giúp (không dùng): dữ liệu CafeF tự doanh / thoả thuận / room ngoại (−0,0085), model chế độ thị trường (−0,009), thêm 83 mã HOSE (+0,002, không đạt luật), đặc trưng theo ngành, DoubleEnsemble, PatchTST.
- **Không cần train lại** khi chỉ giữ "mã so với thị trường": cả 5 kỳ hạn vốn đã là nhãn so với thị trường.

## 4. Head 2 cuối: LoRA `q15b_ck1872` (Qwen2.5-1.5B)

| | |
|---|---|
| Model gốc | `Qwen/Qwen2.5-1.5B`, bf16, LoRA r 16 (alpha 32) trên mọi lớp chiếu, Unsloth |
| Dữ liệu train | 30.000 mẫu ngẫu nhiên (seed 0) của phần fit trong v4_4; prompt = fact sheet + `[DECISION]` câu kịch bản → lời giải thích |
| Train | 1 epoch = 1.875 bước (lô 4 × tích 4, lr 2e-4 cosine, max 1.100 token). Laptop chạy bước 1–800 (22/10), PC1 chạy tiếp 800–1.875 (28/10, 1 giờ 36 phút, `h2/train_h2_resume.py --resume`) |
| Chọn checkpoint | theo loss trên 256 mẫu inner, không theo val: **bước 1.872, 0,3505** (bước 702 là 0,3803) |
| Sinh | greedy, tối đa 480 token, repetition_penalty 1,05, lô 8 trong từng phiên (chạy lại ra y hệt chữ) |
| Bộ kiểm chứng E3 | trượt C2 / C3 / C4 (tiêu đề, con số, mã) thì thay bằng câu từ chối |
| Hiển thị | sau E3: tiêu đề và dòng Kết luận đổi sang MẠNH HƠN / YẾU HƠN / NGANG THỊ TRƯỜNG; thân bài giữ nguyên; chấm trên chữ gốc |
| File | `Training_model/runs/t1/h2/q15b_ck1872/lora`, sha256 `0b257e72116c2688d8f652f0faf791bf7d6f07618ff1bdea5e79f5a0a9a86c9c` |

**Kết quả.** Số test và số val / live tách riêng; mỗi dòng ghi rõ model.

| Tập | Model | n | Đạt C1–C7 | Mẫu UP ngược kịch bản vẫn nói rõ (C7) | Từ chối | ROUGE-L / bge-m3 |
|---|---|---|---|---|---|---|
| **Test (một lần, 27/10)** | ck800 | 1.000 | **97,4%** | 87,6% (186 mẫu) | 0% | 0,431 / 0,881 |
| Val 200 (kịch bản MHQc) | ck800 | 200 | 97,5% | 32/35 | 0,5% | 0,448 / 0,892 |
| Val 200 (kịch bản MHQc) | **ck1872** | 200 | **99,5%** | **35/35** | 0% | 0,450 / 0,896 |
| Live 22–27/10 (kịch bản đúng) | ck800 | 188 | 97,3% | 41/44 | 0% | (chưa có tham chiếu) |
| Live 22–27/10 (kịch bản đúng) | **ck1872** | 188 | **98,9%** | **44/44** | 0% | (chưa có tham chiếu) |

- Ghép cặp ck1872 so với ck800 (val + live): 9 mẫu thắng / 2 thua (p ≈ 0,07). Riêng điểm yếu đã biết từ test (mẫu UP ngược kịch bản): 6 thắng / 0 thua (p = 0,03).
- **ck1872 không có số test.** Test đã dùng một lần cho mỗi head; 97,4% là của ck800.
- C3 (mọi con số có trong fact sheet) đạt 100% trên test và live: model không bịa số.

**Thang model (vì sao 1.5B).** Cùng 200 mẫu val, cùng kịch bản LightGBM, bảng v4_1 (các run 3B / 7B làm trên bảng này):

| Model | Đạt C1–C7 | Mẫu ngược kịch bản vẫn nói rõ (C7, 64 mẫu) | ROUGE-L / bge-m3 | Tốc độ sinh |
|---|---|---|---|---|
| Qwen2.5-3B (PC1, train trên v4_1) | **99,5%** | 100% | 0,426 / 0,892 | 4,5 s/mẫu (PC1) |
| Qwen2.5-7B 4-bit (PC2, train trên v4_1) | 98,0% | 100% | 0,426 / 0,889 | 6,4 s/mẫu (PC2) |
| Qwen2.5-1.5B ck800 (bước 800, v4_4) | 97,5% | 95,3% | 0,417 / 0,886 | 2,1 s/mẫu (PC1) |
| **Qwen2.5-1.5B ck1872** (1 epoch, v4_4) | **99,0%** | 100% | 0,424 / 0,889 | 2,2 s/mẫu (PC1) |

Chạy 28/10 (`runs/t1/h2/ladder_v41_*`), kiểm cùng `sample_id` và cùng kịch bản với run 3B. Bản 1.5B ck1872 ngang 3B (chênh 1 mẫu), hơn 7B, và nhanh gấp 2 lần 3B.

Người dùng chọn 1.5B ngày 26/10 vì chạy được trên máy nhỏ; 3B chậm gấp 2 lần, 7B gấp 3 lần. Bậc 0,5B (máy 3050) chưa chạy.

## 5. Hệ thống chạy live (live benchmark, từ 22/10/2026)

- **Lịch (thứ Hai → thứ Sáu):** 21:00 PC1 head 1 (`b2/run_daily.ps1`, task `FinSTAR_TeamDaily`) → ngay sau đó head 2 từ phiên 02/11 (`b2/run_h2_cron.ps1`; minipc dựng fact sheet; task `FinSTAR_TeamH2` 06:30 giữ làm dự phòng) → 07:30 minipc niêm phong (`seal.py`, git + `ledger.jsonl`) → DB `fin_cap.benchmark`.
- PC1 phải bật và **đã đăng nhập** khoảng 21:00–21:15 (task đặt LogonType Interactive). Bật máy muộn trong tối thì task 21:00 tự chạy bù; bật sang hôm sau thì phải chạy tay.
- **Các hệ so:** `naive_flat`, `naive_momentum`, `gemini` (Gemini có web), `team` (head 1 + head 2).
- **Phiên đã niêm phong:** 22, 23, 26, 27, 28, 29/10; phiên 30/10 chờ niêm phong 07:30 ngày 02/11.
- **Đã chấm 1 phiên (22/10, chấm sáng 30/10):** `team` đúng 42,6%, `gemini` 38,3%, `naive_flat` 31,9%, `naive_momentum` 23,4%. Một phiên chưa nói được gì, và phiên này còn lỗi tên lớp T-032. Dưới 40 phiên chỉ báo mô tả; dự kiến khoảng 42 phiên tới 18/12/2026.

| Phiên | Head 1 | Head 2 | Ghi chú |
|---|---|---|---|
| 22, 23, 26/10 | MHQc_live | ck800 | lỗi tên lớp T-032: mọi "FLAT" niêm phong thực ra là DOWN, lời giải thích viết theo ĐI NGANG; chấm chính thức theo nhãn niêm phong, bảng tham khảo `docs/team_label_fix_20261027.csv` |
| 27/10 | MHQc_live | ck800 | nhãn đúng, chữ hiển thị so với thị trường |
| 28/10 | MHQc_live | **thiếu** | PC1 tắt máy lúc 00:59, head 2 06:30 không chạy; niêm phong chỉ có head 1. Bản chạy bù ck1872 (97,9%) chỉ tham khảo: `docs/team_20261028_h2_chay_bu.json` |
| 29/10 | MHQc_live | **thiếu** | PC1 tắt máy 00:12 → 09:35, head 2 06:30 không chạy; niêm phong chỉ có head 1. Bản chạy bù ck1872 (97,9%) chỉ tham khảo: `docs/team_20261029_h2_chay_bu.json` |
| 30/10 | MHQc_live (chạy tay 21:34) | **ck1872** (chạy sớm, xong 21:46, 97,9%) | PC1 tắt 16:51 → 21:27 nên lỡ 21:00; task tự chạy lại bị Windows từ chối. Chờ niêm phong 07:30 ngày 02/11. Lần đầu ck1872 vào phép chấm |

**PROTOCOL §8 (commit trên minipc):** `b724a1d` head 1 MHQc_live + calib + ck800 · `032b42d` pipeline head 2 · `855452c` lịch head 2 06:30 · `fc0ee74` sửa tên lớp T-032 · `0b4bde1` chữ hiển thị · `5f6a12d` đổi LoRA sang ck1872 · `a422971` phiên 28/10 lỡ head 2. `fe33e63` mục 29/10 (`started_at`), phiên 29, 30/10, head 2 ngay sau head 1.

Hai task PC1 bật "đánh thức máy để chạy" từ 29/10, nhưng cách này không cứu được khi PC1 tắt hẳn. PC1 tắt các đêm 28/10 và 29/10, nên từ phiên 02/11 head 2 chạy ngay sau head 1 (T-039).

**Trên web FinSTAR Console (minipc `UI_UX/`, 28/10):**
- Trang chi tiết mã có thẻ "Dự báo FinSTAR": nhãn MẠNH HƠN / NGANG / YẾU HƠN THỊ TRƯỜNG, 3 xác suất và lời giải thích của hệ `team` ở phiên niêm phong mới nhất.
- Tab MLOps, trang "Dự báo & giải thích" (nhãn MẠNH HƠN / YẾU HƠN / NGANG; cột `pred_excess` hiện là "điểm xếp hạng", không phải lợi suất): run "MHQc_live + q15b_ck1872 · val" (5.358 mẫu val, 5.296 có lời giải thích). Lời giải thích đạt tất cả C1–C7 99,3%, E3 từ chối 0,1%. Server chấm MCC 0,068 [0,043; 0,093], IC 0,110 [0,074; 0,148]. MCC thấp vì head 1 không ra FLAT; thước đo chính của head 1 vẫn là AUC UP/DOWN (Fval 0,572).
- Transformer Ops: đường loss q15b, bước 1 → 1.875.
- Trang Benchmark: từ phiên 29/10 hiện giờ FinSTAR bắt đầu chạy; các phiên trước ghi "không ghi giờ chạy" vì đã niêm phong.

## 6. Hạn chế đã biết

1. Head 1 yếu: KTC AUC test chạm 0,5; chênh lợi suất nhóm cao − thấp nhỏ hơn phí giao dịch.
2. Sản phẩm là hai lớp: MẠNH HƠN / YẾU HƠN thị trường. Nhãn train vẫn có ĐI NGANG (khoảng 27%), nhưng head 1 chọn lớp có xác suất cao nhất nên gần như không ra lớp này; "đứng ngoài" được biểu diễn bằng phép lọc theo độ rõ của điểm (chương kết quả, trụ 2), không bằng nhãn ĐI NGANG.
3. Phiên 22, 23, 26/10 niêm phong với tên lớp sai (T-032); phiên 28, 29/10 niêm phong không có lời giải thích (PC1 tắt máy). Xem bảng ở mục 5.
4. Head 2 ck1872 không có số test; val 200 đã được đọc nhiều lần khi so các bản, nên 99,5% là số **so sánh**, không phải ước lượng mới.
5. Câu kịch bản ghi ngưỡng "≥ 1 điểm %" của nhãn cũ, trong khi ngưỡng thật theo độ biến động từng mã. Thân bài GT vẫn dùng chữ "tăng giá / giảm giá"; 6,9% mẫu GT có chữ ngược chiều giá thật (§45c). Viết lại GT để sau capstone.
6. Fact sheet live: BCTC dùng số Q2/2026, sự kiện HOSE tới 02/10; số HĐQT trong ESG sai khoảng 38% so với PDF (T-009). Từ phiên 03/11 fact sheet lấy số BCTC mới từ Vietcap (không MD&A), PROTOCOL §8 ngày 02/11.
7. **Thời điểm dữ liệu (T-046, quyết định 02/11: giữ số, ghi rõ):** (a) MHQc 79 cột (bản chấm test 0,520) có 6/8 cột `mt_*` lấy giá Mỹ cùng ngày, tức nhìn trước tối đa một phiên Mỹ; bản live `MHQc_live` không có các cột này; chênh trên dev MHQc_live − MHQc = −0,0019 [−0,0059; +0,0025], nên số test có thể lạc quan rất nhẹ và không chấm lại. (b) Fact sheet head 2 tính khối ngoại cộng dồn 5 / 20 phiên gồm cả phiên t (8,5% fact sheet train + val; room ngoại phiên t 11,0%); giữ nguyên, ghi là hạn chế.
8. **"Bám dữ kiện" nghĩa là bám fact sheet, không phải đúng sự thật.** Chuỗi tin cậy theo nguồn: số BCTC khớp Vietcap API 98–100%; số ESG quản trị đúng khoảng 62% theo ý (T-009); khối ngoại trong fact sheet gồm phiên t ở 8,5% mẫu; tin tức lấy nguyên tiêu đề nguồn. Ví dụ FPT 30/10: fact sheet ghi "doanh thu thuần −17,1% YoY" là số Vietcap Q2/2026 đúng nguồn (16.625 → 13.789 tỷ), đứng cạnh tin 9T2026 +12,4% nên đọc như mâu thuẫn; head 2 chép đúng fact sheet, C1–C7 không bắt được (T-048).
9. **Rổ 48 mã có thiên lệch sống sót:** rổ chọn theo vốn hoá và thanh khoản hiện tại (`Stock_universe.json` có nhóm 6 mã ghi rõ "survivorship"); ITA ngừng giao dịch 25/09/2024 nên không có trong live (47 mã). Kết quả không nói được gì về mã đã rời sàn.

## 7. File và sha256

| Thứ | File | sha256 |
|---|---|---|
| Bảng train | `ready_to_train_v4_4.parquet` | `d1d3f1b74ca66dd8…` |
| Head 1 (test) | minipc `Seperate_task/results/laptop/head1_xs/preds/MHQc_Ftest.parquet` | `d988ee38e86282da…` |
| Head 1 (live) | `Seperate_task/models/MHQc_live/manifest.json` (chứa sha 25 booster) | `8b4aa7134379d1a3…` |
| Hiệu chỉnh xác suất | `Seperate_task/models/MHQc_live/calib.json` | `11d645089ba60c85…` |
| Head 2 (live từ 28/10) | `Training_model/runs/t1/h2/q15b_ck1872/lora/adapter_model.safetensors` | `0b257e72116c2688…` |
| Head 2 (test, live 22–27/10) | `Training_model/runs/t1/h2/q15b_ck800/lora/adapter_model.safetensors` | `88879593fb3ca2db…` |
| Sinh head 2 live | `New_method_training/Seperate_task/b2/gen_live_h2.py` | `456a8e60d2e4eac4…` |
| Train head 2 (chạy tiếp) | `Training_model/h2/train_h2_resume.py` | `c701a624f2235d03…` |
| Chấm head 2 | `Training_model/t1/eval_head2.py` | `f9f44991a8edf979…` |

## 8. Các mốc chính

| Ngày | Việc |
|---|---|
| 21/10 | Tách head, chia train 4 máy, nhãn v4 |
| 22/10 | Live benchmark bắt đầu; laptop train q15b tới bước 800 |
| 25/10 | Head 1 MHQc chấm test một lần (0,520); đóng băng `MHQc_final` |
| 26/10 | `MHQc_live` + hiệu chỉnh xác suất; head 2 ck800 cho live |
| 27/10 | Head 2 test một lần (97,4%); phát hiện và sửa lỗi tên lớp T-032 |
| 28/10 | Chữ hiển thị so với thị trường; chỉ giữ "mã so với thị trường"; head 2 train xong 1 epoch, đổi LoRA live sang ck1872 |
