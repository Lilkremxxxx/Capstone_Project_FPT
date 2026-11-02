# Hồ sơ dữ kiện HEAD 1 (dự báo), capstone FinSTAR

Tổng hợp 30/10/2026. Chỉ chép số từ tài liệu và file kết quả có sẵn. Không tính số mới trên split test. Chỗ tài liệu mâu thuẫn được liệt kê cả hai ở mục 9, không tự chọn.

## 0. Nguồn và quy ước

**Viết tắt nguồn:**

| Viết tắt | Đường dẫn |
|---|---|
| NK | minipc `New_method_training/Seperate_task/results/laptop/NHAT_KY_LAPTOP.md` (kèm số §) |
| HO | minipc `Seperate_task/HANDOFF_2026-10-24b_laptop_head1_mhqc.md` |
| HT | minipc `Seperate_task/HUONG_TIEP_2026-10-27.md` |
| XS | minipc `Seperate_task/results/laptop/head1_xs/` (csv, log, preds) |
| BK | minipc `Seperate_task/results/laptop/head1/` (bakeoff laptop: `README.md`, `summary.csv`, `ranking_3fold.csv`) |
| CP | PC1 `Training_model/runs/head1/compare.md` (+ `summary.csv`, `summary_lgbm.csv`) |
| FZ | PC1 `Training_model/runs/FROZEN.md` |
| RT | PC1 `Training_model/runs/report_test.md` |
| AB | PC1 `New_method_training/Seperate_task/ablation/RESULTS.md` (+ `leak.csv`, `logo_*.csv`) |
| EM | PC1 `New_method_training/26_10_2026_Data_method/eval_mhqc/RESULTS.md` (+ `auc.csv`, `paired.csv`) |
| TB | PC1 `Training_model/task_board.md` |
| TK | XS `TONG_KET_HEAD1_DATA_2026-10-23.md` |
| BC | minipc `~/FPT_Capstone/BAO_CAO_CHINH.md` (cập nhật 30/10) |
| RS | PC1 `research/2026-10-26_data_tang_metric_head1.md` |

**Quy ước:**
- KTC = khoảng tin cậy 95%, bootstrap khối 5 phiên (cách tính ở mục 6). "TB" = trung bình 3 fold dev.
- 3 fold dev: F2023, F2024, Fval. Fold năm Y: base = dòng train năm < Y; chấm dòng train năm Y bỏ 5 phiên đầu. Fval: base = toàn train; chấm split val. Inner = 10% ngày cuối của base; fit kết thúc 5 phiên trước inner (`laptop_head1/bakeoff.py::fold_split`).
- **Luật §10 (dùng lại ở hầu hết thí nghiệm, chốt trước khi chạy, NK §10):** biến thể "thắng" nếu AUC UP/DOWN TB 3 fold tăng **≥ +0,005** VÀ tốt hơn ở **≥ 2/3 fold**. Không đạt = hoà. Kèm KTC ghép cặp.
- Mã lớp: `label_direction` −1 = FLAT, 0 = DOWN, 1 = UP. Thứ tự xác suất: FLAT, DOWN, UP (`CLASSES`, `data.LABEL_MAP`).

**Kích thước fold (BK README §3; XS `test_once.log`):**

| Fold | fit | inner | eval |
|---|---|---|---|
| F2023 | 31.128 (06/02/2020..08/09/2022) | 3.648 (16/09/2022..30/12/2022) | 11.712 (10/01/2023..29/12/2023) |
| F2024 | 41.928 (..02/08/2023) | 4.800 (10/08/2023..29/12/2023) | 11.686 (09/01/2024..31/12/2024) |
| Fval | 52.728 (..28/06/2024) | 5.926 (08/07/2024..31/12/2024) | 5.358 (09/01/2025..30/06/2025; 114 ngày) |
| Ftest | 57.578 (1.202 ngày, ..21/11/2024) | 6.439 (137 ngày, 29/11/2024..30/06/2025) | 13.959 (297 ngày, 08/07/2025..16/09/2026) |

Dữ liệu: `ready_to_train_v4_4.parquet`, sha `d1d3f1b74ca66dd8…` (NK §10). Token: `token_features_v3_oblag1`, sha `d0c512b1…`.

---

## 1. Sổ thí nghiệm đầy đủ

Mỗi § một dòng. Dòng không phải thí nghiệm ghi "không thí nghiệm". Nhật ký đánh số không theo thứ tự thời gian (có 2 §7, §6 sau §7, §20c/§23c ghi sau §23b, §20d ghi sau §41c); bảng này xếp theo số §.

### 1.1 Trước thí nghiệm (§1–§9)

| § | Ngày | Nội dung |
|---|---|---|
| 1–7 | 22–23/10 | Việc được giao, môi trường, head 2 `q15b` (không thuộc phạm vi head 1). Việc 1 bakeoff: 180 run, tốt nhất hoà LightGBM (0,541 so với 0,539); `ob_lag1` tốt hơn `no_ob` |
| 8 | 23/10 | Hướng mới: nâng head 1 bằng dữ liệu. Lý do: mọi model quanh AUC 0,52–0,55, LightGBM Fval ~0,50. Nút thắt là thông tin. Kế hoạch: đặc trưng mặt cắt, lịch sự kiện, room t−1 |
| 9 | 23/10 | Chẩn đoán IC hạng trong ngày, chỉ train (58.894 dòng, 1.230 ngày) + 5 subagent research. Số: `obi5` 0,039, `szr5` 0,042, `size` −0,050, `beta60` 0,043. `beta60` IC +0,19 tuần tăng, −0,14 tuần giảm. **Vi phạm nhỏ:** `diag_events.py` lỡ xem val (164 dòng) |

### 1.2 Thí nghiệm §10–§23b (23/10/2026)

| § | Giả thuyết | Luật chốt trước | Biến thể | Mốc | Kết quả AUC F2023 / F2024 / Fval (TB) và ΔAUC [KTC] | Đạt? | Quyết định |
|---|---|---|---|---|---|---|---|
| 10, 10b | Hạng / trừ trung vị ngày / trừ trung vị ngành và nhãn hạng thêm thông tin | §10 | A_ob, A_no (mốc); B_ob, B_no (+88 cột); C_ob (bỏ bản tuyệt đối); D_ob (bỏ macro); E_ob (nhãn hạng Gauss) | A cùng biến thể sổ lệnh | A_ob 0,5795/0,5233/0,5000 (0,5343). A_no 0,5806/0,5151/0,4966 (0,5308). B_ob 0,5794/0,5144/0,5028 (0,5322). C_ob 0,5807/0,5182/0,4958 (0,5316). D_ob 0,5661/0,5068/0,5246 (0,5325). E_ob 0,5801/0,5104/0,5004 (0,5303). B_no 0,5806/0,5072/0,4920 (0,5266). Δ TB: B_ob −0,0021; C_ob −0,0027; D_ob −0,0018 (Fval +0,0246 [−0,000; +0,050]); E_ob −0,0040; B_no −0,0042 | Không (hoà) | Giữ đặc trưng gốc |
| 11, 11b | Lịch GDKHQ Vietcap IQ (756 sự kiện / 46 mã) nâng AUC | §10; kết luận chính dựa F2023 + F2024 | F_ob, F_no (+7 cột `ev.*`) | A_ob, A_no | F_ob 0,5785/0,5222/0,4923, Δ −0,0010 [−0,004; +0,002] / −0,0011 [−0,005; +0,003] / −0,0077 [−0,021; +0,006]. F_no 0,5803/0,5164/0,4914, Δ −0,0003 [−0,005; +0,004] / +0,0013 [−0,002; +0,005] / −0,0052 [−0,019; +0,009] | Không (hoà) | Tín hiệu thật nhưng hiếm; dùng overlay hoặc head 2. Cổ tức CP trong 5 phiên: F2023 UP 60% / DOWN 15% (n 65), F2024 52%/34% (58), Fval 55%/25% (20) |
| 12, 12b | Luật overlay v1: `ev.stock_ratio5 > 0` → TĂNG; `ev.sess_since_ex ≤ 3` → GIẢM | Không tham số; mô tả, không độc lập (đặt sau khi xem tập con §11b) | A_ob + luật | A_ob | Đúng chung 0,3857→0,3865 [−0,0016; +0,0041] / 0,3630→0,3639 [−0,0015; +0,0033] / 0,3382→0,3412 [+0,0009; +0,0052]. AUC 0,5795→0,5824 / 0,5233→0,5248 / 0,5000→0,5078. MCC 0,080→0,081 / 0,017→0,018 / 0,025→0,029 | Mô tả | Tăng nhỏ cùng chiều 3 fold; cần xác nhận test/live. Thử nhanh "chỉ báo khi tự tin": top 10% đúng 0,605 / 0,585 / 0,493 |
| 13, 13b | Ensemble nhiều họ model | §10 so A_ob; ghi trước thiên lệch chọn model | ENS2 (LightGBM + PatchTST); ENS3 (+ GRU); TB hạng trong ngày | A_ob | ENS2 0,5812/0,5205/0,5221, Δ +0,002 [−0,012; +0,015] / −0,003 [−0,016; +0,010] / +0,022 [−0,001; +0,044], TB +0,0070, 2 fold. ENS3 0,5767/0,5191/0,5326, Δ −0,003 [−0,022; +0,016] / −0,004 [−0,020; +0,013] / +0,033 [−0,009; +0,072], TB +0,0085, 1 fold | ENS2 đạt; ENS3 không | ENS2 là ứng viên "bảo hiểm"; phần tăng gần như toàn bộ từ Fval |
| 14 | Đường học theo số mã train | Không luật (mô tả) | 16 / 32 / 48 mã, chấm 16 mã cố định, 3 cách chia × 3 seed | — | 16 mã 0,5629/0,5036/0,5035 (0,5233); 32 mã 0,5730/0,5149/0,4970 (0,5283); 48 mã 0,5795/0,5213/0,4916 (0,5308) | Mô tả | Đề xuất thêm mã; chờ duyệt |
| 15, 15b | Thêm mã HOSE chỉ để train | §10 cho PX − P48. Thắng thì làm bản đủ, không thì dừng | P48 (R = tech + trade + macro + cal, 54 cột); PX (+83 mã, 23.174 dòng) | P48 | P48 0,5571/0,5071/0,5735 (0,5459). PX 0,5451/0,5315/0,5506 (0,5424). Δ −0,0119 [−0,029; +0,003] / +0,0244 [+0,010; +0,040] / −0,0229 [−0,043; −0,002], TB −0,0035, 1 fold | Không | Dừng hướng thêm mã. **Phát hiện phụ:** bỏ `ticker` cứu Fval: ticker 0,5631/0,5145/0,5617 (0,5464); ticker + sector 0,5574/0,5082/0,5698 (0,5451) |
| 16, 16b | Xử lý macro cho tốt hơn | §10 so M0 cùng nền; M4 là đối chứng | M0 thô; M1 bỏ; M2 gọn 4 cột; M3 chỉ tương tác; M4 trộn ngày; M5 min_leaf 1000; 2 nền (đủ, bỏ ticker) | M0 | Nền đủ: M0 0,5343; M1 0,5332 (−0,001/2); M2 0,5289 (−0,005/1); M3 0,5329 (−0,001/2); M4 0,5362 (+0,002/2); M5 0,5360 (+0,002/2). Nền bỏ ticker: M0 0,5631/0,5145/0,5617 (0,5465); M1 0,5340 (−0,012/0); M2 0,5400 (−0,007/1); M3 0,5345 (−0,012/1); M4 0,5385 (−0,008/0); M5 0,5427 (−0,004/1) | Không | Giữ macro thô |
| 17, 17b | Train lại theo quý + ensemble ổn định hơn | §10; so sánh sạch: Q_nt−S_nt, Q_ob−A_ob | S_nt, Q_nt, Q_ob, E_S, E_Q | S_nt, A_ob | S_nt 0,5631/0,5145/0,5617 (0,5465). Q_nt 0,5533/0,5288/0,5585 (0,5469). Q_ob 0,5697/0,5335/0,4845 (0,5292). E_S 0,5664/0,5176/0,5592 (0,5477). E_Q 0,5593/0,5289/0,5581 (0,5488). Q_nt−S_nt −0,010 [−0,026; +0,006] / +0,014 [+0,002; +0,028] / −0,003 [−0,015; +0,009], +0,0004/1. Q_ob−A_ob −0,010 [−0,025; +0,005] / +0,010 [−0,001; +0,022] / −0,016 [−0,037; +0,009], −0,005/1. S_nt−A_ob Fval +0,062 [+0,032; +0,095], +0,012/1. E_S−A_ob +0,0135/1. E_Q−A_ob +0,0145/2 | Q_nt hoà; Q_ob không; E_Q đạt về số, có thiên lệch | Ứng viên lúc đó: E_Q hoặc E_S (đã thay ở §32, §34) |
| 18, 18b | Lọc đặc trưng bằng null importance | §10 so S_nt, chọn chỉ trên fit + inner | N90 (36–45 cột); K20 (20 cột) | S_nt (79 cột) | N90 0,5617/0,5141/0,5611 (0,5456), −0,0008/0. K20 0,5546/0,5012/0,5479 (0,5346), −0,0119/0 | Không | Giữ đủ cột trừ ticker. 31 cột vượt null cả 3 fold |
| 19, 19b | Chấm bằng danh mục long-only có phí | Không luật thắng/thua (mô tả) | A_ob, S_nt, Q_nt, E_Q, ENS2, PatchTST, momentum5 | Rổ 48 mã | Xem mục 5.1 | Mô tả | Chỉ Q_nt dương cả 3 giai đoạn sau phí 0,4%; t-stat từng năm < 2 |
| 20, 20b | Sắc thái tin thật (tone) | §10; gold 100 bài | §20: T_nt, T_ob. §20b thử model cục bộ: Jev 5 mức κ 0,17; Jev 3 mức 0,20; FinBERT 0,21; `growth_direction_fixed` 0,48 | S_nt, A_ob | §20b: Jev, FinBERT không đủ tốt. Kết quả LightGBM ở §20c | — | Chờ nhãn Gemini |
| 21 | Kết thúc phiên 23/10 | không thí nghiệm | | | | | |
| 22, 22b | Thay đổi sở hữu từ tin | §10; Fval sạch hơn | O_nt, O_ob (+4 cột) | S_nt, A_ob | O_nt−S_nt −0,0016 [−0,006; +0,003] / +0,0007 [−0,005; +0,006] / −0,0079 [−0,017; +0,002], −0,0029/1. O_ob−A_ob −0,0049 [−0,008; −0,001] / +0,0012 [−0,003; +0,005] / +0,0175 [+0,001; +0,034], +0,0046/2 | Không (O_ob thiếu 0,0004) | Không nới luật; dùng cho head 2. Đơn biến train: giảm sở hữu UP 43,4 / DOWN 32,2 |
| 23, 23b | Mạng nhỏ attention đọc từng bài tin | NEWS đạt §10 so NUM **và** TB hơn PLACEBO | NUM, NEWS, PLACEBO | NUM | NUM 0,5738/0,5245/0,5293 (0,5425). NEWS 0,5520/0,5245/0,5280 (0,5348). PLACEBO 0,5491/0,5248/0,5269 (0,5336). NEWS−NUM −0,0218 [−0,042; −0,003] / 0,0000 [−0,011; +0,010] / −0,0013 [−0,017; +0,013], −0,0077/0. PLACEBO−NUM −0,0247 [−0,044; −0,006] / +0,0003 / −0,0024, −0,0089/1 | Không | Tin không thêm thông tin kể cả với mạng nơ-ron; NEWS ≈ PLACEBO |

