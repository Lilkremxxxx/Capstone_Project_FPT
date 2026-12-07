# Gộp đồ thị BCTC (Bằng) vào đồ thị KG của Nam — 02/12/2026

Thư mục này làm theo `../DE_XUAT_DO_THI_48_MA.md`. Mọi số dưới đây là số **đã chạy thật** trên PC1 (file nguồn ghi bên cạnh).
Không ghi gì vào minipc. Không sửa `graph_build/out/`, không sửa `New_method_training/`, không đọc dòng `split == "test"`, không đặt `FINSTAR_D3`.
Người chấm ở mục 6 là **agent (Claude)**, không phải người.

## 0. Tóm tắt

| Việc | Kết quả |
|---|---|
| 1. Lọc tên rác OCR | bỏ **62 tên**, **100 cạnh** BCTC (98 vì tên rác, 1 FRT, 1 "công ty mẹ" không kiểm được). 12 cặp "cầu nối giả" biến mất, gồm HSG–ITA, PVD–VND, HDB–VIB |
| FRT là "công ty con" của FPT Q3–Q4/2020 | **sai**, đã bỏ. Văn bản gốc để FRT trong bảng "Tên công ty liên kết" 46,53% |
| 2. Đổi sang schema của Nam | 17.129 dòng (15.726 `existing` + 1.403 `ended`) từ 4.211 cạnh pit_safe |
| 3. Đồng thuận `own` mã–mã | cả 4 cặp của tôi (≥ 5%) đều có trong 7 cặp của Nam; tôi tìm thấy 4/7 (0,571) cặp của Nam, hoặc 5/7 (0,714) nếu không cắt 5% |
| 3. Đồng thuận `own` mã–công ty ngoài sàn | tôi tìm thấy đúng **91/105 (0,867)** cặp kiểu công ty con/liên kết của Nam; cặp kiểu "chủ của mã / người": 4/22 (chỉ PVN, qua bảng bên liên quan). Tính thô mọi cặp: 97/127 (0,764) |
| 4. Gộp + đóng băng | 18.328 dòng. Báo cáo của Nam chạy lại **khớp từng số**. Kiểm PIT đạt. Cặp **mới** so với Nam: **DCM–GAS, DCM–POW** (loại `other`, từ 2024). **Không cặp nào của Nam bị mất** |
| 5. Bảng đường đi 48 × 48 | 02/12/2026: 117 cặp (116 có cạnh trực tiếp, 1 cặp chỉ có đường 2 bước: MBB–VNM qua SCIC); 30/06/2023: 101 cặp |
| 6. Gắn tin qua tên công ty con | +300 liên kết bài–mã mới (120 bài useful). Độ phủ mã-phiên **0,8246 → 0,8248**. Bí danh trỏ đúng công ty 29/30; bài nói thực chất về công ty đó chỉ 6/30 |
| 7. Tái lập nền của Nam trên CPU | `none` = MHc **đúng từng số và từng dòng dự báo**: 0,57127 / 0,53202 / 0,57721. MHK (đồ thị của Nam) = 0,57152 / 0,52644 / 0,57551, TB 0,5578, **đúng mọi chữ số** |

## 1. Lọc tên rác (`code/clean_bctc.py` → `edges_clean.parquet`, `nodes_clean.parquet`, `clean_report.json`)

