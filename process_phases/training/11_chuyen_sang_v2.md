# 11. Chuyển T1 sang data v2 (20/10, bước 0 + 1)

**Yêu cầu:** "bắt đầu làm từ bước 0 và 1 đi. Những phần bạn cần tôi quyết thì tôi sẽ quyết theo bạn".

**Quyết định đã chọn (theo đề xuất):**
- Chọn checkpoint trên inner.
- Bỏ ESG khỏi head 1.
- Train chung 2 head một lần.
- Hoãn stacking.

## Bước 0: kiểm tra trước (CPU)
1. **Hai bộ chấm điểm cho cùng kết quả.** Chạy `metrics.py` của nhóm và `report.py` của mình trên cùng file dự đoán run2b:
   - MCC 0,0861 (cả hai);
   - baseline 0,1066;
   - chênh lệch −0,0205;
   - IC −0,0366.
   Khoảng tin cậy lệch nhau một chút vì hai bên rút mẫu ngẫu nhiên khác nhau. Kết luận: số hai bên so trực tiếp được.
2. **Fact sheet không ghi giá cụ thể.**
   - Chỉ khoảng 1,7% trong 3.000 mẫu có con số trùng giá đóng cửa, và phần lớn là trùng ngẫu nhiên.
   - Fact sheet dùng các câu tương đối ("giá cao nhất kể từ 2020", "%"). Tỷ lệ giữa các giá không bị lỗi giá điều chỉnh ảnh hưởng.
   - Kết luận: phần chữ không dính lỗi rò của cột `close`.
3. **Mốc so sánh mới:** baseline LightGBM v2 của nhóm, chép thành `runs/preds_t0_lgbm_v2.parquet` (chỉ val). bvol/bmom vẫn dùng được vì `ohlcv_window` không đổi.

## Bước 1: sửa code
| File | Thay đổi |
|---|---|
| `finstar_train/data.py` | Mặc định đọc bảng v2 + manifest v2. Đọc được mảng numpy (v2) lẫn JSON (v1). Thêm `tokens()`: ghép token_features_v2 theo `sample_id`. Thêm `select_rows()`: chia fit / inner / val / test và fold. Script T0 cũ đọc v1 qua `FINSTAR_PARQUET` + `FINSTAR_MANIFEST` |
| `t1/model_t1.py` | 11 soft token: 6 patch OHLCV + tabular_safe (6) + macro (23) + tech (22) + trade (6) + 1 token mã/ngành (embedding). Mỗi nhóm gồm giá trị + mask. Không còn esg/media/bctc |
| `t1/train_t1.py` | Đầu vào lấy macro từ token v2 (**không** dùng cột `macro_tabular` của bảng vì còn 4 ô mức). Train trên fit, chọn checkpoint trên inner, val không thấy trong lúc train. Log ghi `inner`, `inner_lm` |
| `t1/predict_t1.py` | Truyền đầu vào dạng dict. Bảng so sánh dùng `t0_lgbm_v2` + `bvol` |
| `tests/` | Test cách chia khớp giao thức của nhóm, test ghép token theo `sample_id` và mask = 0 thì giá trị = 0, test token mã có tác dụng, test không còn cột mức. **23/23 test qua** |

**Cách chia khớp đúng baseline LightGBM v2:**

| | Fit (train model) | Inner (chọn checkpoint) | Chấm |
|---|---|---|---|
| Val | 53.723 dòng, tới 28/06/2024 | 5.926 dòng, từ 08/07/2024 | val 5.358 |
| Fold 2023 | 32.123 | 76 ngày | 11.712 (từ 10/01/2023) |
| Fold 2024 | 42.923 | 100 ngày | 11.686 (từ 09/01/2024) |

**Chạy thử trên GPU (10:19–10:21):** train 40 bước (μ 0,5, 3.000 mẫu) và predict (200 mẫu, sinh 2 lời giải thích) đều exit 0. VRAM 6,9 GB.

**Hệ quả:**
- Checkpoint v1 cũ (run1, run2b, …) không nạp được vào model mới.
- Số val của các run cũ được chọn checkpoint trên chính val, nên lạc quan hơn 0,014–0,040 MCC. Không được đặt chung bảng với số v2 nếu không ghi chú.

