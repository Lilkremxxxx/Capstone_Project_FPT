# Head 2 `h2/web_val_ck1872` trên val (5296 mẫu head2_mask)

Bộ kiểm C1–C7 của `ground_truth_verify/Data_GroundTruth_v7_bang/scripts/12_l2_audit.py`. C3 = mọi con số có trong fact sheet (hoặc ngày phiên / kịch bản). Gen chấm theo nhãn dự báo, ref theo nhãn thật.

| Tập | n | Đạt tất cả | C1_structure | C2_header | C3_numbers | C4_tickers | C5_wording | C6_length | C7_honesty | Số từ (trung vị) |
|---|---|---|---|---|---|---|---|---|---|---|
| gen `h2/web_val_ck1872` (theo nhãn dự báo) | 5296 | **99.3%** | 100.0% | 100.0% | 99.9% | 100.0% | 99.6% | 99.9% | 99.8% | 200 |
| ref cùng mẫu (theo nhãn thật) | 5296 | **100.0%** | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 201 |

- title_ok (predict_t1): 100.0%
- **Bộ kiểm chứng (E3):** từ chối 0.1% (ref: 0.0%); độ phủ 99.9%; trên phần được giữ, đạt tất cả C1–C7 99.3%
- ROUGE-L F gen vs ref: tất cả 0.446; pred = y (2171 mẫu) 0.570; pred ≠ y 0.361
- bge-m3: không chạy (thêm --emb, cần Ollama đang chạy)
- Mẫu gen bị coi là ngược kịch bản (C7 áp dụng): 45.5%; trong đó đạt C7: 99.6%

Số lạ (C3) hay gặp trong gen: `2/2023` (3), `13` (1), `67` (1)