Luật, áp lên tên sau khi bỏ số thứ tự đầu dòng như "(8)", "(a)", "+":
- **Nhãn bảng** (đúng nguyên tên): "Công ty con", "Công ty liên kết", "Tập đoàn", "Cổ phiếu quỹ"…
- **Tiêu đề / khoản mục bảng** (bắt đầu bằng): "Chứng khoán…", "Đầu tư vào…", "Dự phòng…", "Chi phí…", "Phải trả…", "Tiền gửi…", "Trái phiếu…", "Nợ…", "Bảo hiểm xã hội/y tế/thất nghiệp", "Công ty con/liên kết sở hữu gián tiếp…"…
- **Nhiều tên dính nhau** (≥ 3 lần "công ty"), và **OCR dính 2 dòng** ("Tập đoàn Vingroup - Công ty CP Vefac").
- **Không giống tên tổ chức**: không có chữ công ty/TNHH/ngân hàng/quỹ/Ltd/GmbH/… Riêng "Bảo hiểm Bảo Việt" được giữ.
- Tên có `<br>` (tiêu đề dính tên, ví dụ "Công ty liên kết<br>1. Công ty CP Đầu tư Nước Tân Hiệp"): **lấy lại tên thật** sau `<br>`, không xoá.
- "…, tên gọi trước đây là …" thì cắt phần sau. "… và các công ty con" thì cắt đuôi.
- Cạnh "X là công ty mẹ" (bảng bên liên quan): chỉ giữ khi mẹ là một trong 48 mã hoặc PVN. Bỏ 1 cạnh: VHM → "Trung tâm Hội chợ Triển lãm".

Kết quả: 62 tên rác (52 tiêu đề/khoản mục, 6 nhãn bảng, 3 OCR dính dòng, 1 nhiều tên dính nhau), 100 cạnh bị bỏ, 124 tên được sửa nhưng vẫn giữ. Nút: 2.151 → 2.089.
Danh sách: `removed_names.csv`, `removed_edges.csv`.

**Cầu nối giả** (hai mã cùng nối tới một "thực thể" rác) giảm từ 30 xuống 18 cặp. 12 cặp đã mất:
HSG–ITA, CII–HSG, CII–ITA (qua "Công ty con"); PVD–VND ("Cổ phiếu quỹ"); HDB–VIB (3 dòng "Chứng khoán…"); PLX–SSI ("Đầu tư vào công ty liên doanh, liên kết (2)"); BVH–GAS, BVH–HSG, BVH–POW, GAS–HSG, GAS–POW, HSG–POW ("Công ty liên kết").

**FRT.** Trong BCTC FPT Q3/2020 và Q4/2020, dòng FRT nằm dưới tiêu đề "Thông tin chi tiết về các công ty **liên kết** sở hữu trực tiếp…", bảng "Tên công ty liên kết", 46,53%. Câu "2 công ty liên kết trực tiếp: Công ty CP Bán lẻ Kỹ thuật số FPT" cũng nói vậy. Đã bỏ cạnh `subsidiary_of`. Cạnh `associate_of` 46,53% vẫn phủ cả giai đoạn này.

**Còn tồn tại:** 214 trường hợp một cặp vừa là "con" vừa là "liên kết" trong cùng khoảng thời gian (`sub_assoc_overlap_check.csv`; nhiều nhất ở MSN 86, GAS 23, GMD 19). Có lẽ cùng một lỗi tiêu đề bảng như FRT. Tôi **không sửa từng dòng**. Khi đổi sang schema của Nam, cả hai đều thành `own`. Nếu cùng một kỳ có cả hai, giữ dòng hợp luật % (≥ 50% là con).

## 2. Đổi sang schema của Nam (`code/map_to_nam.py` → `bctc_edge_events.parquet`, `map_report.json`)