## Chạy T1v2 đầy đủ
- Cấu hình: `v2_run1`, μ 1, lr LoRA 2e-4, lr head 1e-3, bs 16, 1 epoch, 8 lần chấm, sinh 200 lời giải thích.
- Lý do chọn: đây là công thức duy nhất từng train chung 2 head từ đầu thành công (run1). Dùng 5e-5 thì head 1 học rất chậm khi train từ đầu (run2c_lr5).
- Phương án dự phòng: nếu 2 lần chấm đầu bị sụp (chỉ đoán một lớp và inner_lm không giảm) thì chạy lại với lr 1e-4.

## Nhật ký
- 10:23 chạy `v2_run1` (pid pwsh 29004, `-File`), args đúng. Kiểm ETA ở bước ~100.
- 10:34 bước 100/3.358: 3,1 mẫu/s, còn ~4,7 giờ (train xong ~15:15, predict ~16:05). VRAM 6,9 GB.

| Lần chấm (inner) | MCC | Đoán đúng FLAT / DOWN / UP | Logloss | inner_lm | Ghi chú |
|---|---|---|---|---|---|
| 419 (11:05) | 0,025 | 0,90/0,01/0,12 | 1,0944 | 0,435 | Đang nghiêng về FLAT, chưa sụp (logloss < ln 3), lời giải thích đang học |
| 838 (11:44) | −0,009 | 0,75/0/0,24 | 1,0978 | 0,404 | Head 1 chưa học (logloss ≈ ln 3) nhưng không sụp một lớp; inner_lm giảm đều → chưa đủ điều kiện dừng, chạy tiếp |
| 1.257 (12:22) | −0,006 | 0/0,02/0,98 | 1,1025 | 0,384 | Gần như đoán toàn UP. So run1 (v1) cùng giai đoạn: 0,25 epoch MCC 0,054 (UP 0,89), 0,5 epoch 0,014, tới 0,75 epoch mới 0,072 → head 1 của T1 vốn học muộn. inner_lm giảm đều. Chạy tiếp |
| 1.676 (12:59) | **0,048** | 0,26/0,27/0,56 | 1,0971 | 0,372 | Bắt đầu học, đoán cả 3 lớp cân hơn. Lưu checkpoint |
| 2.095 (13:36) | 0,032 | 0,80/0,14/0,10 | 1,0943 | 0,363 | Nghiêng lại về FLAT; inner_lm tiếp tục giảm |
| 2.514 (14:15) | **0,061** | 0,76/0,16/0,18 | 1,0914 | 0,356 | Tốt nhất tới giờ, lưu checkpoint |
| 2.933 (14:53) | 0,046 | 0,70/0,21/0,17 | 1,0903 | 0,353 | Không lưu (thấp hơn 0,061) |
| 3.352 (15:31) | 0,060 | 0,78/0,18/0,14 | 1,0924 | 0,353 | Không lưu (0,0602 < 0,0614); bước cuối sẽ vào `last/` |
| 3.358 cuối | 0,061 | 0,78/0,18/0,14 | 1,0924 | 0,353 | 15:35 TRAIN exit 0. Checkpoint chính = bước 2.514 (inner 0,0614); `last/` = bước cuối. Predict đang chạy |

### 15:50: kết quả head 1 trên val (`v2_run1/report_val.md`, checkpoint bước 2.514 chọn trên inner, val chấm 1 lần)

| | MCC [CI] | Macro-F1 | AUC FLAT | AUC chiều [CI] | Đoán đúng F/D/U | Logloss |
|---|---|---|---|---|---|---|
| LightGBM v2 (nhóm, 5 seed) | **0,107** [0,068; 0,140] | 0,377 | 0,634 | 0,520 [0,471; 0,560] | 0,68/0,24/0,28 | 1,0821 |
| bvol (luật biến động) | 0,097 [0,056; 0,138] | 0,271 | 0,556 | 0,515 | 0,90/0/0,22 | — |
| **T1 v2_run1** | **0,059** [0,029; 0,082] | 0,345 | 0,601 | 0,477 [0,434; 0,506] | 0,66/0,20/0,25 | 1,0917 |

