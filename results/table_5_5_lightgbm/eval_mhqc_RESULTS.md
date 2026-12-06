# MHQc + dữ liệu mới (ext_*): luật chốt trước (26/10/2026, ghi trước khi chạy)

- **Model:** MHQc, model head 1 tốt nhất trong khoảng 30 hướng laptop đã thử (NHAT_KY_LAPTOP §34b).
  - 5 LightGBM, mỗi model một kỳ hạn h = 1..5, nhãn đã sửa; train lại đầu mỗi quý; 5 seed; không cột ticker; `ob_lag1`.
  - Điểm = TB hạng trong ngày của (p_up − p_down) qua 5 kỳ hạn.
  - Code laptop dùng nguyên (`run_rolling.rolling`, `run_mh_ext.labels`, `run_xs.PARAMS`).
- **Biến thể:**
  - `MHQc`: chạy lại trên PC1 để kiểm tái lập so với laptop 0,564 / 0,545 / 0,575, lệch ≤ 0,005 coi là tái lập.
  - `MHQc_ext`: cộng thêm đủ 15 cột `ext_*`.
- **Luật §10:** `MHQc_ext` thắng nếu AUC UP/DOWN trung bình 3 fold (F2023, F2024, Fval) tăng **≥ +0,005** và tốt hơn ở **≥ 2/3 fold**. Kèm KTC 95% chênh AUC ghép cặp (bootstrap khối 5 phiên, 1.000 lần). Không đạt = hoà. Không đọc test.
- **Kỳ vọng ghi trước:** hoà, hoặc tăng nhẹ ở F2024 / Fval.
  - Nhóm sổ lệnh + khối ngoại cũ chỉ thêm khoảng +0,003 đến +0,007.
  - Tự doanh chỉ có từ 11/2022, nên ở F2023 gần như không có dữ liệu train.
  - Cột sự kiện chỉ số chỉ khác 0 ở khoảng 1,5% dòng.
- **Mốc so sánh:** quyết định §10 chỉ dựa trên so **ghép cặp** với `MHQc` chạy lại trên PC1, dù số đó khớp laptop hay không. So với laptop chỉ là kiểm tái lập. Lệch > 0,005 được ghi là khác nền tảng / phiên bản LightGBM, không chặn quyết định.
- **Nếu không đạt:** không thử tổ hợp con để "tìm cho ra" cột thắng (tránh chọn sau khi nhìn kết quả). Chỉ báo độ quan trọng của cột để mô tả.

## Kết quả (26/10/2026, PC1, 16:18, khoảng 25 phút): KHÔNG ĐẠT, kém hơn ở cả 3 fold

| AUC UP/DOWN | F2023 | F2024 | Fval | TB |
|---|---|---|---|---|
| MHQc (chạy lại trên PC1) | 0,5642 | 0,5446 | 0,5749 | 0,5612 |
| MHQc laptop (§34b) | 0,564 | 0,545 | 0,575 | 0,561 |
| **MHQc_ext** | 0,5464 | 0,5380 | 0,5736 | 0,5527 |

Chênh ghép cặp `MHQc_ext − MHQc` (KTC 95%, khối 5 phiên):
- F2023 **−0,0178 [−0,029; −0,009]**, kém thật;
- F2024 −0,0066 [−0,013; +0,000];
- Fval −0,0013 [−0,010; +0,008].

TB −0,0085, tốt hơn 0/3 fold → **không đạt luật §10**. Tái lập MHQc trên PC1: lệch ≤ 0,0005 so với laptop.

**Mô tả (không chọn model):**
- LightGBM h = 5, seed 0, fold tĩnh: chỉ 30–40 cây trước khi dừng sớm.
- Cột `ext_*` chiếm khoảng 5,5% gain. Đứng đầu là `ext_room_days`, `ext_obc5`, `ext_pt_share_5d`.
- Tự doanh:
  - F2023: phần fit 0% có số, phần chấm 100% có số → model không học được gì về cột này, nhưng gặp giá trị lạ khi chấm;
  - Fval: phần fit 37% có số.
- **Đọc:** cột mới thêm nhiễu (ít cây, dữ liệu ít) nhiều hơn thông tin. Đúng kỳ vọng ghi trước: nhóm dòng lệnh / dòng tiền đã có trong `obi5` / `szr5` / `fnet5`, phần mới quá yếu ở kỳ hạn 5 phiên cho 48 mã lớn. Theo luật chốt trước, không thử tổ hợp cột con.
- MHQc vẫn là model head 1. Dữ liệu mới vẫn dùng được làm **dữ kiện cho head 2** (giải thích: "tự doanh bán ròng 5 phiên", "sắp vào VN30"…), không cần thêm điểm dự báo.

Files: `auc.csv`, `paired.csv`, `preds/{MHQc,MHQc_ext}_{F2023,F2024,Fval}.parquet`, `run.log`.