Cột giống hệt `edge_events.parquet` của Nam: `id, batch, a, b, type, sign, status, mech, ev, valid_from, src, in_u, ka, kb, x, y`.
- `subsidiary_of`, `associate_of`, `invests_in` ≥ 5% → `own`. Ví dụ `mech` = "công ty con 73.66%", "công ty liên kết 18.82%", "đầu tư dài hạn 7.39%". Chiều: `a` = chủ sở hữu.
- "X là công ty mẹ" (bảng bên liên quan) → `own`, `src = bctc_rpt`.
- `related_party_txn` → `other` ("bên liên quan BCTC: <nhãn quan hệ>"). Bảng chỉ có nhãn quan hệ, không có số tiền, nên **không** xếp là `trade`.
- Bỏ: `invests_in` không có % (198 cạnh), `invests_in` < 5% (47 cạnh, ví dụ VCB–MBB 4,3%), mọi cạnh không pit_safe. Không đưa cạnh tương quan giá / beta / đồng nhắc trên tin vào đây.
- Tên ngoài 48 mã được chuẩn hoá bằng `agree.key` của Nam.
- **Mỗi kỳ BCTC có tên đó là một dòng `existing`.** `valid_from` = ngày công bố kỳ đó, `ev` = "file p.trang". Lý do: `active()` của Nam bỏ cạnh có bằng chứng mới nhất cũ hơn 24 tháng. Nếu chỉ có một dòng ở ngày bắt đầu, mọi cạnh BCTC dài sẽ tự tắt sau 2 năm.
- **`ended`** chỉ đặt ở cuối hợp các khoảng của (x, y, type). Đổi %, hay chuyển "con" → "đầu tư" → "liên kết" (VIC–VRE 2024), thì **không** đóng cạnh. `ev` của dòng này là "file (vắng tên)".
- Kết quả: 17.129 dòng (`own`/bctc_notes 14.565, `own`/bctc_rpt 41, `other`/bctc_rpt 2.523). Có 257 dòng mã–mã (gồm 3 dòng `ended` MSN–TCB mà bước gộp bỏ, xem mục 4) thuộc 9 cặp: DCM–DPM, DCM–GAS, DCM–POW, DPM–GAS, FPT–FRT, MSN–TCB, VHM–VIC, VHM–VRE, VIC–VRE.

## 3. Đồng thuận với cạnh `own` của Nam (`code/agree_own.py` → `agreement_own.json`, `agreement_unlisted_matches.csv`)

Hai cách trích độc lập: tôi đọc bảng thuyết minh BCTC bằng code, không dùng LLM; Nam dùng LLM đọc tin và BCTN.

**Mã–mã** (tính mọi thời điểm):
- Nam có 7 cặp: FPT–FRT, HDB–VJC, LPB–STB, MBB–VCB, MSN–TCB, VHM–VIC, VIC–VRE.
- Tôi (≥ 5%) có 4 cặp. **Cả 4 đều có trong của Nam.** Tôi thấy 4/7 = **0,571** cặp của Nam.
- Không cắt 5%: thêm MBB–VCB (VCB nắm 4,3% MBB), được 5/7 = **0,714**.
- HDB–VJC và LPB–STB tôi không có. Hai cặp này không nằm trong bảng công ty con / liên kết / đầu tư của BCTC.
- *Sửa lại đề xuất:* câu "cả 5 cặp của tôi đều có trong 7 cặp của Nam" chỉ đúng khi **không** cắt 5%.

**Mã–công ty ngoài sàn.** Khớp tên trong cùng một mã:
1. **exact:** `agree.key` + bỏ dấu + bỏ từ pháp lý. Cũng tính là exact khi trùng sau khi bỏ dấu cách, hoặc khi hai tên có cùng tập từ. Có so cả tên ngắn trong ngoặc kép, ví dụ ("Công ty Sài Đồng").
2. **brand:** tên của Nam chỉ còn 1 từ dài ≥ 5 ký tự, và từ đó có trong tên của tôi.
3. **fuzzy:** difflib ratio ≥ 0,90, cả hai tên dài ≥ 12 ký tự.

Bản đầu dùng luật "tập từ chứa nhau" và ratio 0,85. Nó sinh 7 cặp sai (nhân thọ / phi nhân thọ Techcom, BIC / BIDC, Petrolimex Lào / Lào Cai…), nên đã bỏ.

| | Số |
|---|---:|
| Cặp mã–ngoài sàn của Nam | 127 |
| trong đó: ngoài sàn là **chủ** của mã hoặc là **người**, gắn tay theo vai trò (đọc tên + `mech` của Nam), **không** theo kết quả khớp: PVN của DCM/DPM/POW/GAS, SCIC, Viettel, Sovico, SADO, Phạm Nhật Vượng… | 22 |
| trong đó: kiểu công ty con / liên kết | 105 |
| kiểu con/liên kết: tôi tìm thấy và khớp đúng | **91 / 105 = 0,867** |
| kiểu chủ/người: tôi tìm thấy và khớp đúng (chỉ PVN của DCM, DPM ×2 tên, POW, qua dòng "công ty mẹ" của bảng bên liên quan; GAS–PVN thì bỏ lỡ) | 4 / 22 |
| khớp không exact, tôi chấm tay đúng | 3/5. Sai: TCB–"Tập đoàn Masan" khớp nhầm Vonfram Masan; TCB nhân thọ khớp nhầm phi nhân thọ |