- So cặp với LightGBM v2: ΔMCC **−0,048 [−0,079; −0,019]**, ΔAUC chiều −0,043 [−0,075; −0,016], ΔMacro-F1 −0,032: **T1 thua rõ** (CI không chứa 0).
- Cũng thấp hơn luật biến động.
- **Không so thẳng với run1 / run2b (0,073–0,096):** số cũ chọn checkpoint trên chính val (lạc quan 0,014–0,040). v2_run1 là số T1 đầu tiên chọn công bằng.
- Đoán 3 lớp cân hơn các run cũ (DOWN 0,20, UP 0,25), nhưng không phân biệt được chiều (AUC chiều < 0,5).

### 16:30: head 2 (`v2_run1/head2_val.md`, 200 mẫu val)

| | Đạt C1–C7 | Tiêu đề khớp nhãn dự báo | C3 số bám fact sheet | Bộ kiểm chứng từ chối | Đạt trên phần giữ | ROUGE-L |
|---|---|---|---|---|---|---|
| run1 (v1) | 92,5% | 98% | 95,0% | 6,0% | 98,4% | 0,431 |
| run2b (v1) | 92,5% | 98% | 95,5% | 5,5% | 97,9% | 0,421 |
| **v2_run1** | **96,5%** | **100%** | **98,0%** | **2,0%** | 98,5% | 0,424 |

- **Lời giải thích tốt hơn rõ** so với các run cũ: lỗi chép số giảm (C3 95 → 98%), bộ kiểm chứng chỉ phải loại 2% thay vì 6%.
- Lưu ý: 200 mẫu; chọn checkpoint theo head 1 (bước 2.514, inner_lm 0,356); bản cuối `last/` (inner_lm 0,353) chưa chấm.

**Tóm tắt v2_run1:** head 1 thua LightGBM v2 rõ (0,059 so với 0,107); head 2 tốt nhất từ trước tới giờ. Đúng hướng luận văn: phần giải thích là thế mạnh, phần dự báo không hơn mô hình cây.

### 16:25: C3 trên v2, chuỗi fold 2023 → fold 2024 (pid pwsh 18792, `scratchpad/chain_folds.ps1`), cùng cấu hình v2_run1, không sinh lời giải thích. Dự kiến xong ~00:30.
- 16:26 tác vụ theo dõi (chờ ETA) bị Claude Code dừng vì RAM máy thấp. Chuỗi train fold chạy riêng (pwsh 18792) **không bị ảnh hưởng**, đang nạp dữ liệu. Không tự bật lại tác vụ theo dõi.
- 17:36 kiểm tay (người dùng hỏi): v2_f2023 bước 775/2.008, còn ~1,8 giờ. 3 lần chấm trên inner (bước 251/502/753): MCC 0 cả 3, toàn đoán 1 lớp (UP rồi DOWN); inner_lm giảm 0,443 → 0,401 → 0,379. Giống v2_run1 ở đầu (head 1 tới ~0,5 epoch mới học) → chưa đủ điều kiện dừng (inner_lm vẫn giảm).
- ~17:40 người dùng: "chạy hết năm 2023 rồi tạm dừng". Thêm cờ dừng vào `run_overnight.ps1` (file `runs/t1/STOP`: run đang chạy chạy hết, run sau bỏ qua) và tạo `runs/t1/STOP` → fold 2024 sẽ ghi SKIPPED, không chạy.

### 20:45: kết quả fold 2023 (train 16:25–19:24, predict xong 19:33; fold 2024 SKIPPED đúng theo cờ STOP)

| Lần chấm (inner, 2022) | 251 | 502 | 753 | 1.004 | 1.255 | 1.506 | 1.757 | 2.008 |
|---|---|---|---|---|---|---|---|---|
| MCC | 0 | 0 | 0 | 0 | 0 | −0,019 | 0 | 0,009 |
| Đoán | toàn UP | toàn DOWN | toàn DOWN | toàn UP | toàn UP | gần toàn DOWN | toàn UP | DOWN/UP |
| inner_lm | 0,443 | 0,401 | 0,379 | 0,369 | 0,359 | 0,350 | 0,347 | 0,346 |

