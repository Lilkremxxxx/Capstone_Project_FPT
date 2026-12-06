# Head 2 `h2/q15b_ck800` trên test (1000 mẫu head2_mask)

Bộ kiểm C1–C7 của `ground_truth_verify/Data_GroundTruth_v7_bang/scripts/12_l2_audit.py`. C3 = mọi con số có trong fact sheet (hoặc ngày phiên / kịch bản). Gen chấm theo nhãn dự báo, ref theo nhãn thật.

| Tập | n | Đạt tất cả | C1_structure | C2_header | C3_numbers | C4_tickers | C5_wording | C6_length | C7_honesty | Số từ (trung vị) |
|---|---|---|---|---|---|---|---|---|---|---|
| gen `h2/q15b_ck800` (theo nhãn dự báo) | 1000 | **97.4%** | 100.0% | 100.0% | 100.0% | 100.0% | 99.9% | 100.0% | 97.5% | 198 |
| ref cùng mẫu (theo nhãn thật) | 1000 | **100.0%** | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 201 |

- title_ok (predict_t1): 100.0%
- **Bộ kiểm chứng (E3):** từ chối 0.0% (ref: 0.0%); độ phủ 100.0%; trên phần được giữ, đạt tất cả C1–C7 97.4%
- ROUGE-L F gen vs ref: tất cả 0.431; pred = y (363 mẫu) 0.562; pred ≠ y 0.356
- bge-m3 cosine gen vs ref: tất cả 0.881; pred = y 0.934; pred ≠ y 0.851
- Mẫu gen bị coi là ngược kịch bản (C7 áp dụng): 48.6%; trong đó đạt C7: 94.9%

Số lạ (C3) hay gặp trong gen: không có