Thêm: Kho Ngoại quan Vân Phong (PLX) có trong dữ liệu của tôi dưới tên OCR viết tắt "kho XD N Quan Văn Phong", nhưng bộ khớp bỏ lỡ.
Nhìn ngược lại: tôi có 1.840 thực thể mã–ngoài sàn, Nam có 127. Vì vậy "tỷ lệ cặp của tôi có trong của Nam" chỉ cho biết độ phủ, **không phải** độ chính xác.

## 4. Gộp + đóng băng (`code/merge_freeze.py`)

- Đầu ra: `KG_copy/data/frozen_merged_2026-12-02/edge_events.parquet`, cùng `SHA256.txt` (băm `fb52ff51…ef96f`; ghi kèm băm của bản Nam và của file dòng BCTC) và `graph_report_merged.json`.
- Bản đóng băng của Nam (`frozen_2026-12-02`) **giữ nguyên** (băm `effe765e…94c4`). Không gọi `build_graph.__main__`, vì nó ghi đè file.
- Kiểm trước khi gộp: chạy phần báo cáo của `build_graph` trên riêng dữ liệu Nam, ra **đúng** `graph_report.json` của Nam ở cả 5 mốc.
- **Luật ưu tiên** (thêm sau khi thấy lỗi): bỏ dòng `ended` của tôi nếu Nam đã có bằng chứng cho cùng (x, y, type) với ngày ≤ ngày `ended` đó. Luật chỉ nhìn quá khứ. Có 29 dòng bị bỏ.
  - `ended` của tôi đến từ việc **vắng tên** trong BCTC, nên dễ sai do OCR. Không có luật này, OCR sót TCB trong BCTC MSN (Q3/2020, Q3/2023, Q1/2026) làm đóng nhầm cạnh `own` MSN–TCB của Nam 3 lần, và đóng nhầm 10 cạnh mã–ngoài sàn của Nam.
  - Sau luật này, kiểm 335 mốc chủ nhật hằng tuần từ 30/06/2020 đến 02/12/2026: **không cạnh (x, y, loại) nào của Nam bị mất**.
- Kiểm PIT của Nam (`edges48(e[e.valid_from <= t], t) == edges48(e, t)`) đạt ở mọi mốc.

| Ngày | Nam: cặp (có cầu nối / không) | Gộp: cặp (có / không) | Cặp mới |
|---|---|---|---|
| 30/06/2021 | 43 / 43 | 43 / 43 | – |
| 30/06/2022 | 88 / 88 | 88 / 88 | – |
| 30/06/2023 | 101 / 101 | 101 / 101 | – |
| 30/06/2024 | 94 / 93 | 96 / 95 | DCM–GAS, DCM–POW (`other`: "Công ty con của Tập đoàn" PVN, BCTC DCM) |
| 30/06/2025 | 106 / 104 | 108 / 106 | DCM–GAS, DCM–POW |

Cặp cũ được thêm loại cạnh mới:
- `other` cho FPT–FRT, VHM–VIC, VHM–VRE, DCM–DPM, DPM–GAS (bên liên quan);
- `own` cho VIC–VRE ở 30/06/2021 (Nam chưa có bằng chứng `own` còn hiệu lực ở ngày đó).

**Không có cầu nối mới** theo luật của Nam (cầu nối chỉ qua `own`/`co`). Các công ty con mà VIC và VHM cùng nắm chỉ nối lại cặp VIC–VHM, vốn đã có cạnh trực tiếp.

