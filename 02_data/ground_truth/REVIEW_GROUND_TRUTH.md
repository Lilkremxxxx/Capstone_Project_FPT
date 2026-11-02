# Rà soát Ground Truth FinSTAR (bản chốt 18/10/2026)

> Người rà soát: Claude (Opus 5.5), 18/10/2026. Chỉ đọc: không sửa data, script, DB.
> Bản được rà soát: `~/FPT_Capstone/Data_Folder/Data_GroundTruth/` trên minipc, trùng 139/139 file (sha256) với bản local `ground_truth_verify/Data_GroundTruth/`; DB `fin_cap`, schema `finstar_gt`.
> Tham chiếu bài toán: FinStar Project Proposal (knowledge_os, project `capstone-project`). Theo người dùng, Proposal là **bản cũ, chỉ để tham khảo**; spec chính là tài liệu trong `Data_GroundTruth/`. `Data.md` trên knowledge_os bị bỏ qua (bản cũ).

## 1. Kết luận

| Phần | Mức đủ tốt | Nhận xét ngắn |
|---|---|---|
| **Head 1: nhãn + đầu vào số (v6/v5)** | **~93%** | Nhãn tái lập được, embargo sạch, không rò rỉ, vector đầy đủ. Hạn chế chính: BCTC cũ ở val/test |
| **Head 2: ground truth giải thích (v7 trên DB)** | **~82%** | `finstar_gt.ground_truth_v7` (nạp 18/10 13:42) đủ 100% mẫu, 99,66% đạt C1–C7 (kiểm lại độc lập trùng khớp), số liệu bám đầu vào 100%. Hạn chế: 307 mẫu khuôn, câu thừa nhận cố định ở 31% kết luận, lời giải thích là lý lẽ theo nhãn (mục 7) |
| **Tổng có trọng số (8 trục)** | **≈ 87%** | Train được cả hai head; cách dùng v7 ở mục 7.4. (Lúc rà soát mục 3, khi v7 chưa có trên DB: ≈ 84%, head 2 ~70%) |

> **Sau rà soát (18/10, 13:42):** minipc đã chạy xong tầng 2 và nạp `finstar_gt.ground_truth_v7`. Bảng này chứa nguyên văn 60.059/60.059 lời giải thích của `Data_GroundTruth_v7_bang/` và lấp đủ 19.617 mẫu còn thiếu, nên **v7_bang và vòng orchestrator `ORCHESTRATOR_L2_AGY.md` không còn cần** (không chạy, không nạp `ground_truth_v7_bang`). Đánh giá v7 ở mục 7.

## 2. Hiện trạng bản chốt

| Thành phần | Trạng thái kiểm được |
|---|---|
| `finstar_gt.ground_truth_v6` | 79.676 dòng, khóa `sample_id` duy nhất. Nội dung **trùng 100%** với `data/ground_truth_v6.parquet` (md5 prompt + lời giải thích, 79.676/79.676); sha256 trong COMMENT khớp file |
| `finstar_gt.ground_truth_v7` | **Chưa có trên DB** lúc rà soát (schema chỉ có `ground_truth_v6`, `sbv_policy_rate_events`); nạp lúc 13:42, xem mục 7 |
| Tầng 1 v7 (`gt_layer1.parquet`) | 79.676 mẫu, 7 đoạn (ohlcv, market, news, bctc, sector, esg, memory) |
| Bộ chọn (`gt_selected.parquet`) | 79.676 mẫu, trung bình 5,96 ý, có ý ngược chiều 98,4%; số ý +/− gần như không đổi theo nhãn (không thiên theo nhãn) |
| Tầng 2 v7 (`l2_outputs.parquet`) | **61.160 / 79.676 (76,8%)**: train 73,0%, val 92,7%, test 86,2% |
| Snapshot đầu vào | 20/20 bảng khớp sha256 trong `SNAPSHOT_MANIFEST.json` |

## 3. Bảng điểm