### 1.3 Thí nghiệm §20c–§36b (24/10/2026)

| § | Giả thuyết | Luật chốt trước | Biến thể | Mốc | Kết quả AUC và ΔAUC [KTC] | Đạt? | Quyết định |
|---|---|---|---|---|---|---|---|
| 20c | Sắc thái Gemini (21.389 tiêu đề, κ có trọng số 0,80) | §10 | T_nt, T_ob (+6 cột) | S_nt, A_ob | T_nt 0,5668/0,5154/0,5625; Δ +0,0036 [−0,000; +0,007] / +0,0009 [−0,003; +0,004] / +0,0008 [−0,007; +0,010], +0,0018/3. T_ob 0,5799/0,5250/0,4940; Δ +0,0005 [−0,002; +0,003] / +0,0017 [−0,003; +0,006] / −0,0060 [−0,021; +0,007], −0,0013/2 | Không (hoà) | Tone dùng cho head 2 |
| 23c | Mạng đọc tin + tone | Luật §23 | NUM, NEWS, PLACEBO (+ one-hot tone) | NUM | NUM 0,5841/0,5217/0,5339 (0,5466). NEWS 0,5768/0,5345/0,5343 (0,5485). PLACEBO 0,5608/0,5335/0,5382 (0,5442). NEWS−NUM −0,0074 [−0,019; +0,003] / +0,0128 [−0,000; +0,026] / +0,0004 [−0,017; +0,018], +0,0019/2. PLACEBO−NUM −0,0233 [−0,041; −0,006] / +0,0118 [+0,004; +0,020] / +0,0043 [−0,013; +0,023], −0,0024/2 | Không | Nhiễu seed ±0,01 mỗi fold lớn hơn hiệu ứng |
| 24 | Kết thúc phiên 24/10 | không thí nghiệm | | | | | |
| 25, 25b | Sắc thái chung thị trường | §10; đơn biến: IC beta tăng dần theo nhóm và đúng ≥ 4/5 năm | M_nt, M_ob (+6 cột) | S_nt, A_ob | IC beta theo tam phân vị: 0,027 / 0,028 / 0,020. M_nt−S_nt −0,0023 [−0,010; +0,006] / −0,0005 / −0,0004, −0,0010/0. M_ob−A_ob −0,0031 [−0,007; +0,002] / −0,0016 / −0,0130 [−0,027; +0,001], −0,0059/0 | Không | Không thử thêm |
| 26, 26b | Thư viện pattern 13 × 7 = 91 ứng viên | Đúng > 0,5 (KTC loại 0,5) và hơn S_nt ở ≥ 2/3 fold; giữ pattern: n ≥ 100, \|edge\| ≥ 0,08 | Overlay theo pattern giữ được | S_nt cùng dòng | Giữ 25/17/16 pattern. Dòng bật 2.537 (21,7%) / 1.054 (9,0%) / 364 (6,8%). Đúng 0,498 [0,477; 0,522] / 0,567 [0,531; 0,601] / 0,512 [0,455; 0,577]. S_nt 0,534 / 0,532 / 0,543. Chênh −0,035 [−0,071; +0,001] / +0,034 [−0,011; +0,085] / −0,031 [−0,109; +0,053] | Không (1/3) | Chỉ E1 (sắp GDKHQ cổ tức CP → TĂNG, đúng 0,81/0,60/0,69, n 48/50/16) đứng vững. Không chi quota Gemini |
| 27, 27b | Công bố HOSE về dòng tiền | Đúng ≥ 4/5 năm train và Fval đúng > 0,5 | H1 mua CP quỹ → TĂNG; H2 bán → GIẢM; H3 niêm yết bổ sung → GIẢM | S_nt cùng dòng | H1 2/5 năm, Fval 0,20 (5 dòng). H2 4/4 năm, Fval 0 dòng. H3 4/5 năm, Fval 0,477 [0,389; 0,561] (130 dòng), S_nt 0,539 | Không | Không thêm nguồn tin |
| 28 | Kết thúc phiên tối 24/10; kết luận chung: mọi dạng tin không vượt luật | không thí nghiệm | | | | | |
| 29 | Tín hiệu nằm ở ngày nào | Không luật (mô tả) | Điểm S_nt, A_ob với excess từng ngày | — | Xem mục 5.3 | Mô tả | Tín hiệu trải đều; không đoán đệ quy |
| 30, 30b | Trần / sàn (±7%) | Đúng ≥ 4 năm train (F2: ≥ 3/4), Fval đúng > 0,5 và hơn S_nt | F1 sàn → GIẢM; F2 sàn kép → GIẢM; F3 trần → TĂNG | S_nt cùng dòng | F1 3/5 năm, Fval 0,509 [0,467; 0,610], S_nt 0,447. F2 2/4 năm, 0,543 [0,391; 0,690], 0,457. F3 5/5 năm, edge +0,24…+0,27, 0,600 [0,532; 0,719], S_nt 0,640. Bỏ dòng khoá: S_nt 0,5600/0,5127/0,5631 | Không | Trần: model đã học, phần lớn không mua được ở giá trần; báo thêm AUC `limit_lock_t = 0` |
| 31, 31b | Nhiều kỳ hạn h = 1..5 làm mục tiêu | §10 so S_nt | MH (TB hạng 5 model) | S_nt | H1 0,5535/0,5526/0,5383 (0,5481); H2 0,5592/0,5490/0,5501 (0,5528); H3 0,5651/0,5421/0,5421 (0,5498); H4 0,5606/0,5367/0,5301 (0,5425); H5 0,5631/0,5145/0,5617 (0,5464); MH 0,5747/0,5451/0,5602 (0,5600). MH−S_nt +0,0116 [−0,006; +0,032] / +0,0306 [+0,020; +0,042] / −0,0015 [−0,028; +0,029], +0,0136/2 | **Đạt** | Lần đầu đạt luật không nhờ Fval. Sau phát hiện nhãn lệch (§33) |
| 32, 32b | Ghép nhiều kỳ hạn với train lại theo quý và PatchTST | §10 cho E_MHQ−E_Q | MHQ, E_MHQ, E_MH | E_Q | MHQ 0,5624/0,5587/0,5586 (0,5599). E_MH 0,5738/0,5350/0,5550 (0,5546). E_MHQ 0,5679/0,5429/0,5537 (0,5548). E_MHQ−E_Q +0,0086 [−0,002; +0,021] / +0,0140 [+0,006; +0,023] / −0,0044 [−0,019; +0,013], +0,0061/2. MHQ−Q_nt +0,0091 / +0,0300 [+0,015; +0,045] / +0,0001, +0,0131/3 | **Đạt** | PatchTST làm kém đi; đề xuất ứng viên MHQ (thiên lệch chọn ghi rõ) |
| 33, 33b | Thêm h = 10, 20; chuyên gia lợi suất riêng trung tính beta. Trước khi chạy sửa nhãn §31 (MHc) | §10 cho từng phép so | MH7, MHR, MH+R; mốc MHc (XMH) | MHc | MHc 0,5713/0,5320/0,5772 (0,5602). MH7 0,5743/0,5187/0,5580 (0,5503). MHR 0,5131/0,5448/0,5192 (0,5257). MH+R 0,5482/0,5411/0,5506 (0,5466). MH7−MHc +0,0030 / −0,0134 [−0,020; −0,007] / −0,0192 [−0,030; −0,010], −0,0098/1. MHR−MHc −0,0582 [−0,098; −0,017] / +0,0128 / −0,0580 [−0,089; −0,026], −0,0345/1. MH+R−MHc −0,0231 / +0,0091 / −0,0266, −0,0135/1. MHc−S_nt +0,0081 [−0,005; +0,022] / +0,0175 [+0,009; +0,027] / +0,0155 [−0,004; +0,037], +0,0137/3 | Không (MH7, MHR, MH+R) | Giới hạn h ≤ 5; giữ MHc. H10 0,553/0,493/0,519; H20 0,560/0,478/0,464 |
| 34, 34b | MHQ với nhãn đã sửa | §10: MHQc−Q_nt. Đạt thì là ứng viên cuối | MHQc, E_MHQc, E_MHc | Q_nt, E_Q, E_S | **MHQc 0,5642/0,5446/0,5749 (0,5612)**, năm tệ nhất 0,5446. E_MHQc 0,5679/0,5348/0,5627 (0,5551). MHQc−Q_nt +0,0109 [−0,004; +0,027] / +0,0158 [+0,004; +0,027] / +0,0164 [−0,004; +0,037], **+0,0144/3**. E_MHQc−E_Q +0,0086 [+0,003; +0,016] / +0,0059 / +0,0046, +0,0063/3. E_MHc−E_S +0,0044 / +0,0107 [+0,006; +0,017] / +0,0067, +0,0073/3 | **Đạt** | **Ứng viên cuối: MHQc** (phụ MHc). PatchTST vẫn làm kém đi |
| 35, 35b | DoubleEnsemble cho LightGBM | §10 cho từng phép so | DE_H5, DE_MH | S_nt, MHc | DE_H5 0,5500/0,5157/0,5621 (0,5426), −0,0131 [−0,031; +0,007] / +0,0012 [−0,007; +0,010] / +0,0004 [−0,030; +0,031], −0,0038/2. DE_MH 0,5725/0,5311/0,5715 (0,5584), +0,0013 [−0,008; +0,010] / −0,0009 [−0,007; +0,004] / −0,0057 [−0,023; +0,011], −0,0018/1 | Không | Bỏ |
| 36, 36b | Cổng chế độ thị trường mềm | §10 GATE−MHc; phụ GATE−SPLIT50 > 0 | GATE, SPLIT50, ORACLE (chẩn đoán) | MHc | GATE 0,5792/0,5131/0,5612 (0,5512). SPLIT50 0,5362/0,5315/0,5303 (0,5327). ORACLE 0,6314/0,5673/0,6078 (0,6022). GATE−MHc +0,0079 [−0,005; +0,021] / −0,0189 [−0,029; −0,009] / −0,0160 [−0,033; +0,002], −0,0090/1. ORACLE−MHc +0,0601 [+0,029; +0,092] / +0,0353 [+0,002; +0,071] / +0,0306 [+0,010; +0,052], +0,0420/3 | Không | Bỏ GATE. Cổng đoán chiều thị trường AUC ~0,50–0,60 |

### 1.4 Thí nghiệm §37–§45 (25–27/10/2026)

| § | Ngày | Giả thuyết | Luật chốt trước | Biến thể | Mốc | Kết quả | Đạt? | Quyết định |
|---|---|---|---|---|---|---|---|---|
| 37, 37b | 25/10 | Cổng v2 với 17 đặc trưng sức khoẻ thị trường | Bước a: AUC inner ≥ 0,60 ở cả 15 ô (h × fold). Đạt mới chạy bước b | LGB_M, LGB_MM, LR_M, LR_MM; đối chứng LGB_OLD | — | TB 0,490 / 0,532 / 0,525 / **0,593** / 0,522; số ô ≥ 0,60: 1 / 1 / 4 / **6** / 1 | Không (bước a) | Dừng hướng cổng; không chạy bước b |
| 38, 38b | 25/10 | Chấm test một lần | KTC trên 0,5 thì có kỹ năng; MHQc−Q_nt > 0 thì nhiều kỳ hạn giúp | MHQc; bối cảnh MHc, Q_nt, S_nt, A_ob | Q_nt, A_ob, MHc | Xem mục 4. **MHQc 0,5202 [0,497; 0,544]**; MHQc−Q_nt +0,0143 [+0,002; +0,027] | Kỹ năng: chưa chứng minh. Nhiều kỳ hạn: có | Không đổi gì sau khi thấy số |
| 39, 39b | 25/10 | Đóng băng MHQc_final | Không luật | 25 booster | — | fit ~70.100 dòng, best_iter 78–317 | Xong | Sau thay bằng MHQc_live (EM) |
| 40, 40b | 25/10 | Thêm 83 mã cho MHc với đủ đặc trưng, ngành ICB | §10; Fval đã mòn, chỉ là gợi ý | MHX | MHc | MHX 0,5714/0,5447/0,5706 (0,5622). Δ +0,0001 [−0,010; +0,012] / +0,0127 [+0,003; +0,023] / −0,0066 [−0,020; +0,006], +0,0021/2 | Không | Giữ 48 mã, dừng hướng thêm mã |
| 41, 41b | 25/10 | 11 đặc trưng cấp ngành | §10 | MHS | MHc | MHS 0,5738/0,5284/0,5731 (0,5584). Δ +0,0025 [−0,004; +0,009] / −0,0036 [−0,013; +0,006] / −0,0041 [−0,012; +0,004], −0,0017/1 | Không | Bỏ MHS |
| 41c | 25/10 | Mô tả: mã biến động cùng ngành hay một mình | Không luật | — | — | Tăng một mình, ngành giảm ≥ 1%: DOWN 44,1%, trung vị −0,37% (463 dòng). Không ổn định theo năm | Mô tả | Không chọn model |
| 20d | 25/10 | Mô tả: tin rất xấu / rất tốt hôm nay | Không luật | — | — | Rất xấu (503 dòng): DOWN 42,7 / UP 33,8; đúng chiều 4/5 năm. Rất tốt (764): UP 39,9 / DOWN 38,1 | Mô tả | Cờ rủi ro / head 2 |
| 42, 42b | 25/10 | Tách 2 model nhị phân UP / DOWN | §10 | MHB | MHc | MHB 0,5736/0,5344/0,5679 (0,5586). Δ +0,0023 [−0,003; +0,007] / +0,0024 [−0,001; +0,006] / −0,0093 [−0,019; +0,000], −0,0016/2 | Không | 12/15 đặc trưng quan trọng trùng nhau |
| 43 | 25/10 | Gộp file kế hoạch, chọn kiến trúc lai | không thí nghiệm | | | | | Sau đổi theo §44 |
| 44, 44b | 25/10 | 5 chuyên gia nhẹ + bộ kết hợp | §10 so MHc; cổng bậc 3: META đạt §10 so EQ | EQ, EQ5, META_LR, META_GBM | MHc, EQ | EQ 0,5800/0,5451/0,5380 (0,5544), −0,0058/2 (+0,009 [−0,006; +0,024], +0,013 [−0,005; +0,030], −0,039 [−0,062; −0,013]). EQ5 0,5762/0,5448/0,5242 (0,5484), −0,0117/2. META_LR 0,5624/0,5267/0,5544 (0,5478), −0,0123/0; so EQ −0,0066/1. META_GBM 0,5426/0,5016/0,5321 (0,5255), −0,0347/0; so EQ −0,0289/0 | Không | Không làm Transformer kết hợp. T1 về phương án A |
| 45, 45b | 27/10 | Đoán giá thật (`label_abs_5d`) | (i) độ chính xác 3 lớp hơn mốc ngây thơ tốt nhất ≥ 2/3 fold; (ii) AUC gộp TB ≥ 0,53 | ABS | MAJ, MOM, MKT, REL | Xem mục 5.4 | Không | Không dùng ABS |
| 45c | 27/10 | Ghi nhận GT head 2 viết "tăng giá" cho nhãn so sánh | Không luật | — | — | 6,9% mẫu ngược chiều giá thật; 55,6% có cụm so sánh thị trường | Mô tả | Đề xuất đổi cách viết |

