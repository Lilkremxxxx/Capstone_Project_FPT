# 13. Đề xuất data v3: nhãn head 1 và đầu vào chữ cho head 2

> 21/10/2026. Chỉ là đề xuất, **chưa code, chưa build**. Dựa trên: đọc `Data_Folder` trên minipc, DB `fin_cap` (40 bảng), gói `FinSTAR_data_v2_2026-10-19`, cùng 3 phép đo nhỏ ở mục 5.

## 1. Tóm tắt

- **Chọn hướng 2:**
  - Giữ phần số đang có (giá, giao dịch, macro, lịch).
  - Bỏ số ESG.
  - Thêm chữ ESG / BCTC / BCTN cho head 2.
  - Lần này bỏ tin tức.
- **Không chọn hướng 1** (làm lại toàn bộ data số). Lý do:
  - BCTC dạng số đã thử 2 lần với 2 nguồn (OCR, Vietcap API) và 2 khung (5 và 20 phiên): 0/22 đặc trưng qua kiểm định.
  - ESG và media phần lớn là số 0. Bỏ ESG làm MCC đổi chưa tới 0,01.
- **Thứ duy nhất có thể đổi điểm head 1 là định nghĩa nhãn** (đúng như kết luận ở `12_...` §5). Sửa ở mục 3.
- **Kỳ vọng thực tế:**
  - Sửa nhãn bỏ được các "lỗi đo": FLAT đang gần như chỉ đo biến động thấp; có mẫu không giao dịch được; scaler nhìn trước dữ liệu.
  - Sửa nhãn **không tạo ra** tín hiệu chiều. AUC UP/DOWN ≈ 0,5 nhiều khả năng vẫn vậy.

## 2. Hiện trạng phần số trong v2 (đo 21/10)

Tỷ lệ ô bằng 0 / tỷ lệ ô thiếu (mask = 0), trên 79.676 dòng:

| Nhóm | Số cột | Ô = 0 | Thiếu | Nhận xét |
|---|---|---|---|---|
| tech | 22 | 0,16 | 0,02 | Đầy đủ. Số 0 chủ yếu là cờ `hit_up5`/`hit_dn5` |
| trade | 6 | 0,02 | 0,00 | Đầy đủ |
| macro | 23 | 0,06 | 0,00 | Đầy đủ. Giống nhau cho 48 mã trong một ngày |
| cal | 3 | 0,17 | 0,00 | Đầy đủ |
| esg | 18 | **0,70** | 0,33 | Thang điểm tự dựng, không có bên chính thống. Phủ 72% train, 100% val |
| media | 18 | **0,89** | 0,13 | 49% mẫu không có tin trong 5 phiên |
| bctc | 8 | 0,42 | 0,03 | Chỉ **1 con số thật** (`bctc_npat_yoy_pct`). 7 cột còn lại là tuổi báo cáo và cờ nguồn |

**Vấn đề "mẫu theo từng ngày" với BCTC:**
- Bộ số BCTC (không tính tuổi) chỉ đổi khoảng **75 phiên một lần**: train có **648 bộ khác nhau / 59.889 dòng**.
- Model thấy cùng một con số khoảng 90 lần, đi với nhãn lên, xuống, ngang đủ kiểu. Thực chất nó chỉ có khoảng 650 mẫu BCTC, và con số này dễ biến thành "mã nhận diện cổ phiếu".
- Cách chia theo ngày **vẫn đúng cho head 1**, vì giá thay đổi mỗi ngày và nhãn là 5 phiên. Nhưng **không nên đưa số BCTC/ESG vào như một hằng số lặp lại mỗi ngày**. Nếu vẫn muốn thử số BCTC thì chỉ làm ablation, dạng "sự kiện":
  - Chỉ bật trong khoảng 10 phiên sau `bctc_available_at`, ngoài khoảng đó thì mask = 0.
  - Kèm `so_phien_tu_khi_cong_bo`.

## 3. Nhãn head 1 (phần số) — quy cách v3

"Head 1" là một module ra 2 thứ: 3 lớp DOWN/FLAT/UP và số excess return. "Head 2" là lời giải thích; `head2_mask` chỉ chặn loss lời giải thích, không đụng phần số.

