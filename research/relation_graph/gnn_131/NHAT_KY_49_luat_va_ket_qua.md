# Trích NHAT_KY_LAPTOP.md §49, §49a, §49b (nguyên văn, laptop, 02/12/2026)

## 49. Mở rộng mã + đồ thị quan hệ → GNN, LUẬT CHỐT TRƯỚC (02/12/2026 tối, ghi trước khi dựng đồ thị mở rộng và trước khi nhìn nhãn/kết quả)
- **Vì sao:** hội đồng góp ý khai thác quan hệ giữa các mã. §47k (MHK, cột hàng xóm trên 48 mã) không đạt; một lý do có thể là 48 mã quá ít nút. Câu hỏi duy nhất: **cùng tập mã, cùng dữ liệu giá, thêm đồ thị quan hệ thì dự báo có tốt hơn không?** Phụ lục / mục riêng; đồ án chính giữ 48 mã. Người dùng chốt (GOAL.md 02/12): fold cũ là luật chính, chấp nhận đồ thị thưa trước 2025 (point-in-time).
- **Fold:** F2023, F2024, Fval của `bakeoff.fold_split` (không đổi). **Không đọc test** (08/07/2025 → 16/09/2026). Phần mô tả 07/2025–09/2026: chưa làm, chờ người dùng.
- **Tập mã U:** 48 mã + mã ngoài của §40 (dòng `liquid` & `head1_mask` = 1 trong `ext_hose/ext_tokens.parquet`, 83 mã HOSE, cờ thanh khoản tính theo từng ngày). Nút của ngày t = các mã có dòng hợp lệ ngày t. Nhãn: như §40 (`run_mhx.ext_frame`, so với trung vị 48 mã). **Chấm trên mọi dòng của U** trong giai đoạn chấm (khác §15/§40); báo riêng nhóm 48 mã và nhóm mã ngoài (mô tả).
- **Đặc trưng (mọi model dùng chung):** chỉ giá + theo ngày: `tech.*`, `trade.*`, `macro.*`, `cal.*`, `sector` (mã ngoài theo ICB như §40). Không tab, media, tin, BCTC (người dùng chốt 02/12).
- **Đồ thị G (dựng và đóng băng sha256 trước khi đọc nhãn):** hợp của (i) bản trích FinSTAR-KG đóng băng `KG/data/frozen_2026-12-02/edge_events.parquet`, nút ngoài 48 mã được gán sang mã niêm yết nếu tên chuẩn hoá (`vckg_merge.norm` + bảng tên viết tắt) khớp duy nhất một mã trong danh sách Vietcap; (ii) cạnh VCKG gán mã toàn sàn như `KG/vckg_coverage.py` (ngày = ngày bài từ URL). Cạnh tại t = `build_graph.edges48` với tập mã U: bằng chứng ≤ t, ≤ 24 tháng, cầu nối own/co qua thực thể ngoài U nối ≤ 6 mã (trọng số 0,5). Vô hướng, gộp mọi kiểu.
- **Model (cùng fold, cùng U, cùng cột):**
  - `LGB_P`: LightGBM nhiều kỳ hạn như MHX (`run_mhx.fit_score`, 5 seed, purge theo h, điểm = TB hạng trong ngày của 5 kỳ hạn).
  - `LGB_NB[g]`: `LGB_P` + cột hàng xóm trên đồ thị g (TB có trọng số qua hàng xóm có mặt ngày t: ret1, ret5, ret20 trừ TB U cùng ngày, `tech.fnet5`, `tech.volratio`, gap5 = ret5 − hàng xóm ret5); không hàng xóm = NaN. Cấm bậc, độ trung tâm, mã hàng xóm.
  - `GNN[g]`: tự viết bằng torch (không thêm thư viện, người dùng chốt): MLP 2 lớp (64, dropout 0,2) → một lớp GAT 2 đầu trên đồ thị g của ngày t, có tự-nối → nối [MLP, GAT] → 15 logit (5 kỳ hạn × 3 lớp). Mỗi ngày là một đồ thị. CE cân lớp theo từng kỳ hạn, nhãn −9 bị che. Adam 1e-3, wd 1e-5, ≤ 60 epoch, dừng sớm theo CE trên inner (kiên nhẫn 8), purge 5 phiên cho mọi kỳ hạn, 3 seed TB xác suất. Cột chuẩn hoá theo thống kê dòng fit, NaN → 0. Điểm như `LGB_P`.
  - `GNN[none]`: cùng mạng, đồ thị chỉ có tự-nối (tách phần "kiến trúc" khỏi phần "quan hệ").
- **Đồ thị đối chứng (cùng cột):** C1 = xáo cạnh giữ bậc (`kg_features.rewire` trên cặp trong U), 3 seed; C2 = cùng ngành; C3 = tương quan 60 phiên đến t, lấy đúng số cặp của G tại t.
- **Luật chính (họ GNN):** đạt nếu `GNN[G]` − `GNN[none]` có AUC TB 3 fold ≥ +0,005, dương ≥ 2/3 fold, VÀ AUC TB `GNN[G]` cao hơn cả C1 (TB 3 seed), C2, C3. **Luật phụ (họ LightGBM), xét độc lập:** như trên với `LGB_NB[G]` − `LGB_P` và `LGB_NB[C1/C2/C3]`. AUC = UP vs DOWN trên nhãn 5 phiên (`run_xs.auc_s`); KTC ghép cặp bootstrap khối (`run_xs.paired_boot`).
- **Mô tả (không vào luật):** tỷ lệ dòng có ≥ 1 hàng xóm theo fold; AUC trên dòng có / không hàng xóm; nhóm 48 / ngoài; `GNN[none]` so `LGB_P`.
- **Kỳ vọng:** −0,003 đến +0,005; đồ thị thưa trước 2025 (VCKG ~55–59 cặp toàn sàn ở mốc 2023/2024). Không đạt thì ghi không đạt, không thử thêm cấu hình / cột rồi chọn. Kiểm ngoài mẫu thật: phiên live sau khi đóng băng.