### 1.5 Thí nghiệm ngoài nhật ký laptop (PC1, 26/10/2026)

| Mã | Giả thuyết | Luật chốt trước | Kết quả | Đạt? | Nguồn |
|---|---|---|---|---|---|
| MHQc tái lập | Chạy lại trên PC1 | Lệch ≤ 0,005 | 0,5642 / 0,5446 / 0,5749 (0,5612); lệch ≤ 0,0005 | Đạt | EM |
| MHQc_ext | +15 cột `ext_*` (CafeF: tự doanh, thoả thuận, room...) | §10 so MHQc | 0,5464 / 0,5380 / 0,5736 (0,5527). Δ −0,0178 [−0,029; −0,009] / −0,0066 [−0,013; +0,000] / −0,0013 [−0,010; +0,008], −0,0085, 0/3 | Không | EM |
| MHQc_live | Bỏ 14 cột không dựng được | Không kém hơn: Δ TB ≥ −0,005 | 0,5621 / 0,5444 / 0,5720 (0,5595). Δ −0,0020 [−0,009; +0,006] / −0,0002 [−0,006; +0,005] / −0,0029 [−0,011; +0,004], −0,0017 | Đạt | EM |
| T-028 | Hiệu chỉnh xác suất | Chỉ mô tả, luật nhãn argmax chốt trước | Xem mục 3.7 | — | EM, `b2/calib_report.csv` |
| T-029 | Ablation + minh hoạ rò rỉ | Chỉ mô tả, không đổi model | Xem mục 5.2 | — | AB |

---

## 2. Mọi kiến trúc đã thử cho head 1

### 2.1 LightGBM nền (tham số chung)

`run_xs.PARAMS` (y hệt `exp_text_v2/lgbm_text.PARAMS` và BASELINE_README của nhóm):

| Tham số | Giá trị |
|---|---|
| objective | multiclass, num_class 3 |
| num_leaves | 31 |
| learning_rate | 0,03 |
| min_data_in_leaf | 200 |
| feature_fraction | 0,8 |
| bagging_fraction / bagging_freq | 0,8 / 1 |
| lambda_l2 | 1,0 |
| số vòng tối đa | 3.000 |
| dừng sớm | 100 vòng trên inner (multi_logloss) |
| cân lớp | `w = len(fit) / (3 · count)`, áp cho cả fit và inner |
| seed | 5 seed 0..4, TB xác suất |
| num_threads | 8 (`LGB_THREADS`) |

Mọi biến thể LightGBM dùng tham số này trừ chỗ ghi khác. Đầu ra p_flat, p_down, p_up; `pred_excess` = p_up − p_down.

### 2.2 Bảng tên model (mọi tên preds)

| Tên | Nghĩa | Cấu hình | Kết quả chính (AUC F2023/F2024/Fval, TB; test nếu có) | Nguồn |
|---|---|---|---|---|
| A_ob | LightGBM mốc, đặc trưng `ob_lag1`, có `ticker` + `sector` | 80 cột (79 + ticker) | 0,5795/0,5233/0,5000 (0,5343); test 0,5079 | NK §10b, §38b |
| A_no | Như A_ob, biến thể `no_ob` (bỏ 8 cột) | 72 cột | 0,5806/0,5151/0,4966 (0,5308) | §10b |
| B_ob / B_no | A + cột mặt cắt (`xs_rank`, `xs_dm`, `sec_dm`, `px.*`) | 168 / 139 cột | 0,5322 / 0,5266 | §10b |
| C_ob | B_ob bỏ bản tuyệt đối của tech/trade | 140 cột | 0,5316 | §10b |
| D_ob | B_ob bỏ macro | 145 cột | 0,5325 | §10b |
| E_ob | Đặc trưng B_ob, nhãn hạng Gauss trong ngày, hồi quy L2; xác suất qua logistic trên inner | 168 cột | 0,5303 | §10b |
| F_ob / F_no | A + 7 cột `ev.*` | 87 cột (F_ob) | F_ob 0,5785/0,5222/0,4923 | §11b |
| A_ob+rule | A_ob + luật overlay v1 | không tham số | AUC 0,5824/0,5248/0,5078 | §12b |
| ENS2 / ENS3 | TB hạng A_ob + PatchTST (5 seed) / + GRU (3 seed) | trọng số đều | ENS2 0,5812/0,5205/0,5221 | §13b |
| P48 / PX | LightGBM 54 cột (tech, trade, macro, cal), không ticker, sector, tab, media; PX thêm 83 mã khi fit | | 0,5459 / 0,5424 | §15b |
| S_nt | A_ob bỏ `ticker`, tĩnh; = H5; = M0 nền bỏ ticker | 79 cột | 0,5631/0,5145/0,5617 (0,5465); test 0,5180 | §17b, §38b |
| Q_nt | S_nt train lại đầu mỗi quý | 79 cột | 0,5533/0,5288/0,5585 (0,5469); test 0,5059 | §17b, §38b |
| Q_ob | A_ob train lại theo quý | 80 cột | 0,5697/0,5335/0,4845 (0,5292) | §17b |
| E_S / E_Q | TB hạng S_nt / Q_nt + PatchTST 5 seed | | 0,5477 / 0,5488 | §17b |
| SEL_S_nt, SEL_N90, SEL_K20 | S_nt; lọc null importance N90; top 20 | 79 / 36–45 / 20 cột | 0,5465 / 0,5456 / 0,5346 | §18b |
| T_nt, T_ob | + 6 cột tone | không lưu preds | T_nt +0,0018/3 fold | §20c |
| O_nt, O_ob | + 4 cột sở hữu | không lưu preds | O_ob +0,0046/2 fold | §22b |
| M_nt, M_ob | + 6 cột sắc thái thị trường | không lưu preds | −0,0010/0; −0,0059/0 | §25b |
| M0..M5 | 6 cách xử lý macro, 2 nền | không lưu preds | mục 1.2 | §16b |
| MH | 5 model h = 1..5, nhãn §31 (có lệch), tĩnh, TB hạng | 5 kỳ hạn × 5 seed | 0,5747/0,5451/0,5602 (0,5600) | §31b |
| MH_H1..MH_H5 | Từng model của MH | | H1 0,5481, H2 0,5528, H3 0,5498, H4 0,5425, H5 0,5464 | §31b |
| **MHc** (= XMH) | MH với nhãn đã sửa §33, tĩnh, purge theo kỳ hạn | 5 × 5 | 0,5713/0,5320/0,5772 (0,5602); test 0,5217 [0,497; 0,545] | §33b, §38b |
| MHQ | MH train lại theo quý, nhãn lệch | 5 × 5 × quý | 0,5624/0,5587/0,5586 (0,5599) | §32b |
| **MHQc** | MHc train lại theo quý | mục 3 | 0,5642/0,5446/0,5749 (0,5612); **test 0,5202 [0,497; 0,544]** | §34b, §38b |
| MHQc_ext | MHQc + 15 cột `ext_*` | 94 cột | 0,5464/0,5380/0,5736 (0,5527) | EM |
| **MHQc_live** | MHQc bỏ `tab_*` và `macro.mt_*`; bản chạy live | 65 cột; `models/MHQc_live` | 0,5621/0,5444/0,5720 (0,5595); không có số test | EM, BC |
| E_MH, E_MHQ | TB hạng MH / MHQ + PatchTST | | 0,5546 / 0,5548 | §32b |
| E_MHc, E_MHQc | TB hạng MHc / MHQc + PatchTST | | E_MHQc 0,5679/0,5348/0,5627 (0,5551) | §34b |
| MH7 (XMH7) | MHc + h = 10, 20 (7 model) | purge theo h | 0,5743/0,5187/0,5580 (0,5503) | §33b |
| MHR (XMHR) | 5 model h = 1..5 học nhãn trung tính beta (residual) | β 60 phiên PIT | 0,5131/0,5448/0,5192 (0,5257) | §33b |
| MH+R (XMH+R) | TB hạng MHc + MHR | | 0,5482/0,5411/0,5506 (0,5466) | §33b |
| DE_H5, DE_MH | DoubleEnsemble: 6 model con, đánh lại trọng số mẫu (10 bin, decay 0,5), chọn đặc trưng (5 bin, tỷ lệ 0,8/0,7/0,6/0,5/0,4) | mặc định Qlib, 5 seed; khoảng 1 giờ 35 phút | 0,5426 / 0,5584 | §35b, `run_double_ens.py` |
| GATE, SPLIT50, ORACLE | 2 chuyên gia TĂNG / GIẢM mỗi kỳ hạn, trộn theo P(thị trường tăng); SPLIT50 p = 0,5; ORACLE p = chế độ thật | Cổng: LightGBM nhị phân, leaves 7, min_data 20, lr 0,03, ff 0,8, l2 1, 26 cột macro + cal, 5 seed | 0,5512 / 0,5327 / 0,6022 | §36b, `run_regime_gate.py` |
| LGB_M, LGB_MM, LR_M, LR_MM, LGB_OLD | Ứng viên cổng v2; M = 17 cột, MM = 43 cột; LR C = 1 | chỉ chấm AUC cổng trên inner | TB 0,490/0,532/0,525/0,593/0,522 | §37b |
| MHX | MHc train trên 48 mã + 83 mã ngoài, đủ đặc trưng, ngành ICB | 23.174 dòng ngoài | 0,5714/0,5447/0,5706 (0,5622) | §40b |
| MHS | MHc + 11 cột ngành | | 0,5738/0,5284/0,5731 (0,5584) | §41b |
| MHB | 2 model nhị phân UP / DOWN mỗi kỳ hạn, điểm p_up − p_down | objective binary, cân 2 lớp `n/(2·n_lớp)`, 5 seed | 0,5736/0,5344/0,5679 (0,5586) | §42b, `run_updown.py` |
| EXP_PRICE / FLOW / NEWS / EVENT / MKT / FULL | Chuyên gia theo nguồn, MH tĩnh 5 kỳ hạn, 3 seed (FULL 5 seed) | 26 / 8 / 24 / 7 / 28 / 78 cột + `sector` | mục 2.5 | §44b |
| STACK_EQ, EQ5, META_LR, META_GBM | TB đều 6; TB đều 5; logistic trên 6 điểm; LightGBM nhỏ + ngữ cảnh | | 0,5544 / 0,5484 / 0,5478 / 0,5255 | §44b, `run_stack.py` |
| ABS | LightGBM 3 lớp trên `label_abs_5d`, đặc trưng S_nt | 79 cột | AUC gộp 0,497/0,570/0,569 (0,545) | §45b |
| LOGO_PRICE/FLOW/NEWS/MACRO/CAL/SECTOR | MHQc bỏ một nhóm cột | | mục 5.2 | AB |
| NN_NUM, NN_NEWS, NN_PLACEBO; NN_tone_* | Mạng nhỏ đọc tin | | mục 2.4 | §23b, §23c |

`multih_qc.csv` ghi tên biến thể MHQ / MH / E_MHQ / E_MH nhưng là bản nhãn đã sửa (MHQc, MHc, E_MHQc, E_MHc). Tên file preds mới có hậu tố đúng.

**Không có trong repo:** `DLinear` (grep `*.py` trong `Training_model`, `laptop_head1`, `laptop_head1_xs`: không thấy). `linear_patch` có trong `encoders/__init__.py` nhưng không nằm trong lưới head 1 nào của `bakeoff.py`, `neural_v4.py`.

**Cổng v2 §37:** LightGBM dừng sớm trên 15% ngày cuối của fit, không dùng inner; LR train trên toàn ngày fit đã purge; thiếu dữ liệu điền trung vị ngày train (`run_gate_screen.py`).

### 2.3 Mạng chuỗi thời gian (bakeoff)

**Cấu trúc chung** (`laptop_head1/bakeoff.py::Model`, `Training_model/head1/neural_v4.py::Model`):
`encoder → AttentionPool(d) → Linear(d, d) + GELU + Dropout 0,1 + Linear(d, 4)`. Bốn đầu ra: 3 logit FLAT/DOWN/UP + `pred_excess`.

**`cls` và `cls_heavy` là biến thể hàm loss, không phải pooling.** Cả hai cùng dùng `AttentionPool`. Loss = CE có trọng số lớp + λ × Huber(δ = 2) trên `excess_return_5d_clip` (±15 điểm %). `cls`: λ = 0,1. `cls_heavy`: λ = 1.

**Huấn luyện:** d = 128, AdamW lr 1e-3, wd 1e-2, batch 256, tối đa 30 epoch, patience 5, clip gradient 1,0. Chọn epoch theo AUC UP/DOWN trên inner. Seed 0–2 (top 2 của laptop thêm seed 3, 4).

**Đầu vào:** `ohlcv_window` [60, 5], `tabular_safe_*` [6], token tech 22, trade 6, media 18, macro 23, cal 3 (+ mask). `no_ob` còn tech 16, trade 4 (laptop bỏ hẳn cột; PC1 `neural_v4` đưa 8 cột về 0 cả giá trị lẫn mask).

**Encoder** (`Training_model/FinSTAR_data_v4/encoders/seq_models.py`, `base.py`):

| Encoder | Cấu hình | Số tham số no_ob / ob_lag1 (BK `summary.csv`, cột `params`) |
|---|---|---|
| groups_only (`NoSeq`) | Không đọc chuỗi, chỉ token nhóm: mỗi nhóm Linear(2w, d) + GELU + Linear(d, d) | 135.172 / 137.220 |
| gru (`RNN`) | 2 lớp, dropout 0,1, 6 đoạn thời gian | 286.084 / 288.132 |
| lstm (`RNN`) | 2 lớp, dropout 0,1, 6 đoạn thời gian | 336.388 / 338.436 (không có trong log; đếm từ code, xem mục 9.3) |
| tcn (`TCN`) | 4 mức, dilation 1, 2, 4, 8, kernel 3, BatchNorm, dropout 0,1, residual, 6 đoạn | 334.084 / 336.132 |
| patchtst (`PatchTST`) | Độc lập kênh, patch 10 → 6 patch, 2 lớp, 4 đầu, FF 2d, pre-norm, dropout 0,1, gộp Linear(5d, d) | 484.356 / 486.404 |
| itransformer (`ITransformer`) | Mỗi kênh Linear(60, d), attention qua kênh và token nhóm, 2 lớp, 4 đầu | 408.580 / 410.628 |

**Kết quả laptop** (BK README §5: 5 encoder × 2 head × 3 fold × 3 seed × 2 biến thể = 180 run; mỗi ô = TB seed):