| # | Hạng mục | v2 (hiện tại) | v3 (đề xuất) |
|---|---|---|---|
| 1 | Giá | `close` vnstock điều chỉnh ngược (`stock_prices_vnstock`) | `adj_close_pit` của `finstar.ohlcv_daily` / export `Data_OHLC`. Khoá theo sha trong `MANIFEST.json`, không đọc schema sống (cron trên minipc chạy `DROP SCHEMA finstar CASCADE`) |
| 2 | Khung 5 phiên | Dịch 5 **dòng** (30 mẫu thực tế dài 8–15 phiên) | 5 **phiên theo lịch sàn**. Có phiên không giao dịch ở t..t+5 thì `head1_mask = 0`. Không xoá dòng để giữ `sample_id` |
| 3 | Mốc so sánh | Trung vị 48 mã cùng ngày | Giữ trung vị cùng ngày, nhưng chỉ trên **mã hợp lệ** ngày đó. Hợp với cách chấm (IC, Rank-IC, long-short đều so trong cùng ngày). VN-Index thành cột thêm cho lời giải thích, không dùng làm nhãn |
| 4 | Ngưỡng FLAT | Cố định ±1 điểm % | \|excess\| < **k × σ_riêng × √5**. σ_riêng = độ lệch chuẩn của (lợi suất ngày − trung vị cùng ngày) trong 60 phiên **đến hết t**. k fit trên train để giữ tỷ lệ FLAT như cũ: **k = 0,271** |
| 5 | Số hồi quy | excess (điểm %), không cắt; `EXCESS_SCALE = 4,59` tính trên toàn bộ data | Giữ excess điểm %, cắt ở ±15 (≈ p1/p99 của train). Hằng số scale **chỉ fit trên train** (theo từng fold). Không đổi hàm loss: các bản z-score/rank đã thử đều giảm MCC |
| 6 | Ngày chạm trần/sàn ở t (~4%) | Không xử lý | Thêm cờ `limit_lock_t`. **Giữ trong train**, nhưng **bỏ khỏi phép tính lãi/lỗ long-short** (giá đó không mua/bán được) |
| 7 | Mã hoá nhãn | −1 FLAT / 0 DOWN / 1 UP (đang có 2 bảng ánh xạ khác nhau trong code) | **DOWN = 0, FLAT = 1, UP = 2**, một chỗ duy nhất. Tên cột ghi đơn vị: `fwd_ret_5d_pct`, `excess_5d_pct` |
| 8 | Split | train ≤ 2024, embargo 5 phiên, val 2025H1, test | Giữ nguyên. Thêm `block_id` (tuần) để bootstrap/CV theo khối |
| 9 | Ngày 2026-09-16 (lỗi nguồn giá, nằm trong test) | Còn trong nhãn | Kiểm lại bằng `adj_close_pit`. Còn lệch thì `head1_mask = 0` |

Ghi chú: nhãn tính từ giá đóng cửa t, trong khi lúc 14:45 vừa có giá đóng cửa thì đã không còn mua được ở giá đó. Muốn sát giao dịch thật thì tính từ đóng cửa t+1. Đề xuất **giữ đóng cửa t** (theo quy tắc N1) và ghi rõ trong luận văn.

## 4. Head 2 theo hướng 2

- **ESG:** chỉ dùng chữ.
  - Nguồn: `esg.esg_evidence_corpus_v32` với `quality = 'OK'`, còn 1.763 / 2.202 trích dẫn, có số trang.
  - Các đoạn `strategy_text`, `mda_management_text`, `business_plan_text`, `risk_factors_text` trong `public.esg_addon` (283 báo cáo, mỗi đoạn khoảng 850 ký tự) có `available_at` **rỗng hết**. Phải lấy mốc thời gian từ `esg.esg_report_registry_v32.effective_session` (chế độ strict).
