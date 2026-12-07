# Kết quả train lại head 1 với đồ thị gộp và bí danh, theo đăng ký trước (02/12/2026)

Luật: `PREREG_RETRAIN.md`. Trước khi chạy đã kiểm sha256 của file đó: `c3405218…3d69f7`, trùng `PREREG_RETRAIN.sha256`. File đó không bị sửa.
Máy chạy: PC1, chỉ CPU (`CUDA_VISIBLE_DEVICES=""`), LightGBM 4.7.0 với 8 luồng, pandas 3.0.6.
Không đọc dòng `split == "test"`, không đặt `FINSTAR_D3`.

**Đây là lần so thứ 13 trở lên trên cùng 3 fold dev** (F2023, F2024, Fval). Fval đã dùng cho nhiều quyết định trước.
- Trước đợt này, Nam đã so 12 lượt.
- Đợt này thêm 11 lượt: 2 biến thể, 7 đối chứng (C1 ×5, C2, C3), 1 lần tái lập MHL_new trên PC1, 1 lần chạy lại `none`.
- KTC ở bảng dưới chưa hiệu chỉnh cho nhiều phép so, nên chỉ dùng để mô tả.

## Kết luận

| Biến thể | Kết quả | Điều kiện không đạt |
|---|---|---|
| **MHK_merged** | **không đạt** | Hỏng mọi điều kiện: TB − MHc = −0,0031 (cần ≥ +0,005); dương 0/3 fold (cần ≥ 2/3); thấp hơn C1 TB 5 seed (0,5570 < 0,5575), C2 (0,5618), C3 (0,5573) và MHK của Nam (0,5578) |
| **MHL_alias** | **không đạt** | Hỏng mọi điều kiện: TB − MHc = −0,0037; dương 0/3 fold; thấp hơn MHL_new của Nam (0,5564 < 0,5588) |

Theo luật: không chọn lại biến thể, không đổi tham số. Báo nguyên bảng.

## Bảng AUC (UP so với DOWN, điểm = TB hạng của 5 kỳ hạn × 5 seed)

Δ = AUC − MHc. KTC 95% là bootstrap ghép cặp theo khối 5 phiên, dùng `paired_boot` của Nam (1.000 lần, seed 0), so với dự báo MHc đã lưu (`XMH_<fold>`).

| Dòng | F2023 | F2024 | Fval | TB | Δ TB | Số fold dương |
|---|---|---|---|---|---|---|
| MHc (nền) | 0,57127 | 0,53202 | 0,57721 | 0,56017 | – | – |
| `none` chạy lại (kiểm tái lập) | 0,57127 | 0,53202 | 0,57721 | 0,56017 | 0 | – |
| **MHK_merged** | 0,57061 | 0,52938 | 0,57115 | **0,55705** | **−0,00312** | **0/3** |
| C1 seed 1 | 0,56981 | 0,52520 | 0,57858 | 0,55786 | −0,00230 | 1/3 |
| C1 seed 2 | 0,56938 | 0,52965 | 0,56985 | 0,55630 | −0,00387 | 0/3 |
| C1 seed 3 | 0,56553 | 0,52620 | 0,57878 | 0,55684 | −0,00333 | 1/3 |
| C1 seed 4 | 0,56902 | 0,52713 | 0,57490 | 0,55702 | −0,00315 | 0/3 |
| C1 seed 5 | 0,57584 | 0,52915 | 0,57398 | 0,55966 | −0,00051 | 1/3 |
| **C1 TB 5 seed** | 0,56992 | 0,52747 | 0,57522 | **0,55753** | −0,00263 | 0/3 |
| C2 cùng ngành | 0,57440 | 0,53758 | 0,57345 | 0,56181 | +0,00164 | 2/3 |
| C3 tương quan 60 phiên (k theo đồ thị gộp) | 0,57011 | 0,52949 | 0,57241 | 0,55734 | −0,00283 | 0/3 |
| MHK của Nam (tái lập PC1) | 0,57152 | 0,52644 | 0,57551 | 0,55782 | −0,00234 | 1/3 |
| **MHL_alias** | 0,56714 | 0,53142 | 0,57076 | **0,55644** | **−0,00372** | **0/3** |
| MHL_new của Nam (tái lập PC1) | 0,56911 | 0,53198 | 0,57521 | 0,55877 | −0,00140 | 0/3 |

Mốc trong đăng ký trước: MHK của Nam = 0,5578 (số đầy đủ 0,557822); MHL_new của Nam = 0,5588 (số đầy đủ 0,558768). Cả hai biến thể đều thấp hơn mốc khá xa, nên cách làm tròn không đổi kết luận.

