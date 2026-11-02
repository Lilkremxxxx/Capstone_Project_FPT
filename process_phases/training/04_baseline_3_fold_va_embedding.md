# 04. Baseline 3 fold và embedding tin tức (19/10, 14:00–14:45, CPU)

**Tasks:** B2, B3. **Script:** `t0_folds.py`, `t0_news_emb.py`.

**Giao thức fold:**
- Fold 2023 / 2024: train là split train trước năm đó; đánh giá từ 09/01 tới hết năm (cách ≥ 5 phiên để tránh nhãn chồng).
- Fold val: train toàn bộ train, đánh giá val 2025H1.
- LightGBM dừng sớm trên chính fold đánh giá. Cách này lạc quan ngang với cách chọn checkpoint của T1.

## B2: MCC theo fold

| Model | 2023 | 2024 | val | TB |
|---|---|---|---|---|
| bvol (range_20 < ngưỡng → FLAT, còn lại UP) | 0,086 | 0,023 | 0,097 | 0,069 |
| bmom (động lượng / đảo chiều) | 0,068 | 0,040 | 0,072 | 0,060 |
| t0b | 0,048 | 0,052 | **0,112** | 0,071 |
| **t0b_fair** (bỏ giá trị mức + mã cổ phiếu) | **0,096** | **0,061** | 0,072 | **0,076** |

- **t0b_fair là model duy nhất có tín hiệu chiều với CI không chứa 0,5:**
  - 2023: AUC chiều 0,555 [0,528; 0,581], Rank-IC t 2,3;
  - 2024: AUC chiều 0,546 [0,513; 0,584], Rank-IC t 2,5;
  - **val: mất hẳn** (AUC 0,477, Rank-IC 0).
- Val khác hẳn hai năm trước: T0b (có giá trị mức) và luật biến động đều thắng ở val.
- **Đính chính:** trước đây ghi MCC của bvol trên val là 0,075. Số đó sai do lỗi closure trong script tính tay (dùng ngưỡng của vòng lặp cuối). Số đúng là **0,097**. Vậy T1 run1 (0,073) **thua một luật if/else với 1 đặc trưng**.

## B3: thêm embedding tin tức vào t0b_fair
- Embedding là trung bình `news.news_embeddings` (768 chiều) của các bài trong cửa sổ, giảm còn PCA 32 (fit trên train, giữ 65,3% phương sai).
- Tỷ lệ mẫu có tin: train 47,5%, val 58,9%.

| Fold | MCC fair → +emb | AUC chiều fair → +emb |
|---|---|---|
| 2023 | 0,096 → 0,096 | 0,555 → 0,554 |
| 2024 | 0,061 → 0,062 | 0,546 → 0,548 |
| val | 0,072 → 0,086 | 0,477 → 0,486 |

ΔAUC chiều ≈ 0 ở cả 3 fold.

## Quyết định
1. **T0b-fair là baseline chính trên 3 fold.** Riêng trên val, mốc so sánh là T0b (0,112) và bvol (0,097).
2. **Cổng G1:** run T1 nào cũng phải vượt bvol 0,097 trên val.
3. **C3 (T1 trên 3 fold) thành bắt buộc.** Kết luận chỉ dựa trên val sẽ sai.
4. **Đóng C5** (không fine-tune PhoBERT), vì embedding tin không cộng thêm tín hiệu chiều.
5. Hướng nên thử: tín hiệu chiều của t0b_fair đến từ mã cổ phiếu cộng với việc bỏ giá trị mức, nên T1 có thể cần thêm token mã cổ phiếu.

## Bài học
- Điều kiện mở C5 ban đầu đặt sai: "AUC chiều CI > 0,5 trên ≥ 2 fold" thì t0b_fair không cần embedding cũng đạt. Điều kiện đúng phải đo **Δ do thêm embedding**.
