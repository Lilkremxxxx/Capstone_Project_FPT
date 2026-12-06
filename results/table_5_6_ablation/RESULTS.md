# Ablation head 1 (T-029): LUẬT CHỐT TRƯỚC (26/10/2026, ghi trước khi chạy)

Chỉ dev 3 fold (F2023, F2024, Fval), không đọc test. **Chỉ để mô tả**: không đổi model cuối (MHQc / MHQc_live) dù kết quả thế nào, và không thử tổ hợp cột khác.

## A. Bỏ lần lượt từng nhóm cột khỏi MHQc (leave-one-group-out)

- Cùng code MHQc (`26_10_2026_Data_method/eval_mhqc/run_mhqc_ext.mhq`): 5 kỳ hạn, train lại theo quý, 5 seed, không ticker, `ob_lag1`.
- So ghép cặp với `MHQc` đã có trong `eval_mhqc/preds/`.
- 6 nhóm, 79 cột:

| Nhóm | Cột |
|---|---|
| PRICE | `tab_0` (lợi suất ngày) + `tech.*` + `trade.*`, trừ cột FLOW |
| FLOW | `tech.obi5, szr5, fnet5, fown, fown_chg20, m_foreign`, `trade.foreign_net_share, foreign_gross_share` (lùi 1 phiên) |
| NEWS | `media.*` (18) + `tab_1..5` (số liệu trích từ tin) |
| MACRO | `macro.*` (23) |
| CAL | `cal.*` (3) |
| SECTOR | `sector` |

- Báo: AUC từng fold, chênh `bỏ nhóm − MHQc` kèm KTC 95% (bootstrap khối 5 phiên), và TB. Chênh càng âm thì nhóm càng đóng góp.
- Đọc cùng bảng "từng chuyên gia một nguồn" ở NHAT_KY_LAPTOP §44b.
- Kỳ vọng: PRICE và MACRO giảm nhiều nhất; NEWS, CAL, SECTOR gần 0; FLOW âm nhẹ (khoảng −0,003 đến −0,007).

## B. Minh hoạ rò rỉ dữ liệu (lỗi hay gặp trong các nghiên cứu Việt Nam, TONG_KET mục 7–8)

- Model: một LightGBM, nhãn 5 phiên (`label_direction`), 79 cột như MHQc, tĩnh (không train lại theo quý), 5 seed, cân lớp. Viết tắt S5.
- Mỗi lỗi chạy trên đúng tập dòng của fold:

| Biến thể | Cách làm |
|---|---|
| OK | đúng cách: `fold_split` theo thời gian, inner 10% cuối, purge 5 |
| L1_random | gộp dòng fit + inner + chấm của fold, chia **ngẫu nhiên** (giữ số dòng chấm, inner = 10% ngẫu nhiên của phần còn lại) |
| L2_future | đúng cách chia, thêm 1 cột **lợi suất vượt của phiên t+1** (thông tin tương lai) |
| L4_nopurge | bỏ khoảng đệm 5 phiên giữa fit và inner, giữa inner và phần chấm (chấm cả 5 phiên đầu năm) |

- L3 (chuẩn hoá trước khi chia) **không làm**: LightGBM không đổi khi biến đổi đơn điệu cột. Chỉ ghi chú.
- Báo: AUC UP/DOWN và độ chính xác 3 lớp (argmax) từng fold, TB, cạnh số của các paper.
- Kỳ vọng: L2 tăng rất mạnh; L1 tăng rõ, vì nhãn 5 phiên của các ngày liền nhau chồng lên nhau; L4 tăng nhẹ hoặc không đổi.

## Kết quả B: minh hoạ rò rỉ (26/10/2026, PC1, xong 19:11)

S5 = một LightGBM, nhãn 5 phiên, 79 cột, 5 seed. Xem `leak.csv`.