### KTC ghép cặp so với MHc, từng fold

| Dòng | F2023 Δ [KTC] | F2024 Δ [KTC] | Fval Δ [KTC] |
|---|---|---|---|
| MHK_merged | −0,00065 [−0,0051; +0,0037] | −0,00264 [−0,0086; +0,0030] | −0,00606 [−0,01185; +0,00002] |
| C2 | +0,00313 [−0,0025; +0,0094] | +0,00556 [+0,0003; +0,0108] | −0,00376 [−0,0131; +0,0059] |
| C3 | −0,00116 [−0,0062; +0,0038] | −0,00253 [−0,0095; +0,0038] | −0,00480 [−0,0124; +0,0020] |
| C1 seed 1 | −0,00145 [−0,0077; +0,0052] | −0,00682 [−0,0117; −0,0020] | +0,00137 [−0,0066; +0,0086] |
| C1 seed 2 | −0,00188 [−0,0093; +0,0057] | −0,00237 [−0,0071; +0,0022] | −0,00736 [−0,0138; −0,0013] |
| C1 seed 3 | −0,00574 [−0,0116; +0,0006] | −0,00582 [−0,0102; −0,0013] | +0,00157 [−0,0041; +0,0072] |
| C1 seed 4 | −0,00224 [−0,0063; +0,0018] | −0,00489 [−0,0086; −0,0005] | −0,00231 [−0,0078; +0,0042] |
| C1 seed 5 | +0,00457 [+0,0002; +0,0090] | −0,00287 [−0,0097; +0,0035] | −0,00323 [−0,0104; +0,0050] |
| MHK của Nam (PC1) | +0,00025 [−0,0043; +0,0049] | −0,00559 [−0,0119; +0,0005] | −0,00169 [−0,0077; +0,0040] |
| MHL_alias | −0,00413 [−0,0094; +0,0013] | −0,00060 [−0,0045; +0,0032] | −0,00645 [−0,0118; −0,0007] |
| MHL_new (PC1) | −0,00215 [−0,0079; +0,0033] | −0,00005 [−0,0036; +0,0035] | −0,00200 [−0,0058; +0,0021] |

So sánh trực tiếp, chỉ để mô tả:
- **MHK_merged − MHK của Nam:** F2023 −0,0009 [−0,0026; +0,0007]; F2024 +0,0030 [+0,0013; +0,0045]; Fval −0,0044 [−0,0094; +0,0007].
- **MHL_alias − MHL_new:** F2023 −0,0020 [−0,0030; −0,0009]; F2024 −0,0006 [−0,0020; +0,0010]; Fval −0,0045 [−0,0087; −0,0002].
- **MHK_merged − C2:** −0,0038 / −0,0082 / −0,0023.
- **MHK_merged − C3:** +0,0005 / −0,0001 / −0,0013.

**Cách đọc KTC:** bootstrap chỉ lấy lại các ngày chấm, còn model giữ nguyên. Nó không tính phần nhiễu khi train lại. Chính C1 cho thấy phần nhiễu này: TB của 5 seed nằm trong 0,5563–0,5597, tức lệch khoảng 0,003. Các chênh như MHL_alias − MHL_new hay MHK_merged − MHK của Nam có cùng cỡ đó. Vì vậy **không** nên đọc chúng là "bí danh làm hại" hay "đồ thị gộp tốt hơn ở F2024".

Toàn bộ số chưa làm tròn: `results_retrain/retrain_summary.csv`.

## Các kiểm tra tái lập

- **`none` chạy lại** ra 0,57127 / 0,53202 / 0,57721. Điểm dự báo trùng từng dòng với `XMH_<fold>`, lệch lớn nhất 0,0. Kiểm này chạy trước mọi biến thể.
- **MHL_new trên PC1** ra 0,569114 / 0,531977 / 0,575213, trùng `L_new` trong `b4_summary.csv` của Nam. KTC so với MHc cũng trùng. Vậy chỗ sửa đường dẫn tone cho đúng số của Nam.
- **C2** ra 0,574396 / 0,537581 / 0,573451, trùng C2 của Nam đến mọi chữ số. Điều này đúng như dự kiến: C2 không dùng cạnh đồ thị, còn `oil5` chỉ đọc cạnh `input`, mà bước gộp không thêm cạnh loại này.

## Vì sao đồ thị gộp gần như không đổi gì

- Phần BCTC thêm vào chủ yếu là `own` (mã – công ty ngoài sàn) và `other` (bên liên quan).
- `other` không thuộc G1, G2 hay SIGN, nên không tạo đặc trưng nào.
- Cạnh mã–mã mới chỉ có DCM–GAS và DCM–POW, đều loại `other`.
- Vì thế độ phủ cột kg chỉ tăng từ 0,485 lên 0,491. Phần thay đổi chủ yếu là trọng số `own` của các cặp đã có, và AUC dao động trong khoảng nhiễu của C1.