- **Head 1 không học được gì ở fold 2023:** xác suất ra gần như hằng số (p_flat 0,325, p_down 0,338, p_up 0,337, độ lệch chuẩn ≈ 0), CE train ≈ ln 3 suốt run.
- Chấm trên năm 2023 (11.712 mẫu, `metrics.py` của nhóm): MCC **−0,011 [−0,025; +0,002]**, Macro-F1 0,212. LightGBM v2 cùng fold: MCC 0,092 (chưa có file dự đoán để so cặp).
- Head 2 vẫn học bình thường (inner_lm 0,443 → 0,346).
- **Ý nghĩa:** head 1 của T1 không ổn định: ở fold val học được yếu (0,059), ở fold 2023 không học được. Theo đúng giao thức C3 (cùng cấu hình cho mọi fold, không chỉnh theo fold), đây là kết quả phải báo cáo, không phải lỗi cần sửa riêng cho fold này.

### 22:02: người dùng "ok tiếp tục chạy đi" → xoá `runs/t1/STOP`, chạy riêng `v2_f2024` (pid pwsh 13228, `-File`), cùng cấu hình v2_run1/v2_f2023. Fit 42.923 mẫu → dự kiến train ~3,9 giờ, xong + predict ~02:10.

| Lần chấm f2024 (inner, cuối 2023) | MCC | Đoán đúng F/D/U | Logloss | inner_lm | Ghi chú |
|---|---|---|---|---|---|
| 335 (22:36) | 0,057 | 0,93/0/0,13 | 1,1143 | 0,453 | Nghiêng về FLAT, chưa đoán DOWN |
| 670 (23:06) | 0,000 | 0,65/0,16/0,19 | 1,0987 | 0,408 | Head 1 chưa học (logloss = ln 3) nhưng đoán cả 3 lớp; inner_lm giảm |

### 23:16: kế hoạch đêm 20→21/10 (người dùng: "nếu 2h sáng chạy xong thì cứ train tiếp theo advisor nhận xét đi. tôi sẽ đi ngủ")
- Advisor quá tải lúc 23:15 → tự chọn theo plan đã duyệt (C2 sau C3), sẽ hỏi advisor ở các điểm có kết quả.
- Chuỗi `scratchpad/chain_ablate.ps1` (pid pwsh 12576, chạy riêng): chờ `v2_f2024` ghi DONE (~02:10), rồi:
  1. `v2_abl_facts`: bỏ fact sheet, chỉ còn đầu vào số (chuỗi ngắn, ~2 giờ).
  2. `v2_abl_num`: bỏ đầu vào số, chỉ còn fact sheet (~5 giờ).
  Cùng cấu hình v2_run1 (μ 1, lr 2e-4, 1 epoch, chọn trên inner) để so cặp với v2_run1 trên val. Dự kiến xong ~09:30.
- Lý do thứ tự: C2 cho biết phần nào (số hay chữ) mang tín hiệu cho head 1; chạy run ngắn trước. Seed 2 để sau.
- Dừng: tạo `runs/t1/STOP`.
| 1.005 | 0,048 | 0,14/0,91/0 | 1,0919 | 0,384 | Nghiêng DOWN |
| 1.340 (00:05) | **0,082** | 0,55/0,07/0,54 | 1,0944 | 0,374 | Tốt nhất tới giờ, lưu checkpoint |
| 1.675 (00:35) | **0,097** | 0,41/0,54/0,24 | 1,0826 | 0,364 | Tốt nhất, lưu; logloss thấp nhất mọi run v2 |
| 2.010 (01:05) | 0,080 | 0,81/0,28/0,05 | 1,0975 | 0,356 | Không lưu (< 0,097) |
| 2.345 (01:36) | **0,116** | 0,63/0,43/0,17 | 1,0870 | 0,352 | Tốt nhất, lưu |
| 2.680 (02:05) | 0,113 | 0,65/0,42/0,15 | 1,0878 | 0,351 | Không lưu (< 0,116) |

### 02:18: kết quả fold 2024 (train 22:02–02:08, predict 02:18; checkpoint bước 2.345, inner MCC 0,116)
- Chấm trên năm 2024 (11.686 mẫu, `metrics.py` của nhóm): MCC **0,070 [0,052; 0,089]**, Macro-F1 0,342, IC theo ngày **0,093 [0,053; 0,133]**. Xác suất có phân tán thật (độ lệch chuẩn 0,03–0,05), khác hẳn fold 2023.
- LightGBM v2 cùng fold: MCC 0,047, IC 0,029 → **năm 2024 T1 cao hơn** (chưa so cặp được, thiếu file dự đoán của nhóm). Khớp quan sát của nhóm: năm 2024 mạng nơ-ron nhỉnh hơn cây.

