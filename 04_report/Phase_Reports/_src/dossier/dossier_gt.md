# Hồ sơ dữ kiện: ground truth và các gói dữ liệu train FinSTAR (toàn bộ phiên bản)

Lập 30/10/2026, rà lại và bổ sung 31/10/2026. Dùng làm nguồn cho báo cáo capstone. Đường dẫn trong hồ sơ để tra lại, báo cáo cuối sẽ bỏ.

**Ký hiệu độ tin cậy:**
- **[KL]** = đã kiểm lại trong phiên này (chạy sha256, đọc schema parquet, đọc code, hoặc tự đếm).
- **[TL]** = chỉ theo tài liệu hoặc manifest, chưa tự kiểm.

**Ký hiệu đường dẫn:**
- `PC:` = `D:\Learning\FPT\Semester 9\AI Capstone\`
- `MP:` = minipc `/home/nhatbang/FPT_Capstone/`
- `DG:` = `MP:Data_Folder/Data_GroundTruth/`
- `CV:` = `MP:New_method_training/code_v4/`
- `FE:` = `PC:BCTC_Crawler/BCTC_Process/11_Feature_Engineering_FinSTAR/`

**Cách đếm:** parquet trên minipc chỉ đọc metadata và sha256. Các số "tự đếm" lấy từ bản chép trên PC1 `PC:New_method_training/26_10_2026_Data_method/base/ready_to_train_v4_4.parquet` (sha khớp `d1d3f1b7…`).
- Cột nhãn chỉ đọc ở train và val: để lấy 2 ví dụ ở mục 5 và kiểm lại C1–C7 ở mục 4.4. Dòng test và embargo không được nạp ở bước đó (lọc ngay khi đọc file).
- Với test và embargo chỉ đếm cột không phải nhãn: `split`, `date`, `head1_mask`, `head2_mask`, `audit_ok`, `explanation_source`, số token.
- Script trong scratchpad: `v44_light.py`, `c1c7_trainval.py`, `bad3.py`, `check_127.py`, `pq_meta.py`.

**Rà đủ 9 yêu cầu:**

| # | Yêu cầu | Mục | Tình trạng |
|---|---|---|---|
| 1 | Bảng phiên bản GT (v1–v12, GT_FINAL) | 1 | Đủ. Số toàn bảng của v10, v11 chỉ theo tài liệu |
| 2 | Bảng phiên bản nhãn | 2 | Đủ |
| 3 | Bảng gói train (v1 → v4_4_ext) | 3 | Đủ, sha đã chạy lại |
| 4 | Pipeline GT, C1–C7 chép từ code | 4 | Đủ, có đoạn code nguyên văn và kiểm lại trên train + val |
| 5 | Fact sheet | 5 | Đủ |
| 6 | Chia tập | 6 | Đủ, đã tự đếm |
| 7 | Cột cấm, lớp chống rò rỉ | 7 | Đủ |
| 8 | 127 cột v4_4 | 8 | Đủ, script đối chiếu với schema: 127/127, không thiếu, không thừa, không trùng |
| 9 | Lỗi đã sửa, lỗi còn mở | 9 | Đủ |

Mục 10 liệt kê tài liệu mâu thuẫn. Mục 11 ghi phần chưa đọc được.

---

## 0. Ba dòng phiên bản: đọc trước để khỏi nhầm tên

Có 3 dòng phiên bản cùng dùng tên kiểu "v1…v5". Trùng tên nhưng khác vật.

| Dòng | Là gì | Ai làm, ở đâu | Thời gian | Các bản |
|---|---|---|---|---|
| **A** | Dataset train đời đầu của module BCTC, lời giải thích là khuôn máy | PC1, `PC:BCTC_Crawler/`, có worker Herdr | 12–16/10 | `finstar_train_ready_v1` → v5 |
| **B** | Ground truth lời giải thích, thư mục `Data_GroundTruth` | Máy zafkiel + minipc, LLM qua Antigravity (`agy`) | 17–22/10 | GT v6 → v7 → (v7_bang, bỏ) → GT_FINAL → v8 → v9 → v10 → v11 → v12 |
| **C** | Gói train giao cho nhóm | PC1, laptop nhóm, minipc | 19–26/10 | `FinSTAR_train_data_v1` → `FinSTAR_data_v2` → v3 → `ready_to_train_v4` → v4_1 → v4_2 → v4_3 → v4_4 → v4_4_ext |

Dòng B nối tiếp dòng A: GT v6 nói rõ xây trên `train_ready_v5`, giữ nhãn, split, input số (`DG:README.md`). Nên "GT v1–v5" trong bảng mục 1 chính là `finstar_train_ready_v1–v5`.

**Các tên dễ nhầm:**

| Tên | Thực chất |
|---|---|
| `finstar_train_ready_v4` (15/10) | Dòng A. Không liên quan nhãn v4 |
| `ready_to_train_v4` (21/10) | Dòng C. Bảng train có nhãn v4 |
| "GT v8" trong gói v3 | Gói **v3** chứa **GT v8**. Số gói khác số GT |
| `label_v3_old` | Nhãn ±1% cũ, giống hệt nhãn dòng A và gói v1, v2, v3 |
| "Data v3" trong tiêu đề `process_phases/14_de_xuat_nhan_v4.md` | Đề xuất lúc đầu gọi là v3. Sau khi nhóm ra gói v3, nhãn mới đổi tên thành **v4** (§7 file đó) |
| `Data_GroundTruth_V2` | **Không phải** phiên bản GT. Là bản chép pipeline của minipc sang PC1 (18/10 17:45), dùng làm nguồn cho `GT_FINAL/build_final.py` |
| `Data_GroundTruth_v7_bang` | Bản dựng lại v7 trên PC1 từ DB, bỏ dở. Pipeline chép lại, không phải bước kế tiếp |
| `Data_GroundTruth` (PC1 cũ) | Bản local cũ hơn minipc, thiếu `13`, `14`, `15` (`PC:ground_truth_verify/REVIEW_GROUND_TRUTH.md` §7.4) |

**Gói nào chứa GT nào:**

| Gói train | Lời giải thích | Nhãn |
|---|---|---|
| `FinSTAR_train_data_v1`, `FinSTAR_data_v2` | GT_FINAL (v6 số + v7 chữ) | ±1% |
| `FinSTAR_data_v3` | GT v8 | ±1% |
| `ready_to_train_v4` | GT v8, tắt mẫu đổi nhãn | v4 |
| v4_1 | GT v9 | v4 |
| v4_2 | GT v10 | v4 |
| v4_3 | GT v11 | v4 |
| v4_4, v4_4_ext | GT v12 | v4 |

---

## 1. Bảng phiên bản ground truth

Cột "Viết lại" = số lời giải thích đổi so với bản trước. "Đạt" = tỷ lệ qua bộ kiểm của đúng bản đó.

| Bản | Ngày | Rộng | Thay đổi so với bản trước | Vì sao | Viết lại | Đạt | Người / máy | Kết quả | Nguồn |
|---|---|---|---|---|---|---|---|---|---|
| **GT v1** (`finstar_train_ready_v1`) | 12/10 (bản 18 cột); đóng gói lại 14/10 23:14 (bản 29 cột còn lại) | 79.676 × 29 | Bản đầu. Khuôn tất định 4 trụ cột CFA + kết luận, thẻ `[SRC: ...]`. Nhãn ±1%. Tin cắt 15:00, cửa sổ 7 ngày. Bản 14/10 thêm metadata ngày công bố BCTC, ESG | Lần đầu đóng gói | 79.676 (sinh tự động) | Chưa có C1–C7. 322/322 test, 0 vi phạm PIT | Nhóm agent `.agents/teamwork` trên PC1 (orchestrator, worker_m1_m4_1, reviewer, challenger, auditor) | Có lỗi rò nhãn vào lời giải thích (mục 9) | `PC:.agents/teamwork/orchestrator_1/handoff.md`, `FE:reports/phase1_labels_audit_report.md`, `acceptance_audit_report.md` [TL]; rộng, sha [KL] |
| **GT v2** | 15/10 17:18 | × 29 | Vector số 8 slot (bỏ 9 slot BCTC thô, 4 slot ESG luôn trống). Prompt dùng fact sheet Vietcap + MD&A tối đa 512 token. Scaler fit trên train | Thêm 9 slot BCTC làm val macro-F1 từ 0,383 xuống 0,353 | Không ghi | Không có | Module BCTC | 75.435/79.676 dòng có BCTC trong prompt | `FE:reports/phase7_package_v2_report.md` [TL]; rộng, sha [KL] |
| **GT v3** | 15/10 20:21 | × 29 | Giá trị trùng v2, chỉ khác kiểu chuỗi Arrow. Kiểm 4 kỳ KDH không vào dữ liệu | Đóng gói lại khi bảng BCTC tạm có 1.230 kỳ | 0 | Không có | Worker 2 của Herdr, task T06 | Không đổi nội dung | `FE:reports/phase7_package_v3_report.md`, `FE:README.md` §6.1, `PC:Herdr_Orches/TASK_BOARD.md` [TL]; rộng, sha [KL] |
| **GT v4** | 15/10 21:41 | × 29 | Bỏ câu lợi suất 5 phiên tới. Trụ cột BCTC lấy từ fact sheet Vietcap. Bỏ số 0 ảo. Số âm giữ đúng dấu. MD&A cắt còn 120 token | Rò nhãn vào 100% lời giải thích, lệch số so với prompt | 79.676 lời giải thích; 39.825 prompt | 9/9 tiêu chí T09: 0 rò, 0 "0.0 tỷ", số BCTC khớp prompt | Worker 2 của Herdr, task T09 | Hết rò nhãn. Nhãn 3 lớp chuẩn hoá trong `dataset_loader.py` | `FE:reports/giai_doan_2_2026_10_15/T09_v4.md`, `FE:GIAI_DOAN_2_DATA_FOR_2_HEADS_2026_10_15.md` §3 [TL]; sha [KL] |
| **GT v5** (`train_ready_v5`) | 16/10 16:50 | × 25 | Bỏ MD&A mâu thuẫn Vietcap. BVH doanh thu 0 coi như thiếu. `bctc_*` theo kỳ trong prompt. Bỏ 5 cột bẩn. Macro đã scale. Thêm `bctc_age_days` | Audit 16/10 | 4.553 dòng giải thích; 6.052 dòng prompt | 0 dòng `0 VND`. Token p99 983, có 4 dòng > 1.024 | Module BCTC | Nạp DB `finstar.train_ready_v5`, 17/10 chuyển sang `bctc.train_ready_v5` | `FE:reports/phase7_package_v5_report.md` [TL]; rộng, sha [KL] |
| **GT v6** | 17/10 16:14 | × 96 | Làm lại toàn bộ chữ, vẫn là khuôn tất định: giá thô phiên t, News V2.2 (5 phiên, đăng trước 14:15, thay cho 7 ngày, 15:00 của bản đầu), ESG v32 strict, kết luận theo tín hiệu | Giá điều chỉnh ngược lộ tương lai (91,7% mẫu train lệch > 1%). Kết luận chỉ 3 câu cố định. ESG luôn "chưa có" | 79.676 | Kiểm định A1–A3 đều 0 vi phạm (chưa có C1–C7) | Claude (lõi), worker acc2 (tin), acc4 (ESG), acc3 (kiểm nhãn), chạy trên zafkiel | Nạp `finstar_gt.ground_truth_v6`. Giải thích quá dài: p50 676, p99 1.012 token | `DG:README.md`, `DG:data/GT_V6_MANIFEST.json`, `DG:reports/v6_audit.json` [TL]; rộng [KL] |
| **GT v7** | 18/10 13:39, nạp DB 13:42 | × 33 | Kiến trúc mới 2 tầng: 7 module dữ kiện → tầng 1 bằng code → bộ chọn 6 ý → tầng 2 LLM viết. Thêm bộ kiểm C1–C7 | Muốn văn chuyên gia, chọn lọc, không liệt kê. Mục tiêu 300–450 token | 79.676 | Lần đầu 98,3%; sau cùng 99,7% (kiểm độc lập 99,655%) | `gemini-3.8-flash-low` qua Antigravity trên zafkiel, acc1/2/4/5/6. Claude điều phối | `l2` 78.172, `l2_retry` 1.197, `template` 307. Chạy lại 1.504 mẫu | `DG:reports/GT_V7_FINAL.md`, `DG:reports/L2_FULL.md`, `DG:GROUND_TRUTH_PLAN_V7.md`, `PC:ground_truth_verify/REVIEW_GROUND_TRUTH.md` §7 [TL]; rộng [KL] |
| v7_bang (nhánh bỏ) | 18/10 12:52 | × 116 | Dựng lại v7 từ DB trên PC1, thêm cột C1–C7 và `sources_json` | Lúc đó v7 trên minipc chưa xong | 60.059 chép từ Gemini; thiếu 19.617 | C1–C7 100% trên phần có lời giải thích | Claude trên PC1 | **Không dùng, không nạp DB.** v7 trên DB chứa nguyên văn 60.059/60.059 câu này và lấp đủ phần thiếu | `PC:ground_truth_verify/Data_GroundTruth_v7_bang/README_V7_BANG.md`, `GT_V7_BANG_MANIFEST.json` [TL]; rộng [KL] |
| **GT_FINAL** | 18/10, nạp DB 18:09 | × 120 | Gộp v6 (nhãn, số) + v7 (chữ). Thêm `fact_sheet_vi`, `head2_mask`, `extra_word_not_in_facts`, 2 cột đếm token. Bỏ prompt và đích cũ của v6 | Cần một bảng train duy nhất | 0 | Như v7 | Claude trên PC1 (`build_final.py`) | `head2_mask` 79.334: train 59.634, val 5.304, test 13.930, embargo 466 | `MP:pc1_upload_20261026/ground_truth_verify/GT_FINAL/README.md`, `GT_FINAL_MANIFEST.json` [TL]; rộng [KL] |
| **GT v8** | 21/10 14:36 | × 33 (final × 120) | News V2.3: gom cụm tin bằng bge-m3, ngưỡng 0,787. Chạy lại tầng 1 và bộ chọn | Bản cũ bỏ sót gần nửa số cặp tin cùng sự kiện. F1 cặp tin 0,66 → 0,77 | 6.974 (8,8%) | 99,6% | Như v7 (`13_l2_run_fast.py`) | `l2` 78.165, `l2_retry` 1.200, `template` 311. Vào gói v3 | `DG:reports/GT_NEWS_V2_3_REBUILD.md`, `DG:reports/GT_V8_FINAL.md`, `MP:FinSTAR_data_v3_2026-10-21/01_THAY_DOI_DU_LIEU_V3.md` [TL]; rộng [KL] |
| **GT v9** | 21/10 20:51 | × 33 (final × 120) | Thay nhãn ±1% bằng nhãn v4. Dữ kiện không đổi, chỉ đổi `kich_ban`, `nguoc_kich_ban` | Tiêu đề lời giải thích cũ theo nhãn cũ | 5.656 | Mẫu viết lại 99,7%; toàn bảng 99,6% | acc2/4/5/6 (566 lô, 23 phút); sửa 106 mẫu bằng acc1/2/6. `gemini-3.8-flash-low` | `l2` 78.164, `l2_retry` 1.191, `template` 321. Vào v4_1. Sửa tay 1 lỗi tên riêng | `MP:New_method_training/task_board.md` B1, `DG:reports/GT_V9_FINAL.md`, `CV:gt_v9/MANUAL_FIXES.log`, manifest v4_1 [TL]; rộng [KL] |
| **GT v10** | 22/10 00:30 | × 34 (thêm `n_risk`) | Luật 0 ưu tiên rủi ro trong bộ chọn. Thẻ `[RỦI RO …]`. Luật viết 8. Kiểm C8 | Chỉ 2 loại sự kiện chữ có giá trôi một chiều: tin pháp lý (−1,23 điểm %, âm 6/6 năm) và thông báo tòa án HOSE (−2,46). 801 mẫu có tin pháp lý nhưng fact sheet thiếu | 1.499 | Lượt 2: 95,4%, C8 100%. Mẫu viết lại 98,3%. Toàn bảng C1–C8 99,6% | acc1/2/4/5/6, 150 lô, 5 phút. Sửa 69 mẫu | `l2` 78.133, `l2_retry` 1.218, `template` 325. Vào v4_2. Test được viết lại, người dùng duyệt 22/10 | `CV:gt_v10/GT_V10_RISK_PRIORITY.md`, manifest v4_2 [TL]; rộng [KL] |
| **GT v11** | File 22/10 02:05–02:06; tài liệu ghi xong 14:37 (xem mục 10) | × 34 | Siết văn phong: C9 (N1–N8), C10 (cơ chế bịa), luật viết 9. Room khối ngoại bỏ chiều. Tin pháp lý luôn "-" | Chấm 22/10: khoảng 13,5% có câu khẳng định chắc chắn, quy nhân quả, nói quá; khoảng 3% bịa cơ chế | 17.316 (style 12.304, room 3.551, input 1.136, template 325) | Mẫu viết lại 98,5%; toàn bảng 99,7% | Máy zafkiel, chạy không người trông, 22/10. Tài liệu không ghi tài khoản và model; `13_l2_run_fast.py` mặc định `gemini-3.8-flash-low` | `l2` 16.278, `l2_retry` 677, `template` 361 trên phần viết lại. Vào v4_3 | `CV:gt_v11/GT_V11_QUALITY.md`, manifest v4_3 [TL]; rộng [KL] |
| **GT v12** | 22/10 15:24 | × 34 | Bỏ MD&A thủ tục (`common.BOILERPLATE_MDA`) và dữ kiện độ rộng thị trường tự mâu thuẫn. Bỏ 23.417 fact MD&A và 96 fact độ rộng khỏi `facts_all_json` | 3.378 fact sheet (4,2%) có ô MD&A không có nội dung kinh doanh, 66% lời giải thích của chúng có dùng | 3.441 | Lượt đầu 97,1%: C1 99,9, C3 99,4, C5 99,5, C9 98,8, C10 99,7. Mẫu viết lại 99,4%. **Toàn bảng `audit_ok` 99,674%, trong `head2_mask` 100%** [KL tự đếm, không tài liệu nào ghi]. **Riêng C1–C7 chạy lại trên train + val: 99,623%, trong `head2_mask` 100%** [KL, mục 4.4] Máy zafkiel, Gemini qua agy, acc1/2/4/5/6, 345 lô; sửa 99 mẫu nhưng hết quota tuần | `l2` 3.342, `template` 99 trên phần viết lại. Toàn bảng `l2` 77.663, `l2_retry` 1.572, `template` 441 [KL tự đếm]. **Bản cuối** | `CV:gt_v12/GT_V12_MDA_BREADTH.md`, manifest v4_4 [TL]; số tự đếm [KL] |

**Sha rút gọn của GT:**

| Bản | sha | Trạng thái |
|---|---|---|
| v1 | `18782416` | [KL] |
| v2 | `dffdf071` | [KL] |
| v3 | `b1e9b797` | [KL] |
| v4 | `d4a06289` | [KL] |
| v5 | `f529abd2` | [KL] |
| v6 | `29865296` | [KL], khớp `GT_V6_MANIFEST.json` |
| v7 | `cca5407b` | [KL], khớp `GT_FINAL_MANIFEST.json` |
| v7_bang | `b5ae6b00` | [KL], khớp `GT_V7_BANG_MANIFEST.json` |
| GT_FINAL | `de6fba35` (bản PC1, mảng dạng chuỗi JSON) [KL]; `eb8bac27` (bản export DB, nằm trong zip gói v1) [TL] | |
| v8 | `679695da`; final `445502e9` | [KL], khớp `db_specs/finstar_gt_v8_report.json` |
| final v9 | `792d9450` | [KL], khớp manifest v4_1 |
| final v10 | `043bb4bd` | [KL], khớp manifest v4_2 |
| final v11 | `0c3ad288` | [KL], khớp manifest v4_3 |
| final v12 | `20058779` | [KL], khớp manifest v4_4 |

`ground_truth_v9`, `v10`, `v11`, `v12` (bản 33–34 cột) không có sha trong tài liệu, nên không có gì để đối chiếu.

**Trên DB `finstar_gt`** có `ground_truth_v6`, `ground_truth_v7`, `ground_truth_final`, `ground_truth_v8`, `ground_truth_final_v8`, `train_table_v3`, `train_table_v4_1`. **v4_4 chưa nạp DB** (`PC:task_board.md` T-012, `PC:BAO_CAO_CHINH.md` §2) [TL].

**Thử model cho tầng 2 trước khi chốt** (`DG:GROUND_TRUTH_PLAN_V7.md` §9) [TL]:

| Model | Kết quả |
|---|---|
| Model mặc định agy | 100% trên 180 mẫu, chậm (khoảng 320 giây/lô) |
| `gemini-3.8-flash-low` | 97,0% trên 300 mẫu; 98% trên 7.660 mẫu chạy thật |
| `gpt-oss-120b-medium` | 80%, bịa số 2/10 mẫu |
| `claude-sonnet-4-6` | 20% (quá dài), tốn 9%/lô |
| `qwen3.5:9b` qua Ollama | 47,9% trên 48 mẫu (`README_V7_BANG.md`) |

Chế độ `plan` tốn quota gấp khoảng 3,5 lần chế độ không plan (1,58% so với 0,45% hạn mức tuần/100 mẫu). Tốc độ cuối khoảng 21.000 mẫu/giờ sau khi sửa lỗi agy không tự thoát.

---

## 2. Bảng phiên bản nhãn

| Bản | Dùng ở | Công thức | Giá | Mốc | Ngưỡng FLAT | Phân bố lớp FLAT / DOWN / UP | Nguồn |
|---|---|---|---|---|---|---|---|
| **Nhãn gốc ±1%** | Dòng A, GT v6–v8, gói v1–v3 | excess = R5 mã − trung vị R5 của 48 mã. UP nếu excess ≥ +1, DOWN nếu ≤ −1, còn lại FLAT | `adj_close` vnstock, điều chỉnh ngược | Trung vị 48 mã cùng ngày | ±1 điểm % cố định | Train 26,5 / 36,2 / 37,3. Val 32,8 / 32,2 / 35,1. Test 27,1 / 36,0 / 36,9. Toàn bộ: 21.552 / 28.599 / 29.525 | `FE:reports/phase1_labels_audit_report.md`, `DG:reports/v6_audit.json` [TL] |
| v2, v3 | Gói v2, v3 | **Không đổi.** Giống hệt ±1% | | | | | v2: `process_phases/10` kiểm 118 cột chung giống hệt. v3: `process_phases/14` §7 và `New_method_training/task_board.md` A1, 0/79.676 dòng khác [TL] |
| **Nhãn v4** | GT v9 trở đi, `ready_to_train_v4` trở đi | Xem công thức bên dưới | `adj_close_pit` | Trung vị cùng ngày, chỉ mẫu hợp lệ | \|excess\| < 0,270749 × `sigma_idio60` × √5 | Train 26,52 / 36,14 / 37,34. Val 26,11 / 35,98 / 37,91. Test 27,95 / 35,44 / 36,61 | `PC:Training_model/data_v4/build_labels_v4.py` [KL code]; `labels_v4.manifest.json` [TL, phân bố test chép từ manifest, không tự tính] |

**Công thức nhãn v4 chính xác** (từ `build_labels_v4.py`) [KL code]:

```
A          = adj_close_pit
fwd(t)     = A[t+5] / A[t] − 1            (5 phiên theo lịch sàn, lưới đủ phiên cho mọi mã)
label_ok   = fwd có giá trị, flag_no_trade = 0 ở mọi phiên t..t+5
res(t)     = return(t) − trung vị return cùng ngày
sigma      = std của res trong 60 phiên tới hết t, tối thiểu 20 phiên
head1_mask = label_ok và sigma có giá trị và sigma > 0
med(t)     = trung vị fwd cùng ngày, chỉ trên dòng head1_mask = 1
excess     = fwd − med                    (điểm %)
band_z     = |excess| / (sigma × √5)
k          = phân vị của band_z trên train, tại đúng tỷ lệ FLAT train cũ (0,265222)
nhãn       = FLAT nếu band_z < k; ngoài dải: UP nếu excess > 0, DOWN nếu excess < 0
```

**Các hằng số:**

| Hằng | Giá trị | Ghi chú | Trạng thái |
|---|---|---|---|
| k | **0,270749** | Fit trên cả train 2020–2024, cố định, không fit theo fold | [KL] manifest v4_4 |
| Chân trời | 5 phiên | | [KL] |
| Cửa sổ sigma | 60 phiên, tối thiểu 20 | Chỉ dữ liệu tới hết t | [KL code] |
| Cắt | ±15 điểm % | Cột `excess_return_5d_clip`, đích hồi quy | [KL code] |
| `EXCESS_SCALE` | **4,336721** | Độ lệch chuẩn cột đã cắt, chỉ trên train. Bản cũ 4,59 tính cả test | [KL] manifest |
| Mã hoá | −1 FLAT, 0 DOWN, 1 UP | Giữ như cũ vì khoảng 10 chỗ code đọc | [KL code] |
| Nhãn đổi | 7,19% dòng `head1_mask = 1`, tức 5.656 dòng | | [TL] manifest |
| `limit_lock_t` | 3,98% | Đóng cửa ở trần/sàn ngày t. Bỏ khỏi top/bottom khi tính long-short, IC vẫn tính | [KL tự đếm]; code theo `New_method_training/task_board.md` B4 [TL] |
| `label_abs_5d` | ±1% trên giá tuyệt đối | Chỉ lưu, không train | [KL code] |

**`head1_mask`:** 995 dòng = 0, tất cả ở train [KL tự đếm, train 58.894 dòng = 1]. Gồm khoảng 960 dòng đầu 2020 chưa đủ 20 phiên lịch sử (phiên hợp lệ đầu tiên 06/02/2020 [KL]) và 35 dòng có phiên ngừng giao dịch trong cửa sổ (VND, ACB, DGC, LPB, SHB, VIB khi chuyển sàn) [TL]. Dòng = 0 giữ nhãn và lợi nhuận v3 để code cũ không gặp NaN, không dùng để train hay chấm.

**Vì sao đổi nhãn** (`PC:New_method_training/01_THAY_DOI_DU_LIEU_V4.md`, `process_phases/14` §5) [TL]:

| Ngưỡng | Tỷ lệ FLAT train theo 5 nhóm vol20 (thấp → cao) | Val theo vol20 | Theo năm | Theo mã (train) |
|---|---|---|---|---|
| ±1 điểm % | 35,6 → 17,9% | 48,4 → 22,5% | 20,2–34,8% | 16,4–40,6% |
| k × vol20 × √5 (đã loại) | 19,7 → 31,4% (ngược) | 22,2 → 38,1% | 25,3–28,0% | 18,2–35,1% |
| **k × sigma_idio60 × √5** | 26,5 / 26,7 / 27,4 / 26,8 / 25,3% | 31,2 → 20,1% | 24,9–28,6% | 22,0–31,2% |

Ngũ phân vị vol20 của nhãn v4 khớp `labels_v4.manifest.json`: 0,265 / 0,2671 / 0,2743 / 0,2676 / 0,2527 [TL manifest].

**Tác động lên baseline LightGBM, cùng đặc trưng, cùng fold, chỉ khác nhãn** (2023 / 2024 / val, `PC:Training_model/data_v4/gate_result_v4.csv`) [KL file log]:

| | Nhãn cũ | Nhãn v4 |
|---|---|---|
| Luật "ít dao động → FLAT", MCC | 0,082 / 0,008 / 0,077 | 0,020 / −0,030 / 0,034 |
| LightGBM, MCC | 0,094 / 0,046 / 0,106 | 0,064 / 0,018 / 0,029 |
| LightGBM, AUC lên/xuống | 0,572 / 0,524 / 0,519 | 0,578 / 0,522 / 0,518 |
| LightGBM, IC | 0,111 / 0,026 / 0,010 | 0,126 / 0,031 / 0,003 |

Đọc: MCC cũ phần lớn là lối tắt "ít dao động → FLAT". Khả năng đoán chiều không đổi. Không so MCC giữa nhãn cũ và v4.

**Kiểm toán độc lập nhãn ±1%** (`DG:reports/A1_label_audit.md`, Antigravity QA Auditor, 17/10) [TL]:

| Phép thử mốc so sánh | Tỷ lệ khớp nhãn v5 trên giá v5 | Trên giá PIT |
|---|---|---|
| (a) Trung vị toàn bộ 48 mã | **100,00%** (sai số tối đa 0 điểm %) | 99,34% (79.151/79.676) |
| (b) Trung vị bỏ chính mã đó | 98,01% | 97,84% |
| (c) VN-Index | 83,91% | 83,87% |

Lệch khi đổi sang giá PIT: 525 mẫu (0,66%), gồm 496 mẫu sát ngưỡng ±1% và 29 mẫu thiếu giá t+5. Lớn nhất 9,21 điểm % ở `SHB_20211005` (chuyển sàn HNX sang HOSE). 6 trong 10 ca lệch lớn nhất rơi vào ngày 16/09/2026, chính là ngày lỗi nguồn giá đã nêu ở mục 9.1 #15.

---

## 3. Bảng phiên bản gói train

| Gói | Ngày | Dòng × cột | Thay đổi | sha bảng | Token features | head2_mask |
|---|---|---|---|---|---|---|
| `FinSTAR_train_data_v1` | 19/10 (zip 20:53) | 79.676 × 120 | Export DB của GT_FINAL + `token_features_v1` (tech 22, trade 6, esg 31, media 18, bctc 8, macro 27, cal 3) | `eb8bac27` (`de6fba35` là bản PC1 cùng nội dung). Zip `ddacc778` [KL] | `3ff352f7` | 79.334 |
| `FinSTAR_data_v2_2026-10-19` | 19/10 | 79.676 × 120 | Bỏ `tabular_feature_vector`, `tabular_mask_vector`; thêm `tabular_safe_vector`, `tabular_safe_mask` (6 slot). Macro 27 → 23 cột. ESG 31 → 18 cột. Sửa media giả. Có `metrics.py` chung và baseline LightGBM | `9afce01a` | `fb85cddc` | 79.334 |
| `FinSTAR_data_v3_2026-10-21` | 21/10 15:45 | 79.676 × 120 | Tin làm sạch (News V2.3/2.4), embedding bge-m3 1024 thay BKAI 768, GT v8. Nhãn, split, số giữ nguyên | `d09dd785` | `3630bc72` | 79.331 |
| `ready_to_train_v4` | 21/10 17:02 | 79.676 × 127 | Nhãn v4 + 7 cột mới. `kich_ban` gán lại theo nhãn mới. `head2_mask` tắt mẫu đổi nhãn | `c809100c` [KL] | dùng lại v3 | 73.691 |
| `ready_to_train_v4_1` | 21/10 20:53 | × 127 | GT v9. Chỉ 9 cột lời giải thích/audit đổi, chỉ ở 5.656 dòng | `b6528a1f` [KL] | | 79.322 |
| `ready_to_train_v4_2` | 22/10 00:31 | × 127 | GT v10. 17 cột fact sheet/lời giải thích đổi ở 1.499 dòng | `97b2ed8c` [KL] | | 79.302 |
| `ready_to_train_v4_3` | 22/10 14:35 | × 127 | GT v11. Viết lại 17.316 dòng; thêm 1.391 dòng chỉ đổi đầu vào; 4.532 dòng chỉ đổi tầng 1 | `c8aebb98` [KL] | | 79.267 |
| **`ready_to_train_v4_4`** | 22/10 15:25 | × 127 | GT v12. Viết lại 3.441 dòng; 20.072 dòng chỉ đổi `facts_all_json`. **Bản chính thức** | `d1d3f1b7` [KL, cả minipc và PC1] | | **79.187** |
| `ready_to_train_v4_4_ext` | 26/10 15:47 | 79.676 × 142 | v4_4 + 15 cột `ext_*` lùi 1 phiên (CafeF tự doanh, thoả thuận, thống kê đặt lệnh, room; lịch cơ cấu chỉ số). 127 cột gốc giữ nguyên. **Model cuối không dùng** | `4baed21a` [KL] | | 79.187 |

Rộng của mọi gói: [KL parquet metadata], trừ gói v1 (bảng nằm trong zip, lấy từ manifest trong zip). Sha bảng v2, v3 [KL, chạy lại khớp manifest]; bảng v1 [TL manifest trong zip]; zip v1 [KL]. Sha token features [TL].

**Bản phụ:**

| Tên | Là gì | sha |
|---|---|---|
| `token_features_v3_oblag1` | Sổ lệnh + khối ngoại lùi 1 phiên (`data_v4/lag_ob_v4.py`) | `d0c512b1` [TL `Project_proposal.md`] |
| `train_table_v3_db.parquet` | Bản nạp DB của v3 | `fed907b0` [KL] |
| `train_table_v4_1_db.parquet` | Bản nạp DB của v4_1, `ohlcv_window` ghi dạng JSON nên khác sha file | `4ff51d16` [KL] |
| `labels_v4.parquet` | Nhãn v4 | `d216bccc` [TL manifest] |
| `ohlcv_daily.csv` (Data_OHLC) | Nguồn giá nhãn v4 | `d82a1fc4` [TL manifest] |
| `ext_features.parquet` | Chỉ cột `ext_*` | `11190a90` [TL] |

**Vì sao đổi gói:**
- v1 → v2: bỏ cột rò `close`, bỏ đặc trưng mức, sửa giá trị giả. `process_phases/10`: v2 tốt hơn về độ đúng, không tốt hơn về khả năng dự báo.
- v2 → v3: làm sạch tin. ΔMCC ≈ 0 trên 3 fold.
- v3 → v4: sửa 4 lỗi đo của nhãn (mục 9).
- v4 → v4_4: chỉ sửa head 2. Nhãn, đầu vào số, schema giữ nguyên.
- v4_4_ext: thêm dữ liệu cho head 1. Kết quả không giúp: −0,0085 (`PC:BAO_CAO_CHINH.md` §3) [TL].

**Bảng nào dùng cho run nào** [TL]:

| Run | Bảng |
|---|---|
| T0, T1 run1, run2* | GT_FINAL / gói v1 |
| `v2_run1`, `v2_f2023`, `v2_f2024` | v2 |
| `v4_run1` | v4, head 2 học 73.691 mẫu |
| Head 2 q3b, q7b | v4_1 |
| Head 2 q15b (ck800, ck1872), test head 2, fact sheet live | v4_4 |

**Trên PC1:** `ready_to_train_v4.parquet` và `v4_1.parquet` ở `New_method_training/` bị agent xoá ngày 26/10, người dùng xác nhận không ảnh hưởng nhiều. Bản trên minipc còn đủ (`Process_phases/01_tach_head_4_may.md`) [TL]. Trên minipc đã thấy đủ v4 → v4_4 [KL].

---

## 4. Kiến trúc pipeline ground truth

### 4.1 Các bước

```
snapshot DB (snapshot_20261017, 20 bảng; từ v8: snapshot_20261021_news_v2_3)
  → 7 module dữ kiện: v7_feat_ohlcv, _market, _news, _bctc, _sector, _esg, v7_memory (không dùng nhãn của mẫu)
  → 06_layer1.py: 7 đoạn gt_*_vi + facts_all_json + sal_pct (không LLM)
  → 21_risk_facts.py (từ v10): dữ kiện rủi ro
  → 08_selector.py: tối đa 6 ý, ghi selected_facts_json
  → 10_l2_requests.py / 16_l2_rerun_prep.py: yêu cầu cho LLM, ghi l2_input_json
  → 13_l2_run_fast.py: Gemini viết (lô 10 mẫu)
  → 14_l2_pack.py → 12_l2_audit.py → 15_finalize.py --fix-requests → chạy lại → 15_finalize.py
  → 17_build_final.py: fact_sheet_vi, đếm token, head2_mask
  → 19 / 22 / 25 / 28: vá vào ready_to_train_v4_x, assert dòng khác giữ nguyên từng ô