| head | encoder | no_ob F2023/F2024/Fval (TB) | ob_lag1 F2023/F2024/Fval (TB) |
|---|---|---|---|
| cls | groups_only | 0,521/0,497/0,524 (0,514) | 0,559/0,508/0,537 (0,535) |
| cls | gru | 0,558/0,506/0,504 (0,522) | 0,558/0,513/0,540 (0,537) |
| cls | itransformer | 0,537/0,491/0,509 (0,512) | 0,534/0,502/0,538 (0,525) |
| cls | patchtst | 0,532/0,506/0,514 (0,517) | **0,565/0,516/0,541 (0,541)** |
| cls | tcn | 0,536/0,493/0,482 (0,503) | 0,543/0,494/0,502 (0,513) |
| cls_heavy | groups_only | 0,520/0,504/0,532 (0,519) | 0,556/0,504/0,549 (0,537) |
| cls_heavy | gru | 0,510/0,507/0,516 (0,511) | 0,537/0,509/0,544 (0,530) |
| cls_heavy | itransformer | 0,535/0,494/0,516 (0,515) | 0,552/0,506/0,530 (0,529) |
| cls_heavy | patchtst | 0,512/0,507/0,528 (0,516) | 0,543/0,506/0,552 (0,534) |
| cls_heavy | tcn | 0,521/0,490/0,483 (0,498) | 0,543/0,500/0,514 (0,519) |
| LightGBM v4 (token gốc, cột `all`) | | 0,578/0,522/0,518 (0,539) | |

Top 2 laptop (5 seed, TB logit; BK README §6):

| Cấu hình | AUC F2023/F2024/Fval | MCC | IC | Nhiệt độ T → log-loss |
|---|---|---|---|---|
| cls patchtst ob_lag1 ens5 | 0,5578/0,5140/0,5410 | 0,0623/0,0181/0,0569 | 0,0951/0,0289/0,0452 | 2,3162/1,4125/1,6629 → 1,0962/1,0998/1,0969 |
| cls_heavy groups_only ob_lag1 ens5 | 0,5599/0,5217/0,5492 | 0,0681/0,0297/0,0736 | 0,0870/0,0537/0,0582 | 1,0438/1,7253/1,3669 → 1,0936/1,1019/1,0978 |

**Kết quả PC1** (CP: 6 encoder × 2 head × 3 fold × 3 seed × 3 biến thể = 324 run; TB seed):

| encoder, head | orig (số cùng ngày, không hợp lệ lúc 14:45) | ob_lag1 | no_ob |
|---|---|---|---|
| gru cls | 0,567/0,523/0,546 (0,545) | 0,558/0,513/0,539 (0,537) | 0,528/0,506/0,503 (0,512) |
| gru cls_heavy | 0,547/0,522/0,552 (0,540) | 0,537/0,509/0,543 (0,530) | 0,531/0,506/0,520 (0,519) |
| lstm cls | 0,555/0,512/0,544 (0,537) | 0,551/0,508/0,532 (0,530) | 0,522/0,504/0,513 (0,513) |
| lstm cls_heavy | 0,565/0,514/0,539 (0,539) | 0,562/0,508/0,539 (0,536) | 0,532/0,508/0,525 (0,522) |
| patchtst cls | 0,568/0,517/0,547 (0,544) | 0,545/0,509/0,544 (0,533) | 0,545/0,499/0,505 (0,516) |
| patchtst cls_heavy | 0,553/0,526/0,553 (0,544) | 0,544/0,510/0,548 (0,534) | 0,509/0,507/0,526 (0,514) |
| itransformer cls | 0,558/0,505/0,546 (0,536) | 0,537/0,508/0,520 (0,522) | 0,514/0,498/0,511 (0,508) |
| itransformer cls_heavy | 0,545/0,506/0,539 (0,530) | 0,532/0,497/0,540 (0,523) | 0,525/0,500/0,515 (0,513) |
| groups_only cls | 0,561/0,515/0,536 (0,537) | 0,559/0,508/0,537 (0,535) | 0,505/0,500/0,512 (0,506) |
| groups_only cls_heavy | 0,560/0,514/0,554 (0,543) | 0,556/0,505/0,549 (0,537) | 0,504/0,504/0,519 (0,509) |
| tcn cls | 0,541/0,501/0,516 (0,519) | 0,527/0,491/0,512 (0,510) | 0,542/0,483/0,488 (0,504) |
| tcn cls_heavy | 0,532/0,509/0,522 (0,521) | 0,528/0,495/0,513 (0,512) | 0,530/0,489/0,491 (0,503) |

So cặp với LightGBM cùng biến thể, KTC ΔAUC: bảng đầy đủ 108 dòng ở CP. Đáng ghi: ở F2023 nhiều cấu hình thua có ý nghĩa; ở Fval thắng có ý nghĩa chỉ 5 dòng, gồm itransformer cls_heavy ob_lag1 +0,046 [+0,001; +0,093], itransformer cls orig +0,058 [+0,018; +0,096], lstm cls orig +0,050 [+0,005; +0,095], itransformer cls_heavy orig +0,047 [+0,001; +0,089], patchtst cls_heavy orig +0,060 [+0,004; +0,116].

LightGBM cùng biến thể (`summary_lgbm.csv`, KTC từ `gate_v4.auc_updown`, n_boot 500):

| Biến thể | F2023 | F2024 | Fval |
|---|---|---|---|
| no_ob | 0,581 [0,545; 0,616] | 0,515 [0,488; 0,546] | 0,497 [0,446; 0,544] |
| ob_lag1 | 0,579 [0,544; 0,614] | 0,523 [0,498; 0,551] | 0,500 [0,456; 0,543] |
| orig | 0,580 [0,545; 0,615] | 0,533 [0,509; 0,560] | 0,502 [0,457; 0,546] |
| all (có esg, bctc) | 0,578 [0,541; 0,616] | 0,522 [0,498; 0,549] | 0,518 [0,479; 0,558] |

Ghép 50/50 LSTM + LightGBM (22/10): 0,586 / 0,520 / 0,538; ΔAUC +0,007 / −0,003 / +0,038, đều chứa 0 (TB dòng 681).

### 2.4 Mạng đọc tin attention (§23, `run_newsnn.py`)

- **Nhánh số:** token ob_lag1 tech 22 + trade 6 + media 18 + macro 23 + cal 3 + tab 6 (giá trị + mask) + embedding ngành 8 chiều → Linear 128, GELU, Dropout 0,2, Linear 128, GELU.
- **Nhánh tin:** tối đa 16 bài gần nhất (cửa sổ t−4..t). Mỗi bài: PCA 32 chiều của bge-m3 (fit trên bài thuộc phần fit của fold), 11 cột số + mask, embedding loại tin 8, chiều số liệu 4, tuổi tin 4 → Linear 64, GELU, Dropout 0,2. Attention pooling với query học được.
- **Đầu ra:** nối [số 128, tin 64, cờ có tin] → Linear 128, GELU, Dropout 0,2, Linear 3.
- **Huấn luyện:** AdamW lr 1e-3, wd 1e-2, batch 512, tối đa 30 epoch, patience 5, chọn theo AUC inner, 3 seed.
- **Biến thể:** NUM (tắt nhánh tin); NEWS; PLACEBO (bài của mẫu khác cùng ngày, hoán vị seed 0). §23c thêm one-hot tone 5 mức.
- Số tham số không ghi trong log. Đếm từ code: 67.691; bản thêm tone 68.011 (d_num 156, d_art 54 hoặc 59, 16 loại tin, 5 chiều số liệu). NUM dựng cùng các lớp nhưng không dùng nhánh tin.

Kết quả AUC ở mục 1.2 (§23b) và 1.3 (§23c). IC, MCC, log-loss từ XS `newsnn.csv`:

| | IC F2023/F2024/Fval | MCC | Log-loss |
|---|---|---|---|
| NUM | 0,1168/0,0424/0,0254 | 0,0792/0,0208/0,0469 | 1,0978/1,0978/1,1230 |
| NEWS | 0,0814/0,0361/0,0142 | 0,0465/0,0295/0,0437 | 1,1171/1,1001/1,1353 |
| PLACEBO | 0,0789/0,0412/0,0232 | 0,0560/0,0345/0,0448 | 1,1101/1,1012/1,1093 |

### 2.5 Chuyên gia theo nguồn + bộ kết hợp (§44, `run_experts.py`, `run_stack.py`)

Nhóm cột: PRICE = `tab_*` + tech trừ cột FLOW + 4 cột trade; FLOW = 8 cột; NEWS = `media.*` + 6 cột tone; EVENT = 7 cột `ev.*`; MKT = `macro.*` + `cal.*` + `tech.beta60` + `tech.size`; FULL = mọi cột. Mọi chuyên gia có thêm `sector`.

| Chuyên gia | 2021 | 2022 | 2023 | 2024 | Fval |
|---|---|---|---|---|---|
| FULL (= MHc) | 0,545 | 0,504 | 0,571 | 0,532 | 0,577 |
| MKT | 0,577 | 0,509 | 0,564 | 0,509 | 0,558 |
| PRICE | 0,541 | 0,499 | 0,558 | 0,517 | 0,546 |
| FLOW | 0,531 | 0,496 | 0,546 | 0,543 | 0,531 |
| EVENT | 0,527 | 0,504 | 0,560 | 0,531 | 0,497 |
| NEWS | 0,532 | 0,503 | 0,540 | 0,535 | 0,475 |

Tương quan hạng (XS `stack_corr.csv`): PRICE–FULL 0,822; MKT–FULL 0,610; NEWS–EVENT 0,703; FLOW–FULL 0,457; EVENT–FULL 0,225; NEWS–FULL 0,199.

Bộ kết hợp học trên dự báo ngoài mẫu các năm 2021..Y−1, purge 5. META_LR: logistic 3 lớp, C = 1, cân lớp, chuẩn hoá z. META_GBM: leaves 7, min_data 200, lr 0,03, 5 seed, tối đa 2.000 vòng, thêm ngữ cảnh `sector`, `macro.vni_ret20`, `macro.vni_vol20`, `macro.vni_dd252`, `cal.days_since_quarter_end`, `cal.days_from_tet`, `tech.size`, `tech.beta60`.

### 2.6 Baseline và T1 đời trước (nhãn cũ, không so trực tiếp với v4)

| Tên | Nghĩa | Nhãn | Số | Nguồn |
|---|---|---|---|---|
| T0a | Tỷ lệ lớp train | v1 | Val: MCC 0; log-loss 1,1079 | `runs/t0/report_val.md` |
| T0b | LightGBM 43 cột (tabular + macro + đặc trưng OHLCV) | v1 | Val: MCC 0,1121 [0,0801; 0,1422]; AUC chiều 0,5254 [0,4821; 0,5704]; Rank-IC 0,0638 | như trên |
| T0c | Logistic trên chiều 6 dữ kiện fact sheet, C 0,01 | v1 | Val: MCC 0,0349; AUC chiều 0,4866 | như trên |
| bvol | Luật chỉ biến động: vol20 < ngưỡng → FLAT, còn lại UP; ngưỡng chọn trên fit | v1, v4 | v1 val MCC 0,097. v4 3 fold MCC 0,020 / −0,030 / 0,034 | TB, `data_v4/gate_result_v4.csv` |
| LightGBM v2 | 5 seed, 106 cột | v2 | MCC 0,092 / 0,047 / 0,107; IC 0,106 / 0,029 / −0,006 | BASELINE_README |
| LightGBM v4 `all` | gate_v4 `num` | v4 | MCC 0,064 / 0,018 / 0,029; AUC 0,578 / 0,522 / 0,518 | `gate_result_v4.csv` |
| T1 run1 | Qwen2.5-1.5B LoRA, head 1 đọc tại [DECISION], μ = 1 | v1 | Val MCC 0,072; AUC chiều 0,489 [0,441; 0,533]; Rank-IC −0,023 | TB dòng 98 |
| T1 run2a_lr5 | μ = 0, lr LoRA 5e-5 | v1 | Val MCC 0,0714 [0,032; 0,106]; AUC chiều 0,482 [0,438; 0,526] | TB dòng 140 |
| T1 run2c_lr5 | như trên + `--feat-token` | v1 | Val MCC 0,096 [0,066; 0,128]; AUC chiều 0,492 [0,448; 0,527] | TB dòng 192 |
| T1 run2b | Train 2 pha, μ = 0,5 | v1 | Val MCC 0,086 [0,059; 0,106]; AUC chiều 0,480 [0,423; 0,531] | TB dòng 195 |
| T1 v2_run1 | Chọn checkpoint trên inner | v2 | Val MCC 0,059 [0,029; 0,082]; AUC chiều 0,477; ΔMCC so LightGBM v2 −0,048 [−0,079; −0,019] | TB dòng 380 |
| T1 v2_f2023 s0 / s1 | Fold 2023, 2 seed | v2 | MCC −0,011 [−0,025; +0,002] / 0,069 [0,049; 0,090] | TB dòng 381, 386 |
| T1 v2_f2024 | Fold 2024 | v2 | MCC 0,070 [0,052; 0,089]; IC 0,093 | TB dòng 383 |
| T1 v4_run1 | Lần T1 cuối | v4 | Chỉ có inner: MCC 0,0235, Rank-IC 0,050, log-loss 1,0975, recall F/D/U 0,006/0,52/0,51; CE đứng ≈ ln 3; không predict | TB dòng 633 |

---

## 3. MHQc chính xác

Tên: **M**ulti-**H**orizon, train lại theo **Q**uý, nhãn đã sửa (**c**orrected). Nguồn code: `laptop_head1_xs/run_xs.py`, `run_mh_ext.py`, `run_rolling.py`, `run_multih_q.py --fixed`, `run_test_once.py`, `train_final.py`; manifest `models/MHQc_final/manifest.json`, `models/MHQc_live/manifest.json`.

### 3.1 79 cột (MHQc, MHQc_final) theo nhóm