- **BCTC:** fact sheet từ Vietcap API + trích đoạn MD&A, như v2. Bỏ 69 kỳ MD&A mâu thuẫn Vietcap.
- **BCTN:** các đoạn chiến lược / kế hoạch / rủi ro ở trên, cùng mốc `effective_session`.
- **Ngân sách token:** fact sheet hiện p99 = 483 token. Bỏ tin tức sẽ trống ra chỗ. Mỗi nguồn chỉ 1–2 trích đoạn ngắn có thẻ `[SRC]`, tổng vẫn ≤ 1.024.
- **Chi phí lớn nhất của hướng 2:**
  - Lời giải thích GT hiện tại dùng dữ kiện tin tức ở **87% mẫu train**, 97% val/test.
  - Bỏ tin khỏi đầu vào mà giữ lời giải thích cũ thì model sẽ học **bịa tin**.
  - Vì vậy phải **sinh lại lời giải thích GT** không có tin, rồi chấm lại C1–C7.

## 5. Phép đo đã chạy (21/10)

Ngưỡng FLAT: tỷ lệ FLAT theo 5 nhóm vol20 (thấp → cao), cùng tỷ lệ FLAT tổng ≈ 26,5% trên train.

| Ngưỡng | Train | Val | Theo năm 2020–2026 | Theo mã (train) |
|---|---|---|---|---|
| ±1 điểm % (v2) | 35,6 → 17,9% | 48,4 → 22,5% | 20,2 – 34,8% | 16,4 – 40,6% |
| k × vol20 × √5 | 19,7 → 31,4% (ngược) | 22,2 → 38,1% | 25,3 – 28,0% | 18,2 – 35,1% |
| **k × σ_riêng 60 phiên × √5 (chọn)** | **26,5 → 25,3%** | 31,2 → 20,1% | **24,9 – 28,6%** | **22,0 – 31,2%** |

- Bản chọn làm FLAT gần như không còn phụ thuộc độ biến động, năm và mã trên train/test.
- Val vẫn còn lệch (val chỉ có 114 ngày).
- Chưa đo MCC/IC với nhãn mới.
- Script nằm trong scratchpad, chưa đưa vào repo.

## 6. Việc tiếp theo nếu duyệt

1. Viết `build_labels_v3.py` (mục 3) + một test nhỏ so với v2 trên các dòng không bị đổi.
2. Chạy lại baseline LightGBM v2 trên nhãn v3, cùng 3 fold. Nhãn v3 phải được giữ cố định trước khi chấm, không chọn lại k theo val.
3. Sinh lại lời giải thích GT không có tin tức, chấm C1–C7.
4. Train lại T1.

## 7. Cập nhật 21/10 chiều: đã làm (trên nền v3 của nhóm)

**Quyết định của người dùng:**
- Nhãn chính = vượt/kém thị trường.
- Lời giải thích viết lại để sau.
- Nhóm ra `FinSTAR_data_v3_2026-10-21`. Bản này chỉ làm sạch tin; nhãn giống hệt v2 (kiểm DB: 0/79.676 dòng khác).
- Vì vậy nhãn mới gọi là **v4**, và **giữ mã hoá −1/0/1** (khoảng 10 chỗ code đọc mã này), thay cho đề xuất DOWN = 0 / FLAT = 1 / UP = 2 ở mục 3.
- Kế hoạch: `C:\Users\NhatBang\.claude\plans\ok-v-y-th-gi-elegant-beaver.md`.

**Code và dữ liệu:**
- `data_v4/build_labels_v4.py` → `labels_v4.parquet` (sha `d216bccc…`, chạy 2 lần ra cùng sha).
- `data_v4/package_v4.py` → `FinSTAR_data_v4/` (bảng sha `c809100c…`, 127 cột).
- `data_v4/gate_v4.py`: cổng B2.
- Nguồn đã khoá: gói v3 `d09dd785…`, `sources/Data_OHLC/ohlcv_daily.csv` `d82a1fc4…`.