### 49a. Đồ thị U đóng băng + dữ liệu dựng xong (02/12/2026, trước khi train; chưa đọc kết quả nào)
- `KG/ext_graph.py` → `KG/data/ext_graph/edge_events_U.parquet` sha256 307ce18ddf073b5e…; U = 131 mã (48 + 83). 18 tên ngoài 48 mã trong bản trích của mình gán được sang mã niêm yết; 12.840 bằng chứng VCKG có ngày. Cặp mã tại mốc 30/06: 56 (2021), 98, 109, 112 (2024), 153 (2025); số mã ngoài có cạnh: 12, 12, 8, 15, 26.
- `laptop_head1_xs/run_gnn_ext.py prep` → `results/laptop/head1_xs/gnn_ext/prep.pkl` (87.896 dòng: 64.722 của 48 mã, 23.174 mã ngoài; 1.374 phiên). Dòng 48 mã của mỗi fold khớp `fold_split` (assert). `run_mhx.ext_frame` tách phần lưới lợi suất thành `run_mhx.ext_grid` (dùng chung), không đổi kết quả.
- **Tỷ lệ dòng chấm có ≥ 1 hàng xóm trên G:** F2023 0,673 / F2024 0,768 / Fval 0,798; nhóm 48 mã 0,861 / 0,938 / 0,970; **nhóm mã ngoài 0,176 / 0,263 / 0,378** (đồ thị thưa ở mã ngoài, đúng như đã ghi trước). C1 0,75–0,81; C2 1,0; C3 0,60–0,63.
- Chỗ cụ thể hoá (không đổi luật): GAT không dùng trọng số cạnh (cầu nối 0,5 chỉ dùng cho cột hàng xóm của LightGBM); C3 lấy k = số cặp của G mà cả hai đầu có mặt ngày t, chọn trong các mã có mặt.

### 49b. KẾT QUẢ: cả hai luật KHÔNG ĐẠT (02/12/2026 ~20:15, mở một lần khi đủ 14 model × 3 fold; không thử thêm cấu hình)
`run_gnn_ext.py` → `results/laptop/head1_xs/gnn_ext/{auc.csv, paired.csv, desc.csv, report.log, lgb.log, gnn.log}`, preds `gnn_ext/preds/`. Chấm trên mọi dòng của U (48 + 83 mã). Thời gian: GNN ~10 s/fold (GPU), LightGBM ~1 phút/fold.

| Model | F2023 | F2024 | Fval | TB |
|---|---|---|---|---|
| LGB_P (chỉ giá) | 0,5584 | 0,5443 | 0,5721 | 0,5583 |
| LGB_NB[G] | 0,5587 | 0,5419 | 0,5718 | 0,5575 |
| LGB_NB C1 (TB 3 seed) / C2 / C3 | | | | 0,5585 / 0,5577 / 0,5600 |
| GNN[none] | 0,5538 | 0,5476 | 0,5698 | 0,5571 |
| **GNN[G]** | 0,5511 | 0,5349 | 0,5576 | **0,5479** |
| GNN C1 (TB 3 seed) / C2 / C3 | | | | 0,5512 / 0,5472 / 0,5518 |

- **Luật chính (GNN):** GNN[G] − GNN[none] = −0,0026 [−0,008; +0,003] / **−0,0127 [−0,021; −0,005]** / **−0,0122 [−0,025; −0,001]**, TB **−0,0092**, dương 0/3 fold; thấp hơn C1 và C3, chỉ hơn C2. **KHÔNG ĐẠT** (hai fold có KTC âm hẳn: thêm đồ thị làm GNN kém đi).
- **Luật phụ (LightGBM):** LGB_NB[G] − LGB_P = +0,0003 / −0,0023 / −0,0002, TB **−0,0008**, dương 1/3; không hơn C1, C2, C3. **KHÔNG ĐẠT** (cùng kết quả với §47k trên 48 mã).
- **Mô tả:** (1) mọi đồ thị (cả đồ thị giả C1–C3) đều làm GNN kém hơn GNN[none]; đồ thị thật ngang đồ thị giả → lan truyền qua cạnh chỉ thêm nhiễu, quan hệ thật không mang tín hiệu riêng. (2) Trên dòng **có** hàng xóm, GNN[G] − GNN[none] vẫn âm (−0,0018 / −0,0098 / −0,0124): độ thưa không giải thích được kết quả. (3) GNN[none] ≈ LGB_P (−0,0047 / +0,0034 / −0,0022, KTC rộng chứa 0): mạng tự viết không thua kém về kiến trúc. (4) Nhóm mã ngoài và nhóm 48 cùng chiều.
- Nằm trong / dưới kỳ vọng ghi trước (−0,003..+0,005; GNN thấp hơn). **Quyết định:** dừng hướng đồ thị → dự báo trên fold cũ. Phần mô tả 07/2025–09/2026 vẫn chờ người dùng.