# MHQc_live: MHQc bỏ 14 cột không dựng được cho phiên mới — LUẬT CHỐT TRƯỚC (26/10/2026, ghi trước khi chạy)

- **Vì sao:** cần dựng đặc trưng cho phiên sau 16/09 để chạy live benchmark (T-027). Dò 26/10 cho thấy:
  - `tab_1..tab_5` lấy từ snapshot tin đã đóng băng, không có script dựng;
  - `macro.mt_us10y_diff5` không có nguồn us10y nào;
  - `tab_0` và 7 cột `macro.mt_*` còn lại dựa trên `public.stock_prices_vnstock` / `public.macro_indicators`, hai bảng này dừng ở 23/09/2026.
  
  Lúc train, 14 cột này luôn có số (mask = 1). Nếu để NaN hay dùng số xấp xỉ thì model gặp giá trị chưa từng thấy, và không đo được sai lệch. Phần lớn chúng có bản gần trùng trong các cột còn lại:
  - `tab_0` ≈ `trade.close_vs_ref`;
  - `mt_brent_*` ≈ `macro.brent_*`;
  - `mt_vcb_ret5` (USDVND) ≈ `macro.usd_ret5`;
  - `mt_mkt_*` ≈ `macro.vni_*`.
  
  Gain trong MHQc_final: `mt_*` 12,9%, `tab_0` 2,2%, `tab_1..5` 1,4%.
- **Biến thể `MHQc_live`:** đúng MHQc (cùng code, nhãn, quý, seed, tham số), bỏ `tab_0..tab_5` và 8 cột `macro.mt_*`, còn 65 cột. Mọi cột này dựng lại được từ `finstar.*` trên DB minipc.
- **Luật (không kém hơn, không phải thắng):** ghép cặp với `MHQc` đã có trong `preds/` (cùng dòng chấm).
  - **Đạt** nếu AUC TB 3 fold `MHQc_live − MHQc` **≥ −0,005**. Ngưỡng này bằng độ lớn của luật §10.
  - Đạt → `train_final.py` trên 65 cột, sha mới ghi vào PROTOCOL §8, thay `MHQc_final` cho live benchmark. Kết quả test của MHQc (§38b) vẫn là kết quả báo cáo của model 79 cột. Ghi rõ live dùng bản 65 cột.
  - Không đạt → giữ `MHQc_final` 79 cột, dựng 14 cột bằng nguồn thay thế (ghi rõ nguồn), báo sai lệch như thực tế.
- Báo cả 3 fold và KTC. Không thử tổ hợp bỏ cột khác.

## Xác suất 3 lớp cho `team.json` (T-028 + T-027), LUẬT CHỐT TRƯỚC (26/10/2026, ghi trước khi thấy Fval của MHQc_live)

MHQc chỉ ra điểm hạng trong ngày, nhưng live benchmark cần `p_flat` / `p_down` / `p_up` và một nhãn.
- **Bộ hiệu chỉnh:** hồi quy logistic 3 lớp (sklearn, C = 1) của `label_direction` trên [s, s², (s − 0,5)·|s − 0,5|]. s là điểm ngoài mẫu (s ∈ [0, 1]).
- **Chấm:** fit trên điểm ngoài mẫu F2023 + F2024 của model được dùng, chấm trên Fval.
  - Log-loss, Brier và ECE (10 bin, lớp có xác suất cao nhất).
  - So với mốc "tỷ lệ lớp của dòng fit".
  - Báo tỷ lệ đoán đúng khi chỉ giữ 10% / 20% / 50% dòng có max p cao nhất.
- **Nhãn** = lớp có xác suất cao nhất. Chốt trước, không đổi sang luật khác sau khi xem số.
- **Bản dùng cho live:** fit lại trên điểm ngoài mẫu của cả 3 fold. Không dùng test.

## Kết quả MHQc_live (26/10/2026, PC1, xong 18:57): ĐẠT luật không kém hơn

| AUC UP/DOWN | F2023 | F2024 | Fval | TB |
|---|---|---|---|---|
| MHQc (79 cột) | 0,5642 | 0,5446 | 0,5749 | 0,5612 |
| **MHQc_live (65 cột)** | 0,5621 | 0,5444 | 0,5720 | 0,5595 |

Chênh ghép cặp `MHQc_live − MHQc`:
- F2023 −0,0020 [−0,009; +0,006];
- F2024 −0,0002 [−0,006; +0,005];
- Fval −0,0029 [−0,011; +0,004].

TB **−0,0017 ≥ −0,005 → ĐẠT**. Cả 3 KTC đều chứa 0. Thông tin của 14 cột bỏ đi đã nằm trong các cột còn lại, nên model hầu như không mất gì.

→ Train `models/MHQc_live` bằng `train_final.py` (`MHQC_LIVE=1`). Bản này thay `MHQc_final` cho live benchmark; sha ghi vào PROTOCOL §8. Số test §38b vẫn là của MHQc 79 cột.
