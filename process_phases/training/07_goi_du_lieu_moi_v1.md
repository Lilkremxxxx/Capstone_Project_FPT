# 07. Đánh giá gói dữ liệu mới `FinSTAR_train_data_v1` (19/10 tối, xong; tech_ob chờ Q1)

**Task:** F1 trên board. **Câu hỏi của người dùng:** bản dữ liệu mới "đỡ sạn hơn" thì có nâng được chất lượng không?

**Trạng thái các việc khác:** tác vụ chờ run2a_lr5 đã dừng. Chuỗi run2a_lr5 → run2c_lr5 trên GPU vẫn chạy, vì train không tạm dừng được, còn kill thì mất tiến độ. F1 chỉ dùng CPU.

## Gói có gì
- `finstar_train_table.parquet`: bảng 120 cột, export từ `finstar_gt.ground_truth_final`.
- `token_features_v1/`: các soft token mới cho kiến trúc "T1+":
  - 7 nhóm số kèm mask: tech 22, trade 6, esg 31, media 18, bctc 8, macro 27, cal 3;
  - id mã / ngành / thứ / tháng;
  - tin theo từng bài: embedding 768 + loại / chiều / tuổi + 11 số liệu;
  - dữ kiện theo từng dòng (`fact_*`, 142 loại).
- `README.md`: kiến trúc T1+ (25–35 soft token, encoder riêng cho từng nhóm, attention pooling cho tin và dữ kiện, modality dropout) và lịch 4 tuần.

## Bước 1: so với dữ liệu đang dùng
- **Bảng train chính giống hệt.** Cùng sample_id, cùng 120 cột. Không khác ở nhãn, `fact_sheet_vi`, `explanation_vi`, `kich_ban`, `head2_mask`, `audit_ok`; các mảng số lệch 0,0. Manifest ghi nguồn sha `de6fba35…`, đúng file PC1 đang dùng.
- ⇒ Nhãn, head 2 và đầu vào hiện tại **không được làm sạch thêm gì**. Thứ mới duy nhất là **thêm đầu vào số cho head 1** (`token_features_v1`).
- Test của gói: 22 pass, 1 skip.

## Bước 2a: quét rò rỉ đơn biến (`t0_token_scan.py` → `runs/t0/token_scan.csv`)
- 115 cột, chấm IC với excess_return_5d và AUC FLAT trên các đoạn train < 2023, 2023, 2024 và val.
- **Không có cột nào tốt đến mức đáng ngờ:**
  - |IC| lớn nhất là `szr5` (sổ lệnh): 0,057 / 0,033 / 0,032 / 0,117, cùng dấu ở mọi đoạn;
  - `beta60` 0,111 ở 2023 nhưng −0,039 ở 2024 (không ổn định);
  - `vol20` và `bbw` cho AUC FLAT khoảng 0,38–0,44, tức tín hiệu biến động như range_20 đã có.
- Cần kiểm thời điểm dù quét không bắt được: `trade.*` và khối ngoại là số liệu cả phiên t, trong khi `prediction_at` là 14:45 (câu hỏi Q1).

## Bước 2b: LightGBM 3 fold, t0b_fair + từng nhóm
- Lệnh: `t0_folds.py --tag tokens --models t0b_fair fair+all fair+tech_long fair+tech_ob fair+foreign fair+trade_px fair+macro_new fair+media fair+bctc fair+esg fair+cal`. Khoảng 35 phút CPU.
- Output: `runs/t0/report_tokens.md`, `runs/t0/tokens.csv`.
- **Luật chấp nhận:** một nhóm chỉ được coi là có thêm tín hiệu khi ΔAUC chiều hoặc ΔMCC (so cặp với t0b_fair) có CI > 0 trên ≥ 2/3 fold.

| Nhóm thêm vào t0b_fair | MCC TB 3 fold | AUC chiều TB | Fold có Δ CI > 0 | Đạt? |
|---|---|---|---|---|
| (gốc) | 0,076 | 0,526 | — | — |
| **tech_ob** (obi5, szr5, hit_up5, hit_dn5) | 0,083 | **0,540** | 2023 ΔMCC +0,012; 2024 ΔAUC +0,009; val ΔAUC +0,027 | **Đạt 3/3** |
| macro_new | 0,085 | 0,530 | 2023 ΔMCC | Không (1/3) |
| foreign | 0,079 | 0,529 | val ΔMCC (cận dưới 0,000) | Không (1/3) |
| all (135 cột) | 0,081 | 0,525 | không fold nào; Rank-IC 2024 giảm −0,054* | Không |
| tech_long, trade_px, media, bctc, cal | 0,074–0,083 | 0,524–0,530 | không | Không |
| esg | 0,071 | 0,518 | 2023 giảm (ΔAUC −0,030*) | Có hại |

- Val sau khi thêm tech_ob: AUC chiều 0,477 → 0,504 [0,454; 0,548]. **Vẫn chưa có tín hiệu chiều trên val.**
- **Độ vững:** xét theo nhóm, khả năng một nhóm vô tác dụng đạt ≥ 2/3 fold do may là khoảng 3%. tech_ob đạt 3/3 (khả năng do may khoảng 0,1%), nên chiều tác động là vững. Nhưng mức tăng trên val dựa nhiều vào `szr5`, cột có IC val 0,117, gấp 3–4 lần các đoạn khác, nên **độ lớn chưa chắc**.
- **Điều kiện:** tech_ob là "trung bình 5 phiên" của sổ lệnh, chưa rõ có gồm phiên t và ảnh chụp lấy lúc nào. Phải có câu trả lời Q1 (có sẵn lúc 14:45 không) trước khi đưa vào cấu hình chốt.

## Kết luận
1. **"Đỡ sạn hơn" không đúng với nhãn và head 2.** Bảng train giống hệt, nên mọi thứ head 2 và nhãn dùng đều không đổi.
2. **Thêm cả gói không nâng chất lượng head 1.** Đo bằng LightGBM là cách rẻ và mạnh để biết thông tin có trong dữ liệu hay không: ΔMCC có CI chứa 0 ở cả 3 fold.
3. **Có một mảnh nhỏ hữu ích:** sổ lệnh (4 cột), AUC chiều trung bình +0,014, cùng dấu ở 3/3 fold, nhưng phụ thuộc Q1.
4. **Không dựng T1+** (kế hoạch 4 tuần). Nếu Q1 ổn thì mở rộng `--feat-token` từ 15 lên 19 cột, chạy 1 run khoảng 2 h.
5. Dùng cho luận văn (CH1/CH2): thêm nhiều nguồn số ≠ thêm tín hiệu chiều; ESG còn làm xấu ở 2023.

## Bài học
- Trước khi đánh giá "dữ liệu mới tốt hơn", so từng giá trị với bản cũ trước. Lần này phần "mới" chỉ là đầu vào thêm, không phải bản làm sạch.
- Advisor dự đoán `tech_long` và `foreign` sẽ thắng, nhưng số đo cho ra `tech_ob`. Báo cáo theo số đo, không theo dự đoán.