| # | Trục | Trọng số | Điểm | Bằng chứng chính |
|---|---|---:|---:|---|
| D1 | Nhãn và split | 15 | 95 | A1 chạy lại cho báo cáo **giống hệt** bản cũ: khớp 100% với công thức v5, 99,34% với giá PIT (525 lệch: sát ngưỡng ±1% hoặc thiếu giá t+5). DB: `label_direction`, `excess_return_5d`, `split` của v6 trùng `bctc.train_ready_v5` (0 lệch). Ngưỡng ±1 điểm % đúng ở 100% mẫu (FLAT ∈ (−1, 1), UP > 1, DOWN < −1). Embargo 5 phiên = đúng chân trời nhãn, 0 vi phạm. Phân bố train 26,5/36,2/37,3 (FLAT/DOWN/UP), val/test tương tự |
| D2 | Không rò rỉ | 15 | 95 | pytest **57/57** (gồm phép kiểm cắt dữ liệu tại t cho 7 module). A2 chạy lại cho cả 7 module (làm hỏng dữ liệu sau t trên 30 mẫu/module): **0 mẫu thay đổi** ở market, bctc, esg, memory, sector, news; ohlcv 1 mẫu (MSN_20220106) là **crash của bộ kiểm** (`int('inf')` khi nhân ×1000), không phải rò rỉ; tương quan feature–nhãn trên train: 0 feature có \|rho\| > 0,15; 0 câu khẳng định tương lai. "Lỗi số" ở ohlcv/news/sector là câu nhiều số (ví dụ "Phục hồi 16,9% … sau khi giảm 33,1%"), đã được chấp nhận. Trừ điểm vì phép kiểm lại ×1,5 cho MSN_20220106 là của phiên trước, phiên này chưa chạy lại. BCTC `available_at ≤ prediction_at` 75.435/75.435. `ohlcv_window` lấy giá điều chỉnh ngược của vnstock (tương quan 1,0 với `public.stock_prices_vnstock`) nhưng **chuẩn hoá theo giá đóng cửa phiên t** (phiên cuối = 21,819 ở mọi mẫu), nên hệ số điều chỉnh của sự kiện tương lai bị triệt tiêu, không lộ |
| D3 | Vũ trụ mẫu | 10 | 95 | 48 mã, 1.671 phiên (02/01/2020–16/09/2026), 79.676 mẫu. `ohlcv_window` 60×5 ở 100% mẫu, 0 NaN; tabular 8, mask 8, macro 12 ở 100% mẫu. ITA chỉ tới 18/09/2024 (đình chỉ) nên val/test có 47 mã |
| D4 | Độ phủ đầu vào | 15 | 80 | Train: BCTC 92,9%, ESG 71,7%, có tin 5 phiên 47,5%. **BCTC cũ > 120 ngày: train 6,7%, val 19,8%, test 15,4%**: lệch phân phối giữa các tập, có thể làm giảm giá trị của nhánh BCTC đúng ở tập đánh giá. Lỗi dữ liệu ESG được chấp nhận là hạn chế (`reports/ESG_DATA_QUALITY.md`) |
| D5 | Ground truth giải thích | 20 | 70 | Kiểm duyệt C1–C7 chạy lại trên **toàn bộ 61.160** mẫu (bản cũ chỉ 7.660): **đạt 98,2%**; C3 số liệu 99,65%; C4 mã khác 100%; C7 trung thực 99,98% (18.924 mẫu đa số dữ kiện ngược nhãn). Đa dạng: 97,7% kết luận khác nhau sau khi che số. Đọc tay: bám dữ kiện, có ý ngược chiều, kiểm duyệt bắt đúng mẫu ghi sai tiêu đề. **Trừ điểm:** thiếu 18.516 mẫu (16.166 ở train); 1.088 mẫu trượt; phương án dự phòng "tầng 1 rút gọn" mới là ý định, chưa có code; 0% lời giải thích có thẻ `[SRC]` (v6 có) |
| D6 | Khớp mô hình và ngân sách token | 10 | 75 | Lời giải thích tầng 2: p50 320 / p99 420 token (đạt mục tiêu 300–450). **Số trong lời giải thích phải có trong đầu vào:** nếu phần chữ của đầu vào chỉ là prompt v6 thì **100%** mẫu có số không có trong đầu vào (model sẽ học bịa số). Prompt v6 + 6 ý: 0,4% số lạ nhưng 56% mẫu > 1.024 token. Prompt v6 + tầng 1 đủ: tổng p50 1.786, quá dài. **Fact sheet 6 ý thay prompt v6: 99,65% grounded, tổng p99 900, 0% > 1.024** → có phương án khả thi, nhưng chưa được chốt và chưa dựng |
| D7 | Sẵn sàng cho thí nghiệm | 5 | 75 | Ablation từng modality làm được (tầng 1 tách theo modality, tabular tách nhóm). Nhãn nhị phân dựng lại được từ `forward_return_5d`. CH1 (giá gốc / điều chỉnh / lợi suất) cần dựng thêm biểu diễn từ `finstar.ohlcv_daily` (`close`, `adj_close_pit`), hiện chỉ có một biểu diễn |
| D8 | Tái lập và DB | 10 | 85 | minipc = local 139/139; snapshot 20/20; DB v6 = parquet; A1 tái lập giống hệt; pytest chạy được trên Windows (5 phút 53 giây). Trừ điểm: tầng 2 chỉ chạy được trên máy có `agy-as` (zafkiel); `cloud` vẫn là superuser, phân quyền và `pg_dump` hằng đêm chưa áp dụng |
| | **Tổng** | 100 | **≈ 84%** (83,75) | |

