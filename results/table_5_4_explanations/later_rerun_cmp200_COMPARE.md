# ck1872 so với khuôn cố định, 200 mẫu val (PC1, 04/11/2026)

Dựng lại `compare_baselines.py` của laptop (script chỉ có trên laptop; thiết kế theo NHAT_KY_LAPTOP §5b) trong `compare_c1_c10.py`:
bộ kiểm C1–C10 thật (`code_v4/gt_v11/12_l2_audit.py` + `l2_style.py`), khuôn = `template()` chép nguyên từ `gt_v11/15_finalize.py`,
ROUGE-L tách khoảng trắng trên mẫu nhãn dự báo = nhãn thật (n = 75), copy5 = tỉ lệ cụm 5 từ chép từ fact sheet,
KTC 95% = bootstrap ghép cặp theo mẫu, 2.000 lần, seed 0. Mẫu: 200 mẫu val seed 0, bảng v4_4, kịch bản argmax `preds_t0_lgbm_v4`.

**Kiểm bản dựng lại:** chấm lại 200 lời giải thích ck800 của laptop: C1, C2, C4–C9 trùng laptop từng mẫu (0 mẫu khác), ROUGE-L 0,520 so với 0,518, số từ 198,5 như nhau.
Khác ở C3 (15 mẫu) và C10 (1 mẫu): lời giải thích laptop chứa số của các ý không còn trong fact sheet v4_4, tức laptop sinh và chấm trên bảng cũ hơn (v4_3).
Điều này cũng giải thích vì sao bộ 200 mẫu chỉ trùng 36 mẫu: tập head2_mask đổi kích thước nên seed 0 chọn mẫu khác.

| Hệ | Đạt C1–C10 | C7 | ROUGE-L (n=75) | copy5 | Số từ |
|---|---|---|---|---|---|
| **ck1872** | **98,5%** | 100% | **0,517** | 0,32 | 199 |
| ck800 | 96,5% | 98,5% | 0,500 | 0,31 | 197 |
| khuôn cố định | 93,5% | 100% | 0,413 | 0,65 | 217 |
| GT (Gemini) | 90,5% | 100% | 1 | 0,26 | 199,5 |

| So sánh | Đạt C1–C10 [KTC 95%] | ROUGE-L [KTC 95%] |
|---|---|---|
| ck1872 − khuôn | **+5,0 điểm % [+2,0; +8,5]** | **+0,104 [+0,087; +0,122]** |
| ck1872 − ck800 | +2,0 [−0,5; +4,5] | +0,016 [+0,002; +0,031] |
| ck800 − khuôn | +3,0 [0,0; +6,0] | +0,088 [+0,073; +0,104] |

- ck1872 hơn khuôn cố định có ý nghĩa ở cả hai chỉ số. Khuôn trượt chủ yếu C6 (độ dài, 95%) và chép nguyên dữ kiện (copy5 0,65).
- ck1872 so với ck800: hơn 2 điểm % kiểm duyệt nhưng KTC chứa 0; ROUGE-L hơn nhỏ, KTC trên 0.
- GT chỉ 90,5% theo bộ kiểm v11 (C9 trượt 8%: N2, N7, N6, N8; C10 1,5%). Trên 400 mẫu val ngẫu nhiên GT cũng ~88%, nên câu "toàn bộ dòng head 2 qua C1–C10" (GT_V12_MDA_BREADTH.md) không khớp bộ kiểm này; GT ở đây chỉ để tham chiếu.
- Không so smoke30 / base / copy như laptop (cần sinh thêm; người dùng chỉ yêu cầu so với khuôn).
- File: `compare.csv`, `compare_diff.csv`, `compare_per_sample.parquet`, `template_val.parquet`.