**Tổng hợp C3 trên v2 (cùng cấu hình, chọn trên inner):**

| Fold | T1 MCC [CI] | LightGBM v2 (ensemble 5 seed) |
|---|---|---|
| 2023 | −0,011 [−0,025; +0,002] | 0,092 |
| 2024 | 0,070 [0,052; 0,089] | 0,047 |
| val | 0,059 [0,029; 0,082] | 0,107 (so cặp: T1 thua −0,048*) |
| **Trung bình** | **0,039** | **0,082** |

- T1 thắng 1/3 năm (2024), thua 2/3; trung bình thấp hơn khoảng một nửa. Head 1 của T1 **không ổn định** giữa các năm (2023 không học được).
- 02:18 chuỗi C2 tự chạy tiếp: `v2_abl_facts` bắt đầu.

### 02:25: advisor nhận xét sau C3 → đổi thứ tự đêm nay
- **Vấn đề:** fold 2023 chỉ có 1 seed. Không phân biệt được "T1 không học được năm này" với "seed 0 xui". Trung bình C3 (0,039 so 0,082) phụ thuộc vào điểm này. Nếu seed 1 học được (~0,06) thì kết luận thành "T1 ≈ LightGBM nhưng dao động nhiều hơn"; nếu cũng sụp thì là kết quả âm chắc chắn.
- **Thay đổi:** tạo `runs/t1/STOP` → chuỗi cũ chạy hết `v2_abl_facts` rồi bỏ `v2_abl_num`. Chuỗi mới (`scratchpad/chain_night2.ps1`) chờ `v2_abl_facts` xong, xoá STOP, chạy `v2_f2023_s1` (`--fold 2023 --seed 1`, cùng cấu hình; seed chỉ đổi khởi tạo LoRA + thứ tự batch, không đổi dữ liệu) rồi `v2_abl_num`.
- Dự kiến: abl_facts xong ~03:30–04:20, f2023_s1 ~07:30, abl_num ~12:30 (sang ngày; dừng được bằng STOP).
- **Lưu ý khi đọc kết quả:** run nào có xác suất gần hằng số (độ lệch chuẩn < 0,01) là "sụp", không phải "đầu vào đó quan trọng". Năm 2024 T1 thắng là so 1 seed với ensemble 5 seed, chưa so cặp.
- 02:20 chạy `chain_night2.ps1` (pid pwsh 2176), đang chờ v2_abl_facts xong.

| Lần chấm abl_facts (inner) | MCC | Đoán đúng F/D/U | Logloss | inner_lm | Ghi chú |
|---|---|---|---|---|---|
| 419 (02:35) | 0 | 0/0/1 | 1,0997 | 0,822 | Toàn UP; inner_lm cao vì không có fact sheet để chép số |
| 838 (02:51) | 0 | 0/1/0 | 1,0993 | 0,762 | Toàn DOWN; rank_ic NaN (dự báo excess hằng số) → dấu hiệu sụp như fold 2023 |
| 1.257 (03:07) | 0 | 0/1/0 | 1,1006 | 0,736 | Vẫn toàn DOWN, rank_ic NaN |
| 1.676 (03:23) | 0 | 0/0/1 | 1,1006 | 0,726 | Nửa chặng vẫn sụp (đầu ra hằng số). Không kill: còn ~1 giờ, inner_lm vẫn giảm (luật kill chưa đủ) |
| 2.095 (03:39) | 0 | 0/0/1 | 1,1000 | 0,725 | Vẫn toàn UP |
| 2.514 (03:54) | 0 | 0/0/1 | 1,0999 | 0,716 | 3/4 chặng vẫn sụp |
| 2.933 (04:10) | 0 | 0/0/1 | 1,0997 | 0,709 | Phân loại vẫn sụp, nhưng **rank_ic 0,226** (đầu ra hồi quy excess bắt đầu xếp hạng được) |
| 3.352 (04:26) | 0 | 0/0/1 | 1,0997 | 0,711 | Cuối vẫn sụp; rank_ic lại −0,030 (0,226 ở trên là dao động) |