## 4. Việc cần làm trước khi train head 2 (theo thứ tự ưu tiên)

1. **Chốt định dạng đầu vào cho v7** (chặn). Lời giải thích tầng 2 dùng số từ 6 ý đã chọn, nên 6 ý này phải nằm trong prompt. **Đề xuất: phần chữ của đầu vào = "fact sheet" gồm 6 ý đã chọn** (thay cho prompt chữ của v6; phần số vẫn là patch OHLCV + tabular). Đo trên 5.000 mẫu: fact sheet p50 301 / p99 436 token; tổng (số + fact sheet + DECISION + lời giải thích) p50 691 / p99 900, **0% mẫu > 1.024**; số trong lời giải thích có trong fact sheet ở 99,65% mẫu (C3). Bộ chọn không dùng nhãn (docstring `08_selector.py` + số ý +/− không đổi theo nhãn), nên fact sheet dùng được làm đầu vào cho cả head 1. Phương án khác (prompt v6 + 6 ý) cũng grounded (0,4% số lạ) nhưng 56% mẫu > 1.024.
2. **Viết bước dựng v7 (chưa có trong code).** Pipeline hiện dừng ở `14_l2_pack.py`; không có script nào tạo `ground_truth_v7`, cũng không có spec `data/db_specs` cho v7. Cần một script `15_v7_assemble.py` (+ spec nạp DB) ghép: khóa và nhãn từ v6, đầu vào số từ v6, fact sheet, `explanation_v7`, `has_explanation`, `nguoc_kich_ban`, kết quả kiểm duyệt C1–C7, `sources_json` (các `source_span` của 6 ý), số token; ghi `finstar_gt.ground_truth_v7` (bảng mới, không ghi đè v6).
3. **Mẫu thiếu hoặc trượt: che loss head 2, không cần template dự phòng.** Phần thiếu phân bố đều (train dùng được 70,6–72,3% theo năm, 70,9–71,9% theo nhãn, 64,1–74,8% theo mã), nên che loss là sạch: head 1 train trên đủ 79.676 mẫu, head 2 train trên 42.917 mẫu train đạt kiểm duyệt; val 4.846, test 11.885 mẫu có tham chiếu. Trộn template tầng 1 vào sẽ tạo hai văn phong khác nhau trong cùng một nhãn. Muốn đủ mẫu thì chạy nốt 18.516 mẫu + chạy lại 1.088 mẫu trượt khi hạn mức agy đặt lại (24/10), ước khoảng 17% hạn mức tuần mỗi tài khoản với 5 tài khoản.
4. **Quyết định cách dạy khi dữ kiện ngược nhãn.** 31% mẫu (18.924) có kết luận "tín hiệu phần lớn ngược với kịch bản này", vì lời giải thích viết theo nhãn thật. Khi suy luận, model sinh giải thích theo nhãn *dự báo*, nên dễ học thói quen tự mâu thuẫn với dự báo của chính nó. Đề xuất: giữ nguyên (đây là tính trung thực, đã chốt), lưu cờ `nguoc_kich_ban`, và khi đánh giá báo cáo riêng độ nhất quán cho hai nhóm; nếu thấy model lạm dụng câu thừa nhận thì giảm trọng số loss nhóm này (ví dụ 0,5).
5. Provenance: lưu `sources_json` (các `source_span` của 6 ý) cạnh lời giải thích để chấm độ chính xác trích dẫn khi đánh giá, thay vì bắt model sinh thẻ `[SRC]` (lời giải thích tầng 2 không có thẻ này).
6. Ghi nhận BCTC cũ ở val/test (19,8% / 15,4%) trong phần hạn chế, và báo cáo kết quả ablation BCTC riêng cho nhóm BCTC mới.

