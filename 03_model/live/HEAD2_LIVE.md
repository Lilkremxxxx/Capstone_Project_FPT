# Head 2 cho live benchmark (đêm 26→27/10/2026)

**Cập nhật 27/10 sáng (người dùng duyệt):**
- §8 đã ghi (`032b42d`, `855452c`).
- 22, 23, 26/10 đã niêm phong bổ sung `team_h2_raw.json`; DB có đủ 141 lời giải thích.
- Lịch hằng ngày: task PC1 `FinSTAR_TeamH2` 06:30 (`run_h2_cron.ps1`).
- Phần dưới là ghi chú đêm 27/10, giữ nguyên để tra lại.

## Ghi chú đêm 27/10: đã chạy, chưa đưa vào benchmark

Đã có lời giải thích cho 141 mẫu (47 mã × 22, 23, 26/10). Chưa gửi lên minipc, chưa niêm phong, chưa sửa PROTOCOL.
PROTOCOL §8 ghi: "khi có [pipeline lời giải thích] sẽ ghi ở mục này trước khi dùng", nên cần người dùng duyệt trước.

## Cách chạy

1. **Fact sheet:** minipc `h2_facts/build_day.sh <t>` (khoảng 7 phút, chỉ CPU, chỉ đọc DB).
   - Đã sửa 1 dòng `scripts/build_fact_sheets.py`: file `live/fact_sheets_<t>.parquet` có thêm cột `selected_facts_json` (cờ ngược kịch bản cho C7).
   - Đã dựng lại 26/10: chữ fact sheet y hệt bản trước.
2. **Sinh + chấm:** PC1 `gen_live_h2.py` (GPU, LoRA q15b_ck800, sha kiểm khi chạy).
   - Prompt như lúc train. Kịch bản = nhãn MHQc_live trong `team.json`. Greedy, max 480 token, repetition_penalty 1,05.
   - **Lô 8 trong từng phiên.**
   - Chấm C1–C7 (`12_l2_audit`). Bộ kiểm chứng E3: trượt C2/C3/C4 thì thay bằng câu từ chối `[KHÔNG ĐỦ BẰNG CHỨNG] …`.
   - Ghi `explanations/<t>.parquet` và `team_predictions/<t>/team_with_expl.json`. File này = `team.json` + `explanation` + `explanation_model`, `lora_sha256`, `fact_sheets_sha256`, `gen`.
3. **Một lệnh cho một phiên:** `pwsh -File run_h2_day.ps1 -T <t>`. Lệnh này gọi bước 1 qua ssh, rồi bước 2. Log ghi vào `h2_day.log`.

## Kết quả (`explanations/REPORT_2026-10-22_2026-10-26.md`)

| Phiên | Đạt C1–C7 | C3 (số có trong fact sheet) | Bị loại (E3) | Ngược kịch bản / đạt C7 |
|---|---|---|---|---|
| 22/10 | 100% | 100% | 0% | 11 / 100% |
| 23/10 | 95,7% | 100% | 0% | 10 / 90% |
| 26/10 | 97,9% | 100% | 0% | 12 / 100% |
| **Tất cả 141** | **97,9%** | 100% | 0% | |

- Trên val, cùng LoRA này đạt 98,0% (A0_base), nên trên phiên mới chất lượng giữ nguyên.
- 3 mẫu trượt:
  - PVD (23/10 và 26/10): C5 văn phong; câu "Ban Tổng Giám đốc chịu trách nhiệm…" lấy từ MD&A.
  - SHB 23/10: C7, phần kết luận không nói rõ tín hiệu ngược kịch bản.

## Phát hiện: sinh theo lô làm chữ phụ thuộc mẫu đi cùng lô

- **Lô 8, trộn 141 mẫu của 3 phiên:** 26/10 chỉ trùng chữ 15/47 mẫu so với khi sinh riêng phiên đó. Do padding trái, các con số bf16 lệch nhẹ.
- **Lô 1:** chạy lại thì y hệt (47/47). Nhưng bịa số nhiều hơn: C3 trượt 7/141 (5% bị loại), lô 8 trượt 0/141. Đây chỉ là quan sát trên 141 mẫu, không dùng để chọn trên val.
- **Đã chốt lô 8 nhưng luôn sinh theo từng phiên.**
  - Chạy riêng 26/10 ba lần: y hệt 47/47.
  - Chạy gộp 3 ngày so với chạy riêng 26/10: y hệt 47/47.
  - Lô 8 cũng là cấu hình đã chấm trên val.
- Các bản thử (`explanations_bs8/`, `explanations_bs1/`, `explanations_prev/`, `dry*`) đã xoá 27/10 (người dùng đồng ý). Số liệu ở trên là bản ghi còn lại; muốn xem lại thì chạy `run_h2_cron.ps1 -Dry`.

## Cần bạn quyết (sáng 27/10)

1. **Duyệt dòng §8 dưới đây.** Đây là điều kiện để dùng lời giải thích. Muốn phiên 27/10 có lời giải thích thì phải duyệt trước **21:00 hôm nay**.
2. **Phiên đã niêm phong 22, 23, 26/10** (26/10 niêm phong lúc 07:30 với `explanation = null`):
   - **(a, đề xuất)** Niêm phong bổ sung một file riêng `team_h2_raw.json` (= `team_with_expl.json`) cho mỗi phiên.
     - `score.py` bỏ qua file `_raw.json`, nên head 1 không bị tính hai lần. `team.json` đã niêm phong giữ nguyên.
     - Cần sửa `seal_backfill.py` để nhận tên file: `ADD = sys.argv[2] if len(sys.argv) > 2 else "team.json"`.
     - **Cũng phải sửa `publish_db.py`** (đã đọc 27/10). Nó bỏ qua mọi file `_raw.json`, nên lời giải thích sẽ không vào `benchmark.predictions` / `v_compare`. Thêm khoảng 3 dòng: nếu phiên có `team_h2_raw.json` thì lấy `explanation` ở đó điền cho các dòng `system = 'team'`.
     - Lời giải thích dùng dữ liệu đến đúng ngày t (fact sheet dựng lại chỉ với dữ liệu đến t ra y hệt), nhưng được sinh sau. Ghi rõ điều này ở §8.
   - **(b)** Chỉ có lời giải thích từ phiên 27/10.