### 04:28: kết quả `v2_abl_facts` (bỏ fact sheet, chỉ đầu vào số)
- Head 1 **sụp suốt run**: mọi lần chấm đoán 1 lớp; trên val xác suất và excess dự báo gần hằng số (độ lệch chuẩn ≤ 0,0002) → MCC val 0,000, đoán toàn UP.
- Theo lưu ý của advisor: đây là **"sụp"**, không được đọc thành "fact sheet là đầu vào quyết định". Cùng cấu hình (lr 2e-4, μ 1) đã sụp ở fold 2023 → cấu hình train head 1 của T1 **dễ sụp**; kết quả ablation này chưa dùng để kết luận phần nào mang tín hiệu.
- inner_lm 0,71 (cao vì không có fact sheet để chép số; head 2 không có ý nghĩa ở run này).
- Chuỗi cũ ghi SKIPPED cho v2_abl_num như dự kiến; chuỗi mới chuyển sang v2_f2023_s1.
- 04:29 `v2_f2023_s1` bắt đầu (`--fold 2023 --seed 1`), STOP đã xoá. Dự kiến train xong ~07:30, rồi v2_abl_num.

| Lần chấm f2023 seed 1 (inner, 2022) | MCC | Đoán đúng F/D/U | Logloss | inner_lm | Ghi chú |
|---|---|---|---|---|---|
| 251 (04:52) | 0,011 | 0,03/0/0,98 | 1,1417 | 0,444 | Gần toàn UP |
| 502 (05:14) | 0 | 0/0/1 | 1,0624 | 0,402 | Toàn UP, nhưng logloss < ln 3 (học được tỷ lệ lớp: UP chiếm 42% inner) |
| 753 (05:36) | 0,002 | 0,74/0/0,29 | 1,1295 | 0,387 | Đoán FLAT/UP, chưa học |
| 1.004 (05:58) | 0,015 | 0,22/0/0,82 | 1,0761 | 0,371 | Nửa chặng; khác seed 0 (lúc này MCC 0, toàn 1 lớp): seed 1 đoán 2 lớp nhưng chưa có DOWN |
| 1.255 (06:21) | −0,028 | 0,41/0,14/0,44 | 1,0839 | 0,363 | Đoán cả 3 lớp nhưng MCC âm |
| 1.506 (06:42) | 0,028 | 0,31/0,56/0,24 | 1,0797 | 0,356 | Tốt nhất tới giờ, lưu; seed 1 không sụp hằng số như seed 0 |
| 1.757 (07:04) | 0,015 | 0,38/0,41/0,29 | 1,0800 | 0,352 | Không lưu |
| 2.008 cuối (07:26) | 0,008 | 0,31/0,45/0,32 | 1,0742 | 0,351 | Checkpoint chính = bước 1.506 |

### 07:35: kết quả fold 2023 seed 1
- Chấm năm 2023 (11.712 mẫu): MCC **0,069 [0,049; 0,090]**, Macro-F1 0,364, IC 0,044 [−0,002; 0,090]. Xác suất phân tán thật (độ lệch chuẩn 0,03–0,05).
- **Seed 0 sụp (−0,011, đầu ra hằng số), seed 1 học được (0,069)** → sụp ở fold 2023 là do **khởi tạo ngẫu nhiên**, không phải T1 không học được năm này. Cấu hình train head 1 (lr 2e-4, μ 1) **không ổn định theo seed**.

- Hai run 2023 dùng **đúng cùng dữ liệu** (config: cùng sha256 parquet, fit 32.123, inner 3.648); `--seed` chỉ đổi khởi tạo LoRA/head và thứ tự batch. Nên khác biệt s0/s1 hoàn toàn do ngẫu nhiên khi train.
- Checkpoint s1 chọn trên inner có MCC inner chỉ 0,028 nhưng chấm năm 2023 được 0,069: inner (76 ngày) là bộ chọn yếu. Không đọc 0,069 thành "đã chọn cho đẹp".

**C3: liệt kê mọi run (sửa 07:45 theo advisor, không chọn seed đẹp):**

