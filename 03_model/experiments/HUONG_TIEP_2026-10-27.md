# Hướng tiếp (27/10/2026 tối, PC1): theo handoff 4.1b của laptop, không tách hướng khác

Đọc kèm: `HANDOFF_2026-10-24b_laptop_head1_mhqc.md` §4.1b, `results/laptop/NHAT_KY_LAPTOP.md` §36b, §37b, §45b, §45c, `Training_model/runs/report_test.md`.

**Giới hạn chung:** test đã dùng hết cho cả hai head (head 1 §38b, head 2 ngày 27/10). Mọi việc dưới đây chỉ chấm trên dev / inner, và ghi rõ "không có số test".

## 1. Lõi, làm ngay: sản phẩm hai dự đoán (4.1b) + viết báo cáo (D4)

- **Giá của chính mã 5 phiên tới** (tăng ≥ 1% / đi ngang / giảm ≤ −1%):
  - Cách tính: tỷ lệ lịch sử `label_abs_5d` của chính mã (chỉ dùng train), điều chỉnh theo điểm MHQc, fit trên inner, luật chốt trước.
  - Công: vài giờ, không cần model mới. Laptop đã có preds dev của MHQc nên làm ở laptop.
  - Kết quả dự kiến: vì "luôn đoán TĂNG" đúng 41% (§45b), phần này đa số ngày sẽ ra TĂNG. Đó là biểu hiện đúng của độ chắc thấp, không phải lỗi. Ghi rõ độ chắc thấp khi hiện cho người dùng.
- **Mã so với thị trường** = MHQc, hiện là **MẠNH HƠN / NGANG / YẾU HƠN THỊ TRƯỜNG**.
  - Head 1 với luật argmax không bao giờ ra FLAT (T-032). Khi hiển thị, có thể dùng ngưỡng xác suất cao nhất để ra "NGANG".
  - Muốn đổi luật nhãn của live benchmark thì phải có dòng §8 riêng. Hai việc này tách nhau.
- **Chữ hiển thị (thay cho viết lại GT):**
  - Đổi tiêu đề head 2 "TĂNG GIÁ / GIẢM GIÁ / ĐI NGANG" thành "MẠNH HƠN / YẾU HƠN / NGANG THỊ TRƯỜNG" **sau** bộ kiểm chứng E3 (C2 vẫn kiểm tiêu đề gốc).
  - Thêm một dòng nhắc dưới mỗi lời giải thích: thân bài vẫn viết "tăng giá", nghĩa là so với thị trường.
  - Viết lại 79 nghìn GT rồi train lại là việc sau capstone. §45c (6,9% mẫu ngược chiều giá thật) ghi là hạn chế.
- **Báo cáo (D4):** số test head 1 0,520 [0,497; 0,544]; head 2 97,4% (1.000 mẫu, kịch bản đúng); lỗi T-032 và cách sửa; live benchmark.

## 2. Model thị trường riêng: không phải lõi

- Ảnh 1 nói quá. "Giải được thị trường thì cả hai bài đều lợi" chỉ đúng với **ORACLE** (biết trước tương lai), cho +0,042 (§36b). Đây là trần lý thuyết.
- Cổng thật (AUC thị trường 0,50–0,60) còn **làm giảm** −0,009, vì cổng sai thêm nhiễu. Phải có model thị trường vượt hẳn 0,6 mới hoà vốn; chưa ai làm được ở kỳ hạn 5 phiên.
- **DB minipc (kiểm chỉ đọc, 27/10):** `finstar.macro_series` chỉ có brent, dxy, spx, usdvnd, vnindex, giá xăng dầu, lãi suất điều hành. §36–§37 đã thử đúng những chuỗi này.
  - **Không có:** phái sinh VN30F (chênh lệch giá, khối lượng mở), chỉ số châu Á qua đêm, dòng tiền ETF ngoại.
  - Dư nợ margin chỉ có theo quý nên vô dụng ở kỳ hạn 5 phiên; bỏ khỏi danh sách.
- **Nếu người dùng vẫn muốn:** làm phụ lục thử nghiệm, tối đa 1 ngày, luật chốt trước kiểu nhật ký laptop, chỉ chấm dev, ghi "không có test".
  - Bước dữ liệu: chỉ số châu Á lấy từ Yahoo (`^N225`, `^HSI`, `^KS11`; pipeline đã lấy `VND=X` từ Yahoo).
  - VN30F: kiểm API DNSE (đang dùng cho nến 1 phút, T-015) trước, không đoán nguồn.
- **Đề xuất:** bỏ qua cho tới khi có bản nháp báo cáo.

## 3. Ground truth v4.4

- Là `ready_to_train_v4_4.parquet` (chuỗi GT v12, `code_v4/gt_v12/28_patch_train_v4_4.py`).
  - Trên minipc từ 22/10 15:25, ở `New_method_training/` và `Seperate_task/data/`.
  - sha256 `d1d3f1b7…`, trùng bản PC1. Đây chính là bảng dùng cho test head 2, fact sheet live và MHQc_live. Không có bản mới hơn.
- **Chưa có trong DB:** `finstar_gt` mới tới `train_table_v4_1` (21/10). T-012 vẫn chờ duyệt.
  - Có thể nạp thêm bảng mới `finstar_gt.train_table_v4_4` (chỉ thêm, không xoá). Không pipeline nào cần, vì nguồn chuẩn là file + sha.

## Cần người dùng quyết

- (a) Có nạp v4_4 vào DB không? Đề xuất: chưa cần.
- (b) Có làm phụ lục dữ liệu thị trường (≤ 1 ngày) không? Đề xuất: để sau bản nháp báo cáo.