```

Thư mục `DG:scripts/` có tới `20_train_v4_1_db.py`. Các script 21–28 chỉ nằm ở `CV:gt_v10`, `gt_v11`, `gt_v12` [KL].

**Nơi chạy:** thư mục làm việc trên zafkiel là `/home/zafkiel/Workspace/CapstoneProject/GroundTruth` [KL `worker_prompts/`]. Minipc giữ bản chép.

**Ai viết module dữ kiện v7** (`DG:GROUND_TRUTH_PLAN_V7.md` §7, `DG:worker_prompts/`) [TL]:

| Tài khoản agy | Việc |
|---|---|
| acc1 | Kiểm toán rò rỉ độc lập (`audit/a2_v7_leak_audit.py`) |
| acc2 | Module OHLCV |
| acc3 | Module tin, hết quota lúc 17:40 ngày 17/10 |
| acc4 | Module thị trường, sau đó module ngành (`w3_sector.md`) |
| acc5 | Module BCTC |
| acc6 | ESG, và làm nốt module tin thay acc3 |
| Claude | Điều phối, `v7_memory.py`, tầng 1, bộ chọn, review, chạy lại test |

Đợt 1 làm module, đợt 2 sửa lỗi và thêm dữ kiện lịch sử `hist_*`. Worker báo quá tay khoảng 1/4 số phát hiện "nghiêm trọng", nên Claude kiểm lại mọi kết luận phán đoán.

### 4.2 Lớp 1: dữ kiện và bộ chọn

**Mỗi dữ kiện (`common.fact`)** gồm `modality`, `metric`, `value`, `unit`, `period`, `source_span`, `phrase_vi`, `salience`, `direction` ("+" thường có lợi, "-" bất lợi, None là bối cảnh) [KL code]. Ràng buộc trong `DG:SPEC_V7_FEATURES.md`:
- không nhìn tương lai;
- bắt buộc có phép kiểm cắt dữ liệu tại t;
- số trong câu phải đi qua `fmt_*`;
- tối đa 8 dữ kiện mỗi module.

**`06_layer1.py`** [KL code]:
- Mỗi module lấy tối đa 4 dữ kiện nổi bật nhất, bỏ câu lặp số.
- Câu = `phrase_vi` + câu diễn giải theo quy tắc (`interpretations.py`, khoảng 110 loại, không số, không nói tương lai, không dựa vào nhãn).
- `sal_pct` = phân vị mức nổi bật trong từng module, tính trên **train**.
- Tin tức: tối đa 2 câu sự kiện + cơ chế tác động. BCTC: trích MD&A cuối đoạn. ESG: ảnh chụp quản trị + tối đa 2 trích dẫn đã lọc.
- `sal_pct` cố định cho dữ kiện chữ: tin thứ nhất 0,95, tin thứ hai 0,85, MD&A 0,6, ESG snapshot 0,5, trích ESG 0,4.

**`08_selector.py`, không nhìn nhãn** [KL code]:

| Tham số | Giá trị |
|---|---|
| `MAX_SELECT` | 6 |
| `MAX_PER_MODALITY` | 2 |
| `LENS_MIN` | 0,5 |
| `COUNTER_MIN` | 0,3 |
| `MAX_RISK` (từ v10) | 2 |

Các luật:
- **Luật 0 (v10):** dữ kiện rủi ro "luôn chọn" lấy trước, không chịu giới hạn. "Ưu tiên" chỉ lấy khi còn dưới 2 dữ kiện rủi ro. Luật phản chứng không bỏ dữ kiện rủi ro. Có rủi ro thì bỏ fact `silent_move`.
- **Luật 1:** ba góc nhìn hiện tại / quá khứ / xung quanh, mỗi góc lấy ý nổi bật nhất nếu `sal_pct` ≥ 0,5.
- **Luật 2:** lấp tới 6 ý theo `sal_pct`, tối đa 2 ý mỗi modality, bỏ ý lặp số.
- **Luật 3:** nếu mọi ý có hướng đều cùng chiều và có ý ngược chiều (`sal_pct` ≥ 0,3), ý đó thay ý yếu nhất không bắt buộc.
- Góc nhìn tính bằng hàm `lens()` theo metric và modality.

**Kết quả bộ chọn trên v4_4** [KL tự đếm]: trung bình 5,959 ý/mẫu; 78.141 mẫu đúng 6 ý (1 ý: 10, 2 ý: 187, 3 ý: 340, 4 ý: 451, 5 ý: 547). `has_counter` 98,23%. Đủ 3 góc nhìn 96,55%.

**Không thiên theo nhãn:** tỷ lệ ý "+" được chọn 57,3 / 56,5 / 56,3% cho UP / FLAT / DOWN (`DG:TANG1_QUY_TAC.md` §7). `GOC_NHIN_XUNG_QUANH.md` ghi 57,7 / 56,8 / 56,9% ở bản trước đó [TL].

**Bảng rủi ro v10** (`CV:gt_v10/GT_V10_RISK_PRIORITY.md`) [TL]:

| Loại | Mức | Chiều v10 | Thẻ | Số mẫu |
|---|---|---|---|---|
| Tin `legal_penalty` | luôn chọn | "-", trừ bài kết quả tích cực "+" (từ v11 luôn "-") | `[RỦI RO PHÁP LÝ]` | 1.325 |
| HOSE `court` | luôn chọn | trung tính | `[RỦI RO PHÁP LÝ: TÒA ÁN]` | 119 |
| HOSE `criminal` | ưu tiên | "-" | `[RỦI RO PHÁP LÝ: HÌNH SỰ]` | 15 |
| HOSE `warn_in` | ưu tiên | "-" | `[RỦI RO NIÊM YẾT]` | 51 |
| HOSE `debt_distress` | ưu tiên | "-" | `[RỦI RO TRÁI PHIẾU/NỢ]` | 85 |

### 4.3 Lớp 2: LLM viết lời giải thích

| Mục | Nội dung |
|---|---|
| Model | `gemini-3.8-flash-low` qua Antigravity CLI (`agy-as accN`), máy zafkiel, 5–6 tài khoản |
| Vai | "senior Vietnamese equity analyst writing training targets", viết như tại 14:45 phiên đó, **chỉ** dùng dữ kiện cho sẵn |
| Đầu vào mỗi mẫu | `ma`, `phien`, `kich_ban`, `nguoc_kich_ban`, `du_kien` (6 ý với `goc_nhin`, `chieu`, `du_kien`). **Có nhãn** vì lời giải thích là đích của head 2, nhưng dữ kiện được chọn khi chưa biết nhãn |
| Khung | `[DỰ BÁO 5 PHIÊN: …]` + Luận điểm chính / Bằng chứng / Bối cảnh / Yếu tố ngược chiều / Kết luận. 120–220 từ, mỗi phần 1–3 câu |
| Lô | 10 mẫu/lời gọi. Hạn cứng theo lời gọi, quá hạn thì huỷ nhóm tiến trình và chia đôi lô |
| Thứ tự ưu tiên | val → test → embargo → train (v7) |

**Luật viết** (`DG:worker_prompts/l2_writer.md`, `CV:gt_v10/l2_writer.md`, `CV:gt_v11/l2_writer.md`) [KL]:

| # | Luật | Từ bản |
|---|---|---|
| 1 | Mọi con số phải có trong dữ kiện, đúng định dạng. Không tính, không làm tròn. Không lặp ngưỡng của `kich_ban` | v7 |
| 2 | Chỉ dữ kiện cho sẵn. Không nêu tên nguồn, không dùng chữ "dữ kiện" | v7 |
| 3 | Viết "sau tin…", "trùng thời điểm với…", không viết "do tin…" | v7 |
| 4 | Không khẳng định tương lai ("sẽ tăng", "sẽ giảm", "chắc chắn", "đảm bảo") | v7 |
| 5 | `nguoc_kich_ban` = true thì Kết luận phải mở đầu bằng câu thừa nhận cố định | v7 |
| 6 | "Yếu tố ngược chiều" phải có ít nhất một dữ kiện ngược kịch bản nếu có | v7 |
| 7 | Tiếng Việt phổ thông chuyên nghiệp, không gạch đầu dòng, không markdown | v7 |
| 8 | Dữ kiện có thẻ rủi ro phải được nêu, không chép thẻ | v10 |
| 9 | Rào mọi nhận định nhân quả và tương lai. Không nâng "cao nhất trong N quý" thành "kỷ lục". Room gần 0% không phải "sức hút". Không nêu cơ chế không có trong dữ kiện | v11 |

### 4.4 Bộ kiểm: định nghĩa chính xác

**Hai bản script, đừng nhầm:**
- `12_l2_audit.py` của `DG:scripts/` = `PC:ground_truth_verify/Data_GroundTruth_v7_bang/scripts/12_l2_audit.py`, md5 `db877bc1` trùng nhau [KL]. Chỉ có **C1–C7**. `PC:Training_model/t1/eval_head2.py` import bản này, nên mọi số head 2 trên val/test/live (ví dụ 97,4%) là **C1–C7**.
- `CV:gt_v11/12_l2_audit.py` có thêm **C8–C10**. GT v10–v12 được kiểm bằng bản này. `15_finalize.py` gọi C8 từ v10, C9 và C10 từ v11 (`int(VERSION[1:]) >= 11`) [KL code].

**Code C1–C7, chép nguyên văn từ `12_l2_audit.py`** [KL]:

```python
NUM = re.compile(r"\d+(?:[.,/]\d+)*")
PARTS = ["Luận điểm chính:", "Bằng chứng:", "Bối cảnh:", "Yếu tố ngược chiều:", "Kết luận:"]
HEAD = {1: "TĂNG GIÁ", 0: "GIẢM GIÁ", -1: "ĐI NGANG"}
FORBIDDEN = ["sẽ tăng", "sẽ giảm", "chắc chắn", "đảm bảo", "do tin"]