| Run | Fold | Seed | Sụp? (đầu ra hằng số) | T1 MCC [CI] | LightGBM v2 (ensemble 5 seed, 0 sụp) |
|---|---|---|---|---|---|
| v2_f2023 | 2023 | 0 | **Có** | −0,011 [−0,025; +0,002] | 0,092 |
| v2_f2023_s1 | 2023 | 1 | Không | 0,069 [0,049; 0,090] | 0,092 |
| v2_f2024 | 2024 | 0 | Không | 0,070 [0,052; 0,089] | 0,047 |
| v2_run1 | val | 0 | Không | 0,059 [0,029; 0,082] | 0,107 |
| v2_abl_facts | val (bỏ fact sheet) | 0 | **Có** | 0,000 | — |

- Trung bình phụ (ghi rõ là phụ): mọi run C3 0,047 (lấy TB 2 seed cho 2023: 0,053); chỉ run không sụp 0,066. LightGBM 0,082.
- **Kết luận chính: train head 1 của T1 không ổn định với cấu hình cố định** (2/5 run sụp). Hai cách đọc còn mở: "T1 gần LightGBM nhưng dễ sụp" hay "T1 kém LightGBM": quyết định bằng seed 1 ở val và 2024 (đang xếp hàng).
- Hai "thắng" ở 2024 vẫn chưa so cặp và là 1 seed so ensemble 5 seed. Không có bằng chứng head 2 ngoài val (fold không sinh lời giải thích).
- 07:35 `v2_abl_num` bắt đầu (bỏ đầu vào số, chỉ fact sheet), dự kiến xong ~12:40.

### 07:38: xếp hàng sau v2_abl_num (advisor: ưu tiên thêm seed hơn thêm ablation)
- Chuỗi `scratchpad/chain_day3.ps1` (pid pwsh 19204): chờ `v2_abl_num` DONE (~12:40) → `v2_run1_s1` (val, ~18:00) → `v2_f2024_s1` (~22:30) → `v2_abl_facts_s1` (~00:30). Cùng cấu hình, `--seed 1`, không sinh lời giải thích.
- Lý do: train không ổn định theo seed, nên mọi số 1 seed đều yếu; abl_facts sụp nên phải chạy lại mới đọc được C2. Giữ nguyên cấu hình (độ dễ sụp là một kết quả, không chỉnh giữa chừng).
- Dừng: tạo `runs/t1/STOP`.

| Lần chấm abl_num (inner) | MCC | Đoán đúng F/D/U | Logloss | inner_lm | Ghi chú |
|---|---|---|---|---|---|
| 419 (08:15) | 0 | 1/0/0 | 1,0960 | 0,433 | Toàn FLAT |
| 838 (08:52) | −0,022 | 0,02/0,53/0,41 | 1,1069 | 0,405 | Đoán DOWN/UP, MCC âm |
| 1.257 (09:30) | 0,049 | 0,17/0,25/0,66 | 1,0984 | 0,381 | Đoán 3 lớp, lưu |
| 1.676 (10:07) | 0,036 | 0,28/0,22/0,56 | 1,1005 | 0,371 | Không lưu |
| 2.095 (10:45) | 0,028 | 0,50/0,20/0,34 | 1,0984 | 0,362 | Không lưu |

### 10:52: dừng tất cả (người dùng: "thôi dừng ở checkpoint hiện tốt nhất đi. để nhóm làm lại data về ground truth")
- Dừng `v2_abl_num` ở bước ~2.175/3.358 (65%) và huỷ chuỗi chờ `chain_day3.ps1` (v2_run1_s1, v2_f2024_s1, v2_abl_facts_s1 **không chạy**). GPU trống.
- `v2_abl_num` giữ checkpoint tốt nhất: bước 1.257 (inner MCC 0,049). Chưa predict trên val (run dừng giữa chừng nên không có `last/`).
- Checkpoint còn lại: v2_run1 (bước 2.514), v2_f2023 (sụp), v2_f2023_s1 (1.506), v2_f2024 (2.345), v2_abl_facts (sụp).
- **Việc dở dang khi có data mới:** seed 1 cho val/2024 để biết train có ổn định không; chạy lại abl_facts; predict v2_abl_num nếu cần; xin file dự đoán LightGBM 2023/2024 của nhóm.