Sau khi lọc, đồ thị BCTC riêng (`edges_clean.parquet`, mọi loại cạnh BCTC kể cả bên liên quan) còn 18 cặp mã có chung một thực thể. **Chưa ai soát tay các cặp này**:
BVH–VHM, BVH–VIC (Hòn Tằm Biển Nha Trang), CII–KBC (CTCP Đầu tư Sài Gòn), DCM–DPM, DCM–POW, DPM–POW (PVN và công ty của PVN), DPM–PVD (PVD Training, PVD Logging), DPM–SAB (CTCP PVI), FPT–FRT (8), ITA–KBC (KCN Sài Gòn Nhơn Hội), LPB–POW (Điện Việt Lào), MSN–TCB (MHT, Phúc Long, MTC), MSN–VIC (CrownX), MSN–VRE (Vincommerce), TCB–VIC (One Mount), VHM–VIC (90), VHM–VRE (22), VIC–VRE (33).

## 5. Bảng đường đi 48 × 48 (`code/pair_paths.py`)

- File: `pair_paths_<ngày>.parquet/.csv` (mỗi cặp một dòng) và `pair_paths_long_<ngày>.parquet` (mỗi đường một dòng). Ngày "mới nhất" = **02/12/2026** (ngày đóng băng). Ngày thứ hai: 30/06/2023.
- Cạnh trực tiếp: dùng đúng `active()` của Nam. Ghi loại cạnh, số bằng chứng trong 24 tháng, nguồn, ngày bắt đầu chuỗi hiện tại, và bằng chứng mới nhất.
- Đường 2 bước A–X–B: X là thực thể ngoài 48 mã, **cả hai bước phải còn hiệu lực ở t** (mỗi bước qua `active()`). "Từ ngày" của đường = ngày muộn hơn trong hai ngày bắt đầu, tức là phần giao.
  - Bỏ bước loại `input` (hàng hoá, ví dụ dầu).
  - X nối với > 6 mã thì bị gắn cờ hub. Ở cả hai ngày không có X nào như vậy (bậc lớn nhất là 3–4).
- 02/12/2026: 117 cặp, 93 đường 2 bước. Cặp duy nhất **chỉ** có đường 2 bước là MBB–VNM qua SCIC: Nam ghi SCIC nắm 9,83% MBB (BCTN); BCTC VNM ghi SCIC là "Cổ đông".
- 30/06/2023: 101 cặp, 74 đường 2 bước.
- Tóm tắt VIC: `VIC_duong_di.md`.
  - 02/12/2026: VIC nối 13 mã. VHM có 5 loại cạnh, 38 bằng chứng, 55 đường 2 bước qua công ty con chung. VRE có `own` (liên kết 18,82%), `deal`, `other`, 15 bằng chứng, 14 đường 2 bước qua Vinpearl, VinFast, Vinschool… Các mã còn lại là ngân hàng (`credit`) và hợp tác (`coop`).
  - 30/06/2023: VIC nối 11 mã (có MSN `co`/`deal`, PLX `coop`).

## 6. Gắn tin qua tên công ty con (`code/alias_links.py` → `article_entity_alias.parquet`, `alias_table.csv`, `alias_report.json`)

- **Nguồn bí danh:** chỉ cạnh `subsidiary_of`/`associate_of` (thuyết minh BCTC, pit_safe, mẹ thuộc 48 mã). Không dùng bảng bên liên quan.
- **Bí danh** là "từ thương hiệu": chữ hoa giữa từ (VinFast, CrownX), hoặc Vin…/Win…. So khớp không phân biệt hoa thường, có ranh giới từ.
- **Lọc bỏ:**
  - từ chung (GmbH, Mekong, Windows…) và PetroVietnam (thương hiệu của PVN, không riêng PVD);
  - tên đã có trong bảng của Nam (Vinhomes, Vingroup, Long Châu…) hoặc chứa tên đó;
  - tên chứa mã chứng khoán;
  - tên thuộc > 1 mã **trong cùng khoảng thời gian** (Vincom: VIC + VRE);
  - tên xuất hiện trong > 1.000 bài. Ngưỡng đầu 300 làm rơi VinFast (567 bài) nên đã nâng.
