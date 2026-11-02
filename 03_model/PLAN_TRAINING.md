# Plan: Train FinSTAR trên `finstar_gt.ground_truth_final` (4 máy, 2–4 tuần)

> Lập ngày 18/10/2026. Trạng thái: **plan, chưa chạy**. Các con số tốc độ và VRAM là ước lượng, sẽ đo thật ở tuần 1.

## Tóm tắt

- **Dữ liệu:** dùng một bảng duy nhất `finstar_gt.ground_truth_final`. Trên máy chính có thêm bản parquet: `ground_truth_verify/GT_FINAL/ground_truth_final.parquet`, sha256 trong `GT_FINAL_MANIFEST.json`.
- **Cách làm:** dựng baseline và bộ đánh giá chung trước, rồi chạy song song 4 hướng, mỗi hướng một máy.
- **Thời gian:** có mốc cho bản 2 tuần và bản 4 tuần.

## 1. Đề bài

| | Nội dung |
|---|---|
| Dữ liệu | 79.676 dòng × 120 cột. Train 59.889, val 5.358, test 13.959, embargo 470 (không dùng để train) |
| Head 1 | Phân loại 3 lớp `label_direction` (-1 FLAT 26,5%, 0 DOWN 36,2%, 1 UP 37,3%), kèm hồi quy `excess_return_5d` (đơn vị điểm %) |
| Head 2 | Sinh `explanation_vi`. Chỉ tính loss ở dòng `head2_mask` (79.334 dòng; train 59.634). Đầu vào: `fact_sheet_vi` + `kich_ban`. Khi train, `kich_ban` lấy theo nhãn thật; khi suy luận, lấy theo nhãn dự báo |
| Đầu vào số | `ohlcv_window` 60×5, `tabular_feature_vector` 8 + `tabular_mask_vector` 8, `macro_tabular` 12. Trên DB đã là kiểu mảng; trong parquet là chuỗi JSON |
| Lọc chặt hơn (tuỳ chọn) | `head2_mask & ~extra_word_not_in_facts` (74.197 dòng) |
| Kỳ vọng thực tế | Lợi suất vượt trội 5 phiên gần như ngẫu nhiên: đoán theo chiều đa số của 6 dữ kiện chỉ đúng khoảng 50%. Tiêu chí thành công của head 1 là **thắng baseline có ý nghĩa thống kê** (MCC > 0, khoảng tin cậy bootstrap không chứa 0), không phải đạt một mức accuracy cao |

## 2. Hiện trạng code và môi trường (đã kiểm trên PC1)

- **Chưa có code train FinSTAR nào.** Những thứ dùng lại được:
  - `ground_truth_verify/Data_GroundTruth_V2/scripts/12_l2_audit.py`: `audit_one`, `audit_honesty` để chấm C1–C7 cho lời giải thích do model sinh.
  - `ground_truth_verify/GT_FINAL/build_final.py`: định dạng `fact_sheet_vi`, regex kiểm số liệu bám đầu vào.
  - `Final_Capstone/Capstone_Project_FPT/News_Process/News_process/phase_6_scope_and_dual_role_benchmark/`: đã từng dùng `vinai/phobert-base-v2`.
  - Test viết bằng pytest, theo mẫu `ground_truth_verify/Data_GroundTruth_v7_bang/tests/test_v7_bang.py`.
- **PC1 đã có:** torch 2.11+cu128, transformers 5.5 (có `qwen3_5`), peft, trl, accelerate, bitsandbytes 0.50.2, lightgbm, triton.
- **PC1 còn thiếu:**
  - `flash-linear-attention`: thiếu gói này thì phần attention tuyến tính của Qwen3.5 chạy đường torch chậm.
  - `sentence-transformers`.
  - WSL đang hỏng nên không dùng được Unsloth.
- **FinBERT** chỉ có tiếng Anh. Vì vậy thay bằng **PhoBERT-base-v2** (tiếng Việt) hoặc **bge-m3** (đa ngôn ngữ, ngữ cảnh 8k, đã có trong Ollama).

## 3. Bốn hướng thử nghiệm và phân máy

