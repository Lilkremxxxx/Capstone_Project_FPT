# Đăng ký trước: train lại head 1 với đồ thị gộp (Bằng + Nam)

Ghi ngày 02/12/2026, **trước khi** chạy bất kỳ biến thể nào trên đồ thị gộp hay bí danh. Sha256 của file này ghi ở `PREREG_RETRAIN.sha256` ngay khi tạo. Không sửa file này sau khi mở kết quả.

## Bối cảnh
- Nền MHc đã tái lập trên CPU: 0,57127 / 0,53202 / 0,57721 (trùng từng dòng với XMH của Nam).
- MHK của Nam đã tái lập: 0,57152 / 0,52644 / 0,57551, TB 0,5578.
- Đây là lần so thứ 13 trở lên trên cùng 3 fold dev (F2023, F2024, Fval). Fval đã dùng cho nhiều quyết định trước. Không đọc test, không đặt `FINSTAR_D3`.
- Đồ thị gộp: `KG_copy/data/frozen_merged_2026-12-02/edge_events.parquet` (sha256 bắt đầu `fb52ff51`). Bí danh công ty con: `article_entity_alias.parquet`.

## Đúng hai biến thể, không thêm
1. **MHK_merged** = code `kg_features`/`run_kg` của Nam, y nguyên công thức, chỉ đổi file đồ thị sang đồ thị gộp.
2. **MHL_alias** = code `run_lnk` của Nam (biến thể `new`), chỉ đổi bảng liên kết sang bảng mới của Nam ∪ liên kết qua bí danh (mỗi bí danh chỉ trong khoảng ngày hiệu lực).

## Đối chứng (chạy lại trên đồ thị gộp khi đối chứng phụ thuộc đồ thị)
- C1: xáo cạnh giữ bậc trên đồ thị gộp, seed 1–5, lấy TB.
- C2: cùng ngành (không phụ thuộc đồ thị, dùng lại số đã tái lập nếu trùng code).
- C3: tương quan 60 phiên, số cạnh k lấy theo đồ thị gộp.
- Mốc của Nam: MHK = 0,5578; MHL_new = 0,5588.

## Luật đạt (cả hai biến thể)
- AUC trung bình 3 fold − MHc ≥ +0,005, **và** dương ở ≥ 2/3 fold.
- MHK_merged còn phải: cao hơn C1 (TB 5 seed), C2, C3 **và** cao hơn MHK của Nam (0,5578).
- MHL_alias còn phải: cao hơn MHL_new của Nam (0,5588).
- Không đạt thì ghi "không đạt", báo nguyên bảng; không chọn lại biến thể, không đổi tham số sau khi xem số.
- Kèm KTC ghép cặp theo khối 5 phiên của code Nam cho từng fold (chỉ để mô tả).