**Số đo nhãn v4:**
- k = 0,2707.
- FLAT train theo 5 nhóm vol20 (thấp → cao): 26,5 / 26,7 / 27,4 / 26,8 / 25,3% (v3: 35,6 → 17,9%).
- 7,2% nhãn đổi.
- `head1_mask = 0` ở 995 dòng, đều thuộc train: khoảng 960 dòng 17–20 phiên đầu 2020 (chưa đủ lịch sử), 35 dòng có phiên ngừng giao dịch.
- `EXCESS_SCALE` chỉ trên train = 4,337 (cũ 4,59, tính cả test).
- `head2_mask`: 79.331 → 73.691 (bỏ mẫu đổi nhãn, vì tiêu đề lời giải thích theo nhãn cũ). `kich_ban` gán lại theo nhãn mới.

**Code train sửa:**
- `finstar_train/data.py`: mặc định đọc v4, tự bỏ `head1_mask = 0`; mốc fit/inner vẫn tính trên mọi dòng train, nên inner = 5.926 như baseline.
- `heads.py`: `EXCESS_SCALE` đọc từ manifest.
- `t1/train_t1.py`: hồi quy trên `excess_return_5d_clip`.
- `exp_text_v2/lgbm_text.py`: đường dẫn.
- `tests/test_data.py`: số dòng v4.
- **23/23 test qua.** Bảng cũ vẫn đọc được qua `FINSTAR_PARQUET`.

### Cổng B2: LightGBM chỉ số và luật "chỉ biến động", cùng đặc trưng, cùng chia fold, chỉ khác nhãn

5 seed, bootstrap khối 5 phiên, [khoảng tin cậy 95%]:

| Fold | Mô hình | MCC nhãn v3 | MCC nhãn v4 | AUC lên/xuống v3 | AUC lên/xuống v4 | IC v3 | IC v4 |
|---|---|---|---|---|---|---|---|
| 2023 | luật biến động | +0,082 [+0,059; +0,104] | +0,020 [−0,005; +0,042] | | | | |
| 2023 | LightGBM | +0,094 [+0,066; +0,121] | +0,064 [+0,038; +0,089] | 0,572 [0,532; 0,612] | 0,578 [0,541; 0,616] | +0,111 | +0,126 |
| 2024 | luật biến động | +0,008 [−0,008; +0,024] | −0,030 [−0,045; −0,015] | | | | |
| 2024 | LightGBM | +0,046 [+0,027; +0,065] | +0,018 [−0,003; +0,040] | 0,524 [0,501; 0,549] | 0,522 [0,498; 0,549] | +0,026 | +0,031 |
| val | luật biến động | +0,077 [+0,042; +0,105] | +0,034 [−0,001; +0,061] | | | | |
| val | LightGBM | +0,106 [+0,065; +0,142] | +0,029 [−0,005; +0,058] | 0,519 [0,479; 0,562] | 0,518 [0,479; 0,558] | +0,010 | +0,003 |

- LightGBM trên nhãn v3 ra lại đúng số của nhóm (0,092 / 0,047 / 0,107).
- **Đọc kết quả:**
  - MCC giảm gần đúng bằng phần luật biến động mất đi. Riêng val, luật biến động còn 0,034 với khoảng tin cậy chạm 0.
  - **Khả năng đoán chiều (AUC lên/xuống, IC) không đổi.**
  - Kết luận: MCC cũ phần lớn là "đoán FLAT cho mã ít dao động". Nhãn v4 bỏ được phần đó, nên MCC v4 phản ánh đúng khả năng đoán chiều, vốn yếu.
  - Năm 2023 có tín hiệu chiều thật ở cả hai nhãn: AUC 0,58, khoảng tin cậy không chứa 0,5; IC 0,11–0,13.
  - 2024 và val: AUC khoảng 0,52, khoảng tin cậy chạm hoặc chứa 0,5.
- Ở fold val, LightGBM nhãn v4 dừng sớm chỉ sau 1–15 cây (v3: 113–170). Trên inner (nửa cuối 2024) gần như không còn gì để học, khi đã không có lối tắt biến động.
- **BCTC dạng sự kiện** (npat_yoy bật ≤ 10 phiên sau công bố + số phiên): chênh lệch MCC chứa 0 ở 3/3 fold; IC val giảm có ý nghĩa (−0,036 [−0,064; −0,010]).
  - Theo luật đã đặt: **đóng hẳn hướng BCTC số cho head 1.** Đây là lần thứ 3 thử BCTC số đều không qua.
