# Kết quả test một lần (D3), FinSTAR

Luật và sha: `runs/FROZEN.md`. Test = `split == "test"`, 08/07/2025 → 16/09/2026, 297 phiên. Mỗi head chấm đúng một lần; không đổi gì sau khi thấy số.

## Head 1: MHQc (chấm 25/10/2026 trên laptop, NHAT_KY_LAPTOP §38b)

| Model | AUC UP/DOWN test [KTC 95%, khối 5 phiên] | Dòng giao dịch được | IC | Dev TB 3 fold |
|---|---|---|---|---|
| **MHQc** (chốt) | **0,520 [0,497; 0,544]** | 0,517 | 0,029 | 0,561 |
| MHc (tĩnh) | 0,522 [0,497; 0,545] | 0,519 | 0,032 | 0,560 |
| A_ob (mốc gốc) | 0,508 [0,483; 0,534] | 0,507 | 0,014 | 0,534 |

- KTC chạm 0,5, nên **chưa chứng minh được kỹ năng trên test** (chỉ suýt). Cộng nhiều kỳ hạn thì giúp thật: MHQc − Q_nt = +0,014 [+0,002; +0,027].
- Mọi model đều tụt 0,03–0,04 so với dev. 2 quý cuối 2025 gần như đoán mò; 2026Q1 đạt 0,56.

## Head 2: LoRA q15b_ck800 (chấm 27/10/2026 trên PC1)

**Lần 2 (số chính, theo luật):** kịch bản = nhãn MHQc trên test sau hiệu chỉnh (fit trên dev): DOWN 451 mẫu, UP 549. Head 1 không bao giờ ra FLAT.

| | Val A0_fix (200 mẫu) | **Test (1.000 mẫu)** |
|---|---|---|
| Đạt C1–C7 | 97,5% | **97,4%** |
| C3 (mọi con số có trong fact sheet) | 99,5% | 100% |
| Từ chối (E3) | 0,5% | 0,0% |
| ROUGE-L / bge-m3 so với tham chiếu | 0,448 / 0,892 | 0,431 / 0,881 |
| Đạt C1–C7 theo nhãn DOWN / UP | 100% / 95,4% | 99,6% / 95,6% |
| Mẫu ngược kịch bản → đạt C7 | 98 mẫu → 96,9% | 486 mẫu → 94,9% |
| … trong đó DOWN / UP | 100% / 91,4% | 99,3% / **87,6%** |

- **Đọc:** trên test, chất lượng bằng val (97,4% so với 97,5%). Không bịa số (C3 100%), không bị loại, đúng mã, đúng tiêu đề.
- **Điểm yếu duy nhất:** mẫu UP mà dữ kiện nghiêng ngược chiều. 12,4% lời giải thích không nói rõ tín hiệu ngược (C7). Kịch bản DOWN gần như không có lỗi này.
- **Lần 1 (kịch bản đổi chỗ, chỉ để đối chiếu):** 97,3%.
  - Lỗi tên lớp `b2/calibrate.py` (T-032) làm 451 mẫu DOWN bị đưa vào dưới tên "FLAT".
  - Giữ ở `runs/t1/h2/q15b_ck800/*_run1_swapped.*`. Chi tiết trong `runs/FROZEN.md`.
- Chi tiết: `runs/head2_test.md`, từng mẫu ở `runs/t1/h2/q15b_ck800/head2_test.parquet`.

**Ghi chú 28/10/2026:** từ phiên 28/10, head 2 chạy live là `q15b_ck1872` (cùng run, train xong 1 epoch). Bản này không có số test; số 97,4% ở trên là của ck800. Xem `FROZEN.md` mục "SAU TEST" và `../../BAO_CAO_CHINH.md`.