## Bí danh trong MHL_alias

- Bảng = bảng của Nam (frozen) ∪ 300 liên kết qua bí danh. Mỗi bí danh chỉ dùng trong khoảng ngày hiệu lực của nó; việc lọc ngày đã làm khi dựng `article_entity_alias.parquet`.
- Sau đó áp **đúng** luật `new` của Nam lên bảng hợp: bài useful hoặc tên có trong tiêu đề, và mỗi bài nối tối đa 5 mã. Cách áp này chốt trước khi chạy.
- Kết quả: giữ 131 liên kết bí danh. Có 9 bài vượt 5 mã sau khi thêm bí danh, làm rơi 37 liên kết cũ của Nam. Tổng liên kết đi từ 47.199 lên 47.293.

## Thời gian chạy (PC1, CPU)

| Lượt | Giây |
|---|---|
| `none` | 108 |
| MHK_merged + C1 ×5 + C2, một tiến trình (đến khi C3 lỗi) | 1.427 |
| MHL_new + MHL_alias, chạy song song với lượt trên | 285 |
| C3 chạy lại sau khi sửa | 173 |
| Đọc tổng hợp (`code/read_retrain.py`) | không đo |

**Có một lượt bị lỗi.** C3 trong lượt đầu dừng với lỗi `ValueError: assignment destination is read-only`. Nguyên nhân: pandas 3 trả mảng chỉ đọc từ `.corr().to_numpy()`. Đã sửa bằng `.copy()`, chỉ chép, không đổi giá trị. Sau đó chạy lại riêng C3. Log: `results_retrain/run_kg_graph.log`, `results_retrain/run_kg_C3.log`.

## Code đã sửa (chỉ trong bản chép `KG_copy/`)

| File | Sửa |
|---|---|
| `kg_features.py` | `[PC1 retrain]` `fz` trỏ sang `data/frozen_merged_2026-12-02/edge_events.parquet`. Phép kiểm băm vẫn giữ và đọc `SHA256.txt` của thư mục gộp (`fb52ff51…`). C1 (xáo cạnh) và k của C3 lấy từ `E["ev"]`, nên tự dùng đồ thị gộp. `[PC1 copy fix]` C3: `.corr(...).to_numpy().copy()` |
| `run_kg.py` | `[PC1 retrain]` `OUT` → `merged/results_retrain/`, để không ghi đè bản tái lập MHK của Nam trong `KG_copy/results/`. Dự báo MHc vẫn đọc từ `KG_copy/results/preds/XMH_<fold>.parquet` |
| `run_lnk.py` | `[PC1 retrain]`: (1) thêm `kind="alias"`, đọc `merged/article_entity_alias.parquet` và tính dòng có `via_alias` là một nguồn liên kết (gộp vào `by_text`), còn lại giữ nguyên luật `new`; (2) tone đọc từ `merged/tone/tone_gemini.parquet`, vì đường dẫn cũ `R.TASK/data/news_tone` không có trên PC1; (3) ghi preds vào `merged/results_retrain/preds` thay vì cây đang chạy thật; (4) tính AUC và KTC ghép cặp so với MHc bằng đúng các lệnh của `run_kg.py`, ghi vào `results_retrain/mhl.csv`; (5) kiểm không có cặp (bài, mã) trùng |
| `code/read_retrain.py` (mới) | đọc mọi preds, tính AUC và `paired_boot` giống `read_b4.py`, ghi ra `results_retrain/retrain_summary.csv` |

Không sửa: `PREREG_RETRAIN.md`, `New_method_training/` (chỉ import code và đọc bảng), `graph_build/out`, MHQc_live, minipc.
Đã đặt `PYTHONDONTWRITEBYTECODE=1`, nên không ghi `__pycache__` vào cây đang chạy thật.

Lưu ý: vì `kg_features.py` nay trỏ sang đồ thị gộp, muốn tái lập MHK trên đồ thị của Nam thì phải đổi `fz` về `data/frozen_2026-12-02`.

## Đầu ra

`merged/results_retrain/`:
- `mhk.csv`, `mhk_paired.csv`, `mhl.csv`, `retrain_summary.csv`;
- `preds/MHK_{none,real,C1s1..5,C2,C3}_<fold>.parquet` (`real` ở đây = MHK_merged), `preds/MHL_{new,alias}_<fold>.parquet`;
- log của từng lượt.
