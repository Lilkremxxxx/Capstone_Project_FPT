# 01. Rà soát GT, DB và hướng train (18–19/10)

**Mục tiêu:** kiểm `finstar_gt.ground_truth_final` (79.676 mẫu), 6 schema của DB `fin_cap` và kiến trúc trong proposal, rồi đặt hướng train cho baseline và model chính.

**Tài liệu:** `../REVIEW_GT_FINAL_AND_TRAINING.md` (§0–4 lúc rà soát, §5 cập nhật sau run1). DB chỉ đọc, không sửa GT, không chạm test.

## Phát hiện chính
1. **MCC của head 1 gần như toàn bộ đến từ việc đoán FLAT (biến động).** T0b có AUC FLAT/còn lại 0,57–0,65 nhưng AUC UP/DOWN chỉ 0,50–0,53. Tiêu chí "MCC > 0" của plan đạt được bằng một model chỉ đoán biến động.
2. **Val 2025H1 là fold dễ.** Cùng cấu hình T0b: MCC 0,048 (2023), 0,052 (2024), 0,112 (val). Chọn cấu hình chỉ trên val sẽ khớp theo một chế độ thị trường.
3. **Dữ liệu cần sửa rẻ:**
   - bỏ đặc trưng mức tuyệt đối (giá, khối lượng, DXY, USDVND, Brent, US10Y);
   - thêm mã/ngành cho baseline;
   - đánh giá trên 3 fold thời gian.
4. **DB:** `news.news_embeddings` (39.397 × 768) chưa được dùng; 33 cột `features_daily`/`features_explain` (khối ngoại, sổ lệnh…) chưa vào vector số; không có bảng chỉ tiêu BCTC dạng số.
5. **Head 2:** 3 mẫu train có 2 tiêu đề (GMD_20221013, MSN_20240620, SHB_20201027).

## Quyết định
- **Thước đo:** tách MCC thành phần FLAT và phần chiều; dùng bootstrap khối 5 ngày (nhãn 5 phiên chồng nhau).
- **Train T1 hai pha:** head 1 trước (μ = 0), rồi bật head 2. Lý do: ở run1, loss LM giảm đều trong khi MCC dao động.
- **Baseline mới:**
  - luật biến động (bvol);
  - động lượng (bmom);
  - T0b-fair (bỏ giá trị mức, thêm mã cổ phiếu).
- **Cách viết luận văn** theo 3 trụ:
  1. đánh giá chặt;
  2. FLAT/biến động là tín hiệu "không giao dịch";
  3. giải thích có kiểm chứng.

## Câu hỏi mở
- Q1: dữ liệu khối ngoại/sổ lệnh có thật sự sẵn lúc 14:45 không?
- Q2: 4.241 mẫu train không có BCTC thì giữ hay bỏ?