| Nhóm | Số cột | Cột |
|---|---|---|
| tab | 6 | `tab_0` `daily_return`; `tab_1` `news_max_deal_value`; `tab_2` `news_max_shares_volume`; `tab_3` `news_yoy_growth_pct`; `tab_4` `news_dividend_pct`; `tab_5` `news_7d_count` (tên từ BK README §4, `make_train_table_v3.py`) |
| tech | 22 | `obi5`*, `szr5`*, `hit_up5`, `hit_dn5`, `ret5`, `ma20gap`, `ma20_50`, `mom_120_20`, `dist_hi252`, `dist_lo252`, `gap`, `vol20`, `bbw`, `logval20`, `volratio`, `size`, `beta60`, `rs20`, `fnet5`*, `fown`*, `fown_chg20`*, `m_foreign`* |
| trade | 6 | `close_vs_ref`, `range_vs_ref`, `body_vs_ref`, `log_matched_value`, `foreign_net_share`*, `foreign_gross_share`* |
| media | 18 | `media_has_row`, `media_company_news_volume_total`, `media_company_news_volume_useful`, `media_company_news_volume_noise`, `media_useful_news_ratio`, `media_counterparty_news_volume`, `media_sector_macro_context_volume`, `media_total_context_volume`, `media_unique_sources_count`, `media_source_hhi`, `media_max_cluster_size_so_far`, `media_max_minutes_since_first_article`, `media_news_velocity_30m_sum`, `media_news_velocity_60m_sum`, `media_has_earnings_news`, `media_has_corporate_action`, `media_has_debt_news`, `news_n_articles_5s` |
| macro | 23 | `mt_brent_ret5`, `mt_brent_ret20`, `mt_dxy_ret5`, `mt_us10y_diff5`, `mt_vcb_ret5`, `mt_mkt_ret5`, `mt_mkt_vol20`, `mt_macro_stress_index` (8 cột `mt_*`); `usd_ret5`, `usd_ret20`, `usd_vol20`, `brent_ret5`, `brent_ret20`, `brent_vol20`, `spx_ret1`, `spx_ret5`, `vni_ret5`, `vni_ret20`, `vni_vol20`, `vni_dd252`, `policy_refi_rate`, `policy_last_change_pp`, `policy_recent_change` |
| cal | 3 | `days_since_quarter_end`, `reporting_window`, `days_from_tet` |
| sector | 1 | Categorical, danh mục 1..7 = banking, consumer_goods, energy_oil_gas, financials, non_financials, real_estate, technology_retail (`token_spec.json`). 12 / 5 / 4 / 4 / 9 / 10 / 4 mã (NK §41) |
| **Tổng** | **79** | Không có `ticker`. Đã bỏ nhóm `esg`, `bctc` |

Dấu * = 8 cột sổ lệnh + khối ngoại, biến thể `ob_lag1`: lấy số phiên t−1 cùng mã (`data_v4/lag_ob_v4.py`). Phiên trước không có dòng thì giá trị 0 + mask 0 (55 dòng, TB dòng 632).

`obi5` = TB 5 phiên của (B−S)/(B+S); `szr5` = TB 5 phiên của ln((B/Bc)/(S/Sc)), B/S = KL đặt mua/bán, Bc/Sc = số lệnh (RS mục A.0, theo `finstar/ohlcv/pipeline/features.py`).

### 3.2 65 cột (MHQc_live)

Từ `models/MHQc_live/manifest.json`, `features` có 65 phần tử: **tech 22 + trade 6 + media 18 + macro 15 + cal 3 + sector 1**. Đúng 79 cột trên, bỏ 14 cột: `tab_0..tab_5` và 8 cột `macro.mt_*`.

Macro 15 cột còn lại: `usd_ret5`, `usd_ret20`, `usd_vol20`, `brent_ret5`, `brent_ret20`, `brent_vol20`, `spx_ret1`, `spx_ret5`, `vni_ret5`, `vni_ret20`, `vni_vol20`, `vni_dd252`, `policy_refi_rate`, `policy_last_change_pp`, `policy_recent_change`.

Lý do bỏ (EM): `tab_1..5` từ snapshot tin đã đóng băng, không có script dựng; `macro.mt_us10y_diff5` không có nguồn; `tab_0` và 7 cột `mt_*` còn lại dựa trên 2 bảng dừng ở 23/09/2026. Gain trong MHQc_final: `mt_*` 12,9%, `tab_0` 2,2%, `tab_1..5` 1,4%.

Live: 2 cột `policy_last_change_pp`, `policy_recent_change` lấy cố định từ phiên train cuối (`b2/predict_live.py::frozen_context`). Hạng trong ngày tính trên 47 mã (`universe.json`, bỏ ITA).

### 3.3 Nhãn từng kỳ hạn

**Nhãn gốc h = 5 (`label_direction`, `data_v4/build_labels_v4.py`):**
- `fwd = adj_close_pit(t+5) / adj_close_pit(t) − 1` (× 100, điểm %), 5 phiên theo lịch.
- `σ = sigma_idio60` = độ lệch chuẩn cuốn chiếu 60 phiên (tối thiểu 20) của (r − trung vị r cùng ngày), dữ liệu đến hết t.
- `head1_mask = 1` nếu có fwd, không ngừng giao dịch ở t..t+5, σ > 0.
- `ex = fwd − trung vị fwd cùng ngày` (trên dòng hợp lệ) = `excess_return_5d`.
- `k = 0,270749`: phân vị của |ex|/(σ√5) trên train sao cho giữ tỷ lệ FLAT train cũ.
- FLAT nếu |ex| / (σ·√5) < k; ngoài dải: UP nếu ex > 0, DOWN nếu ex < 0.

**Nhãn h = 1..4 (`run_mh_ext.labels`, `resid=False`, bản "đã sửa" §33):**
- `r_t = clip(raw_close / raw_ref_price − 1, ±0,2)`.
- `rx_t = 100 · (r_t − trung vị r cùng ngày)`.
- `crx_{t,h} = Σ_{k=1..h} rx_{t+k}` theo từng mã.
- `ex_{t,h} = crx_{t,h} − trung vị cùng ngày của crx_{t,h}` (trên dòng head1_mask = 1 có giá trị).
- FLAT nếu |ex| < 0,270749 · σ_idio60 · √h; ngoài dải UP nếu ex > 0, DOWN nếu không.
- Thiếu ex hoặc σ: mã −9, không dùng.

**Khác bản §31 (MH, MHQ):** §31 không có bước trừ trung vị của giá trị cộng dồn, nên tỷ lệ UP của h = 3 là 42% so với 37,4% của nhãn gốc h = 5 (NK §33). Không phải rò rỉ, chỉ lệch tỷ lệ lớp.

### 3.4 Công thức điểm

Với mỗi kỳ hạn h và mỗi seed s, booster cho P_{h,s} (3 lớp). Trong ngày d, mỗi mã i:

```
P_h(i)   = TB_s P_{h,s}(i)                         # 5 seed, TB xác suất
s_h(i)   = P_h(i, UP) − P_h(i, DOWN)
R_h(i)   = hạng phần trăm của s_h(i) trong ngày d   # pandas rank(pct=True), trong (0; 1]
score(i) = TB_h R_h(i)                             # 5 kỳ hạn, trọng số đều
```

Điểm chỉ so được trong cùng ngày. Trên test, điểm là của nhóm 48 mã; live là của 47 mã.

### 3.5 Lịch train lại theo quý (`run_rolling.rolling`)

Với mỗi quý q có dòng chấm:

```
qs      = ngày đầu quý
k       = chỉ số phiên đầu tiên >= qs trên lịch chung
last_t  = cal[k − 5 − 1]                      # nhãn t..t+5 kết thúc trước phiên Qs
base    = dòng được phép và date <= last_t
bd      = các ngày của base, n_in = ceil(0,1 · len(bd))
inner   = base và date >= bd[−n_in]
fit     = base và date <  bd[−n_in − 5]
```

- **Dòng được phép:** head1_mask = 1, nhãn h hợp lệ, split: F2023 / F2024 = `train`; Fval = `train`, `val`; Ftest = `train`, `val`, `test`. Embargo không dùng.
- **Dự báo:** chỉ cho dòng chấm của quý q; kết quả ghép lại theo fold.
- Là train lại từ đầu mỗi quý, không phải cập nhật tiếp.
- Khác `fold_split` tĩnh: cắt dựa trên dòng hợp lệ của từng h, nên fit lệch nhau vài dòng giữa các h.

Số dòng thật (`XS test_once.log`, Ftest, ví dụ h = 1): quý 2025Q3 fit 57.483 / inner 6.298 / chấm 2.773; 2025Q4 59.974 / 6.580 / 3.102; 2026Q1 62.747 / 6.909 / 2.679; 2026Q2 65.144 / 7.191 / 2.914; 2026Q3 67.776 / 7.473 / 2.491. Dev: F2023 fit 31.032 → 39.000; Fval 52.584 → 54.888 (NK §17b).

**Model cuối:** tương đương bản "quý 2026Q4" (`train_final.py`): mọi dòng có nhãn đến 16/09/2026, inner 10% ngày cuối, purge 5, không train lại nữa.

### 3.6 Số cây, dừng sớm, cân lớp

- Tối đa 3.000 vòng; dừng sớm 100 vòng trên inner (metric mặc định `multi_logloss`); dùng `best_iteration`.
- Cân lớp: `w = len(fit) / (3 · bincount(y_fit))`, áp cho fit và inner.
- Số cây thực tế của các lần train theo quý **không được ghi** (`rolling` không log `best_iteration`). Chỉ có 2 model cuối:

| h | MHQc_final fit / inner (ngày fit cuối; inner) | best_iter 5 seed | MHQc_live best_iter 5 seed |
|---|---|---|---|
| 1 | 70.220 / 7.708 (06/01/2026; 14/01–15/09/2026) | 317, 204, 84, 164, 158 | 137, 281, 171, 156, 220 |
| 2 | 70.172 / 7.708 (05/01/2026; 13/01–14/09/2026) | 143, 118, 122, 78, 118 | 135, 107, 118, 116, 120 |
| 3 | 70.124 / 7.708 (31/12/2025; 12/01–11/09/2026) | 143, 116, 86, 124, 108 | 117, 115, 131, 132, 99 |
| 4 | 70.076 / 7.708 (30/12/2025; 09/01–10/09/2026) | 241, 106, 177, 105, 126 | 117, 108, 120, 107, 131 |
| 5 | 70.221 / 7.755 (06/01/2026; 14/01–16/09/2026) | 121, 128, 138, 122, 122 | 170, 117, 135, 89, 125 |

Tổng 25 booster mỗi bản. Fit từ 06/02/2020. Số dòng fit / inner của MHQc_live giống MHQc_final.

### 3.7 Hiệu chỉnh xác suất (T-028, T-032)

**Công thức** (`b2/calibrate.py`, `b2/predict_live.py::probs`):

```
Z(s) = [s, s², (s − 0,5)·|s − 0,5|]
logit_c = intercept_c + coef_c · Z(s),  c ∈ {FLAT, DOWN, UP}
P = softmax(logit)
nhãn = argmax P
```

sklearn `LogisticRegression(C=1.0, max_iter=1000)`, y = `label_direction` + 1 (0 FLAT, 1 DOWN, 2 UP).

**Có 3 bộ hiệu chỉnh khác nhau:**

| Bộ | Điểm đầu vào | Fit trên | Dùng cho | File |
|---|---|---|---|---|
| Live | MHQc_live | ngoài mẫu F2023 + F2024 + Fval, n = 28.756 | `team.json`, live benchmark | `models/MHQc_live/calib.json` (sha `0fa80839…` ngày 26/10; `11d64508…` sau T-032, chỉ đổi `classes`) |
| Chấm T-028 và val head 2 | MHQc_live | F2023 + F2024, chấm Fval | `calib_report.csv`, `phuong_an_A/prep.py` | Không lưu hệ số |
| Kịch bản test head 2 | MHQc 79 cột | F2023 + F2024 + Fval (`eval_mhqc/preds/MHQc_F*.parquet`) | `test_h2/prep_test.py` | Không lưu hệ số; sinh `test_h2/preds_mhqc_test.parquet` |

**Hệ số `calib.json`** (lớp FLAT, DOWN, UP; thứ tự cột s, s², (s−0,5)|s−0,5|):

| Lớp | coef s | coef s² | coef (s−0,5)\|s−0,5\| | intercept |
|---|---|---|---|---|
| FLAT | 0,27834991 | −0,08565705 | −0,34402538 | −0,29171172 |
| DOWN | −0,25137330 | −0,16578474 | −0,04985103 | 0,25347147 |
| UP | −0,02697661 | 0,25144179 | 0,39387641 | 0,03824025 |

**Kết quả trên Fval** (fit F2023 + F2024, `b2/calib_report.csv`, EM):

| | log-loss | Brier | ECE | đúng 3 lớp | đúng top 10% / 20% / 50% (max p) |
|---|---|---|---|---|---|
| Tỷ lệ lớp (mốc) | 1,0870 | 0,6592 | 0,0133 | 37,9% | 37,9% |
| MHQc_live + hiệu chỉnh | 1,0815 | 0,6552 | 0,0227 | 41,1% | 47,0% / 44,5% / 43,0% |

Cột `pred_share_down/flat/up` trong csv ghi 0,00 / 0,46 / 0,54, nhưng thứ tự thật là FLAT / DOWN / UP (T-032): FLAT 0%, DOWN 46%, UP 54%.

**Lỗi T-032 (phát hiện 27/10 ~17:20, FZ):** `calibrate.py` gọi cột 0/1/2 là `p_down/p_flat/p_up`; lớp thật là FLAT/DOWN/UP. Hệ quả: P(DOWN) và P(FLAT) đổi chỗ trong `prep_test.py`, `phuong_an_A/prep.py`, `team.json` phiên 22, 23, 26/10. Không ảnh hưởng AUC §38b (dùng `score`) và log-loss / Brier / tỷ lệ đúng của T-028. Đã sửa, thêm `check()`: điểm 0 phải ra DOWN cao nhất.

**Argmax không bao giờ ra FLAT** (lớp thiểu số, khoảng 26%). Trên test: DOWN 46,7%, UP 53,3%, FLAT 0% (FZ, lần 2).

### 3.8 Kết quả dev

| Model | F2023 | F2024 | Fval | TB | Năm tệ nhất | Dòng giao dịch được (`limit_lock_t` = 0) |
|---|---|---|---|---|---|---|
| Q_nt | 0,5533 | 0,5288 | 0,5585 | 0,5469 | 0,5288 | 0,5500 / 0,5275 / 0,5587 |
| MHc | 0,5713 | 0,5320 | 0,5772 | 0,5602 | 0,5320 | 0,5678 / 0,5300 / 0,5725 |
| **MHQc** | 0,5642 | 0,5446 | 0,5749 | 0,5612 | 0,5446 | 0,5604 / 0,5428 / 0,5708 |
| MHQc_live | 0,5621 | 0,5444 | 0,5720 | 0,5595 | 0,5444 | không có |

Kỳ hạn lẻ nhãn đã sửa (AUC trên nhãn 5 phiên, tĩnh; XS `mh_ext.csv`): H1 0,5527/0,5498/0,5370; H2 0,5678/0,5328/0,5747; H3 0,5640/0,5292/0,5625; H4 0,5608/0,5173/0,5644; H5 0,5631/0,5145/0,5617.

**IC / MCC dev của các model có `p_*`** (XS `rolling.csv`, `summary.csv`). MHQc, MHc không có IC / MCC dev trong tài liệu đã đọc.

| Model | IC F2023/F2024/Fval | MCC | Log-loss |
|---|---|---|---|
| A_ob | 0,1264/0,0273/−0,0290 | 0,0802/0,0166/0,0247 | 1,0915/1,0973/1,0978 |
| S_nt | 0,0943/0,0205/0,0802 | 0,0694/0,0053/0,0590 | 1,0935/1,0959/1,0947 |
| Q_nt | 0,0712/0,0500/0,0773 | 0,0489/0,0165/0,0638 | 1,0949/1,0941/1,0931 |
| E_Q | 0,0881/0,0455/0,0653 | 0,0607/0,0259/0,0777 | 1,0958/1,0967/1,0930 |

---

## 4. Kết quả test đầy đủ (§38b, chấm một lần 25/10/2026)

Nguồn: XS `test_once.csv`, `test_once_paired.csv`, `test_once_quarter.csv`, `test_once.log`; NK §38b; RT. Không tính lại.

