# 10. Đánh giá gói `FinSTAR_data_v2_2026-10-19` so với v1 (20/10 sáng)

**Câu hỏi của người dùng:** "Đây là bản datav2 đã được qua xử lý nhất định bạn đánh giá theo chuẩn 1 AI engineer xem data này có điểm gì tốt hơn so với bộ data cũ không".

**Cách làm:**
- Đọc `01_THAY_DOI_DU_LIEU.md`, `02_...` (mục 1, 5.1, 5.5) và `baseline/BASELINE_README.md`.
- Kiểm độc lập bằng `scratchpad/v2/audit_v2.py`: chỉ đọc, chỉ dùng train/val, không chạm nhãn test.

## 1. Gói nói gì và kiểm lại có đúng không

| Thay đổi theo gói | Kiểm lại |
|---|---|
| sha256 các file | Khớp cả 3 |
| Nhãn và mọi cột khác giữ nguyên | **Đúng:** 79.676 dòng, cùng `sample_id` và thứ tự, 118 cột chung giống hệt |
| Tabular 8 → 6 slot: bỏ `close`, `volume` | **Đúng:** 6 slot còn lại giống hệt slot 1, 3–7 của v1 |
| `close` = mức giá điều chỉnh ngược (rò cổ tức tương lai) | IC val −0,137; nửa năm train từ −0,159 đến +0,071. Không kiểm lại riêng bằng chứng nhảy bậc ngày GDKHQ, nhưng giá điều chỉnh ngược về bản chất có chứa hệ số của các sự kiện sau t |
| `volume` là mức, không rò | IC val +0,124 nhưng nửa năm train từ −0,147 đến +0,103 (trung bình 0,013): không ổn định, bỏ là đúng |
| Token tech/trade/bctc/cal/tin giống hệt | **Đúng** (max \|Δ\| = 0) |
| Macro bỏ mức | Bỏ 12 cột `macro_tabular_*` (có 4 cột mức), thêm 8 cột dạng thay đổi (`mt_*_ret5/20`, `mt_us10y_diff5`, …); 27 → 23 cột |
| Media: 3 cột từng mang giá trị giả | **Đúng và lớn hơn mô tả:** đổi ở **79,4% dòng** (giá trị giả 0 hoặc 2,65, nay mask = 0) |
| ESG bỏ 16 `esg_mask_*` ngược cực, thêm `esg_has_pillar_E/S/G` | Đúng |
| Mask = 0 thì giá trị = 0; scaler fit trên train; cắt ±5 | Đúng: 0 vi phạm. 13/98 cột chạm ±5 ở trên 1% dòng (cao nhất là media noise 4,9%) |

## 2. Điểm tốt hơn v1
1. **Bỏ một đặc trưng rò dữ liệu tương lai** (`close`). T0b và mọi run T1 của mình đang dùng nó.
2. **Bỏ đặc trưng mức** (giá, khối lượng, 4 macro), đúng quy tắc N7. Giải quyết luôn câu hỏi "baseline được lợi thế đầu vào".
3. **Sửa giá trị giả ở media** (79% dòng) và thống nhất cực của mask (1 = có dữ liệu).
4. **Tài liệu hoá và tái lập được:** sha256 nguồn, scaler trong spec, `metrics.py` chung, baseline 5 seed chọn số cây trên đoạn inner có purge, chấm 3 fold.
5. **Mốc so sánh trung thực:** LightGBM ensemble MCC 0,092 / 0,047 / 0,107 (2023 / 2024 / val) trên đầu vào không có mức. Mốc này mạnh hơn t0b_fair của mình (0,096 / 0,061 / 0,072) ở val và kém ở 2023 / 2024, chủ yếu nhờ dùng thêm 106 token features.

## 3. Điểm v2 chưa giải quyết
| Vấn đề | Bằng chứng | Mức |
|---|---|---|
| Không thêm tín hiệu | MCC v2 so với v1 trong nhiễu (gói tự ghi); IC theo ngày LightGBM trên val −0,006; chỉ 2/98 cột cùng dấu IC ở cả 10 nửa năm train | Bản chất bài toán |
| Macro vẫn có cột trôi | `policy_recent_change` +1,17 SD, `usd_vol20` +0,89, `usd_ret20` −0,85, `vni_dd252` +0,76 (train → val) | Trung bình: vẫn có thể làm "đồng hồ" |
| ESG vẫn nằm trong đầu vào của baseline | 18 cột, phủ 72% → 100%; 11 cột gần hằng theo mã; `esg_delta_independent_board_ratio` IC val 0,083 vượt mọi nửa năm train (phủ 23%) | Trung bình: gói tự khuyên bỏ nhưng baseline vẫn dùng |
| `szr5` IC val 0,108 > mọi nửa năm train (0,018–0,082) | Theo luật 4 của chính gói thì phải báo lại | Phụ thuộc giả định "biết sổ lệnh lúc 14:45" (Q1) |
| Scaler fit trên cả train 2020–2024 | Fold 2023/2024 nhìn trước nhẹ ở khâu chuẩn hoá | Nhỏ, gói đã ghi |
| `dist_hi252/lo252` phủ 84% train, 100% val | Cần 252 phiên khởi động, nên thiếu ở năm 2020 | Nhỏ, đã có mask |
| DB vẫn còn cột `tabular_feature_vector` có rò | `finstar_train/data.py` đọc `ground_truth_final.parquet` | **Cao với mình:** pipeline T0/T1 đang đọc cột này |

## 4. Kết luận
- v2 **tốt hơn về độ đúng**: bỏ 1 cột rò, bỏ đặc trưng mức, sửa giá trị giả, mask thống nhất, có giao thức đánh giá trung thực. v2 **không tốt hơn về khả năng dự báo**.
- **Nên dùng v2 làm nguồn duy nhất.** Mọi số T0b / T1 hiện có đều trên v1, có cột rò và đặc trưng mức. Rò ở val nhỏ (gói đo IC phần rò ≈ 0 trên val) nhưng phải chạy lại để bảo vệ được.
- F3 (`Reprocess_Data.md`) thu hẹp lại: v2 đã làm Task 1.1 (bỏ mức), 1.6 (macro gọn), 1.7 (mask) và một phần P4 (mask ESG). Còn lại:
  - bỏ ESG khỏi head 1;
  - token mã cổ phiếu cho T1;
  - biến thể tech_ob dùng t−1 (Q1);
  - OOF stacking;
  - xử lý 4.241 dòng không có BCTC.

## Giới hạn
- Chưa kiểm lại bằng chứng nhảy bậc ngày GDKHQ của `close`.
- Chưa chạy lại baseline của gói.
- Kiểm IC chỉ cho từng cột riêng lẻ.
