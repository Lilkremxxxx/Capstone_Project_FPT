# Head 2 `v2_run1` trên val (200 mẫu head2_mask)

Bộ kiểm C1–C7 của `ground_truth_verify/Data_GroundTruth_v7_bang/scripts/12_l2_audit.py`. C3 = mọi con số có trong fact sheet (hoặc ngày phiên / kịch bản). Gen chấm theo nhãn dự báo, ref theo nhãn thật.

| Tập | n | Đạt tất cả | C1_structure | C2_header | C3_numbers | C4_tickers | C5_wording | C6_length | C7_honesty | Số từ (trung vị) |
|---|---|---|---|---|---|---|---|---|---|---|
| gen `v2_run1` (theo nhãn dự báo) | 200 | **96.5%** | 99.0% | 100.0% | 98.0% | 100.0% | 99.5% | 100.0% | 99.5% | 188 |
| ref cùng mẫu (theo nhãn thật) | 200 | **100.0%** | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 198 |

- title_ok (predict_t1): 100.0%
- **Bộ kiểm chứng (E3):** từ chối 2.0% (ref: 0.0%); độ phủ 98.0%; trên phần được giữ, đạt tất cả C1–C7 98.5%
- ROUGE-L F gen vs ref: tất cả 0.424; pred = y (71 mẫu) 0.503; pred ≠ y 0.380
- bge-m3: không chạy (thêm --emb, cần Ollama đang chạy)
- Mẫu gen bị coi là ngược kịch bản (C7 áp dụng): 18.0%; trong đó đạt C7: 97.2%

Số lạ (C3) hay gặp trong gen: `3.5551` (2), `01/111/2023` (1), `12/3` (1)