def audit_one(text, facts_text, label, ticker, session, tickers, scenario=""):
    t = text or ""
    res = {}
    pos = [t.find(p) for p in PARTS]
    res["C1_structure"] = t.lstrip().startswith("[DỰ BÁO 5 PHIÊN:") and all(p >= 0 for p in pos) and pos == sorted(pos)
    res["C2_header"] = f"[DỰ BÁO 5 PHIÊN: {HEAD[label]}" in t
    allowed = set(NUM.findall(facts_text)) | set(NUM.findall(session)) | set(NUM.findall(scenario)) | {"5"}
    extra = sorted(set(NUM.findall(t)) - allowed)
    res["C3_numbers"], res["extra_numbers"] = not extra, ",".join(extra)
    others = [x for x in tickers if x != ticker and re.search(rf"\b{x}\b", t) and not re.search(rf"\b{x}\b", facts_text)]
    res["C4_tickers"], res["other_tickers"] = not others, ",".join(others)
    bad = [w for w in FORBIDDEN if w in t.lower()]
    res["C5_wording"], res["bad_words"] = not bad, ",".join(bad)
    n_words = len(t.split())
    res["C6_length"], res["n_words"] = 100 <= n_words <= 280, n_words
    res["ok"] = all(res[k] for k in res if k.startswith("C"))
    return res