3. **Giờ chạy head 2 hằng ngày** (GPU khoảng 2 phút, minipc khoảng 7 phút):
   - **(a)** Nối ngay sau head 1 lúc 21:00. Sẽ giật nếu bạn đang chơi game lúc đó.
     - Nếu lúc 21:00 DB chưa đủ dữ liệu phiên t, `build_day.sh` thoát mã 2. Khi đó phiên t gửi đi **không có lời giải thích**, chỉ chạy bù tay mới có lại.
   - **(b)** Task riêng lúc 06:30 sáng hôm sau, trước khi niêm phong 07:30. PC1 phải bật, nhưng DB chắc chắn đã đủ dữ liệu, và không trùng giờ chơi game.
   - **Chưa thử:** nhánh dựng fact sheet mới qua ssh → mã thoát → scp. Bản chạy thử 26/10 rơi vào nhánh "file đã có → thoát 0".
     - Bằng chứng nhánh dựng mới chạy được: `build_day.sh 2026-10-26` lúc 01:08 đêm nay dựng đủ.
     - Phiên 27/10 sẽ là lần chạy thật đầu tiên. Nên xem `h2_day.log` sau lần đó.
   - Khoá phụ mới trong `team_with_expl.json` (`explanation_model`, `lora_sha256`, `fact_sheets_sha256`, `gen`, `env`) không ảnh hưởng gì: `score.py` và `publish_db.py` chỉ đọc `js["predictions"]` và `x.get("explanation")`.
   - Đoạn sửa `run_daily.ps1` cho (a), đặt giữa bước dự báo và bước `scp`:

   ```powershell
   & pwsh -NoProfile -File "$PSScriptRoot\run_h2_day.ps1" -T $T
   $f = "team.json"; if ($LASTEXITCODE -eq 0) { $f = "team_with_expl.json" } else { say "head 2 lỗi: gửi team.json không có lời giải thích" }
   scp -q "team_predictions/$T/$f" "minipc:lb_runner/live_benchmark/predictions/$T/team.json"
   ```

## Bản nháp dòng PROTOCOL §8

- 27/10/2026, trước lần đầu dùng lời giải thích của hệ `team` (người dùng duyệt 27/10): pipeline head 2.
  - **Fact sheet:** chạy lại chuỗi GT v12 (theo luật, không LLM) với dữ liệu DB đến ngày t. Tin chỉ lấy đến 14:15 ngày t. Code ở minipc `FPT_Capstone/New_method_training/Seperate_task/b2/h2_facts/` (`build_day.sh`).
    - Kiểm: dựng lại 79.676 fact sheet cũ, khớp 100% v4_4.
    - Fact sheet 22, 23/10 dựng lại chỉ với dữ liệu đến hôm đó: y hệt.
  - **Sinh:** PC1, LoRA ck800 (sha ở trên), prompt như lúc train, kịch bản = nhãn head 1 trong `team.json`. Greedy, lô 8 trong từng phiên. Chạy lại trên PC1, cùng môi trường (unsloth 2026.10.6, transformers 5.17.0, torch 2.11.0+cu128; ghi ở trường `env`) và cùng 47 mã, cho ra y hệt chữ.
  - **Bộ kiểm chứng:** C1–C7 (`12_l2_audit.py`). Trượt C2/C3/C4 (sai số liệu / mã / tiêu đề) thì thay bằng câu từ chối `[KHÔNG ĐỦ BẰNG CHỨNG] …`.
  - **Ghi:** trường `explanation` của `team.json`, cùng `lora_sha256` và `fact_sheets_sha256`.
  - **Hạn chế đã biết:**
    - BCTC dừng ở Q2/2026 (cũ);
    - sự kiện rủi ro HOSE chỉ đến 02/10;
    - tin 26/09–21/10 không có;
    - số liệu HĐQT trong ESG sai khoảng 38% so với PDF (T-009).
  - **Phiên 22, 23, 26/10:** (theo quyết định 2).

> **Đính chính 27/10/2026 (T-032):** nhãn `FLAT` trong `team.json` 22, 23, 26/10 thực ra là DOWN (lỗi tên lớp p_down ↔ p_flat), nên lời giải thích của các mã đó được viết theo kịch bản ĐI NGANG. Đã sửa từ phiên 27/10 (PROTOCOL §8, `fc0ee74`).

## 28/10/2026: đổi LoRA sang `q15b_ck1872` từ phiên 28/10 (PROTOCOL §8)

- `gen_live_h2.py`: `RUN = runs/t1/h2/q15b_ck1872`, sha `0b257e72…`; tiêu đề báo cáo và `explanation_model` lấy theo `RUN.name`.
- Chấm thử trước khi đổi (`eval_live_lora.py`, kịch bản = nhãn đã sửa T-032, ghi `eval_live/<run>/`): 188 mẫu 22–27/10, ck800 97,3% → ck1872 98,9%; C7 mẫu UP ngược kịch bản 41/44 → 44/44.
- Lưu ý: số 97,9% ở trên (141 mẫu) là ck800 với kịch bản bị đổi chỗ (DOWN viết thành ĐI NGANG). Cùng kịch bản đúng thì ck800 được 97,3%.
