# T1 head 1: chấm test một lần (20/11/2026)

AUC UP/DOWN (bỏ FLAT), CI bootstrap khối 5 phiên. Điểm = p_up − p_down.

| split   | model      |     AUC |   ci_lo |   ci_hi |     n |      MCC3 |
|:--------|:-----------|--------:|--------:|--------:|------:|----------:|
| val     | v4_run1    | 0.4566  | 0.40819 | 0.50755 |  5358 |  -0.03193 |
| val     | v4_run1_s1 | 0.52763 | 0.50106 | 0.55425 |  5358 |   0       |
| val     | v4_run1_s2 | 0.48117 | 0.43962 | 0.51967 |  5358 |   0.01476 |
| val     | mean_seeds | 0.48379 | 0.43723 | 0.5269  |  5358 | nan       |
| test    | v4_run1    | 0.48871 | 0.46936 | 0.5097  | 13959 |  -0.0099  |
| test    | v4_run1_s1 | 0.50858 | 0.49337 | 0.52335 | 13959 |   0       |
| test    | v4_run1_s2 | 0.5108  | 0.49513 | 0.52551 | 13959 |   0.00819 |
| test    | mean_seeds | 0.50444 | 0.48908 | 0.52112 | 13959 | nan       |
| test    | MHQc       | 0.52017 | 0.49663 | 0.54354 | 13959 | nan       |

So cặp với MHQc (test, d_auc = T1 − MHQc):

| model      | vs   |    d_auc |    ci_lo |    ci_hi |
|:-----------|:-----|---------:|---------:|---------:|
| v4_run1    | MHQc | -0.03146 | -0.05023 | -0.01376 |
| v4_run1_s1 | MHQc | -0.01158 | -0.03805 |  0.01537 |
| v4_run1_s2 | MHQc | -0.00937 | -0.03904 |  0.02058 |
| mean_seeds | MHQc | -0.01573 | -0.03616 |  0.00362 |

Chấm một lần lúc 21/11/2026 ~07:12 (PC1), theo `runs/FROZEN.md` mục bổ sung 20/11. Kiểm: MHQc tính lại 0,520 [0,497; 0,544] khớp số đã báo cáo. Seed 1 chọn checkpoint inner bước 412 (gần như sụp, đoán một lớp). `mean_seeds` = trung bình hạng phần trăm của `p_up − p_down` trên 3 seed. MCC3 = MCC 3 lớp theo argmax. Seed 3 huỷ 21/11 07:33 theo người dùng (không predict, không chấm).

Model so sánh thêm, chạy sau mốc đóng băng 27/10, không thay model đã báo cáo.
