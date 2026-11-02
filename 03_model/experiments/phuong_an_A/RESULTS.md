# Phương án A (T-030): head 2 biết xác suất head 1 và ý kiến từng nguồn — LUẬT CHỐT TRƯỚC (26/10/2026, ghi trước khi chạy)

**Vì sao:** người dùng chọn 26/10 (thay cho Transformer kết hợp head 1, §44 bậc 3). Xác suất cuối vẫn là MHQc. Head 2 chỉ dùng thêm thông tin để viết giải thích.

**Bước A0, không train lại** (rẻ, làm trước):
- LoRA `q15b_ck800` (bản dùng cho live) chỉ đọc `fact_sheet_vi` dạng các dòng `- (góc nhìn; chiều) dữ kiện`.
- Thêm 2 dòng **cùng khuôn đó** vào cuối fact sheet, để model coi như dữ kiện:
  1. `- (hiện tại; <chiều>) Mô hình dự báo: xác suất tăng X%, đi ngang Y%, giảm Z%, độ chắc <thấp|trung bình|cao>`.
     - Chiều = + nếu p_up > p_down + 0,03; − nếu ngược lại; "trung tính" nếu chênh nhỏ hơn.
     - Độ chắc theo max p so với ngưỡng tam phân vị trên dòng fit (F2023 + F2024).
  2. `- (hiện tại; trung tính) Tín hiệu theo nguồn: giá–kỹ thuật <…>; dòng tiền <…>; tin tức <…>; sự kiện <…>; vĩ mô <…>`.
     - Mỗi nguồn: "nghiêng tăng" nếu hạng ngoài mẫu > 0,6; "nghiêng giảm" nếu < 0,4; còn lại "trung tính".
     - Điểm lấy từ `EXP_<nguồn>_Fval` (§44b, ngoài mẫu).
- Xác suất: `MHQc_live` Fval, hiệu chỉnh **chỉ fit trên F2023 + F2024** (không dùng bản fit cả 3 fold, vì bản đó đã thấy Fval).
- **Hai nhánh, cùng 200 mẫu val** (`train_h2.gen_split`, seed 0), cùng LoRA, cùng bảng v4_4. Kịch bản của cả hai = nhãn của MHQc_live (lớp có xác suất cao nhất):
  - **A0_base**: fact sheet gốc.
  - **A0_plus**: fact sheet + 2 dòng.
- **Số báo:**
  - C1–C7 (`t1/eval_head2.py`), ROUGE-L, bge-m3.
  - **Tỷ lệ nhắc**: lời giải thích có "mô hình", "xác suất" hoặc "tín hiệu theo nguồn".
  - **Khớp độ chắc**: tỷ lệ có từ thận trọng ("thận trọng", "chưa rõ", "giằng co", "độ chắc thấp", "chưa chắc") ở nhóm độ chắc thấp so với nhóm cao.
- **Luật:**
  - A0_plus **dùng được** nếu C1–C7 đạt ≥ A0_base − 2 điểm % và tỷ lệ nhắc ≥ 50%.
  - Nếu không đạt: kết luận "chỉ thêm dữ kiện thì head 2 không dùng". Muốn dùng phải train lại với lời giải thích mẫu có nhắc độ chắc, việc này cần viết lại GT, nằm ngoài phạm vi hiện tại.
  - Live benchmark **không đổi** (PROTOCOL §8 đã chốt fact sheet gốc).

## Kết quả A0 (26/10/2026, PC1, xong 19:58): KHÔNG ĐẠT

LoRA `q15b_ck800`, 200 mẫu val, kịch bản = nhãn MHQc_live (hiệu chỉnh fit F2023 + F2024). Run: `Training_model/runs/t1/h2/{A0_base,A0_plus}/head2_val.md`.

| | Đạt C1–C7 | C7 (trung thực) | C7 trên mẫu ngược kịch bản (35 mẫu) | ROUGE-L | bge-m3 | Nhắc mô hình / xác suất | Nhắc tín hiệu theo nguồn |
|---|---|---|---|---|---|---|---|
| A0_base | **98,0%** | 99,0% | 94,3% | 0,434 | 0,889 | 0,5% | 0% |
| A0_plus | 89,0% | 89,0% | **37,1%** | 0,417 | 0,884 | **40,5%** | 33,5% |

Tỷ lệ có từ thận trọng theo độ chắc (thấp / trung bình / cao):
- base: 29,5% / 33,3% / 21,0%;
- plus: 30,8% / 35,0% / 22,6%.

Hai nhánh gần như không khác nhau.

- **Không đạt luật:** C1–C7 giảm 9 điểm % (ngưỡng −2), và tỷ lệ nhắc 40,5% < 50%.
- **Vì sao hỏng:** ở các mẫu mà dữ kiện ngược kịch bản, model dùng dòng "tín hiệu theo nguồn" làm bằng chứng ủng hộ kịch bản và bỏ phần thừa nhận yếu tố ngược chiều. C7 ở các mẫu này giảm từ 94% xuống 37%. Model cũng **không** đổi giọng theo độ chắc.
- **Đọc:** LoRA đã học viết theo các dữ kiện trong fact sheet. Thêm dòng mới thì model chép vào, nhưng không biết dùng đúng, vì lời giải thích mẫu lúc train không bao giờ nhắc độ chắc hay ý kiến từng nguồn. Muốn head 2 dùng xác suất head 1 thì phải **train lại với lời giải thích mẫu có nhắc độ chắc**. Việc này cần viết lại GT bằng LLM, nằm ngoài phạm vi hiện tại.
- **Quyết định theo luật:** live benchmark và head 2 giữ fact sheet gốc. Phương án A dừng ở A0; kết quả này dùng làm ablation head 2 ("có / không đưa xác suất head 1 vào prompt").

> **Đính chính 27/10/2026:** A0 (cả A0_base và A0_plus) dùng `preds_mhqc_live_val.parquet` bị đổi chỗ p_down ↔ p_flat (lỗi tên lớp trong `b2/calibrate.py`, T-032). Kịch bản "ĐI NGANG" của A0 thực ra là dự báo GIẢM, và dòng "xác suất … đi ngang Y%, giảm Z%" của A0_plus bị đổi số. Hai nhánh cùng lỗi nên hướng so sánh vẫn giữ. Bản sửa nằm ở `preds_mhqc_live_val.parquet` mới (bản cũ: `*_swapped.parquet`); mốc val sửa là `runs/t1/h2/A0_fix`.