| Hướng | Kiến trúc | Máy | VRAM ước tính | Vai trò |
|---|---|---|---|---|
| **T0: Baseline** | Đoán lớp đa số; LightGBM trên tabular + macro + đặc trưng rút từ OHLCV; logistic trên chiều của dữ kiện | **3050 4GB** (chủ yếu CPU) | < 2 GB | Ngưỡng tối thiểu. Hướng nào không thắng T0 thì không có giá trị |
| **T1: FinSTAR chính** | Qwen2.5-1.5B + LoRA bf16 (16 GB đủ, không cần lượng tử 4-bit). Encoder patch OHLCV (6 patch) và projector tabular/macro tạo soft token. Chuỗi: `[số] fact_sheet [DECISION] kich_ban explanation`. Head 1 = MLP trên hidden state **tại token DECISION**: CE có trọng số lớp + λ·Huber cho hồi quy. Head 2 = LM loss trên phần lời giải thích, nhân `head2_mask` | **PC1 5060 Ti 16GB** | khoảng 10–13 GB, chuỗi 1.024, gradient checkpointing | Đúng hướng của proposal; là kết quả chính của luận văn |
| **T2: LLM lớn** | Qwen3.5-9B QLoRA 4-bit, chỉ đầu vào chữ: fact sheet + tóm tắt số dạng chữ. Head 1 = sinh token nhãn (hoặc đọc logit của 3 token nhãn). Head 2 = SFT lời giải thích. Train trên khoảng 20k mẫu lấy cân theo nhãn và năm | **PC2 5060 Ti 16GB** | khoảng 12–15 GB, batch 1, tích luỹ gradient 16 | Mức trần chất lượng lời giải thích; kiểm xem model lớn có giúp head 1 không. Dự phòng: Qwen3-8B hoặc Qwen2.5-7B |
| **T3: LSTM + model giải thích** | **T3a:** BiLSTM/GRU trên OHLCV 60×5, ghép MLP trên tabular/macro, ra head 1. **T3b:** Qwen2.5-1.5B QLoRA chỉ chữ, đầu vào `fact_sheet_vi + kich_ban`, đích `explanation_vi` | T3a: **3050** · T3b: **laptop 4060 8GB** | T3a < 2 GB · T3b khoảng 6–7 GB | Kiểu hai tầng tách rời. Model giải thích T3b **dùng chung** cho T3 và T4 |
| **T4: Encoder chữ + LSTM, rồi LLM** | Mã hoá fact sheet bằng PhoBERT-base-v2: mỗi dữ kiện một vector (PhoBERT giới hạn 256 token), gộp 6 vector bằng attention pooling. Hoặc dùng bge-m3 mã hoá cả fact sheet một lần. Fusion với LSTM của T3a ra head 1. Sau đó dùng model giải thích của T3b (hoặc T2) sinh lời giải thích theo nhãn dự báo | Trích embedding: **3050**. Fine-tune PhoBERT và fusion: **laptop 4060** | 4–6 GB | Kiểm xem chữ có giúp head 1 không, khi tách riêng khỏi LLM |

**Ước lượng tốc độ (phỏng đoán, sẽ đo ở tuần 1):**

| Hướng | Một epoch trên train | Kế hoạch |
|---|---|---|
| T1 | khoảng 6–10 giờ | 2–3 epoch |
| T2 (20k mẫu) | khoảng 12–20 giờ | 1 epoch |
| T3b | khoảng 10–14 giờ | 1–2 epoch |
| T3a, LightGBM | vài phút | thoải mái thử nhiều cấu hình |

## 4. Phần dùng chung (làm trước, mọi hướng đều phụ thuộc)

1. **Kéo dữ liệu một lần.** Đọc DB (chỉ đọc) hoặc copy `ground_truth_final.parquet` (398 MB) sang 3 máy còn lại, kèm kiểm sha256 theo manifest. Chia tập cố định: train để học, val để dừng sớm và chọn cấu hình, test chỉ chạy một lần ở cuối.
2. **Gói `Training_model/finstar_train/`:**
   - `data.py`: dataset và collate, tách số và chữ, xử lý mask.
   - `metrics.py`, `eval_head2.py`.
   - `configs/<hướng>.yaml`.
   - Mọi hướng xuất dự đoán cùng một định dạng `preds_<hướng>.parquet`: `sample_id`, `p_flat`, `p_down`, `p_up`, `pred_excess`, `explanation`.
3. **Thước đo head 1:**
   - macro-F1, MCC 3 lớp, accuracy so với lớp đa số;
   - IC (Spearman) của `pred_excess` so với `excess_return_5d`;
   - tất cả kèm khoảng tin cậy bootstrap 1.000 lần, tính theo ngày.
4. **Thước đo head 2** (sinh theo **nhãn dự báo**, đúng như lúc suy luận):
   - tỷ lệ đạt C1–C7 và tỷ lệ số liệu bám đầu vào;
   - ROUGE-L và độ tương đồng bge-m3 so với lời giải thích tham chiếu, trên test có `head2_mask`;
   - tiêu đề có khớp nhãn dự báo không;
   - báo riêng nhóm `nguoc_kich_ban`;
   - đọc mù 100 mẫu cho mỗi hướng tốt nhất;
   - độ trễ suy luận và VRAM.
5. **Ablation:** bỏ chữ, bỏ số, và bỏ từng góc nhìn (`lenses`) trong fact sheet.

## 5. Lịch theo tuần