- **Thời hạn:** mỗi bí danh chỉ dùng cho bài có `effective_trade_date` trong [ngày công bố BCTC đầu tiên có tên, ngày tên hết khỏi BCTC).
- 73 bí danh ứng viên, giữ 38: VIC 27, MSN 8, SBT 2, HAG 1.
- Trúng 1.676 cặp bài–mã trong hạn; 1.376 cặp đã có trong `article_entity` của Nam. **Mới: 300 liên kết** (298 bài; 120 bài useful): VIC 277, MSN 17, SBT 6. Nhiều nhất: vinfast 143, vinpearl 48, vinwonders 41, vinmec 25, wincommerce 11.
- **Độ phủ mã-phiên.**
  - Cách tính: lịch phiên lấy từ OHLCV, 1.695 phiên, 81.360 mã-phiên. Một bài ở phiên i được tính cho các phiên i..i+4, giống `news5` của Nam. Chỉ tính bài useful.
  - Gắn cũ (`is_assigned`): 0,5963.
  - Gắn mới của Nam: **0,8246**.
  - Gắn mới của Nam + bí danh: **0,8248** (+0,0002).
  - Tính mọi bài, không lọc useful: 0,952 → 0,952.
  - Lý do tăng ít: bí danh rơi gần hết vào VIC/MSN, mà hai mã này gần như phiên nào cũng đã có tin.
- **Độ chính xác** (30 liên kết mới, rút ngẫu nhiên seed 20261202). **Agent (Claude) tự đọc và chấm, không phải người.** File: `alias_sample30_verdicts.csv`.
  - Bí danh trỏ đúng công ty con / thương hiệu của mã: **29/30**. Ca sai là bài lừa đảo mạo danh "quỹ tiết kiệm nội bộ VinFast".
  - Bài nói **thực chất** về công ty đó: **6/30**. Ví dụ: HPG tiếp cận VinFast, MWG + V-Green, kế hoạch của WinCommerce, AgriS.
  - 24/30 bài còn lại chỉ nhắc tên làm tiện ích trong quảng cáo Vinhomes, giải thưởng ô tô VinFast của ngân hàng, hoặc địa điểm sự kiện.
- `article_entity_alias.parquet` = toàn bộ `article_entity` của Nam (`via_alias` rỗng) + 300 dòng mới (`via_alias` = bí danh). Ở dòng mới, `by_llm = by_text = is_assigned = False`.

## 7. Tái lập nền của Nam trên CPU (không chạy biến thể mới)

Chạy `KG_copy/run_kg.py` với `FINSTAR_PARQUET` = `New_method_training/26_10_2026_Data_method/base/ready_to_train_v4_4.parquet` (sha khớp `d1d3f1…`), token `ob_lag1` (sha khớp `d0c512…`), `CUDA_VISIBLE_DEVICES=""`, LightGBM 4.7.0. Kết quả ghi vào `KG_copy/results/` (`mhk.csv`, `mhk_paired.csv`, `preds/`, log).

| Biến thể | F2023 | F2024 | Fval | TB | Mục tiêu (báo cáo Nam) |
|---|---|---|---|---|---|
| `none` | 0,57127 | 0,53202 | 0,57721 | 0,5602 | MHc 0,5713 / 0,5320 / 0,5772. **Khớp**; điểm dự báo trùng từng dòng với `XMH_<fold>` của Nam (lệch lớn nhất 0,0) |
| MHK `real` (đồ thị đóng băng **của Nam**, tone của Nam) | 0,57152 | 0,52644 | 0,57551 | 0,5578 | 0,5715 / 0,5264 / 0,5755 (TB 0,5578). **Khớp** đến mọi chữ số với `b4_summary.csv` của Nam (0,5715165127764167 / 0,5264353999221341 / 0,5755149436840998); KTC ghép cặp với MHc cũng trùng (F2023 [−0,0043; 0,0049], F2024 [−0,0119; 0,0005], Fval [−0,0077; 0,0040]) |