## 5. Ghi chú kỹ thuật

- `excess_return_5d` và `forward_return_5d` có đơn vị **điểm %**, không phải tỷ lệ (FLAT khi |excess| < 1).
- `ohlcv_window`, `tabular_*`, `macro_tabular` lưu dạng **chuỗi JSON** trong parquet và DB, cần `json.loads` khi nạp.
- `reports/L2_FULL.md` ghi "thừa nhận tín hiệu trái chiều: 2,0%" là **sai số của báo cáo**; chạy lại trên 61.160 mẫu cho 99,98% (khớp C7).
- Proposal (bản cũ) khác bản chốt ở: nhãn (nhị phân, lợi suất tuyệt đối, MCC → 3 lớp excess so với trung vị 48 mã + hồi quy), số mẫu (75.672 → 79.676), danh sách mã, ngữ cảnh 512–1.024 token. Nếu dùng Proposal trong luận văn thì cần cập nhật các mục 5.1, 5.2.

## 6. Cách kiểm lại

Mọi phép kiểm chạy ở chế độ chỉ đọc (kết nối DB với `default_transaction_read_only=on`):

- `pytest -q tests` với `PYTHONPATH=scripts` (57 passed).
- `audit/a1_label_audit.py`, `audit/a2_v7_leak_audit.py`: chạy nguyên bản, chỉ đổi thư mục ghi báo cáo sang scratchpad.
- Kiểm duyệt tầng 2: gọi lại `audit_one` / `audit_honesty` của `scripts/12_l2_audit.py` trên `l2_requests.parquet` + `l2_outputs.parquet`.
- Token đo bằng tokenizer `Qwen/Qwen2.5-1.5B` trên 8.000 mẫu ngẫu nhiên (tầng 1) và 5.000 mẫu (tổ hợp đầu vào).

## 7. Đánh giá `finstar_gt.ground_truth_v7` (nạp 18/10/2026 13:42)

Bảng do `scripts/15_finalize.py` trên minipc tạo sau lúc rà soát mục 1–6: 79.676 dòng × 33 cột, khóa `sample_id`, sha256 parquet trong COMMENT. Trên minipc, feature, tầng 1, bộ chọn, `12_l2_audit.py` và `l2_writer.md` giống hệt bản chốt, nên D1–D4 và D7 giữ nguyên; chỉ head 2 thay đổi. Mọi phép kiểm chạy trên **cả 79.676 dòng** kéo từ DB (chỉ đọc).

### 7.1 Kết quả kiểm