Thiết kế: 08/07/2025 → 16/09/2026, 297 phiên, 13.959 dòng, 5 quý. Fold Ftest: fit 57.578, inner 6.439, eval 13.959. Luật đọc chốt trước: có kỹ năng nếu KTC của AUC nằm trên 0,5; nhiều kỳ hạn giúp thật nếu MHQc − Q_nt > 0.

| Model | AUC | KTC 95% | AUC dòng giao dịch được | IC (Spearman TB ngày) | 2025Q3 | 2025Q4 | 2026Q1 | 2026Q2 | 2026Q3 | Dev TB |
|---|---|---|---|---|---|---|---|---|---|---|
| **MHQc** | **0,52017** | [0,49663; 0,54354] | 0,51704 | 0,02873 | 0,50517 | 0,49607 | 0,55985 | 0,52293 | 0,52019 | 0,561 |
| MHc (XMH) | 0,52165 | [0,49664; 0,54520] | 0,51868 | 0,03194 | 0,50380 | 0,49637 | 0,56143 | 0,53861 | 0,51227 | 0,560 |
| S_nt | 0,51801 | [0,49225; 0,54190] | 0,51505 | 0,03180 | 0,49496 | 0,49763 | 0,56875 | 0,53135 | 0,50986 | 0,546 |
| Q_nt | 0,50588 | [0,48134; 0,52908] | 0,50192 | 0,01338 | 0,49499 | 0,48099 | 0,55219 | 0,49105 | 0,52333 | 0,547 |
| A_ob | 0,50790 | [0,48276; 0,53429] | 0,50662 | 0,01364 | 0,47109 | 0,47787 | 0,56178 | 0,49554 | 0,53838 | 0,534 |

Số dòng theo quý: 2.773 / 3.102 / 2.679 / 2.914 / 2.491.

| So sánh | ΔAUC | KTC 95% |
|---|---|---|
| MHQc − Q_nt | +0,01429 | [+0,00164; +0,02691] |
| MHQc − A_ob | +0,01227 | [−0,00792; +0,03282] |
| MHQc − MHc | −0,00148 | [−0,00712; +0,00404] |

**Đọc theo luật chốt trước (NK §38b):** cận dưới 0,497 < 0,5 nên **chưa chứng minh được kỹ năng trên test** (chỉ suýt). MHQc − Q_nt > 0 với KTC dương nên **nhiều kỳ hạn giúp thật**.

- **"IC" chính là Rank-IC:** `R.B.daily_ic` = TB theo ngày của Spearman giữa điểm và `excess_return_5d`. Không có Pearson IC riêng, không có KTC cho IC trên test.
- **Không có so cặp S_nt trên test.** Chỉ 3 phép so trên.
- **MHQc_live không có số test.**

**Long-short trên test:** chỉ có mô tả ở NK §39 (sau §39b, không thuộc luật §38, không chọn model), không có KTC, không có script lưu lại:

| Nhóm | UP | DOWN | Excess 5 phiên TB |
|---|---|---|---|
| 20% điểm cao nhất mỗi ngày | 38,5% | 34,1% | +0,65% |
| 20% điểm thấp nhất | 35,7% | 37,0% | +0,49% |
| Cả test | 36,6% | 35,4% | không ghi |

- Dòng UP/DOWN đoán đúng chiều (hạng > 0,5 ↔ UP): MHQc 51,4%, A_ob 50,4%.
- Chênh nhóm cao − thấp: **+0,17 điểm % / 5 phiên** (A_ob +0,04), nhỏ hơn phí khứ hồi ~0,4%. Bảng trên trừ thẳng ra +0,16 do làm tròn.

**AUC của MHc theo ngành, test** (XS `sector_auc.csv`, chỉ mô tả): technology_retail 0,5559; consumer_goods 0,5459; banking 0,5368; energy_oil_gas 0,5228; financials 0,5086; real_estate 0,5056; non_financials 0,5047.

Mọi model tụt 0,03–0,04 so với dev. NK nhận định: thiên lệch chọn lựa trên Fval giải thích một phần; phần lớn có lẽ do giai đoạn test khó hơn.

---

## 5. Kết quả chi tiết

### 5.1 Backtest long-only (§19, `backtest.py`, XS `backtest.csv`)

Thiết kế: mua đều top 20% theo điểm, giữ 5 phiên, cân bằng lại mỗi 5 phiên, TB 5 offset. Lợi suất `forward_return_5d`. Mốc = mua đều mọi mã, không tính phí. Phí trừ theo vòng quay. Quy năm × 50. Sharpe = TB / độ lệch × √50.

**MHQc, MHc không có backtest** (§19 chạy trước khi có các model này).

Phí 0,4% khứ hồi: excess %/năm (Sharpe; t; tỷ lệ thắng; vòng quay):

| Model | 2023 (48 kỳ) | 2024 (49 kỳ) | 2025H1 (22 kỳ) |
|---|---|---|---|
| A_ob | +21,8 (1,82; 1,78; 0,586; 0,33) | −3,9 (−0,48; −0,46; 0,482; 0,34) | −6,7 (−0,73; −0,45; 0,412; 0,33) |
| S_nt | +20,6 (1,73; 1,69; 0,611; 0,37) | −7,5 (−1,01; −0,99; 0,478; 0,38) | +18,1 (2,19; 1,48; 0,579; 0,45) |
| Q_nt | +13,7 (1,18; 1,17; 0,533; 0,44) | +1,3 (0,17; 0,16; 0,498; 0,35) | +17,0 (2,16; 1,43; 0,570; 0,44) |
| E_Q | +18,0 (1,51; 1,53; 0,590; 0,43) | −4,2 (−0,54; −0,52; 0,445; 0,44) | +3,9 (0,46; 0,24; 0,474; 0,59) |
| ENS2 | +25,9 (2,08; 2,09; 0,611; 0,34) | −7,1 (−0,86; −0,84; 0,445; 0,43) | −11,5 (−1,16; −0,78; 0,360; 0,54) |
| PatchTST | +17,2 (1,47; 1,47; 0,557; 0,40) | −6,0 (−0,76; −0,74; 0,441; 0,54) | −3,3 (−0,37; −0,27; 0,456; 0,67) |
| momentum5 | −21,7 (−2,24; −2,22; 0,352; 0,77) | −16,0 (−2,26; −2,25; 0,371; 0,78) | +4,9 (0,38; 0,29; 0,456; 0,75) |

Phí 0,2%: excess %/năm:

| Model | 2023 | 2024 | 2025H1 |
|---|---|---|---|
| A_ob | +25,2 | −0,5 | −3,4 |
| S_nt | +24,3 | −3,7 | +22,6 |
| Q_nt | +18,1 | +4,8 | +21,4 |
| E_Q | +22,3 | +0,2 | +9,8 |
| ENS2 | +29,3 | −2,8 | −6,2 |
| PatchTST | +21,2 | −0,6 | +3,4 |
| momentum5 | −13,9 | −8,2 | +12,4 |

Mốc rổ 48 mã (quy năm): +26,1 / +6,9 / +32,8. NK §19b: chỉ Q_nt dương cả 3 giai đoạn sau phí 0,4%; t-stat từng năm đều < 2 (ghi ví dụ A_ob 2023 t 1,78; Q_nt 2025 t 1,43). **Lưu ý:** csv có ENS2 2023 t = 2,09 và momentum5 |t| > 2; NK chỉ nói về cả nhóm model. Xem mục 9.

### 5.2 Ablation T-029 (AB)

**A. Bỏ từng nhóm khỏi MHQc** (chênh = bỏ nhóm − MHQc, âm = nhóm có đóng góp):

| Bỏ nhóm (số cột) | AUC sau khi bỏ F2023/F2024/Fval | Δ F2023 | Δ F2024 | Δ Fval | Δ TB |
|---|---|---|---|---|---|
| PRICE (21) | 0,5411/0,5381/0,5250 | −0,023 [−0,051; +0,004] | −0,006 [−0,029; +0,013] | −0,050 [−0,081; −0,022] | −0,027 |
| FLOW (8) | 0,5599/0,5371/0,5521 | −0,004 [−0,014; +0,007] | −0,007 [−0,018; +0,002] | −0,023 [−0,037; −0,008] | −0,012 |
| MACRO (23) | 0,5515/0,5453/0,5722 | −0,013 [−0,032; +0,006] | +0,001 [−0,010; +0,012] | −0,003 [−0,019; +0,013] | −0,005 |
| CAL (3) | 0,5697/0,5382/0,5648 | +0,006 [−0,005; +0,016] | −0,006 [−0,014; −0,000] | −0,010 [−0,022; +0,001] | −0,004 |
| NEWS (23) | 0,5633/0,5456/0,5717 | −0,001 [−0,006; +0,005] | +0,001 [−0,002; +0,004] | −0,003 [−0,008; +0,001] | −0,001 |
| SECTOR (1) | 0,5578/0,5383/0,5884 | −0,006 [−0,015; +0,001] | −0,006 [−0,012; −0,001] | +0,014 [−0,002; +0,027] | +0,000 |

Nhóm cột: PRICE = `tab_0` + tech, trade trừ FLOW; FLOW = 8 cột `ob_lag1`; NEWS = `media.*` + `tab_1..5`; MACRO; CAL; SECTOR (khi bỏ, thay bằng hằng số).

**B. Minh hoạ rò rỉ** (S5 = một LightGBM nhãn 5 phiên, 79 cột, 5 seed; `leak.csv`, seed RNG 0):

| Biến thể | AUC F2023 | F2024 | Fval | AUC TB | Đúng 3 lớp F2023/F2024/Fval | Đúng 3 lớp TB |
|---|---|---|---|---|---|---|
| OK (chia theo thời gian, purge 5) | 0,5631 | 0,5145 | 0,5617 | 0,546 | 37,44/35,62/35,78% | 36,3% |
| L1: chia ngẫu nhiên | 0,8757 | 0,8709 | 0,8856 | 0,877 | 59,08/58,25/60,54% | 59,3% |
| L2: thêm lợi suất vượt phiên t+1 | 0,7487 | 0,7372 | 0,7476 | 0,745 | 47,82/47,73/47,28% | 47,6% |
| L4: không purge | 0,5575 | 0,5139 | 0,5482 | 0,540 | 37,68/35,70/35,31% | 36,2% |

L3 (chuẩn hoá trước khi chia) không chạy: LightGBM không đổi khi biến đổi đơn điệu cột. L4 chấm thêm 5 phiên đầu năm (n 11.952 / 11.926 / 5.358).

**Ablation cũ §15b trên A_ob** (XS `ablation_groups.csv`, có nhìn Fval):

| Bỏ | F2023 | F2024 | Fval | TB |
|---|---|---|---|---|
| Đủ A_ob | 0,5795 | 0,5233 | 0,5000 | 0,5343 |
| media | 0,5759 | 0,5225 | 0,5008 | 0,5331 |
| tab | 0,5757 | 0,5244 | 0,4999 | 0,5333 |
| ticker | 0,5631 | 0,5145 | 0,5617 | 0,5464 |
| ticker + sector | 0,5574 | 0,5082 | 0,5698 | 0,5451 |

### 5.3 §29: tín hiệu nằm ở ngày nào

IC trong ngày của điểm (p_up − p_down) với excess từng ngày (NK §29; không có csv riêng):

| Model / fold | t+1 | t+2 | t+3 | t+4 | t+5 | Tổng 5 ngày |
|---|---|---|---|---|---|---|
| S_nt F2023 | +0,048 | +0,040 | +0,030 | +0,034 | +0,040 | +0,100 |
| S_nt F2024 | +0,018 | +0,013 | −0,003 | −0,008 | −0,003 | +0,024 |
| S_nt Fval | +0,035 | +0,030 | +0,026 | +0,013 | +0,023 | +0,081 |
| A_ob F2023 | +0,059 | +0,051 | +0,045 | +0,046 | +0,046 | +0,131 |
| A_ob F2024 | +0,018 | +0,017 | +0,003 | −0,002 | +0,001 | +0,031 |
| A_ob Fval | −0,019 | −0,025 | −0,028 | −0,033 | −0,027 | −0,027 |

Tín hiệu trải đều 5 ngày, không dồn vào t+1. IC của tổng 5 ngày gấp khoảng 2 lần IC một ngày. Dự báo đệ quy không thêm thông tin. Excess ngày = close/ref − 1 trừ trung vị cùng ngày; tổng 5 ngày tương quan 0,985 với `excess_return_5d`.

### 5.4 §45: đoán giá thật (ABS)

Nhãn `label_abs_5d`: `forward_return_5d` ≥ +1% UP, ≤ −1% DOWN, còn lại FLAT. Chỉ dev, không dùng test.

| Thước đo | Model | F2023 | F2024 | Fval | TB |
|---|---|---|---|---|---|
| Độ chính xác 3 lớp | ABS | 0,3607 | 0,3832 | 0,3595 | 0,368 |
| | MAJ (luôn đoán TĂNG) | 0,4366 | 0,3651 | 0,4349 | 0,412 |
| | MOM (chiều 5 phiên vừa qua của mã) | 0,3543 | 0,3402 | 0,3602 | 0,352 |
| | MKT (chiều 5 phiên vừa qua của thị trường) | 0,3639 | 0,3202 | 0,3554 | 0,347 |
| AUC UP/DOWN gộp | ABS | 0,4973 | 0,5698 | 0,5688 | 0,545 |
| | REL (điểm MHc) | 0,5499 | 0,5319 | 0,5561 | 0,546 |
| | MOM | 0,4839 | 0,4767 | 0,4974 | 0,486 |
| | MKT | 0,4965 | 0,4881 | 0,5156 | 0,500 |
| AUC UP/DOWN trung bình trong ngày | ABS | 0,5265 | 0,5021 | 0,5383 | 0,522 |
| | REL | 0,5729 | 0,5391 | 0,5863 | 0,566 |
| | MOM | 0,4907 | 0,4913 | 0,5047 | không ghi |

Tỷ lệ thật UP / DOWN: 0,437/0,341; 0,365/0,358; 0,435/0,292. ABS đoán FLAT 30,3% / 51,5% / 55,3%.

Luật (i) không đạt: chỉ hơn mốc tốt nhất 1/3 fold. Luật (ii) AUC gộp 0,545 ≥ 0,53 nhưng 2023 chỉ 0,497. **Không dùng ABS.** Sau đó T-033: bỏ phần "giá của chính mã", chỉ giữ mã so với thị trường (BC, root `task_board.md`).

---

## 6. Công thức metric đang dùng trong code

### 6.1 AUC UP/DOWN