| Tuần | PC1 (T1) | PC2 (T2) | Laptop 4060 (T3b → T4) | 3050 (T0, T3a, embedding) |
|---|---|---|---|---|
| **1** | Viết `finstar_train`. Chạy thử T1 trên 500 mẫu: kiểm LoRA trên Blackwell, đo tốc độ và VRAM | Cài `flash-linear-attention`; chạy thử Qwen3.5-9B QLoRA 200 bước. **Cổng ngày 3:** chạy không được hoặc chậm hơn 0,2 mẫu/giây thì đổi sang Qwen3-8B / Qwen2.5-7B | Chạy thử T3b 500 mẫu | Chạy T0 đủ, cài bộ đánh giá, trích embedding PhoBERT và bge-m3 cho 79.676 mẫu |
| **2** | T1 chạy 1 (2 epoch, chọn trên val) | T2 chạy 1 (20k mẫu) | T3b train đầy đủ | T3a quét cấu hình (LSTM, GRU, TCN); chấm T0 và T3a trên val |
| **3** | T1 chạy 2: chỉnh λ, trọng số lớp, giảm trọng số loss nhóm `nguoc` (0,5); ablation | T2: đánh giá head 2, sinh lời giải thích cho val | T4: fine-tune PhoBERT, fusion với LSTM; nối với T3b | Chấm head 2 cho T2 và T3b; bootstrap |
| **4** | Chạy test một lần cho mọi hướng; đọc mù; báo cáo so sánh và chọn kiến trúc chốt | Phụ: sinh lời giải thích cho T4/T3a bằng 9B nếu tốt hơn T3b | Phụ: T1 bản QLoRA chạy trên 8GB (kiểm triển khai trên máy yếu) | Gom kết quả, bảng, biểu đồ |

**Bản 2 tuần:** giữ T0, T1, T3a, T3b và bộ đánh giá. T2 chỉ làm SFT lời giải thích trên khoảng 10k mẫu. Bỏ T4. Test chạy ở ngày 12–14.

## 6. Rủi ro

| Rủi ro | Mức | Cách giảm |
|---|---|---|
| Head 1 không thắng baseline (tín hiệu yếu) | **Cao** | Đặt tiêu chí theo khoảng tin cậy từ đầu; báo IC và MCC; trình bày như một kết quả thật của bài toán |
| Qwen3.5-9B (kiến trúc lai) chậm hoặc lỗi khi train trên Windows/Blackwell | Cao | Cổng ngày 3 kèm phương án Qwen3-8B / Qwen2.5-7B; train trên tập con |
| bitsandbytes hoặc kernel 4-bit trên sm_120 + Windows | Trung bình | T1 dùng LoRA bf16, không phụ thuộc bitsandbytes; QLoRA chỉ cần ở T2 và T3b |
| Rò nhãn vào head 1 qua `kich_ban` / lời giải thích | Trung bình | Head 1 chỉ đọc hidden state **tại DECISION**, trước `kich_ban` (causal mask đảm bảo). Thêm test: đổi `kich_ban` thì logit head 1 không đổi |
| Head 2 học câu thừa nhận cố định (31%) và giọng "lý lẽ theo nhãn" | Trung bình | Giảm trọng số nhóm `nguoc`; báo cáo riêng nhóm này; chấm theo nhãn dự báo |
| LM loss lấn át loss phân loại ở T1 | Trung bình | Chỉnh λ trên val; hoặc train 2 pha: head 1 trước, sau đó LoRA cho head 2 |
| PhoBERT giới hạn 256 token | Thấp | Mã hoá từng dữ kiện; hoặc dùng bge-m3 |
| 4 máy lệch môi trường | Thấp | Ghim `requirements.txt` và phiên bản torch/cu128; có test chạy thử khi cài máy |

**Độ phức tạp: Cao**, khoảng 3 tuần làm và chạy cho bản đầy đủ. Mất nhiều công nhất là `finstar_train` cùng encoder số của T1 (khoảng 4–5 ngày) và bộ đánh giá head 2 (khoảng 2 ngày).

## 7. Tiêu chí hoàn thành

- [ ] Có `preds_<hướng>.parquet` trên test cho T0–T3 (thêm T4 nếu theo bản 4 tuần).
- [ ] Có bảng head 1 kèm khoảng tin cậy, trong đó ít nhất một hướng có MCC > 0 với khoảng tin cậy không chứa 0, hoặc kết luận rõ là không thắng được.
- [ ] Có bảng head 2: C1–C7, tỷ lệ số liệu bám đầu vào, ROUGE-L, đọc mù 100 mẫu, báo riêng nhóm `nguoc`.
- [ ] Có ablation chữ / số / từng góc nhìn cho hướng tốt nhất.
- [ ] Chọn được kiến trúc chốt, kèm VRAM và độ trễ suy luận trên 8GB và 4GB.

## 8. Quyết định cần chốt trước khi làm

1. Theo bản **2 tuần** hay **4 tuần**.
2. Đổi FinBERT sang **PhoBERT-base-v2** hay **bge-m3**.
3. Mặt nạ head 2: `head2_mask` (79.334 dòng) hay bản lọc chặt `head2_mask & ~extra_word_not_in_facts` (74.197 dòng).
