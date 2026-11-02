# Quá trình train FinSTAR theo giai đoạn

Tổng hợp từ `../task_board.md`. Board là nơi ghi chi tiết **trong lúc làm**. Thư mục này là bản **đã kết luận** theo từng giai đoạn: làm gì, ra số gì, quyết định gì, rút ra gì. Mỗi giai đoạn xong thì thêm hoặc cập nhật file tương ứng.

**Cách ghi (từ 19/10):** mỗi lần nhận nhiệm vụ mới, có kết quả mới hoặc chấm kết quả thì ghi chi tiết vào `task_board.md` **và** cập nhật file giai đoạn ở đây (kèm dòng tương ứng trong bảng dưới).

Quy tắc xuyên suốt:
- Không chạm test trước D3.
- Mọi CI dùng bootstrap khối 5 ngày.
- Chỉ viết "dự báo chiều" khi CI của AUC UP/DOWN không chứa 0,5.

| # | Giai đoạn | Thời gian | Trạng thái | Kết luận một dòng |
|---|---|---|---|---|
| 01 | [Rà soát GT, DB và hướng train](01_ra_soat_gt_va_huong_train.md) | 18–19/10 | Xong | "Tín hiệu" head 1 gần như toàn là đoán FLAT/biến động, chưa phải chiều |
| 02 | [Baseline T0 và T1 run1](02_baseline_t0_va_t1_run1.md) | 18–19/10 | Xong | T1 run1 MCC 0,073 < T0b 0,112; head 2 dùng được |
| 03 | [Hạ tầng train 2 pha và đánh giá chặt](03_ha_tang_train_va_danh_gia.md) | 19/10 sáng | Xong | μ = 0, token đặc trưng, `--init`, bootstrap khối 5 ngày, tách MCC |
| 04 | [Baseline 3 fold và embedding tin tức](04_baseline_3_fold_va_embedding.md) | 19/10 | Xong | T0b-fair là baseline chính; luật biến động 0,097 trên val; đóng C5 |
| 05 | [Head 2: bộ chấm và bộ kiểm chứng](05_head2_cham_va_kiem_chung.md) | 19/10 | Xong | run1 đạt 92,5% C1–C7, sau kiểm chứng 98,4% với độ phủ 94% |
| 06 | [run2a sụp, chẩn đoán, chạy lại](06_run2a_sup_va_chan_doan.md) | 19/10 chiều–tối | Xong (G1 chấm) | lr 2e-4 thì sụp; lr 5e-5 chạy được nhưng MCC 0,071 ≈ run1 < bvol 0,097; run2c_lr5 học muộn, 0,097 ở bước 2.808 (sửa 20/10, không phải kill). G1: dừng tune head 1, A5 từ run1 |
| 07 | [Gói dữ liệu mới FinSTAR_train_data_v1](07_goi_du_lieu_moi_v1.md) | 19/10 tối | Xong (tech_ob chờ Q1) | Bảng train giống hệt; thêm cả gói không nâng chất lượng; chỉ sổ lệnh (4 cột) giúp nhẹ, cùng dấu ở 3/3 fold |
| 08 | [DB fin_cap: xử lý 4 module](08_db_fin_cap_4_module.md) | 19/10 tối | Xong | Cả 4 module đạt PIT; chỉ module thị trường có tín hiệu cho head 1; tin/BCTC/ESG dành cho head 2 |
| 09 | [Đêm 20/10: run2c_lr5 chốt, A5](09_dem_20_10_a5.md) | 20/10 01:34–08:52 | Xong | run2c_lr5 0,096 ≈ bvol, token đặc trưng chưa có bằng chứng; run2b (A5) head 1 0,086, head 2 92,5% ngang run1 → checkpoint T1 = run2b; sửa lưu checkpoint cuối |
| 10 | [Đánh giá gói data v2](10_danh_gia_data_v2.md) | 20/10 sáng | Xong | v2 đúng như mô tả; tốt hơn về độ đúng (bỏ `close` rò, bỏ mức, sửa media giả 79% dòng, mask thống nhất), không tốt hơn về tín hiệu; nên dùng v2 làm nguồn duy nhất, chạy lại T0/T1 |
| 11 | [Chuyển T1 sang data v2](11_chuyen_sang_v2.md) | 20/10 | Xong v2_run1 | Code đọc v2, chọn checkpoint trên inner. v2_run1: head 1 0,059 thua LightGBM v2 0,107 rõ; head 2 96,5% (tốt nhất) |
| 12 | [Tổng hợp kiến trúc + vì sao head 1 kém](12_tong_hop_kien_truc_va_head1.md) | 21/10 | Xong | Head 1 kém chủ yếu vì bài toán (dữ liệu chỉ có tín hiệu biến động, không có tín hiệu chiều), cộng thêm T1 học số kém hơn cây và train không ổn định |
| 13 | [Thêm chữ (không tin) vào LightGBM](13_them_chu_vao_lightgbm.md) | 21/10 | Xong | Tự tái lập LightGBM v2 (0,092/0,047/0,107). Thêm dấu / con số / vector bge-m3 của fact sheet (bỏ tin): 12/12 phép so CI chứa 0 → chữ hiện có không thêm tín hiệu chiều |
| 14 | [Nhãn v4 trên nền v3 (trước gọi là data v3)](14_de_xuat_nhan_v4.md) | 21/10 | Xong B0–B3 (chưa T1) | Gói `FinSTAR_data_v4` = v3 nhóm + nhãn mới (giá PIT, 5 phiên theo lịch, FLAT theo dao động riêng: FLAT hết phụ thuộc vol20). Cùng LightGBM: MCC 0,094/0,046/0,106 → 0,064/0,018/0,029 do mất lối tắt biến động; AUC lên/xuống và IC không đổi. BCTC sự kiện không giúp → đóng BCTC số |

Tiếp theo: chạy thử --fold/--ablate → A5 (run2b, head 2 trên head 1 đã học) → C1 chốt cấu hình → C2 ablation, C3 3 fold → D (đóng băng, test một lần, viết).

Đang chờ duyệt: `../Reprocess_Data.md` (F3, data v2). Ghi nhận 19/10: T1 và t0b_fair **không cùng đầu vào** (T1 còn 6 cột mức, mã chỉ có trong chữ). Không giải thích được việc T1 thua T0b trên val (cùng đầu vào), nhưng làm lệch so sánh ở fold 2023/2024 và test. Đã thêm quy tắc N7 vào plan.

Đêm 20/10 (01:34 → 10:00, tự động): predict run2c_lr5 → chạy thử A5 → A5 (run2b, từ run1, μ 0,5) qua đêm → bootstrap token đặc trưng (run2c_lr5 với run2a_lr5) → chạy thử fold/ablate nếu kịp. Chi tiết và kết quả: `09_dem_20_10_a5.md`. Bỏ T1-fair và F3 (chưa duyệt).