- **Trên mẫu không FLAT: đúng.** `run_xs.auc_s(y_lab, s)`: lấy `m = y_lab != −1`, rồi `roc_auc_score(y_lab[m] == 1, s[m])`. Gộp mọi ngày và mọi mã của fold, không tính theo từng ngày.
- **Điểm s:** model có xác suất dùng `p_up − p_down`; model nhiều kỳ hạn và ensemble dùng `score` (TB hạng trong ngày).
- Cùng công thức ở: `bakeoff.auc_updown`, `gate_v4.auc_updown`, `neural_v4.auc_ud`, `compare_v4.paired_auc`, `finstar_train.metrics.point` (tên `auc_dir`).
- **Dễ nhầm:** `AUC_UP` / `AUC_DOWN` (bakeoff), `auc_up` / `auc_down` (finstar_train, cột "AUC up / down" của `report.py`) là một-chọi-phần-còn-lại trên mọi dòng, không phải AUC UP/DOWN. Con số `0,5736 / 0,5579` của T0b là loại này.
- **Bản theo ngày:** `run_abs.auc_day`: tính AUC từng ngày có cả UP lẫn DOWN, rồi lấy TB. Chỉ dùng ở §45.
- **AUC dòng giao dịch được:** cùng công thức, chỉ giữ `limit_lock_t = 0`.

### 6.2 IC và Rank-IC

- **Trong mọi code head 1, "IC" chính là Rank-IC.** Không có Pearson IC (grep `pearson`, `corrcoef` chỉ ra MCC).
- `bakeoff.daily_ic(dates, score, target)`: mỗi ngày có ≥ 5 mã và điểm không hằng, tính `spearmanr(score, excess_return_5d)`; lấy `nanmean` qua các ngày.
- `New_method_training/metrics.py::_daily_ic` và `finstar_train.metrics.daily`: cùng công thức.
- **Điểm đưa vào IC khác nhau theo model:** LightGBM: `p_up − p_down`. Mạng nơ-ron: đầu hồi quy `pred_excess`. BASELINE v2: một LightGBM hồi quy riêng. Vì vậy với mạng nơ-ron, AUC và IC không cùng một điểm.

### 6.3 MCC

- `bakeoff.score`: `sklearn.matthews_corrcoef(y, CLASSES[P.argmax(1)])`, 3 lớp, argmax không chỉnh ngưỡng.
- `finstar_train.metrics.mcc(cm)`, `New_method_training/metrics.py::_scores`: dạng Gorodkin, tương đương: `(c·s − t·p) / sqrt((s² − p·p)(s² − t·t))`, với c = vết ma trận nhầm lẫn, s = tổng mẫu, t, p = tổng theo hàng, cột.
- `mcc_dir`: MCC trên mẫu không FLAT theo dấu của `p_up − p_down`.
- Model chỉ có `score` không có MCC. MHQc không có số MCC nào trong tài liệu.

### 6.4 Log-loss, Brier, ECE

- Log-loss: `sklearn.log_loss` 3 lớp (bakeoff); `finstar_train` chuẩn hoá lại sau khi clip 1e-7.
- `b2/calibrate.report`: Brier = TB `Σ(P − one-hot)²`; ECE: 10 bin theo xác suất lớp cao nhất.

### 6.5 Long-short và danh mục

**Long-short (`finstar_train.metrics.daily` + `point`):**
- Mỗi ngày bỏ dòng `limit_lock_t = 1`; k = max(1, round(0,2·n)); chênh = TB `excess_return_5d` của k mã điểm `pred_excess` cao nhất − k mã thấp nhất.
- `ls_gross` = TB theo ngày. `ls_net = ls_gross − 2 × FEE_PER_LEG = ls_gross − 0,8` điểm %. `FEE_PER_LEG = 0,4` ghi chú "mua 0,15 + bán 0,15 + thuế 0,1 cho một vòng giữ 5 phiên".
- Chỉ dùng trong `report.py` (T0, T1). **MHQc chưa được chấm bằng hàm này.** Hàm cần cột p_*, nên file chỉ có `score` phải qua `b2/calibrate` hoặc thêm cột trước.

**Danh mục long-only (`backtest.py`):** xem mục 5.1. `excess_annual = TB kỳ 5 phiên × 50`; `sharpe = TB / độ lệch × √50`; `t` = TB qua 5 offset của `mean / std × √count`. Phí trừ theo vòng quay: `cost × turnover`; kỳ đầu vòng quay 1,0.

### 6.6 Bootstrap (có nhiều bản, không giống nhau)

Mọi bản lấy phân vị 2,5 và 97,5.

| Hàm | Khối | Lần lặp | Seed | Kiểu khối | Dùng cho |
|---|---|---|---|---|---|
| `run_xs.paired_boot` | 5 phiên | 1.000 | 0 | **Cố định, không chồng**: chỉ số ngày // 5, lấy lại số khối có hoàn lại. Cùng mẫu cho 2 model | Mọi KTC ΔAUC trong NK, EM, AB; KTC AUC đơn của test |
| `finstar_train.metrics.bootstrap` | 5 phiên | 1.000 | 0 | **Trượt**: điểm bắt đầu ngẫu nhiên, cắt còn đúng số ngày | `report.py` (T0, T1) |
| `New_method_training/metrics.py::evaluate` | 5 phiên | 1.000 | 0 | Cố định, dùng chung draw khi so baseline | MCC, IC, F1 của `gate_v4`, `lgbm_v4`, `neural_v4` |
| `gate_v4.auc_updown` | 5 phiên | **500** | 0 | Cố định | Cột `auc_ci` |
| `compare_v4.paired_auc` | 5 phiên | 1.000 | 0 | Cố định, ghép cặp | CP |
| `event_rule.boot_acc_diff` | 5 phiên | 1.000 | 0 | Cố định | §12b |
| `run_gate_screen.boot_auc` | 5 ngày | 1.000 | 0 | Cố định, trên chuỗi ngày | §37b |
| `run_patterns.boot_ci` | **1 ngày** | 1.000 | 0 | Lấy lại từng ngày | §26, §27, §30 |

**KTC AUC đơn của test:** `paired_boot(v, zero)` so với vector 0 (AUC = 0,5), rồi cộng 0,5 vào phân vị. `run_test_once.py` dòng 70–71.

`FinSTAR_data_v4/metrics.py` và `New_method_training/metrics.py` chỉ khác đường dẫn `TABLE` (bỏ qua khác biệt xuống dòng).

### 6.7 Cách tính p

**Head 1 không có code tính p-value** (grep `ttest`, `wilcoxon`, `binomtest`, `mcnemar`, `p_value`, `pvalue` trong `laptop_head1_xs`, `finstar_train`, `head1`: không có). Quyết định dựa trên luật chốt trước + KTC có chứa 0 hay 0,5 không.

Chỉ có các t-stat:

| t | Công thức | Nguồn |
|---|---|---|
| Rank-IC | `TB / độ lệch × √(n_ngày / 5)` | `finstar_train.metrics.point` |
| Backtest | `TB qua offset của mean / std × √count` trên kỳ không chồng | `backtest.py` |
| IC đặc trưng §9 | t trên ngày cách 5 phiên | NK §9, `diag/` |
| IC tone §20c | `TB / độ lệch × √n_ngày`, **không** chỉnh chồng nhãn | `run_tone.uni` |

Các số p ≈ 0,07 và p = 0,03 ở BC là của head 2, không thuộc hồ sơ này.

---

## 7. File dự đoán hiện có

Số dòng: F2021 = 11.736; F2022 = 11.712; F2023 = 11.712; F2024 = 11.686; Fval = 5.358; Ftest = 13.959. Đọc từ metadata parquet, không đọc giá trị.

### 7.1 Minipc `Seperate_task/results/laptop/head1_xs/preds/` (200 file, tên `<model>_<fold>.parquet`)

| Cột | Fold | Model |
|---|---|---|
| `sample_id, split, p_flat, p_down, p_up, pred_excess` | F2023, F2024, Fval | A_no, A_ob, A_ob+rule, B_no, B_ob, C_ob, D_ob, E_ob, E_Q, E_S, ENS2, ENS3, F_no, F_ob, MH_H1, MH_H2, MH_H3, MH_H4, MH_H5, NN_NEWS, NN_NUM, NN_PLACEBO, NN_tone_NEWS, NN_tone_NUM, NN_tone_PLACEBO, P48, PX, Q_nt, Q_ob, S_nt, SEL_K20, SEL_N90, SEL_S_nt |
| `sample_id, p_flat, p_down, p_up` | F2023, F2024, Fval | ABS (nhãn giá thật, không so với thị trường) |
| `sample_id, score` | F2023, F2024, Fval | DE_MH, E_MH, E_MHQ, E_MHQc, E_MHc, GATE, MH, MHB, MHQ, MHS, MHX, STACK_EQ, STACK_EQ5, STACK_META_GBM, STACK_META_LR, STACK_MHc, XMH+R, XMH7, XMHR |
| `sample_id, score` | F2023, F2024, **Ftest**, Fval | **MHQc**, **XMH** (= MHc) |
| `sample_id, score` | **Ftest** | A_ob, Q_nt, S_nt (file dev của 3 model này có cột khác, ở dòng 1) |
| `sample_id, s1..s5, score` | F2021..F2024, Fval | EXP_EVENT, EXP_FLOW, EXP_MKT, EXP_NEWS, EXP_PRICE. s_h = hạng trong ngày theo kỳ hạn h |
| `sample_id, s1..s5, score` | F2021, F2022 | EXP_FULL |
| `sample_id, score` | F2023, F2024, Fval | EXP_FULL (bản chép của XMH) |

**Không có preds:** T_nt, T_ob, O_nt, O_ob, M_nt, M_ob, M0..M5, SPLIT50, ORACLE, DE_H5, các cổng §37.

### 7.2 Minipc `Seperate_task/results/laptop/head1/` (204 file)

Cột `sample_id, split, p_flat, p_down, p_up, pred_excess`; F2023, F2024, Fval.

- `preds_<cls|cls_heavy>_<groups_only|gru|itransformer|patchtst|tcn>_<no_ob|ob_lag1>_s<0|1|2>_<fold>`: 180 file.
- Thêm seed s3, s4 của `cls_patchtst_ob_lag1` và `cls_heavy_groups_only_ob_lag1`: 12 file.
- `ens5`, `ens5T` của 2 cấu hình đó: 12 file.

### 7.3 PC1 `Training_model/runs/head1/` (bản chép minipc `results/pc1/head1/`, 336 file)

Cột như 7.2; F2023, F2024, Fval.

- `preds_<groups_only|gru|lstm|tcn|patchtst|itransformer>_<cls|cls_heavy>_<no_ob|ob_lag1|orig>_s<0|1|2>_<fold>`: 324 file.
- `preds_lgbm_<all|no_ob|ob_lag1|orig>_<fold>`: 12 file.

### 7.4 PC1, thư mục khác

| Thư mục | File | Cột | Dòng |
|---|---|---|---|
| `New_method_training/26_10_2026_Data_method/eval_mhqc/preds/` | MHQc, MHQc_ext, MHQc_live × F2023, F2024, Fval | `sample_id, score` | 3 fold dev |
| `New_method_training/Seperate_task/ablation/preds/` | LOGO_CAL, FLOW, MACRO, NEWS, PRICE, SECTOR × 3 fold | `sample_id, score` | 3 fold dev |
| `New_method_training/Seperate_task/test_h2/` | `MHQc_Ftest` | `sample_id, score` | 13.959 |
| | `preds_mhqc_test` | `sample_id, p_flat, p_down, p_up` | 13.959 |
| | `preds_mhqc_test_run1_swapped` | `sample_id, p_down, p_flat, p_up` | 13.959; bản đổi chỗ T-032 |
| `New_method_training/Seperate_task/phuong_an_A/` | `preds_mhqc_live_val`, `preds_mhqc_live_val_swapped`, `extra_val`, `extra_val_swapped` | p_* hoặc `extra, conf` | 5.358 |
| `Training_model/exp_text_v2/preds/` | emb, num, sign, text, value × 3 fold | `sample_id, p_flat, p_down, p_up, pred_excess` | 3 fold dev, nhãn v2 |
| `Training_model/FinSTAR_data_v4/baseline/` | `BASELINE_lgbm_ens_val` | như trên | 5.358, nhãn v2 |
| `Training_model/runs/` (`PRED_COLS`: `sample_id, split, p_flat, p_down, p_up, pred_excess, explanation`) | `preds_t0a`, `t0b`, `t0c` | | 79.206 |
| | `preds_bmom`, `bvol`, `t0b_fair`, `t1_run1`, `t1_run2a_snap`, `t1_run2a_lr5`, `t1_run2b`, `t1_run2c_lr5`, `t1_v2_run1`, `t1_v2_abl_facts` | | 19.317 |
| | `preds_t0_lgbm_v2`, `t0_lgbm_v4`, `bvol_v4` | | 5.358 |
| | `preds_t1_v2_f2023`, `t1_v2_f2023_s1`, `t1_v2_f2024` | | 11.712 / 11.712 / 11.686 |
| | `preds_t1_smoke2`, `smoke_v2`, `smoke_fold_last` | | 128 / 400 / 300 |

Minipc `results/baselines/`: `preds_bvol_v4`, `preds_t0_lgbm_v4`.

Live: minipc `~/lb_runner/live_benchmark/predictions/<ngày>/team.json` (JSON, không phải parquet), các trường `ticker, label, p_flat, p_down, p_up, score, explanation`. 7 thư mục phiên đến 30/10. Cột `score` của `team.json` có sẵn, không có nhãn thật cho phiên chưa đủ t+5.

### 7.5 Lưu ý khi dựng bảng benchmark thống nhất

1. **Chỉ 5 model có dự báo test:** MHQc, XMH, Q_nt, S_nt, A_ob, và chỉ có trên minipc (PC1 chỉ có `MHQc_Ftest`). Mạng nơ-ron, MHQc_live không có test.
2. **File chỉ có `score` không tính được** MCC, log-loss, long-short của `finstar_train`. Chỉ tính được AUC, IC, chênh nhóm theo điểm.
3. **Điểm không cùng thang.** Model nhiều kỳ hạn dùng hạng trong ngày; A_ob, S_nt, Q_nt dùng `p_up − p_down` thô. AUC gộp mọi ngày nên phần chênh giữa các ngày chỉ có ở loại thô. Muốn so công bằng cần đổi hết về hạng trong ngày trước khi chấm.
4. **`pred_excess` khác nghĩa:** LightGBM: `p_up − p_down`. ENS2, ENS3, E_S, E_Q: TB hạng. E_ob: điểm hồi quy. Mạng nơ-ron và T0b, T1: đầu hồi quy.
5. **Tên cột và tên model lệch nhau:** `multih_qc.csv` ghi MHQ / MH / E_MHQ / E_MH nhưng là bản nhãn đã sửa. MHc nằm ở file `XMH_*`.
6. **Thứ tự tên khác nhau:** laptop `preds_cls_<enc>_...`, PC1 `preds_<enc>_cls_...`.
7. **Nhãn cũ:** `preds_t0*`, `preds_bvol`, `preds_bmom`, `preds_t1_*` theo nhãn v1 hoặc v2. Không so với v4.
8. **File có dòng test đời trước:** nhóm 79.206 và 19.317 dòng chứa dòng ngoài val (5.358 + 13.959 = 19.317). Phải lọc `split == "val"`; hồ sơ này không đọc giá trị các dòng đó.
9. `preds_mhqc_test` và `*_swapped`: chỉ dùng bản không có `swapped` (T-032).
10. Dev của các fold năm nằm trong split train, nên file không có `split = "val"` ở F2023, F2024.

---

