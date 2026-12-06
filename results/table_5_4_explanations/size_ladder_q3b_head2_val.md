# Head 2 `h2/q3b` trên val (200 mẫu head2_mask)

Bộ kiểm C1–C7 của `ground_truth_verify/Data_GroundTruth_v7_bang/scripts/12_l2_audit.py`. C3 = mọi con số có trong fact sheet (hoặc ngày phiên / kịch bản). Gen chấm theo nhãn dự báo, ref theo nhãn thật.

| Tập | n | Đạt tất cả | C1_structure | C2_header | C3_numbers | C4_tickers | C5_wording | C6_length | C7_honesty | Số từ (trung vị) |
|---|---|---|---|---|---|---|---|---|---|---|
| gen `h2/q3b` (theo nhãn dự báo) | 200 | **99.5%** | 100.0% | 100.0% | 100.0% | 100.0% | 99.5% | 100.0% | 100.0% | 198 |
| ref cùng mẫu (theo nhãn thật) | 200 | **100.0%** | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 199 |

- title_ok (predict_t1): 100.0%
- **Bộ kiểm chứng (E3):** từ chối 0.0% (ref: 0.0%); độ phủ 100.0%; trên phần được giữ, đạt tất cả C1–C7 99.5%
- ROUGE-L F gen vs ref: tất cả 0.426; pred = y (75 mẫu) 0.521; pred ≠ y 0.369
- bge-m3 cosine gen vs ref: tất cả 0.892; pred = y 0.936; pred ≠ y 0.866
- Mẫu gen bị coi là ngược kịch bản (C7 áp dụng): 32.0%; trong đó đạt C7: 100.0%

Số lạ (C3) hay gặp trong gen: không có