- Kết quả: `data_v4/gate_result_v4.csv`, `data_v4/gate_result_v3.csv`, log `gate_v4.log`, `gate_v3.log`.

- **T1 chạy thử 500 mẫu trên v4 (21/10 16:34, `runs/t1/v4_smoke500`, 62 bước):** chạy hết không lỗi, VRAM khoảng 5 GB. Huber 0,75 → 0,40; LM 1,34 → 0,57. CE đứng ở khoảng 1,10 (≈ ln 3), các lần chấm cuối gần như toàn UP. Với 500 mẫu thì chưa kết luận được gì về head 1; mục đích chỉ là kiểm đường chạy.

**Lưu ý:**
- k và scaler token fit trên cả train 2020–2024, nên fold 2023/2024 có nhìn trước nhẹ.
- `limit_lock_t` mới chỉ là cờ, chưa được dùng khi chấm.
- `nguoc_kich_ban` ở mẫu đổi nhãn đã cũ, nhưng các mẫu này đã bị chặn bằng `head2_mask`.

**Chưa làm:**
- Viết lại khoảng 5,5 nghìn lời giải thích của mẫu đổi nhãn (cần zafkiel).
- Đẩy code lên minipc.

## 8. Cập nhật 21/10 tối: v4_1 (lời giải thích viết lại cho mẫu đổi nhãn)

- Nhóm làm xong B1 bằng GT v9, script ở `New_method_training/code_v4/gt_v9/`. Kết quả: `ready_to_train_v4_1.parquet`, sha `b6528a1f…`.
  - `head2_mask`: 73.691 → 79.322. 5.631/5.656 mẫu viết lại được bật lại.
  - Đạt kiểm duyệt C1–C7: 99,7%.
- **Kiểm độc lập**, so từng ô với v4 (`scratchpad/check_v4_1.py`, chạy trên minipc):
  - Chỉ 9 cột lời giải thích / audit đổi, và chỉ ở 5.656 mẫu đổi nhãn. Nhãn, đầu vào số, schema giữ nguyên.
  - Tiêu đề khớp nhãn v4 ở mọi dòng `head2_mask`, trừ 3 mẫu có 2 tiêu đề đã bị `BAD_HEAD2` loại.
  - Mỗi nhãn có đúng 1 `kich_ban`.
  - Trong `head2_mask`: 0 mẫu quá 960 token, 0 mẫu dùng khuôn, 0 mẫu trượt audit.
- **Code:**
  - `finstar_train/data.py` mặc định đọc `FinSTAR_data_v4/data/finstar_train_table_v4_1.parquet`.
  - `tests/test_data.py`: head2 = 58.626 / 5.303 / 13.930.
  - `metrics.py` của `New_method_training` trỏ sang v4_1.
- **Lưu ý:** run T1 `v4_run1` (21/10) train trên v4, head 2 có 73.691 mẫu. Run sau dùng v4_1.

## 9. 21/10 tối: đổi hướng, tách 2 head, chia 4 máy

- Người dùng chốt hướng mới: head 1 dùng model chuỗi thời gian, head 2 dùng LLM giải thích. Hai head train riêng, chỉ nối nhau qua file preds.
- Lý do:
  - `v4_run1` cho thấy head 1 trong T1 không học (CE ≈ ln 3), còn head 2 học tốt.
  - Code chuỗi thời gian của nhóm (`neural2.py` + `encoders/`) đã ngang LightGBM trên nhãn v2.
- Kế hoạch chia việc: `New_method_training/Seperate_task/task.md`.
  - PC1 = head 2 Qwen 1,5B.
  - PC2 = head 2 model lớn + chạy test.
  - Laptop 4060 = head 1 chuỗi thời gian.
  - 3050 = mốc LightGBM, chấm điểm, ghép model.
  - Có 8 câu hỏi cho nhóm, 4 câu hỏi cho chủ máy.
- Data khoá ở `ready_to_train_v4_1` (sha `b6528a1f…`). `Seperate_task/data/` dùng hardlink, không tạo bản data mới.