MHK dùng `tone_gemini.parquet` do điều phối viên chép từ minipc `~/FPT_Capstone/Bao_cao/Gui_Bang/tone_gemini.parquet` vào `merged/tone/` (sha256 `4c859dd2…7c7f`, đã kiểm lại). Độ phủ TB cột kg = 0,485, bằng đúng log của Nam. Vậy khung chạy trên PC1 cho đúng số của Nam ở cả nền lẫn MHK; sau này có thể so biến thể đồ thị gộp với hai số này.

Không chạy biến thể nào với đồ thị gộp hay với liên kết bí danh. Thí nghiệm đó sẽ được đăng ký trước riêng.

## 8. Những chỗ sửa trong bản chép code của Nam (`KG_copy/`, đánh dấu `[PC1 copy fix]`)

| File | Sửa |
|---|---|
| `build_article_entity.py` | `SRC` → bản tin trên PC1 `news_daily_pc1/News/v2/data_v2_4/full_canonical_news_v2_4.parquet` (md5 trùng bản `Data_Folder` trên minipc); `OUT` → `KG_copy/data`; bảng tên → `KG_copy/config/company_aliases.json` (chép từ minipc `Data_Folder/Data_BCTN_ESG/config`; bản trên PC1 trong `Final_Capstone` có md5 khác) |
| `kg_features.py` | `XS` → đường dẫn tuyệt đối `New_method_training/Seperate_task/laptop_head1_xs` trên PC1; tone đọc từ `merged/tone/tone_gemini.parquet` (bản chép của minipc `Bao_cao/Gui_Bang/tone_gemini.parquet`, sha `4c859dd2…`). Nếu thiếu tone thì neg5/pos5 = NaN, và `block()` chặn mọi biến thể khác `none` |
| `run_kg.py` | `OUT` → `KG_copy/results` (bản gốc ghi vào `Seperate_task/results` của cây đang chạy thật); `XMH_<fold>.parquet` (F2023/F2024/Fval, không lấy Ftest) chép từ minipc |

Đã chép từ minipc, chỉ đọc: toàn bộ `*.py`/`*.md` của `KG/`, `data/frozen_2026-12-02/`, `data/article_entity.parquet`, `data/edge_events.parquet`, `data/graph_report.json`, `data/report_registry_raw.txt`, `data/rel/`, `b0_report.json`, `b4_summary.csv`, `run_kg.log`. Băm của `edge_events` và `article_entity` khớp `SHA256.txt` của Nam.
Đặt `PYTHONDONTWRITEBYTECODE=1`, để không ghi `__pycache__` vào thư mục đang chạy thật.

## 9. Hạn chế

- Đồ thị BCTC vẫn bị giới hạn bởi OCR: bộ đọc chỉ phủ khoảng 55% số công ty con được khai, còn 214 chỗ con/liên kết chồng nhau, và tên viết khác nhau tạo nút trùng.
- `ended` suy từ việc vắng tên dễ sai. Luật ưu tiên ở mục 4 chỉ bảo vệ cạnh mà Nam đã có. Cạnh chỉ BCTC có thì vẫn có thể bị đóng nhầm (ví dụ MSN–TCB trong bản `bctc_edge_events.parquet` riêng).
- Luật ưu tiên ở mục 4 có giá: nếu một công ty thật sự thoái vốn mà Nam đã có bằng chứng cũ hơn, dòng `ended` của tôi bị bỏ. Khi đó cạnh vẫn được tính là còn hiệu lực đến 24 tháng sau bằng chứng mới nhất. Đó là cái giá để không đóng nhầm cạnh của Nam.
- Gắn tay ở mục 3 (22 cặp "chủ/người") và chấm ở mục 6 là của agent, chưa có người soát.
- Các bảng mục 5 có cột ngày bắt đầu chuỗi. Không được đưa thẳng vào đặc trưng mô hình nếu chưa kiểm PIT lại.