## 8. Danh sách run lỗi, sụp, huỷ

### 8.1 Head 1 tách riêng (laptop, PC1)

| Run | Ngày | Loại | Chi tiết | Nguồn |
|---|---|---|---|---|
| Bakeoff laptop | 22/10 | Không lỗi | 180/180 + 12/12 `ok`, không NaN. Yếu nhất: `groups_only no_ob` seed 1 F2023 AUC 0,465 | BK README §7 |
| Lưới PC1 | 22/10 | Không lỗi | 324 dòng `summary.csv`; `grid.err` chỉ có cảnh báo; `lgbm.err` rỗng | CP |
| `diag_events.py` | 23/10 | Vi phạm nhỏ | Lọc `split != "test"` nên xem val 164 dòng. Khi chấm đặc trưng GDKHQ phải ghi chú | NK §9 |
| `diag_events.py`, `diag_insider_deal.py` | 23/10 | Lỗi nhãn | Cột "DOWN" thực ra là FLAT; đã đính chính, tỷ lệ UP vẫn đúng | NK §11b |
| LightGBM Fval mọi biến thể có ticker | 23/10 | Sụp một phần | A_ob Fval 0,500, dừng sau 8/8/16/1/11 cây; C_ob có seed 1 cây; `lgbm_all` 15/6/1/1/4 cây | XS `summary.csv`, CP |
| Tone Gemini | 23/10 | Hoãn | 6 tài khoản còn 0–1% quota tuần; chạy 24/10 | NK §20, §20c |
| Nhãn §31 | 24/10 | Lỗi logic, phát hiện sau | MH, MHQ học nhãn lệch; dựng lại thành MHc, MHQc | NK §33 |
| Bản nháp §33 | 24/10 | Lỗi đơn vị, sửa trước khi train | Beta ra 0,01 do r theo tỷ lệ, m theo điểm %; đã sửa | NK §33 |
| `run_multih_q.py --fixed` lần 1 | 24/10 | Crash | Trùng tên biến `X` với module; sửa, chạy lại | NK §34b |
| `run_gate_screen.py` lần 1 | 25/10 | Crash | `ma20` là object, trước khi tính AUC; `astype(float)` | NK §37b |
| Bước b §37 | 25/10 | Không chạy | Bước a không đạt | NK §37b |
| Bản quý của MHX, MHS, GATE | 24–25/10 | Không chạy | Luật: chỉ chạy nếu bản tĩnh đạt | NK §36, §40, §41 |
| Transformer kết hợp (bậc 3) | 25/10 | Huỷ | Không qua cổng; META_GBM dừng sau 1–6 cây ở F2023, Fval | NK §44b |
| Kiến trúc lai phương án B | 25/10 | Huỷ | Về phương án A | NK §43, §44b |
| MHQc_final | 26/10 | Thay thế | 14 cột không dựng được cho phiên mới; thay bằng MHQc_live | EM |
| T-034 phụ lục model thị trường | 28/10 | Huỷ | Chỉ giữ mã so với thị trường | root `task_board.md` |
| Phần "giá của chính mã" | 28/10 | Bỏ | T-033 | root `task_board.md` |

### 8.2 T1 (head 1 cùng LLM, PC1, nhãn cũ)

| Run | Ngày | Loại | Chi tiết | Nguồn (TB) |
|---|---|---|---|---|
| Lần chạy lúc 14:10 | 19/10 | Lỗi chạy | `Start-Process -ArgumentList` mất dấu ngoặc, exit 2 | dòng 51 |
| `run2a` | 19/10 | **Sụp** | CE đứng ≈ ln 3, 5 lần chấm đoán một lớp, dừng ở bước ~2.800/3.744 | dòng 84–92 |
| `run2c` | 19/10 | **Huỷ** | Chưa bắt đầu; dừng chuỗi pid 26512 | dòng 92 |
| Chấm `run2a_snap` lần đầu | 19/10 | Lỗi | `OSError: paging file too small` khi chạy song song | dòng 89 |
| `run2c_lr5` | 19/10 | Chết giữa chừng | Đạt tiêu chí kill ở bước 936, người dùng chưa kill; tự học muộn, log dừng ở bước 3.100, không có `TRAIN exit`, không rõ lý do. Predict bước 2.808 sau đó | dòng 143–149, 192 |
| Tác vụ canh `run2a_lr5` | 19/10 | Bị dừng | Thiếu RAM, không phải lỗi run | dòng 137 |
| A5 lần 1 pid 20116 | 20/10 | Lỗi chạy | Lỗi ngoặc `-Command`; chạy lại bằng `-File` | dòng 193 |
| Chuỗi chạy thử sau A5 | 20/10 | Dừng | RAM thấp lúc 08:18 | dòng 196 |
| `v2_f2023` seed 0 | 20/10 | **Sụp** | Head 1 không học; MCC −0,011 | dòng 381, 386 |
| `v2_abl_facts` | 21/10 | **Sụp** | Đầu ra hằng số, MCC val 0 | dòng 385 |
| `v2_abl_num` | 21/10 | Dừng | Dừng ở 65% theo người dùng, giữ checkpoint bước 1.257, chưa predict | dòng 388 |
| `v2_run1_s1`, `v2_f2024_s1`, `v2_abl_facts_s1` | 21/10 | **Huỷ** | Chưa chạy | dòng 387–388 |
| `v4_run1` | 21/10 | Không predict | CE đứng ≈ ln 3; predict bị dừng khi đang nạp model, không ghi file; T-007 huỷ 27/10 | dòng 452, 633–637; root `task_board.md` |

Tổng kết TB dòng 386: train head 1 trong T1 không ổn định theo seed, 2/5 run sụp. Run `q3b` chết ở bước 640 là head 2, không tính ở đây.

### 8.3 Live

| Sự kiện | Chi tiết | Nguồn |
|---|---|---|
| T-032 | `team.json` 22, 23, 26/10 đổi chỗ FLAT ↔ DOWN. Phiên đã niêm phong giữ nguyên. Chạy lại 26/10: 22 FLAT → DOWN, 25 UP, điểm y hệt | root `task_board.md` |
| T-039 | PC1 tắt: head 1 lỡ giờ 21:00 ngày 30/10; head 2 lỡ phiên 28, 29/10 | root `task_board.md` |
| Thiếu dữ liệu live | `fown`, `fown_chg20` NaN ở 16, 23, 26/10; tin 26/09–21/10 không có trong DB | PROTOCOL §8 |
| "Bản chính" mốc tin | Chưa dựng; chỉ có bản cắt 14:15 | PROTOCOL §8 |

---

## 9. Mâu thuẫn và phần còn thiếu

### 9.1 Mâu thuẫn giữa tài liệu (liệt kê, không chọn)

| # | Nội dung | Nguồn A | Nguồn B |
|---|---|---|---|
| 1 | AUC `cls patchtst ob_lag1` | BK: 0,565/0,516/0,541 (0,541) | CP: 0,545/0,509/0,544 (0,533). Cùng cấu hình, khác code chạy (`bakeoff.py`, `neural_v4.py`) và máy |
| 2 | PatchTST 5 seed | BK ens5 (TB logit): 0,5578/0,5140/0,5410 | NK §13b (TB xác suất): 0,5580/0,5140/0,5411 |
| 3 | AUC E_Q | NK §17b, `rolling.csv`: 0,5593/0,5289/0,5581 | NK §30b: 0,5609/0,5198/0,5477. Không rõ vì sao |
| 4 | Lớp không bao giờ được chọn | FZ phần đầu: "không bao giờ chọn DOWN"; PROTOCOL §8 dòng 26/10: "chỉ ra UP / FLAT" | FZ đính chính, HT, RT: không bao giờ ra FLAT |
| 5 | sha `calib.json` | PROTOCOL §8 (26/10): `0fa80839…` | T-032: sha mới `11d64508…` (chỉ đổi `classes`, hệ số giữ nguyên) |
| 6 | t-stat backtest | NK §19b: "t-stat từng năm đều < 2" | `backtest.csv`: ENS2 2023 t = 2,09 (phí 0,4%); phí 0,2% có A_ob 2,06, S_nt 2,00, ENS2 2,36; momentum5 −2,22, −2,25 |
| 7 | Ứng viên cuối | TK §5, NK §17b: E_Q | TK dòng 22, NK §34b, HO, BC: MHQc. Mốc thời gian khác nhau |
| 8 | Xác suất 3 lớp cho `team.json` | HO 4.4: lấy p từ 5 booster h = 5 | Thực tế `b2/calibrate.py`: logistic trên điểm hạng |
| 9 | Sản phẩm | HO 4.1b, HT mục 1, NK §45c: 2 dự đoán, có giá của chính mã | T-033, BC: chỉ so với thị trường |
| 10 | Mã hoá nhãn | TB dòng 410 (đề xuất): DOWN 0 / FLAT 1 / UP 2 | Thực tế: FLAT −1 / DOWN 0 / UP 1. Tên sai ở `calibrate.py` giống đề xuất cũ |
| 11 | Số mã đường học §14 | NK §14 và cột `n_train_tickers`: 48 mã | `ticker_curve.py` bỏ ITA khỏi danh sách, nên 16 + 32 chỉ có 47 mã thật |
| 12 | Nhóm của `tab_1..5` | §44: thuộc PRICE | T-029: thuộc NEWS |
| 13 | Mốc LightGBM | task.md, BK: 0,578/0,522/0,518 (token gốc, có esg, bctc) | A_ob: 0,5795/0,5233/0,5000 (ob_lag1, bỏ esg, bctc). Khác đầu vào |
| 14 | Làm tròn | S_nt TB 0,5464 (§31b, `ablation_groups`), 0,5465 (§16b); MHc−S_nt F2023 +0,0081 (§33b), +0,0082 (§34b) | MHQc_live TB 0,5595 (EM), 0,560 (BC); long-short +0,17 (NK), bảng trừ ra +0,16 |
| 15 | Ngày cập nhật | NK dòng 3: "Cập nhật lần cuối 22/10/2026" | Nội dung NK đến 27/10 |

**Không phải mâu thuẫn, ghi để khỏi hiểu nhầm:** F2023 fit 32.123 (TB dòng 378, data v2) và 31.128 (v4): v4 bỏ 995 dòng `head1_mask = 0`. ENS2 "đạt" theo §13b nhưng kèm thiên lệch chọn model và phần tăng gần như toàn bộ ở Fval.

### 9.2 Hạn chế cần ghi trong báo cáo

- Fval đã mòn: "bỏ ticker", PatchTST, đặc trưng GDKHQ đều chọn sau khi nhìn Fval. Chọn MHQ thay E_MHQ cũng sau khi xem 3 fold (NK §32b).
- `k` của nhãn v4 và scaler token fit trên toàn train 2020–2024, nên fold 2023, 2024 nhìn trước nhẹ ở định nghĩa nhãn (BK README §8).
- Model quý 2/2025 của Fval học cả nhãn val quý 1/2025 (NK §17).
- Dữ liệu mã ngoài chỉ từ Vietcap; các cột dài hạn của vài mã khớp 82–96% (TK §6).
- MHQc_live không có số test; số test báo cáo là của MHQc 79 cột (FZ).
- Live chạy trên 47 mã, test trên 48 mã (có ITA).
- Hiệu ứng nhiễu seed mạng nhỏ ±0,01 mỗi fold, lớn hơn mọi chênh NEWS − NUM (NK §23c).

### 9.3 Chưa đọc được / còn thiếu

**Số liệu không có trong nguồn:**
- Số cây từng lần train theo quý của MHQc: `run_rolling.rolling` không log.
- IC, MCC của MHQc, MHc trên dev: không có file kết quả. Tính được từ preds dev (đề nghị tính cho benchmark).
- KTC của AUC MHQc trên từng fold dev: chỉ có KTC của chênh lệch.
- KTC của IC trên test; so cặp S_nt trên test.
- Script long-short trên test (§39): không lưu; không có KTC.
- Backtest của MHQc, MHc: chưa từng chạy.
- Số tham số LSTM và mạng đọc tin: không có trong log. Số ở mục 2.3, 2.4 do tôi đếm bằng cách dựng model trên CPU theo code (không train, không đọc dữ liệu test); phương pháp này ra đúng các số đã log của 5 encoder còn lại.
- Số dòng test `head1_mask = 0`: nguồn chỉ ghi 13.959 dòng chấm.

**Chưa đọc hết:**
- Đọc đầy đủ: `run_xs`, `run_rolling`, `run_multih`, `run_multih_q`, `run_mh_ext`, `run_test_once`, `train_final`, `backtest`, `run_abs`, `run_double_ens`, `run_regime_gate`, `run_gate_screen`, `run_experts`, `run_stack`, `run_newsnn`, `run_updown`, `run_mhx`, `run_sector`, `run_select`, `run_macro`, `run_ext`, `run_own`, `run_limits`, `run_hose_flow`, `ensemble`, `event_rule`, `ticker_curve`, `xs_features`, `bakeoff`, `top2`, `calibrate`, `predict_live`, `prep_test`, `run_mhqc_ext`, `run_ablation`, `gate_v4`, `lgbm_v4`, `neural_v4`, `compare_v4`, `lgbm_text`, `build_labels_v4`, `lag_ob_v4`, `encoders/*`, `finstar_train/{data,metrics,report}`, 2 bản `metrics.py`, `neural2`, `lgbm2`.
- Đọc một phần: `run_tone.py` (100 dòng đầu), `run_patterns.py` (80 dòng đầu + `boot_ci`), `ev_features.py` (60 dòng đầu), `phuong_an_A/prep.py`.
- Chỉ xem đầu file hoặc grep: `baseline/code/head1_exp/{common,lgbm,neural}.py`, `head1_exp2/{common2,analyze2}.py`, `bakeoff_exp/bakeoff_v2x.py`, `head1_exp2/q_*.sh`.
- Chưa đọc: `build_ext.py`, `validate_ext.py`, `fetch_vci_events.py`, `fetch_ext_hose.py`, `jev_tone.py`, `agy_tone_run.py`, `check_folds.py`, `table.py`, `diag/*.py`. Số của các phần này lấy từ NK.
- Chưa đọc: `head1_xs/RESEARCH_SPECIALIST_MODELS_2026-10-24.md`; log chi tiết `gate_screen.log`, `mhx.log`, `patterns.log`; `Training_model/process_phases/*` (trừ đầu file 12); định nghĩa từng cột tech/trade/media/macro ở `finstar/ohlcv/pipeline/features.py`, `Training_model/scripts/build_token_features.py` (minipc).
- `Training_model/runs/t0/report_folds.md`, `report_tokens.md`, `report_text_emb.md`: chưa đọc.
- PROTOCOL live benchmark: chỉ đọc mục 8 đến dòng 110.

**Thao tác ngoài phạm vi chỉ đọc, cần báo:**
- Tạo tạm `/tmp/preds_schema_ro.py` trên minipc để đọc metadata parquet bằng `.venv` của dự án, chạy xong đã xoá. Không sửa file dự án.
- Trên PC1, chỉ đọc metadata parquet và `token_spec.json`, `news_items.npz` (kích thước). File `*_Ftest.parquet` chỉ đọc schema, không đọc giá trị.