## 10. 21/10 22:00: chốt với nhóm, thang model head 2

**Nhóm trả lời:**

| Câu | Trả lời | Áp dụng |
|---|---|---|
| Duyệt nhãn v4 | Có | v4 là nhãn chính |
| Sổ lệnh / khối ngoại lúc 14:45 | Chưa có, muốn thêm | Xem ghi chú bên dưới |
| Chữ ESG/BCTN cho head 2 | Gộp vào head 2 | **Đã có sẵn trong v4_1**, xem ghi chú bên dưới |
| Scaler theo fold | Nhóm gửi `build_token_features.py` | Xem ghi chú bên dưới |
| Model head 2 | Thử thang SLM → LLM trên 4 máy | Xem ghi chú bên dưới |
| Mẫu test cho head 2 | 1.000 mẫu ngẫu nhiên | Như vậy |
| Thước đo head 1 | AUC + IC, MCC phụ | Như vậy |
| Lịch | Theo tiến độ train | Như vậy |
| Horizon | Giữ 5 phiên | Người dùng hỏi về 1 ngày; trả lời: data không nhỏ đi, phải viết lại toàn bộ 79 nghìn lời giải thích, T+2 nên khó giao dịch theo dự báo 1 ngày |

- **Sổ lệnh / khối ngoại lúc 14:45:**
  - `obi5`, `szr5` là thống kê đặt lệnh **cả ngày**: tổng khối lượng và số lệnh đặt mua / bán, trung bình 5 phiên. Nguồn là API price-history của Vietcap IQ, đối chiếu thêm với SSI iBoard (`finstar/ohlcv/datafetch/`). Khối ngoại cũng là số cuối ngày.
  - `hit_up5` / `hit_dn5` chỉ dùng giá đóng cửa, nên **không** có vấn đề.
  - Lịch sử thì đã có đủ. Vấn đề chỉ là lúc 14:45 các số này chưa được công bố.
  - Cách làm: model cuối dùng biến thể `no_ob`. Khi nhóm gửi script token thì làm thêm bản lùi 1 phiên (số của t−1).
  - Muốn biết số cùng ngày có dùng được không: chạy cron trên minipc, chụp bảng giá SSI / Vietcap lúc 14:46 mỗi ngày, rồi so với số cuối ngày.
- **Chữ ESG/BCTN cho head 2:** đo trên `head2_mask` của v4_1.
  - 43% fact sheet có chữ ESG/BCTN. Trong các mẫu có báo cáo thường niên đang hiệu lực, tỉ lệ là 55%. Ở những mẫu đó, 69% lời giải thích có nhắc tới.
  - Chữ BCTC (MD&A) có ở 89% mẫu.
  - Không viết lại thêm, chỉ còn bước đối chiếu 20 trích dẫn với PDF.
- **Scaler theo fold:** token features để theo từng fold (`token_features_v4/{F2023,F2024,Fval}/`), sha ghi trong manifest. **k của nhãn giữ cố định**, vì fit k theo fold thì nhãn và lời giải thích sẽ khác nhau giữa các fold.
- **Thang model head 2:**
  - Qwen2.5 0,5B (3050), 1,5B (laptop), 3B (PC1), 7B 4-bit (PC2).
  - Cùng 30.000 mẫu, 1 epoch, batch hiệu dụng 16. Chấm trên cùng 200 mẫu val, nhãn theo LightGBM v4.
  - Script mới `h2/train_h2.py`: chỉ dùng chữ, không có soft token số. Lý do: `v2_abl_num` có `inner_lm` ngang run có số. Có test `tests/test_h2.py`.

**Đã làm:**
- Code đồng bộ lên minipc `~/FPT_Capstone/Training_model` (code và tài liệu), kèm `ground_truth_verify/.../scripts`.
- `data.TOKENS` lấy theo thư mục của bảng, đổi được bằng `FINSTAR_TOKENS`.
- `Seperate_task/task.md` chỉ ghi việc của 3 máy (PC2, laptop, 3050), theo yêu cầu người dùng.