| Phép kiểm | Kết quả |
|---|---|
| Khớp v6 | 79.676/79.676 ghép qua `sample_id`; 0 lệch `ticker`, `date`, `split`, `label_direction` |
| Độ phủ | 100% mẫu có `explanation_vi`: `l2` 78.172, `l2_retry` 1.197, `template` 307 |
| C1–C7 chạy lại độc lập | Đạt 99,655%, **trùng từng dòng** với `audit_ok` / `audit_failed` (C1–C4 và C7 đạt 100%, C6 đạt 99,99%). 275 mẫu trượt đều là `template` và trượt ở C5: khuôn chép nguyên dữ kiện có cụm "tài sản đảm bảo" (270 mẫu). Lý do không phải độ dài như `GT_V7_FINAL.md` ghi |
| Số liệu bám đầu vào (kiểm chặt, không dung sai) | 0 mẫu có số nằm ngoài 6 dữ kiện, kịch bản, ngày phiên và "5" |
| Đầu vào LLM = bộ chọn | `l2_input_json` khớp `selected_facts_json` ở 79.676/79.676 dòng (cùng thứ tự, cùng chiều). So với request dựng lại từ DB hôm nay: lệch 16 mẫu, là lỗi tie-break tin tức đã biết |
| So với v7_bang | 60.059/60.059 lời giải thích giống hệt từng ký tự |
| Nhãn không lộ trong đầu vào | 0 dữ kiện chứa tiêu đề dự báo hoặc kịch bản |
| Ngày sau phiên t | 3.919 dữ kiện có ngày sau t. Tất cả là lịch sự kiện (chốt quyền, ĐHĐCĐ, đăng ký giao dịch) trong tin đăng ≤ t; 0 tin đăng sau t |
| Token (Qwen2.5-1.5B) | Fact sheet p50 350 / p99 483; lời giải thích p50 320 / p99 424; tổng p99 884, max 1.019; 39 mẫu > 960 |
| Văn mẫu | 10 dòng trùng nguyên văn (5 cặp `template` ở hai ngày liền nhau). Sau khi che số: "Luận điểm chính" trùng 5,1%; "Bối cảnh" trùng 17,5% (do chép câu dữ kiện) |
| Câu thừa nhận | 24.627 kết luận (30,9%) mở đầu bằng cùng một câu cố định |
| Từ cấm bổ sung của vòng orchestrator 14:05 (`chốt lời`, `kỳ vọng`, `thoái vốn`, `đầu cơ`, `bắt đáy`) | 10.277 dòng có ít nhất một từ. Trong đó 5.137 dòng dùng từ **không có trong dữ kiện của chính nó** (`kỳ vọng` nhiều nhất); phần còn lại chép lại dữ kiện. Lỗi tự gán tên ngành không dò được bằng máy, chỉ đọc tay mới bắt được |

### 7.2 Hạn chế về nội dung (không phải lỗi pipeline)

- **Chiều của 6 dữ kiện gần như không liên quan tới nhãn.**
  - Lấy chiều đa số (+/−) để đoán UP/DOWN chỉ đúng 48–52% ở mọi split.
  - Nhãn `chieu` lệch dương: 59% "+" so với 41% "−", và cân bằng trung bình ≈ +0,9 ở cả 3 nhãn. Vì vậy `nguoc_kich_ban` bật ở 60% mẫu DOWN nhưng chỉ ở 25% mẫu UP.
  - Lời giải thích là **lý lẽ viết theo nhãn** (token DECISION đứng trước), không phải bằng chứng cho thấy có thể suy ra nhãn từ dữ kiện. Lợi suất vượt trội 5 phiên vốn gần như ngẫu nhiên với mọi bộ dữ kiện; đây là tính chất của bài toán, không phải lỗi GT.
- **Ở nhóm ngược nhãn**, khoảng 32% dữ kiện được trích trong "Luận điểm chính"/"Bằng chứng" có chiều ngược nhãn (ví dụ "phục hồi 103% từ đáy" được viết thành "nguy cơ chững lại"); ở nhóm thuận chỉ 1,5%. Khoảng 3.400 lần một dữ kiện xuất hiện ở cả hai phía. Đây là số ước lượng, vì dữ kiện được dò qua con số riêng của nó.
- **Đọc tay 10 mẫu:**
  - không có số bịa;
  - LLM thêm diễn giải ngoài dữ kiện ("áp lực bán ngắn hạn", "đảo chiều tâm lý rõ nét");
  - dữ kiện ngược chiều đôi khi bị xếp vào "Bối cảnh" thay vì "Yếu tố ngược chiều";
  - mẫu `template` dựng máy móc: chép nguyên cả "Cơ chế tác động theo phân tích tin tức: …", và luận điểm chính có thể là một dữ kiện trung tính.
- **`l2_raw_vi` không phải đích.** Với `l2_retry`, cột này là bản lần đầu đã trượt (1.070 dòng khác đích). Với `template`, đó là bản LLM bị loại.
- **Không có cột fact sheet dạng chuỗi.** Code train phải tự dựng từ `l2_input_json`. Định dạng đã đo ở 7.1: dòng đầu `Mã {ticker}, phiên {dd/mm/yyyy}.`, sau đó mỗi dữ kiện một dòng `- ({goc_nhin}; {chieu}) {du_kien}`.
- **Tài liệu minipc ghi sai 2 chỗ:**
  - lý do mẫu khuôn trượt là C5, không phải C6;
  - số mẫu ngược nhãn là 24.626 (`L2_FULL.md` ghi 24.584 vì tính trên 79.546 bản lần đầu).