| Biến thể | AUC F2023 | F2024 | Fval | **AUC TB** | Đúng 3 lớp TB |
|---|---|---|---|---|---|
| **OK** (chia theo thời gian, purge 5) | 0,563 | 0,515 | 0,562 | **0,546** | 36,3% |
| L1: chia ngẫu nhiên | 0,876 | 0,871 | 0,886 | **0,877** | **59,3%** |
| L2: thêm lợi suất phiên t+1 | 0,749 | 0,737 | 0,748 | **0,745** | 47,6% |
| L4: không purge | 0,558 | 0,514 | 0,548 | 0,540 | 36,2% |

- **Chia ngẫu nhiên đẩy AUC từ 0,55 lên 0,88 và độ chính xác từ 36% lên 59%**, cùng model, cùng cột.
  - Nguyên nhân: nhãn 5 phiên của các ngày liền nhau gần như trùng nhau. Ngày t ở tập chấm có ngày t−1 và t+1 cùng mã nằm trong tập train, nên model "nhớ" được nhãn.
  - Đây là cỡ các con số 80–93% trong một số paper Việt Nam chia ngẫu nhiên (Trương 2023: 80,9%).
- **Chỉ một cột tương lai (lợi suất phiên t+1) đẩy AUC lên 0,745.** Đây là lỗi nhãn và đặc trưng dùng chung giá đóng cửa.
- **Bỏ purge ở đây không làm số đẹp lên** (0,540 so với 0,546). Purge vẫn cần về nguyên tắc, nhưng không phải nguồn chính gây số ảo.
- L3 (chuẩn hoá trước khi chia): không ảnh hưởng LightGBM, không chạy.
- **Ý cho luận văn:** con số 0,52–0,56 của nhóm thấp vì cách chấm đúng, không phải vì model kém hơn paper. Cùng model mà chấm sai thì ra 0,88.

## Kết quả A: bỏ lần lượt từng nhóm cột khỏi MHQc (26/10/2026, PC1, xong 19:37)

Xem `logo_auc.csv`, `logo_paired.csv`. Chênh = AUC khi bỏ nhóm − AUC MHQc (âm = nhóm có đóng góp). KTC 95% ghép cặp.

| Bỏ nhóm (số cột) | F2023 | F2024 | Fval | **TB** |
|---|---|---|---|---|
| PRICE (21) | −0,023 [−0,051; +0,004] | −0,006 [−0,029; +0,013] | **−0,050 [−0,081; −0,022]** | **−0,027** |
| FLOW (8, lùi 1 phiên) | −0,004 [−0,014; +0,007] | −0,007 [−0,018; +0,002] | **−0,023 [−0,037; −0,008]** | **−0,012** |
| MACRO (23) | −0,013 [−0,032; +0,006] | +0,001 | −0,003 | −0,005 |
| CAL (3) | +0,006 | −0,006 [−0,014; −0,000] | −0,010 | −0,004 |
| NEWS (23) | −0,001 | +0,001 | −0,003 | −0,001 |
| SECTOR (1) | −0,006 | −0,006 [−0,012; −0,001] | +0,014 [−0,002; +0,027] | +0,000 |

- **Giá / kỹ thuật là nguồn chính** (−0,027). Năm 2025 mất 0,05 AUC khi bỏ nhóm này.
- **Dòng tiền khối ngoại / sổ lệnh** (dù đã lùi 1 phiên) đứng thứ hai (−0,012), lớn hơn kỳ vọng (−0,003 đến −0,007). Điều này khớp với kết quả `ext_*`: thông tin dòng tiền đã nằm trong 8 cột này, nên thêm cột CafeF không giúp.
- **Vĩ mô nhỏ hơn kỳ vọng** (−0,005, chủ yếu ở 2023). **Tin tức gần 0** (−0,001), đúng như §13, §14, §20c: tin không thêm tín hiệu chiều 5 phiên.
- **Ngành đổi chiều theo năm:** giúp ở 2023–2024, có hại ở 2025. Cùng kiểu với cột `ticker` (§10): model học "ngành nào hay thắng", điều này đúng ở giai đoạn này nhưng sai ở giai đoạn khác.
- Theo luật chốt trước: **không đổi model**. Bảng này để mô tả đóng góp từng nguồn. Đọc cùng §44b: model chỉ có một nguồn thì MKT, PRICE mạnh nhất; FLOW tốt ở 2024.