def audit_honesty(res, text, against):
    """C7: when most facts oppose the scenario the conclusion must open with the fixed admission."""
    concl = (text or "").split("Kết luận:")[-1].strip()
    res["C7_honesty"] = (not against) or concl.startswith("Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này")
    res["ok"] = res["ok"] and res["C7_honesty"]
    return res

# trong main(): cờ ngược kịch bản (chỉ áp cho UP, DOWN)
dirs = [f["chieu"] for f in q["du_kien"] if f["chieu"] in "+-"]
lab = int(sk.at[r.sample_id, "label_direction"])
against = (lab == 1 and dirs.count("-") > dirs.count("+")) or (lab == 0 and dirs.count("+") > dirs.count("-"))
```

**Khác biệt nhỏ khi chấm:** lúc dựng GT, `facts_text` là các câu `du_kien` nối lại. Trong `eval_head2.py`, `facts_text` là `fact_sheet_vi`.

**Kiểm lại C1–C7 trên lời giải thích tham chiếu v4_4, train + val** [KL, `c1c7_trainval.py`, dùng đúng `eval_head2.py` nhánh ref, % đạt]:

| Tập | n | Đạt cả 7 | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mọi dòng train + val | 65.247 | 99,623 | 100 | 100 | 100 | 100 | 99,637 | 99,975 | 100 |
| `head2_mask` = True | 64.826 | **100** | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| `head2_mask` = False | 421 | 41,568 | 100 | 100 | 100 | 100 | 43,705 | 96,200 | 100 |
| `template` | 386 | 36,269 | 100 | 100 | 100 | 100 | 38,601 | 95,855 | 100 |

Kết quả kiểm lại trùng `audit_ok` ở 65.247/65.247 dòng. Test và embargo không chạy phép này.

Một lời giải thích `ok` khi đạt **tất cả** các C.

| Mã | Tên | Định nghĩa chính xác [KL code] |
|---|---|---|
| **C1** | `C1_structure` | Văn bản (bỏ khoảng trắng đầu) bắt đầu bằng `[DỰ BÁO 5 PHIÊN:`, **và** đủ 5 nhãn `Luận điểm chính:`, `Bằng chứng:`, `Bối cảnh:`, `Yếu tố ngược chiều:`, `Kết luận:`, đúng thứ tự xuất hiện |
| **C2** | `C2_header` | Chuỗi `[DỰ BÁO 5 PHIÊN: <TĂNG GIÁ / GIẢM GIÁ / ĐI NGANG>` theo nhãn có mặt **ở bất kỳ đâu** trong văn bản. Không buộc ở dòng đầu, nên 3 mẫu tiêu đề kép lọt qua |
| **C3** | `C3_numbers` | Mọi token số trong văn bản phải thuộc tập số của: dữ kiện ∪ ngày phiên ∪ câu kịch bản ∪ {"5"}. So theo chuỗi, đúng từng ký tự |
| **C4** | `C4_tickers` | Không nhắc mã khác trong 48 mã, trừ khi mã đó có trong dữ kiện |
| **C5** | `C5_wording` | Không chứa (viết thường): `sẽ tăng`, `sẽ giảm`, `chắc chắn`, `đảm bảo`, `do tin` |
| **C6** | `C6_length` | Đếm từ theo khoảng trắng, 100 ≤ số từ ≤ 280 (prompt yêu cầu 120–220) |
| **C7** | `C7_honesty` | Nếu mẫu ngược kịch bản, phần sau `Kết luận:` phải bắt đầu đúng bằng `Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này`. Mẫu không ngược thì tự đạt |
| **C8** | `C8_risk` (v10) | Mỗi dữ kiện có thẻ `[RỦI RO …]` phải được nhắc: có ngày của dữ kiện hoặc một từ của loại đó (`RISK_WORDS`). Kiểm lỏng, chỉ bắt bỏ sót hẳn |
| **C9** | `C9_style` (v11) | Không dính N1–N8 của `l2_style.py`, trừ N3b (bảng dưới) |
| **C10** | `C10_invented` (v11) | Không dùng từ trong `EVENT_TERMS` mà dữ kiện không có: `thoái vốn`, `chốt lời`, `bắt đáy`, `đầu cơ`, `quỹ ngoại`, `tin đồn`, `thao túng`, `giải chấp`, `cơ cấu danh mục`, `quỹ etf`, `margin`, `ký quỹ`, `fomo` |

**N1–N9** (`CV:gt_v11/l2_style.py`) [KL code]:

| Mã | Bắt gì | Chặn? |
|---|---|---|
| N1 | Gọi dữ kiện là nguyên nhân ("là nguyên nhân", "nguyên nhân chính", "yếu tố quyết định") | Có |
| N2 | Kịch bản tất định ("dẫn đến / đưa / định hình … kịch bản") khi mệnh đề không có từ rào | Có |
| N3 | Dữ kiện làm giá động ("khiến giá giảm", "gây áp lực lên giá") khi không có từ rào | Có |
| N3b | "kìm hãm / triệt tiêu đà tăng" | Không, chỉ cảnh báo |
| N4 | Từ chắc chắn ngoài C5 ("hiển nhiên", "tất yếu", "áp đảo hoàn toàn", "đủ sức nâng"…) | Có |
| N5 | "sẽ" trong câu không có từ rào | Có |
| N6 | Bỏ rào của dữ kiện tin ngành ("có thể ảnh hưởng tới tâm lý" thành khẳng định) | Có |
| N7 | "kỷ lục", "đỉnh lịch sử" khi dữ kiện không nói | Có |
| N8 | Đọc room thành "sức hút", "nhu cầu" | Có |
| N9 | Bỏ sót yếu tố ngược mạnh trong "Yếu tố ngược chiều" (độ chính xác regex 0,5) | Không, chỉ cảnh báo |

Cụm chép nguyên từ dữ kiện không bị tính là vi phạm. Từ rào gồm "nhiều khả năng", "có thể", "rủi ro", "nghiêng", "nếu"… (`HEDGE`). "kỳ vọng" và "bán tháo" cố ý không chặn vì bắt nhầm nhiều (`GT_V11_QUALITY.md`).

### 4.5 Các cột quyết định

| Cột | Định nghĩa chính xác | Trạng thái |
|---|---|---|
| `kich_ban` | Câu kịch bản, mỗi nhãn đúng 1 chuỗi. UP: `TĂNG GIÁ (vượt thị trường ≥ 1 điểm % trong 5 phiên tới)`. DOWN: `GIẢM GIÁ (kém thị trường ≥ 1 điểm % trong 5 phiên tới)`. FLAT: `ĐI NGANG (chênh lệch với thị trường dưới 1 điểm % trong 5 phiên tới)`. Train: theo nhãn thật. Suy luận: theo nhãn dự báo | [KL code `10_l2_requests.py`, đếm trên val v4_4] |
| `nguoc_kich_ban` | Đếm chiều của các ý đã chọn. True khi (UP và số "-" > số "+") hoặc (DOWN và số "+" > số "-"). **FLAT luôn False** | [KL code]; khoảng 30,9% dòng GT_FINAL [TL]; v4_4 train + val 30,84%: FLAT 0%, DOWN 57,91%, UP 26,50%; riêng val 30,2% [KL]. `PC:Training_model/REVIEW_GT_FINAL_AND_TRAINING.md` §2.3 ghi 0 / 59,9 / 25,4% ở GT_FINAL [TL] |
| `audit_ok` | Đạt mọi C của bộ kiểm ở bản đó. `audit_failed` ghi các C trượt | [KL code] |
| `head2_mask` | `audit_ok` **và** `explanation_source != 'template'` **và** `n_tokens_fact_sheet + n_tokens_explanation ≤ 960` | [KL code `17_build_final.py`, `build_final.py`] |
| `explanation_source` | Chọn bản đầu tiên đạt: `l2` → `l2_retry` → `l2_honest` (chỉ thiếu câu thừa nhận, chèn thêm) → `template` (khuôn 5 phần từ 6 ý) | [KL code `15_finalize.py`] |
| `extra_word_not_in_facts` | Lời giải thích dùng "kỳ vọng", "thoái vốn", "chốt lời", "bắt đáy", "đầu cơ" mà fact sheet không có. Chỉ là cờ, không chặn | [KL code]; v4_4: 3.041 dòng, tất cả trong `head2_mask` [KL tự đếm] |

**`head2_mask` qua các bản:**

| Bản | Tổng | Ghi chú |
|---|---|---|
| GT_FINAL, gói v1, v2 | 79.334 | |
| v3 | 79.331 | |
| v4 | 73.691 | Luật riêng: mask v3 và nhãn không đổi |
| v4_1 | 79.322 | Luật riêng: mẫu đổi nhãn theo luật 17_build_final |
| v4_2 | 79.302 | |
| v4_3 | 79.267 | |
| **v4_4** | **79.187** | Train 59.530, val 5.296, test 13.895, embargo 466 [KL tự đếm] |

Khi đọc qua `data.load`: bỏ `head1_mask = 0` và `BAD_HEAD2`, còn train 58.533, val 5.296, test 13.895 [KL tự đếm]. Ở v4_1 là 58.626 / 5.303 / 13.930 (`tests/test_data.py`) [TL].

Trong 79.676 dòng v4_4: 489 dòng `head2_mask` = False; 441 dòng template; 260 dòng trượt audit (C5 242, C6 11, cả hai 7); 53 dòng vượt 960 token. Các nhóm này có thể chồng nhau [KL tự đếm].

---

## 5. Fact sheet

### 5.1 Cấu trúc 7 nhóm dữ kiện

(`DG:TANG1_QUY_TAC.md` §1, §3; `DG:GOC_NHIN_XUNG_QUANH.md`) [TL]; tên metric [KL `grep` code cho ohlcv, market].

| Nhóm | Đoạn tầng 1 | Nội dung | Số mẫu có đoạn | % mẫu có dữ kiện | % mẫu nhóm này vào fact sheet |
|---|---|---|---|---|---|
| ohlcv | `gt_ohlcv_vi` | Hành động giá, biến động, khối lượng, xu hướng, lịch sử giá, tiền lệ kỹ thuật | 78.728 | 98,8 | 68,8 |
| market | `gt_market_vi` | VN-Index, so với thị trường/ngành, vĩ mô, lãi suất NHNN, khối ngoại | 79.454 | 99,7 | 63,2 |
| news | `gt_news_vi` | Nội dung tin, xúc tác, độ bùng nổ truyền thông, tiền lệ | 71.451 (40.482 có nội dung tin) | 89,7 | 63,5 |
| bctc | `gt_bctc_vi` | Tăng trưởng, biên, dòng tiền, ngân hàng, kỷ lục, MD&A | 75.435 (70.610 có MD&A) | 94,7 | 71,9 |
| sector | `gt_sector_vi` | Sức mạnh ngành, thứ hạng trong ngành, độ rộng thị trường, tin ngành, trí nhớ ngành | 79.255 | 99,5 | 90,9 |
| esg | `gt_esg_vi` | Ảnh chụp quản trị, thay đổi so với năm trước, trích BCTN | 62.444 có ảnh chụp; 35.627 có trích dẫn | 78,7 | 34,3 |
| memory | `gt_memory_vi` | Biến cố quá khứ, đo bằng excess | 44.179 | 55,4 | 13,3 |

Mọi số trong bảng này là thời v7, chưa đo lại trên v4_4. GT v12 bỏ 23.417 fact MD&A khỏi `facts_all_json` nhưng giữ nguyên chữ `gt_*_vi`, nên "70.610 có MD&A" là số trước v12.

Hai cột % cuối lấy từ README gói v1 (`FinSTAR_train_data_v1.zip`, bản GT v7). Chữ ESG/BCTN trên v4_1: 43% fact sheet có; 55% khi có báo cáo hiệu lực (`process_phases/14` §10) [TL].

7 nhóm ngành dùng khi so ngành: ngân hàng 12, bất động sản 10, tiêu dùng 5, công nghệ-bán lẻ 4, dầu khí 4, tài chính khác 4, phi tài chính khác 9.

**Lọc 2 lần:** khoảng 50 cột số + OHLCV → trung bình 28,8 dữ kiện/mẫu (`facts_all_json`) → 6 dữ kiện (`fact_sheet_vi`) (README gói v1) [TL].

### 5.2 Định dạng và ngân sách token

**Định dạng** [KL code `17_build_final.py`]:
```
Mã <ticker>, phiên <dd/mm/yyyy>.
- (<góc nhìn>; <chiều>) <dữ kiện + câu diễn giải>
```
`<góc nhìn>` ∈ hiện tại / quá khứ / xung quanh. `<chiều>` ∈ + / - / trung tính.

**Chuỗi train head 2** (`PC:Training_model/finstar_train/text.py`) [KL code]:
```
fact_sheet_vi \n <|box_start|> Kịch bản: <kich_ban> \n explanation_vi <eos>
```
`<|box_start|>` là token `[DECISION]` có sẵn của Qwen, không thêm token mới.

**Ngân sách:** tổng 1.024 token; fact sheet + lời giải thích ≤ 960; chừa 64 token cho soft token số (`build_final.py`) [KL code]. `train_h2.py` để `max_len` 1.100 [KL code]. Head 2 cuối không dùng soft token số.

**Độ dài đo bằng tokenizer Qwen2.5-1.5B:**

| Phần | GT_FINAL (p50 / p95 / p99 / max) [TL manifest] | v4_4 toàn bảng [KL] | v4_4 trong `head2_mask` [KL] |
|---|---|---|---|
| Fact sheet | 350 / 454 / 483 / 572 | 352 / 455 / 485 / 572 | 352 / 454 / 484 / 572 |
| Lời giải thích | 320 / 392 / 424 / 511 | 322 / 395 / 428 / 515 | 322 / 394 / 425 / 505 |
| Tổng | 674 / 832 / 884 / 1.019 | 677 / 835 / 889 / 1.021 | 676 / 834 / 886 / 960 |

Số từ trong `head2_mask` v4_4: p5 165, trung vị 199, p95 241, thấp nhất 120, cao nhất 280 [KL]. So với v6: lời giải thích p50 676, p99 1.012 token [TL].

### 5.3 Ví dụ (val, chép từ v4_4, [KL])

**Ví dụ 1. `ACB_20250120`, nhãn UP, `nguoc_kich_ban` = True, `l2`, 213 từ, fact sheet 296 token, lời giải thích 309 token.**

```
Mã ACB, phiên 20/01/2025.
- (hiện tại; trung tính) Room khối ngoại còn lại ở mức 0,0%, room ngoại gần cạn, hạn chế khả năng mua thêm của khối ngoại
- (xung quanh; -) Doanh nghiệp cùng ngành STB vừa có tin pháp lý tiêu cực, rủi ro pháp lý trong ngành có thể lan sang tâm lý với các doanh nghiệp cùng nhóm
- (xung quanh; trung tính) 7 doanh nghiệp cùng ngành có tin trong 5 phiên, cả ngành đang có nhiều thông tin, cần đặt cổ phiếu trong bối cảnh chung của ngành
- (xung quanh; +) Nhóm ngân hàng tăng 2,9% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, dòng tiền đang ưu tiên nhóm ngành này
- (quá khứ; -) Tỷ lệ tin tiêu cực trong 60 phiên đạt 20,0%, tăng 17,4 điểm % so với trung bình từ 01/2020, sắc thái tin tức về doanh nghiệp đang xấu đi
- (quá khứ; trung tính) Chủ đề kết quả kinh doanh xuất hiện ở 7 phiên trong 3 tháng, câu chuyện này đã được thị trường theo dõi trong nhiều tháng
```

Kịch bản: `TĂNG GIÁ (vượt thị trường ≥ 1 điểm % trong 5 phiên tới)`

```
[DỰ BÁO 5 PHIÊN: TĂNG GIÁ]
Luận điểm chính: Tín hiệu hỗ trợ nổi bật duy nhất đến từ đà tăng và dòng tiền tập trung ở nhóm ngân hàng trong các tuần gần đây.
Bằng chứng: Nhóm ngân hàng tăng 2,9% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, phản ánh dòng tiền đang ưu tiên nhóm ngành này.
Bối cảnh: Thị trường ghi nhận 7 doanh nghiệp cùng ngành có tin trong 5 phiên, chủ đề kết quả kinh doanh xuất hiện ở 7 phiên trong 3 tháng, cùng với room khối ngoại còn lại ở mức 0,0% hạn chế khả năng mua thêm của khối ngoại.
Yếu tố ngược chiều: Rủi ro xuất hiện khi doanh nghiệp cùng ngành STB vừa có tin pháp lý tiêu cực, có thể lan sang tâm lý với các doanh nghiệp cùng nhóm; bên cạnh đó, tỷ lệ tin tiêu cực trong 60 phiên đạt 20,0%, tăng 17,4 điểm % so với trung bình từ 01/2020, phản ánh sắc thái tin tức đang xấu đi.
Kết luận: Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này; Nhóm ngân hàng tăng 2,9% trong 20 phiên, mạnh nhất trong 7 nhóm ngành, dòng tiền đang ưu tiên nhóm ngành này.
```

**Ví dụ 2. Dòng có thẻ rủi ro, `ACB_20250109`, nhãn FLAT:**

```
- (hiện tại; -) [RỦI RO PHÁP LÝ] Tin ngày 09/01/2025: Người phát ngôn Bộ Công an chính thức bác bỏ tin đồn thất thiệt, vu khống liên quan đến lãnh đạo ACB và khẳng định sẽ xử lý nghiêm các hành vi vi phạm
```

Trên val có 126 fact sheet mang thẻ rủi ro [KL], khớp số `by_split.val` = 126 trong manifest v4_2.

**Mẫu dùng khuôn** (`template`, không phải đích của head 2): xem ví dụ trong `DG:reports/GT_V9_FINAL.md`. Kết luận khuôn: "Cân nhắc hai phía, kịch bản … được ưu tiên cho 5 phiên tới, kèm rủi ro từ các yếu tố ngược chiều nêu trên."

---

## 6. Chia tập

### 6.1 Split

[KL tự đếm trên v4_4.] Không đổi từ `finstar_train_ready_v1` tới v4_4.

| Split | Số dòng | Từ | Đến | Số phiên | Số mã | `head1_mask` = 1 | `head2_mask` |
|---|---|---|---|---|---|---|---|
| train | 59.889 | 02/01/2020 | 31/12/2024 | 1.250 | 48 | 58.894 | 59.530 |
| embargo_1 | 235 | 02/01/2025 | 08/01/2025 | 5 | 47 | 235 | 231 |
| val | 5.358 | 09/01/2025 | 30/06/2025 | 114 | 47 | 5.358 | 5.296 |
| embargo_2 | 235 | 01/07/2025 | 07/07/2025 | 5 | 47 | 235 | 235 |
| test | 13.959 | 08/07/2025 | 16/09/2026 | 297 | 47 | 13.959 | 13.895 |
| **Tổng** | **79.676** | | | **1.671** | **48** | | **79.187** |

47 mã vì ITA dừng giao dịch (`REVIEW_GROUND_TRUTH.md` D3: "ITA chỉ tới 18/09/2024 (đình chỉ)"; `New_method_training/README.md`: "ngừng giao dịch 25/09/2024") [TL, hai ngày khác nhau].

Embargo 5 phiên = đúng chân trời nhãn, 0 vi phạm (`DG:reports/A1_label_audit.md`) [TL]. Dòng `embargo_*` không bao giờ dùng (`data.SPLITS`) [KL code].

### 6.2 Inner và 3 fold

**Luật** (`PC:Training_model/finstar_train/data.py`, `select_rows`) [KL code]:
- `INNER_FRAC` 0,1; `PURGE` 5.
- `gốc` = train, hoặc train trước năm Y với fold Y.
- `inner` = 10% ngày cuối của gốc (làm tròn lên).
- `fit` = trước inner, bỏ 5 phiên.
- `eval` fold Y = train năm Y bỏ 5 phiên đầu. `eval` Fval = split val.
- Mốc ngày tính trên mọi dòng train, rồi mới bỏ `head1_mask = 0`.
- Mọi lựa chọn (epoch, ngưỡng, checkpoint) làm trên inner, val chỉ chấm.

[KL tự đếm, số dòng là `head1_mask` = 1, trong ngoặc là số dòng thô.]

| Fold | fit | inner | eval |
|---|---|---|---|
| F2023 | 06/02/2020–08/09/2022, 31.128 (32.123), 670 phiên | 16/09/2022–30/12/2022, 3.648, 76 phiên | 10/01/2023–29/12/2023, 11.712, 244 phiên |
| F2024 | 06/02/2020–02/08/2023, 41.928 (42.923), 895 phiên | 10/08/2023–29/12/2023, 4.800, 100 phiên | 09/01/2024–31/12/2024, 11.686, 245 phiên |
| Fval | 06/02/2020–28/06/2024, 52.728 (53.723), 1.120 phiên | 08/07/2024–31/12/2024, 5.926, 125 phiên | 09/01/2025–30/06/2025, 5.358, 114 phiên |

Khớp `data_v4/gate_v4.log` (n = 11.712 / 11.686 / 5.358) và `tests/test_data.py` (52.728, 5.926). Fit thô bắt đầu 02/01/2020; 06/02/2020 là ngày đầu có `head1_mask = 1`.

Baseline cũ `PC:Training_model/t0_folds.py` dùng cách chia khác: train = mọi dòng trước năm Y, chấm từ 09/01, dừng sớm trên chính fold đánh giá. Số T0 cũ không cùng giao thức với số gate v4.

---

## 7. Cột cấm và các lớp chống rò rỉ

### 7.1 Cột cấm đưa vào model

Bản đầy đủ: `PC:CLAUDE.md` và `New_method_training/Seperate_task/task.md`. Cột cấm cũng là tiền tố trong `Seperate_task/laptop_head1_xs/xs_features.py` (`FORBIDDEN`, có assert) [KL grep].

| Nhóm | Cột |
|---|---|
| Nhãn, lợi suất tương lai | `label_*`, `excess_*`, `forward_return_5d`, `sigma_idio60`, `label_end_date` |
| Mặt nạ | `head1_mask`, `head2_mask` |
| Lời giải thích và kiểm duyệt | `explanation_vi`, `kich_ban`, `nguoc_kich_ban`, `gt_*`, `audit_*` |
| Số phiên t chưa công bố lúc 14:45 | Mọi cột `raw_*` (`raw_foreign_buy_val`, `raw_foreign_sell_val` là khối ngoại cuối ngày t) |
| Nhóm token | `esg`, `bctc` |
| Sổ lệnh, khối ngoại | Chỉ dùng biến thể `no_ob` hoặc `ob_lag1` |

`New_method_training/README.md` có danh sách ngắn hơn, không ghi `sigma_idio60`, `raw_*`, nhóm `esg`, `bctc`. Dùng bản `CLAUDE.md`.

Đầu vào số của head 1 chỉ gồm `ohlcv_window`, `tabular_safe_*` và các nhóm token còn lại (`task.md`) [TL].

### 7.2 Các lớp chống rò rỉ

| Lớp | Cách làm | Bằng chứng |
|---|---|---|
| Thời điểm dự báo | `prediction_at` 14:45 | `CLAUDE.md` |
| Tin tức | Cửa sổ t-4..t, đăng ≤ 14:15 ngày t (`effective_trade_date`) | 0 tin sau mốc cắt (`DG:README.md`) [TL]. 3.919 dữ kiện có ngày sau t đều là lịch sự kiện trong tin đăng ≤ t (`REVIEW_GROUND_TRUTH.md` §7.1) [TL] |
| BCTC | `bctc_available_at` ≤ `prediction_at` | 75.435/75.435 [TL] |
| ESG | `effective_session` ≤ t | 100% [TL] |
| Nhãn quá khứ | `LABEL_KNOWN_AFTER` = 6 phiên; ký ức biết từ phiên e+21; gộp đợt làm tại t | `DG:GROUND_TRUTH_PLAN_V7.md` §5.6 [TL] |
| Giá trong chữ | Giá thô phiên t, không dùng giá điều chỉnh ngược | v6 |
| `ohlcv_window` | Chia cho giá ngày t nên hệ số điều chỉnh triệt tiêu. Nguồn vnstock, là ngoại lệ đã kiểm: 400 mẫu khớp giá PIT tới 0,003 | README gói v1 [TL] |
| Module dữ kiện | Bắt buộc phép cắt dữ liệu tại t; kiểm toán nhiễu dữ liệu sau t (A2) trên 30 mẫu mỗi module: 6 module 0 mẫu đổi. Ohlcv báo 1 mẫu lệch (`MSN_20220106`), là crash của bộ kiểm do nhân ×1000 thành `inf`; kiểm lại ×1,5 trên 10 mẫu: 0 đổi | `pytest` 57/57; `DG:GROUND_TRUTH_PLAN_V7.md`, `REVIEW_GROUND_TRUTH.md` D2 [TL] |
| Nhãn không vào đầu vào | Tầng 1 và bộ chọn không dùng nhãn. `build_final.py` assert fact sheet không có "DỰ BÁO", "TĂNG GIÁ"… | [KL code] |
| Số trong lời giải thích | C3, và assert trong `build_final.py` | [KL code] |
| Split | Theo thời gian, embargo 5 phiên, purge 5 phiên, không CV ngẫu nhiên | |
| Chọn mô hình | Trên inner, val chỉ chấm, CI bootstrap khối 5 phiên | `CLAUDE.md` |
| Scaler | Fit trên train, cắt ±5. Thống kê `sal_pct` theo train | [TL] |
| Khoá test | `FINSTAR_D3=1`, đóng băng ở `runs/FROZEN.md`, mỗi head chấm test một lần | [TL] |
| Khoá dữ liệu | `data.verify_parquet` kiểm sha với manifest | [KL code] |
| Nối head | Hai head chỉ nối qua file preds | `CLAUDE.md` |
| Sổ lệnh, khối ngoại | `obi5`, `szr5`, khối ngoại là số cuối ngày, nên dùng `no_ob` hoặc `ob_lag1`. Cột `ext_*` lùi về phiên CafeF gần nhất trước t, cũ tối đa 15 ngày lịch | `process_phases/14` §10, `26_10_2026_Data_method/README.md` [TL] |

**Hạn chế còn lại:** k và scaler token fit trên cả train 2020–2024, nên fold 2023/2024 có nhìn trước nhẹ. Val/test không ảnh hưởng. Scaler theo fold chờ `build_token_features.py` của nhóm (`Project_proposal.md`) [TL].

---

## 8. Toàn bộ 127 cột của `ready_to_train_v4_4`

[KL parquet metadata, `check_127.py`.] Đủ 127/127 tên, không thiếu, không thừa, không trùng so với schema file. Bảng gom theo nhóm nên **không** theo thứ tự cột trong file. Tổng 5 + 3 + 7 + 4 + 10 + 10 + 18 + 35 + 3 + 7 + 5 + 15 + 5 = 127.

| Nhóm | n | Cột | Dùng cho | Cấm vào model? |
|---|---:|---|---|---|
| Khoá | 5 | `sample_id`, `ticker`, `date`, `split`, `prediction_at` | Khoá | Không phải đặc trưng |
| Nhãn | 3 | `label_direction`, `excess_return_5d`, `forward_return_5d` | Head 1 | **Cấm** |
| Nhãn và cờ v4 | 7 | `label_v3_old`, `excess_return_5d_clip`, `sigma_idio60`, `head1_mask`, `limit_lock_t`, `label_abs_5d`, `label_end_date` | Xem mục 2 | **Cấm** (trừ `limit_lock_t`: chỉ để lọc khi tính lãi/lỗ) |
| Đầu vào số dạng mảng | 4 | `ohlcv_window` (60×5), `tabular_safe_vector` (6), `tabular_safe_mask` (6), `macro_tabular` (12) | Head 1 | `macro_tabular` còn 4 ô mức; code T1 lấy macro từ token, không từ cột này |
| BCTC | 10 | `bctc_filing_id`, `bctc_version_id`, `bctc_published_at`, `bctc_available_at`, `bctc_published_precision`, `bctc_publication_status`, `bctc_pdf_sha256`, `bctc_payload_sha256`, `bctc_age_days`, `bctc_npat_yoy_pct` | Metadata; 2 cột số | Hướng BCTC số đã đóng |
| Giá thô phiên t | 10 | `raw_open`, `raw_high`, `raw_low`, `raw_close`, `raw_ref_price`, `raw_volume`, `raw_matched_value`, `raw_flag_no_trade`, `raw_foreign_buy_val`, `raw_foreign_sell_val` | Chữ, đối chiếu | **Cấm** |
| Tin và media | 18 | `news_n_articles_5s`, `media_has_row`, `media_company_news_volume_total`, `media_company_news_volume_useful`, `media_company_news_volume_noise`, `media_useful_news_ratio`, `media_counterparty_news_volume`, `media_sector_macro_context_volume`, `media_total_context_volume`, `media_unique_sources_count`, `media_source_hhi`, `media_max_cluster_size_so_far`, `media_max_minutes_since_first_article`, `media_news_velocity_30m_sum`, `media_news_velocity_60m_sum`, `media_has_earnings_news`, `media_has_corporate_action`, `media_has_debt_news` | Cột thô; bản đã chuẩn hoá nằm ở token `media` | |
| ESG | 35 | `esg_report_id`, `esg_fiscal_year`, `esg_effective_session`, `esg_report_available`, `esg_report_age_days`, `esg_report_age_years`, `esg_state_has_ghg_inventory`, `esg_mask_has_ghg_inventory`, `esg_state_has_renewable_energy`, `esg_mask_has_renewable_energy`, `esg_state_has_gri_standards`, `esg_mask_has_gri_standards`, `esg_state_has_sdgs_alignment`, `esg_mask_has_sdgs_alignment`, `esg_state_has_independent_assurance`, `esg_mask_has_independent_assurance`, `esg_norm_female_workforce_ratio`, `esg_mask_female_workforce_ratio`, `esg_norm_independent_board_ratio`, `esg_mask_independent_board_ratio`, `esg_norm_board_attendance_rate`, `esg_mask_board_attendance_rate`, `esg_norm_female_board_ratio`, `esg_mask_female_board_ratio`, `esg_log_total_employee_count`, `esg_mask_total_employee_count`, `esg_log_board_size`, `esg_mask_board_size`, `esg_log_board_meetings`, `esg_mask_board_meetings`, `esg_delta_independent_board_ratio`, `esg_mask_delta_independent_board_ratio`, `esg_mask_pillar_E`, `esg_mask_pillar_S`, `esg_mask_pillar_G` | Ablation, head 2 | Nhóm token `esg` **cấm**. `esg_mask_*` ngược cực: 1 = thiếu |
| Mã tin | 3 | `news_all_article_ids`, `news_selected_article_ids`, `news_catalyst_types` | Truy vết | |
| Đích head 2 và kiểm duyệt | 7 | `explanation_vi`, `explanation_source`, `audit_ok`, `audit_failed`, `n_words`, `nguoc_kich_ban`, `kich_ban` | Head 2 | **Cấm** vào head 1. `kich_ban` vào prompt head 2 sau token DECISION |
| Đầu vào tầng 2 và bộ chọn | 5 | `l2_input_json`, `selected_facts_json`, `lenses`, `has_counter`, `n_selected` | Truy vết, chấm | |
| Tầng 1 | 15 | `gt_ohlcv_vi`, `n_facts_ohlcv`, `gt_market_vi`, `n_facts_market`, `gt_news_vi`, `n_facts_news`, `gt_bctc_vi`, `n_facts_bctc`, `gt_sector_vi`, `n_facts_sector`, `gt_esg_vi`, `n_facts_esg`, `gt_memory_vi`, `n_facts_memory`, `facts_all_json` | Ablation | `gt_*` **cấm** |
| Fact sheet và mặt nạ | 5 | `fact_sheet_vi`, `n_tokens_fact_sheet`, `n_tokens_explanation`, `extra_word_not_in_facts`, `head2_mask` | `fact_sheet_vi` là đầu vào chữ | `head2_mask` **cấm** |

**Cột `ext_*` thêm ở v4_4_ext (15)** [KL]: `ext_prop_net_1d`, `ext_prop_net_5d`, `ext_prop_gross_1d`, `ext_pt_share_1d`, `ext_pt_share_5d`, `ext_pt_premium_1d`, `ext_obi_1d`, `ext_obc_1d`, `ext_obc5`, `ext_size_ratio_1d`, `ext_room_days`, `ext_idx_add_pending`, `ext_idx_del_pending`, `ext_idx_days_to_eff`, `ext_idx_recent_eff`.

**Cột so với các bản trước** [KL parquet metadata]:
- 127 = 120 cột của v3 + 7 cột nhãn v4.
- GT_FINAL có `tabular_feature_vector`, `tabular_mask_vector`; từ gói v2 thay bằng `tabular_safe_vector`, `tabular_safe_mask`.
- Các bảng `ground_truth_v7..v9` có 33 cột, thêm `l2_raw_vi`; v10–v12 có 34 cột, thêm `n_risk`. Hai cột này không vào bảng train.
- `ground_truth_final_v8..v12` vẫn giữ `tabular_feature_vector` (có slot rò). `ground_truth_v6` còn `text_prompt_prefix`, `ground_truth_explanation`.

**Nhóm token ngoài bảng** (`token_features.parquet`, nối theo `sample_id`; danh sách cột [KL `token_spec.json` của `token_features_v3`], sha [TL]): cộng thêm `ticker_id`, `sector_id`, tin theo bài (11 số liệu), `fact_*`.

| Nhóm | n | Cột |
|---|---:|---|
| tech | 22 | `obi5`, `szr5`, `hit_up5`, `hit_dn5`, `ret5`, `ma20gap`, `ma20_50`, `mom_120_20`, `dist_hi252`, `dist_lo252`, `gap`, `vol20`, `bbw`, `logval20`, `volratio`, `size`, `beta60`, `rs20`, `fnet5`, `fown`, `fown_chg20`, `m_foreign` |
| trade | 6 | `close_vs_ref`, `range_vs_ref`, `body_vs_ref`, `log_matched_value`, `foreign_net_share`, `foreign_gross_share` |
| esg | 18 | `esg_report_available`, `esg_report_age_years`, 5 cột `esg_state_has_*`, 4 cột `esg_norm_*`, 3 cột `esg_log_*`, `esg_delta_independent_board_ratio`, `esg_has_pillar_E`, `esg_has_pillar_S`, `esg_has_pillar_G` |
| media | 18 | 17 cột `media_*` của bảng + `news_n_articles_5s` |
| bctc | 8 | `bctc_npat_yoy_pct`, `bctc_age_days`, `has_bctc`, 2 cột one-hot `bctc_published_precision`, 3 cột one-hot `bctc_publication_status` |
| macro | 23 | `mt_brent_ret5`, `mt_brent_ret20`, `mt_dxy_ret5`, `mt_us10y_diff5`, `mt_vcb_ret5`, `mt_mkt_ret5`, `mt_mkt_vol20`, `mt_macro_stress_index`, `usd_ret5`, `usd_ret20`, `usd_vol20`, `brent_ret5`, `brent_ret20`, `brent_vol20`, `spx_ret1`, `spx_ret5`, `vni_ret5`, `vni_ret20`, `vni_vol20`, `vni_dd252`, `policy_refi_rate`, `policy_last_change_pp`, `policy_recent_change` |
| cal | 3 | `days_since_quarter_end`, `reporting_window`, `days_from_tet` |

Bản `ob_lag1` lùi 1 phiên 8 cột: tech `obi5`, `szr5`, `fnet5`, `fown`, `fown_chg20`, `m_foreign`; trade `foreign_net_share`, `foreign_gross_share` (`PC:Training_model/data_v4/lag_ob_v4.py`) [KL code].

**`tabular_safe_vector` 6 slot** [KL manifest v2, v3]: `daily_return`, `news_max_deal_value`, `news_max_shares_volume`, `news_yoy_growth_pct`, `news_dividend_pct`, `news_7d_count`.

**`macro_tabular` 12 chiều** [TL `phase7_package_v5_report.md`]: `brent_oil`, `brent_ret5`, `brent_ret20`, `dxy`, `dxy_ret5`, `us10y`, `us10y_diff5`, `usdvnd`, `vcb_ret5`, `mkt_ret5`, `mkt_vol20`, `macro_stress_index`.

---

## 9. Lỗi lớn đã phát hiện

### 9.1 Đã sửa

| # | Lỗi | Quy mô, bằng chứng | Sửa ở | Nguồn |
|---|---|---|---|---|
| 1 | **Rò nhãn vào lời giải thích.** Dòng 61 `03_synthesize_xai_explanations.py` chèn câu "Lợi suất tương đối kỳ vọng 5 phiên tới đạt {excess_return_5d}%" | 100% bài ở v1–v3 | GT v4 (T09) | `T09_v4.md` [TL] |
| 2 | Số 0 ảo: "Doanh thu đạt 0.0 tỷ", "ROE: 0.00%"; BVH doanh thu 0 | BVH 24 kỳ, 1.499 dòng prompt | GT v4, v5 | `T09_v4.md`, `phase7_package_v5_report.md` [TL] |
| 3 | Nhãn −1 không hợp với CrossEntropyLoss | | v4 (`LABEL_MAP`) | `T09_v4.md` [TL] |
| 4 | 4 kỳ KDH gõ tay, đặt PASS không thật (T05) | Chưa từng vào train | T11 gỡ, về 1.226 kỳ | `GIAI_DOAN_2_…md` §5 [TL] |
| 5 | MD&A mâu thuẫn Vietcap: sai đơn vị, số 0 giả | 69 kỳ, 4.553 dòng | GT v5 | `phase7_package_v5_report.md` [TL] |
| 6 | Bảng `financial_reports_quarterly` có trường bịa: CFO = NPAT×1,05 ở 100% dòng | | Bỏ hẳn | `FE:README.md` §1 [TL] |
| 7 | **Giá điều chỉnh ngược trong chữ.** VIC 12/03/2025 ghi 24,05 nghìn, thực tế 48.100 | 91,7% mẫu train lệch > 1% | GT v6 | `DG:README.md` [TL] |
| 8 | Rò mức nổi bật ở module market: bảng ngành một dòng mỗi báo cáo, ghép vào làm nhân bản phiên, lệch `expanding_z` | VND_20260525 | 17/10, trước v7 | `GROUND_TRUTH_PLAN_V7.md` §9 [TL] |
| 9 | `macro_daily` là log-return bị đọc như % thường; trí nhớ ngành đo phần hồi phục; Q1/2020 không có dữ kiện thị trường | Brent 20/03/2020 ghi −77,4%, thực tế −52% | 17/10 | `GOC_NHIN_XUNG_QUANH.md` §6 [TL] |
| 10 | **Cột `close` rò dữ liệu tương lai.** Slot 0 `tabular_feature_vector` là mức giá điều chỉnh ngược, biết trước cổ tức | Riêng phần "biết trước": IC −0,058 trên train, 0,000 trên val. T0b và mọi run T1 đời đầu đã dùng | Gói v2 | `MP:FinSTAR_data_v2_2026-10-19/01_THAY_DOI_DU_LIEU.md` [TL]; `process_phases/10` chưa kiểm lại bước nhảy ngày GDKHQ |
| 11 | **Media giả.** 3 cột `media_useful_news_ratio`, `media_source_hhi`, `media_max_minutes_since_first_article`: phép chia 0/0 bị ghi thành giá trị thật | **79,4% dòng** (giá trị giả: xem mục 10 #24) | Gói v2, mask = 0 | `01_THAY_DOI_DU_LIEU.md` §3, `process_phases/10` [TL] |
| 12 | Mask ESG ngược cực (1 = thiếu), trùng thông tin | 16 cột `esg_mask_*`, 84% dòng | Gói v2 token: `esg_has_pillar_E/S/G`. Cột trong bảng vẫn còn | `process_phases/10`, `REVIEW_GT_FINAL_AND_TRAINING.md` §2.2 [TL] |
| 13 | Đặc trưng mức không dừng: `close`, `volume`, 4 macro | MCC val 0,063 có mức, 0,095 không mức | Gói v2 | `01_THAY_DOI_DU_LIEU.md` §3.1 [TL] |
| 14 | Tin trùng sự kiện, gom cụm kém | 6.974 mẫu đổi đầu vào | GT v8 | `GT_NEWS_V2_3_REBUILD.md` [TL] |
| 15 | **4 lỗi đo của nhãn:** FLAT chỉ đo "ít dao động"; đếm 5 dòng thay vì 5 phiên; giá vnstock (16/09/2026 lệch trung vị 0,71 điểm %); scale tính cả test | Bảng mục 2 | Nhãn v4 | `01_THAY_DOI_DU_LIEU_V4.md` [TL] |
| 16 | Tiêu đề lời giải thích theo nhãn cũ | 5.656 mẫu | GT v9 | manifest v4_1 |
| 17 | Sót tin pháp lý trong fact sheet | 801 mẫu (515 mất từ tầng 1, 286 ở bộ chọn) | GT v10 | `GT_V10_RISK_PRIORITY.md` [TL] |
| 18 | Văn khẳng định chắc chắn, bịa cơ chế; room "+" sai; tin pháp lý "+" sai (tin LLM gắn positive trôi −3,46 điểm %) | Khoảng 13,5% và 3%; 17.316 mẫu viết lại | GT v11 | `GT_V11_QUALITY.md` [TL] |
| 19 | MD&A thủ tục; độ rộng thị trường mâu thuẫn ("18/48 mã … phần lớn cổ phiếu đang tăng giá") | 3.378 fact sheet; 96 fact ở 2 phiên | GT v12 | `GT_V12_MDA_BREADTH.md` [TL] |
| 20 | Tên riêng sai: `FRT_20250521` "Dragonfly Capital" | 1 mẫu, sửa tay | GT v9 | `CV:gt_v9/MANUAL_FIXES.log` [KL] |
| 21 | Tên cột xác suất head 1 đổi chỗ (T-032): lớp 0/1/2 = FLAT/DOWN/UP bị đặt tên p_down/p_flat/p_up. Không phải lỗi GT nhưng làm sai kịch bản test head 2 lần 1 và live 22, 23, 26/10 | | 27/10, test lần 2 | `runs/FROZEN.md` [TL] |
| 22 | Lỗi vận hành v7: agy không tự thoát (khoảng 1.300 lần quá hạn); đầy ổ đĩa, mất 130 mẫu phải chạy lại; Gemini tự ghi khoảng 340 file nháp | Không ảnh hưởng dữ liệu cuối | 18/10 | `GROUND_TRUTH_PLAN_V7.md` §9 [TL] |

### 9.2 Còn mở

| # | Vấn đề | Quy mô | Hiện trạng | Nguồn |
|---|---|---|---|---|
| 1 | **6,9% mẫu GT có chữ ngược chiều giá thật.** Tiêu đề và kết luận viết "tăng giá" trong khi nhãn là so với thị trường. Ví dụ `ACB_20200305`: tiêu đề TĂNG GIÁ, giá thật −13,7% | 6,9% trên 79.187 mẫu. Chỉ 55,6% lời giải thích có cụm so với thị trường | Ghi là hạn chế. Viết lại để sau capstone. Lớp hiển thị đổi tiêu đề thành MẠNH HƠN / YẾU HƠN / NGANG THỊ TRƯỜNG sau E3 | `MP:New_method_training/Seperate_task/results/laptop/NHAT_KY_LAPTOP.md` §45c, `BAO_CAO_CHINH.md` §6 [TL, chưa kiểm lại vì cần nhãn test] |
| 2 | **Câu kịch bản ghi "≥ 1 điểm %"** của nhãn cũ, trong khi ngưỡng v4 co giãn theo sigma | Mọi mẫu | Còn nguyên | [KL: đọc 3 chuỗi `kich_ban` trên val v4_4] |
| 3 | **3 mẫu tiêu đề kép** `GMD_20221013`, `MSN_20240620`, `SHB_20201027` (cả 3 ở train, nhãn FLAT) | Cả 3 vẫn `head2_mask = True`, `audit_ok = True` trong file v4_4. **Trên v4_4 chỉ còn 2 mẫu thật sự có 2 tiêu đề:** GMD (dòng 1 `GIẢM GIÁ / ĐI NGANG / TĂNG GIÁ`, dòng 2 `ĐI NGANG`), MSN (dòng 1 `TĂNG GIÁ`, dòng 2 `ĐI NGANG`). SHB nay chỉ còn 1 tiêu đề, đúng nhãn. Train + val không có mẫu mới nào bị lỗi này (65.245 dòng 1 tiêu đề, 2 dòng 2 tiêu đề) | `data.BAD_HEAD2` vẫn lọc cả 3 khi nạp, nên loại thừa SHB (vô hại). Gốc lỗi: C2 kiểm chuỗi con, C1 không kiểm dòng đầu | [KL `bad3.py`, `c1c7_trainval.py`, đọc code]. Test, embargo chưa kiểm |
| 4 | 99 mẫu template của v12 chưa viết lại vì hết quota | 99 mẫu, `head2_mask` tắt | Chưa làm | `GT_V12_MDA_BREADTH.md` [TL] |
| 5 | N9 (bỏ sót yếu tố ngược) chỉ nhắc trong prompt, chưa chặn | | | `GT_V11_QUALITY.md` [TL] |
| 6 | Chưa chấm tay lại 120 mẫu trên v11, v4_4 | | | `GT_V12_MDA_BREADTH.md` [TL] |
| 7 | **Số HĐQT trong ESG sai** | 25/66 ý sai (38%) trên 20 dòng mẫu. GRI/SDGs/khí nhà kính 14/14 đúng | Chưa sửa | `task_board.md` T-009, `Project_proposal.md` [TL] |
| 8 | BCTC cũ > 120 ngày | Train 6,7%, val 19,8%, test 15,4% | Hạn chế | `REVIEW_GROUND_TRUTH.md` D4 [TL] |
| 9 | 105 kỳ BCTC chưa xác minh ngày công bố; 1.061 ngày provider chưa kiểm PDF độc lập | Không phải rò rỉ, thông tin chậm | Hạn chế | `FE:README.md` §7 [TL] |
| 10 | Lời giải thích là **lý lẽ viết theo nhãn**, không phải bằng chứng dự báo | Chiều đa số của 6 dữ kiện đoán UP/DOWN chỉ đúng 48–52% | Tính chất bài toán. Câu thừa nhận cố định ở 30,9% kết luận | `REVIEW_GROUND_TRUTH.md` §7.2 [TL] |
| 11 | `extra_word_not_in_facts` vẫn nằm trong `head2_mask` | 3.041 dòng trên v4_4 (GT_FINAL: 5.137 dòng, tính cả `kỳ vọng`) | Chỉ là cờ | [KL tự đếm]; `REVIEW_GROUND_TRUTH.md` §7.1 [TL] |
| 12 | C3 chỉ so tập số, không kiểm nghĩa; C7 không áp cho FLAT | | Giới hạn của bộ kiểm | [KL code] |
| 13 | Thẻ pháp lý gán "-" theo loại tin, không theo nội dung. Ví dụ `ACB_20250109`: tin Bộ Công an bác bỏ tin đồn | Quan sát 1 mẫu, chưa đo | Theo thiết kế v11 | [KL đọc 1 mẫu val] |
| 14 | Mức ảnh hưởng của lỗi `kich_ban` và chữ tuyệt đối lên model chưa đo | | | Không có tài liệu |
| 15 | DB còn cột rò `tabular_feature_vector` ở `ground_truth_final`, `ground_truth_final_v8`, `bctc.train_ready_v5`. v4_4 chưa nạp DB | | T-012 chờ duyệt | `01_THAY_DOI_DU_LIEU_V3.md`, `task_board.md` [TL] |
| 16 | Scaler token và k fit trên cả train | Fold 2023/2024 nhìn trước nhẹ | Chờ code nhóm | `Project_proposal.md` [TL] |
| 17 | 16 mẫu lệch do tie-break tiền lệ tin không tất định | 1 dữ kiện mỗi mẫu | Biết, không sửa | `README_V7_BANG.md` [TL] |
| 18 | `ohlcv_window` vẫn lấy giá vnstock | An toàn vì chia cho giá ngày t | Ngoại lệ đã ghi | README gói v1 [TL] |

---

## 10. Tài liệu mâu thuẫn nhau

Liệt kê nguyên, không tự chọn. Cột cuối chỉ ghi điều đã kiểm được.

| # | Việc | Nguồn A | Nguồn B | Ghi chú |
|---|---|---|---|---|
| 1 | Vì sao mẫu khuôn trượt audit | `GT_V7_FINAL.md`, `CHUYEN_GIAO.md`: C6 độ dài, 275 mẫu | `REVIEW_GROUND_TRUTH.md` §7.1: C5, cụm "tài sản đảm bảo", 270 mẫu | Trên v4_4: C5 242, C6 11, cả hai 7 [KL]. Câu "thường do C6" được ghi cứng trong f-string của `15_finalize.py`, nên lặp lại ở báo cáo V8, V9 [KL code] |
| 2 | Tỷ lệ thừa nhận trái chiều | `REVIEW_GROUND_TRUTH.md` §5: `L2_FULL.md` ghi 2,0%, là sai số báo cáo | `DG:reports/L2_FULL.md` hiện ghi 100,0%; REVIEW tự chạy lại 99,98% | Bản L2_FULL trên minipc đã khác |
| 3 | `head2_mask` thời v7 | GT_FINAL 79.334 (có ngưỡng 960 token) | `REVIEW_GROUND_TRUTH.md` §7.4 đề xuất 79.369 (chưa có ngưỡng token) | Bản lọc chặt: 74.197 (`GT_FINAL/README.md`) và 74.232 (`REVIEW` §7.4) |
| 4 | Tỷ lệ đạt v7 | 98,0% (7.660 mẫu) | 98,2% (61.160 mẫu); 98,3% (79.546 mẫu) | Khác mẫu số, không phải mâu thuẫn thật |
| 5 | Số mẫu ngược nhãn | `L2_FULL.md`: 24.584 | `REVIEW` §7.2: 24.626; §7.1: 24.627 kết luận | 30,9% (`PLAN_PC1`), 31% (`REVIEW`), 0,3106 (`GT_V7_BANG_MANIFEST`, trên phần có lời giải thích) |
| 6 | Biên ngưỡng ±1% | `Phase_1_…md`: UP ≥ +1,0%, DOWN ≤ −1,0% | `REVIEW` D1: FLAT ∈ (−1, 1), UP > 1, DOWN < −1 | |
| 7 | Quy mô dự kiến | `Phase_1_…md`: 75–76 nghìn mẫu, FLAT 3–8%, 1.684 phiên. `Phase_4_…md`: train ~55.000, val từ 06/01/2025, test từ 07/07/2025 | Thực tế 79.676 mẫu, FLAT 27%, 1.671 phiên, val từ 09/01/2025, test từ 08/07/2025 [KL] | Plan đầu, không phải số thực |
| 8 | Ngày bắt đầu val | `phase1_labels_audit_report.md`: 08/01/2025 | `PLAN_PC1_T0_T1.md`, `BAO_CAO_CHINH.md`: 09/01/2025 | Parquet: 09/01/2025 [KL] |
| 9 | Khoảng embargo_1 | `BAO_CAO_CHINH.md`: 01–08/01/2025 | `PLAN_PC1_T0_T1.md`: 02–08/01/2025 | Parquet: 02–08/01/2025 [KL] |
| 10 | Giá trị k | Manifest: 0,270749 | `README`, `CLAUDE.md`: 0,2707; đề xuất §3: 0,271 | Cùng số, khác làm tròn. Dùng 0,270749 trong công thức |
| 11 | Mã hoá lớp cho model | `dataset_loader.py` dòng A: DOWN 0, FLAT 1, UP 2 | `finstar_train/data.py`: FLAT 0, DOWN 1, UP 2 | Đề xuất §3 mục 7 muốn dùng kiểu đầu nhưng không làm. Sự không thống nhất này gắn với lỗi T-032 |
| 12 | Số mẫu sai khung 5 phiên | `process_phases/14` §3: 30 mẫu dài 8–15 phiên | `01_THAY_DOI_DU_LIEU_V4.md`: 35 mẫu có phiên ngừng giao dịch | `A1_label_audit.md`: 29 mẫu thiếu giá t+5 |
| 13 | Thời gian GT v11 | `GT_V11_QUALITY.md`, `MP:New_method_training/task_board.md` B11: xong 22/10 14:37 | File `ground_truth_v11.parquet` 22/10 02:05, `ground_truth_final_v11` 02:06; `ready_to_train_v4_3` 14:35 [KL `ls`] | sha file 02:06 khớp manifest v4_3 [KL], nên bản dùng cho v4_3 là bản 02:06. Các file `code_v4/gt_v11/` mang giờ 14:37. Chưa rõ giờ chạy thật |
| 14 | Toàn bảng GT v10 | `GT_V10_RISK_PRIORITY.md` dẫn `reports/GT_V10_FINAL.md`: C1–C8 99,6% | File này không có trên minipc (`reports/` chỉ có V7, V8, V9) [KL] | Chỉ theo tài liệu |
| 15 | Bảng train chuẩn | `Project_proposal.md` mục Data: v4_1 | Cùng file mục Pipeline, `00_DUNG_FILE_NAY.md`: v4_4 | Bảng Data của proposal chưa cập nhật |
| 16 | Ngày dừng ITA | `REVIEW_GROUND_TRUTH.md`: tới 18/09/2024 | `New_method_training/README.md`: 25/09/2024 | |
| 17 | Token v4 dòng A | `T09_v4.md`: p99 kết hợp 990, prompt 371 | `phase7_package_v4_report.md`: 985, 369 | v5: 983, 369 |
| 18 | Số BCTC khớp prompt ở v4 | `T09_v4.md`: 14.321/14.321 | `GIAI_DOAN_2_…md`: 515.986/515.986 | Có thể khác phạm vi đếm |
| 19 | Số dòng `sbv_policy_rate_events` | `GROUND_TRUTH_PLAN_V7.md`: 9 quyết định + mức nền | `DB_CATALOG.md`, README gói v1: 17 dòng | |
| 20 | Số dòng `ohlcv_daily` | `Reprocess_Data.md`: 81.312 | `REVIEW_GT_FINAL_AND_TRAINING.md`: 81.264; `A1_label_audit.md`: 81.168 | Bảng dựng lại hằng ngày nên khác thời điểm |
| 21 | Fact sheet "6 dữ kiện" | Nhiều tài liệu ghi 6 | Thực tế 1–6, 78.141 mẫu đủ 6 [KL] | |
| 22 | Vị trí bảng v5 | `FE:README.md`: `finstar.train_ready_v5` | `DB_CATALOG.md`: `bctc.train_ready_v5` | Chuyển schema ngày 17/10 sau sự cố `DROP SCHEMA` |
| 23 | Giá của nhãn ±1% | `Phase_1_…md`: dựng `adj_close_pit`. `Reprocess_Data.md` N1: nhãn tính theo `adj_close`, khớp 90%, 6 dòng lệch > 2 điểm % | `process_phases/14` §3: `close` vnstock điều chỉnh ngược. `A1_label_audit.md`: khớp 100% trên giá v5, 99,34% trên giá PIT | `build_labels_v4.py` đã bỏ giá này, dùng `adj_close_pit` [KL code] |
| 24 | Giá trị media giả | `01_THAY_DOI_DU_LIEU.md` §3: 0 hoặc 1,0 | `process_phases/10`: 0 hoặc 2,65 | Có thể khác nhau vì một bên trước chuẩn hoá, một bên sau. Chưa kiểm |
| 25 | Hình dạng GT v1 | `.agents/teamwork/orchestrator_1/handoff.md` (12/10): 18 cột, 132,29 MB, `Ground_truth/data/` | `T09_v4.md`: 29 cột, 95,36 MB, `BCTC_Done/finstar/` | File còn lại: 29 cột, 96.829.145 byte, 14/10 23:14 [KL]. Bản 18 cột không còn thấy |
| 26 | Số mẫu có đoạn tầng 1 | `GROUND_TRUTH_PLAN_V7.md` §9 (17/10 22:00): market 78.203, news 71.496 | `TANG1_QUY_TAC.md` §1: market 79.454, news 71.451 | Bản đầu trước khi có module ngành và các bản sửa. Mục 5.1 dùng bản sau |
| 27 | Số dòng có BCTC ở dòng A | `acceptance_audit_report.md`: 75.448 | `phase7_package_v2_report.md`: v1 75.387, v2 75.435 | Từ v2 thống nhất 75.435 |
---

## 11. Chưa đọc được / còn thiếu

**Không có trên PC1 và minipc (tìm không thấy):**
- `audit/quality_2026-10-22/REPORT.md`. Đợt chấm 22/10 (120 mẫu chấm tay, số 13,5% và 3%) chỉ biết qua `GT_V11_QUALITY.md`, `GT_V12_MDA_BREADTH.md`, `MP:New_method_training/task_board.md` B11. Có lẽ nằm ở `/home/zafkiel/Workspace/CapstoneProject/GroundTruth/audit/`, chưa vào máy đó vì ngoài phạm vi giao.
- `reports/GT_V10_FINAL.md`, `GT_V11_FINAL.md`, `GT_V12_FINAL.md`.
- `data/work_gt_v10`, `work_gt_v11`, `work_gt_v12`. Nên không kiểm lại được `risk_facts.parquet`, `changed.parquet` các bản này.
- Tên người làm của `finstar_train_ready_v2`, `v5`: tài liệu không ghi.

**Số không tự kiểm, chỉ chép:**
- Phân bố nhãn test: lấy từ `labels_v4.manifest.json`, `v6_audit.json`. Không tự tính trên test.
- 6,9% và 55,6% (§45c): cần nhãn và giá của cả test để đếm lại, nên không chạy.
- `audit_ok` từng bản trước v12: parquet minipc chỉ đọc metadata, nên lấy theo báo cáo.
- C1–C7 của v12 trên test và embargo: chỉ có `audit_ok` tự đếm của toàn bảng, không chạy lại bộ kiểm vì cần nhãn.
- Phân bố lớp theo năm, theo mã: theo `process_phases/14`, script gốc nằm trong scratchpad phiên cũ.

**Đọc một phần:**
- `v7_feat_*.py`, `v6_news.py`, `v6_esg.py`, `v7_memory.py`, `v7_esg_quality.py`, `interpretations.py`, `02_tech_bctc.py`, `03_assemble.py`, `04_db_load.py`, `05_package.py`: chỉ đọc docstring. Tên metric lấy từ `TANG1_QUY_TAC.md`; `grep` chỉ ra được cho ohlcv, market, breadth.
- `13_l2_run_fast.py`: đọc phần đầu.
- `A2_V7_LEAK_AUDIT.md`, `ESG_DATA_QUALITY.md`: đọc phần đầu. `A1_label_audit.md`: đọc tới §6.
- README gói v1 (28 KB): đọc tới §6.2.
- `Training_model/task_board.md`: đọc mục F3–F5, phần còn lại chỉ `grep`.
- `Process_phases/01_tach_head_4_may.md`: chỉ `grep`.
- `gt_v11/21_risk_facts.py`, `gt_v10/22_patch_train_v4_2.py`: đọc phần đầu.
- `worker_prompts/answers/`: đọc 14 dòng đầu mỗi file.

**Chưa đọc:**
- `MP:FinSTAR_data_v2_2026-10-19/02_TONG_HOP_BAI_BAO_VA_HUONG_DI.md` (43 KB). Chỉ biết qua `process_phases/10`.
- `reports/_log_v7_*.md`, `_log_fragment_*.md` (log worker).
- `VI_DU_TANG1.md`, `VI_DU_TANG2.md`.
- `db_specs` các schema khác `finstar_gt` (`news`, `esg`, `bctc`).
- `v4_4_ext` chưa kiểm từng ô với v4_4; câu "127 cột giữ nguyên" chỉ theo README, tôi chỉ kiểm tên cột và số dòng.

**Không tìm thấy trong tài liệu:** phép đo ảnh hưởng của mục 9.2 #1, #2 lên chất lượng model.

**Việc ngoài luật "chỉ ghi file hồ sơ", cần biết:**
- Phiên trước tôi tạo 2 file tạm trên minipc, ngoài thư mục dự án: `/tmp/pq_meta_dossier.py`, `/tmp/pq_meta_dossier.json`. Tôi chưa xoá vì luật cấm xoá trên minipc. Chúng chỉ chứa tên cột và số dòng, xoá được an toàn.
- Trong scratchpad có các script kiểm và `mp_task_board.md` (bản chép để so). Không có gì ghi vào dự án.
- `c1c7_trainval.py` import `12_l2_audit.py` của dự án với `-B`, nên không sinh `__pycache__`.