- Minipc chưa có test cho bảng v7.

### 7.3 Chấm lại (chỉ các trục thay đổi)

| # | Trục | Trọng số | Mục 3 | v7 trên DB | Lý do |
|---|---|---:|---:|---:|---|
| D5 | Ground truth giải thích | 20 | 70 | 82 | Đủ 100% mẫu; C1–C7 đạt 99,66% (kiểm lại độc lập trùng khớp); số liệu bám đầu vào 100%; đầu vào khớp bộ chọn 100%. Trừ điểm: 307 mẫu khuôn khác văn phong; câu thừa nhận cố định ở 31% kết luận; chưa có `sources_json` / `[SRC]`; chưa đánh giá mù |
| D6 | Khớp mô hình và ngân sách token | 10 | 75 | 85 | Đầu vào chữ đã cố định trong từng dòng (`l2_input_json`); tổng p99 884 token. Trừ điểm: không có cột fact sheet dựng sẵn; 39 mẫu sát 1.024 token khi cộng thêm token số |
| D8 | Tái lập và DB | 10 | 85 | 85 | v7 có trên DB kèm sha256 của parquet. Trừ điểm: tầng 2 vẫn chỉ chạy được trên zafkiel; tài liệu ghi sai 2 chỗ; chưa có test cho v7 |
| | **Tổng** | 100 | 83,75 | **87,15** | D1 95, D2 95, D3 95, D4 80, D7 75 giữ nguyên |

### 7.4 Dùng v7 để train head 2

1. **Đích và mặt nạ loss.** Đích là `explanation_vi`. Mặt nạ loss head 2 là `audit_ok AND explanation_source <> 'template'`, tức 79.369 mẫu (train 59.657, val 5.307, test 13.939, embargo 466). Head 1 vẫn dùng đủ 79.676 mẫu.
   Nếu giữ tiêu chí từ cấm của vòng orchestrator: loại thêm 5.137 dòng dùng từ ngoài dữ kiện, còn 74.232 mẫu (train 55.830, val 4.958, test 13.029, embargo 415).
2. **Đầu vào chữ.** Fact sheet dựng từ `l2_input_json` theo định dạng ở 7.2, đặt trước token DECISION. Feature số lấy từ `finstar_gt.ground_truth_v6`, ghép qua `sample_id`. 39 mẫu có fact sheet + lời giải thích > 960 token: che head 2 ở các mẫu này.
3. **Đánh giá head 2.** Báo cáo riêng theo nhãn và theo `nguoc_kich_ban` (mục 4, việc 4). Không coi lời giải thích là bằng chứng cho dự báo (7.2).
4. **Bỏ v7_bang.** Không còn cần `Data_GroundTruth_v7_bang/` và vòng orchestrator `r1`. Không nạp `ground_truth_v7_bang`.
5. **Bản local cũ hơn minipc.** `Data_GroundTruth/` ở local thiếu `13_l2_run_fast.py`, `14_l2_pack.py`, `15_finalize.py`, `reports/GT_V7_FINAL.md` và `CHUYEN_GIAO.md` mới. Chưa đồng bộ.

**Cách kiểm lại:**
- Chạy `python v7_db_check/pull_v7.py` để kéo bảng (chỉ đọc), rồi `python v7_db_check/eval_v7.py`. Cả hai lệnh chạy trong thư mục `v7_db_check/` với `PYTHONUTF8=1`; script đọc và ghi parquet ở thư mục hiện tại.
- Kiểm lại C1–C7 bằng cách gọi lại `audit_one` / `audit_honesty` của `Data_GroundTruth/scripts/12_l2_audit.py`.

**Bản final để train:** `GT_FINAL/ground_truth_final.parquet` (v6 + v7 từ V2, có `fact_sheet_vi` và `head2_mask`). Xem `GT_FINAL/README.md`.
