# 02 — Test một lần, live benchmark và viết báo cáo

**Status:** in-progress | **Started:** 2026-10-28 | **Ended:** -

## Goal
- Live benchmark chạy đều mỗi phiên với model cuối (head 1 MHQc_live, head 2 `q15b_ck1872`) tới khoảng 18/12/2026.
- Viết kết quả theo 3 trụ (D4): đánh giá chặt chẽ, tín hiệu "không giao dịch", giải thích có kiểm chứng.
- Báo cáo chính luôn khớp model đang chạy: `../BAO_CAO_CHINH.md`.

## Scope
- **In:**
  - chỉ dự đoán mã so với thị trường (người dùng chốt 28/10);
  - mọi số mới chỉ trên dev / inner / val / live, ghi rõ "không có số test";
  - mọi thay đổi hệ `team` ghi PROTOCOL §8 trước khi dùng.
- **Out:**
  - đọc lại test (đã dùng hết cho cả hai head);
  - dự đoán xu hướng thị trường, giá của chính mã (T-033 phần giá, T-034);
  - viết lại GT, train lại head 1.

## Tasks
- Phase này: T-011, T-027, T-031 … T-036 (`../task_board.md`).
- Chuyển từ phase 01 (tuỳ chọn, máy 3050): T-003, T-010. Còn mở từ 01: T-008, T-012, T-015, T-023, T-025.

## Work log
- 2026-10-28 [claude-code] Mở phase (đóng 01, xem dòng cuối của `01_tach_head_4_may.md`). Các việc 27–28/10 về test một lần, T-032, chữ hiển thị, T-036 đã ghi ở work log của 01.
- 2026-10-28 [claude-code] Đổi head 2 live sang `q15b_ck1872` (người dùng "Ok, bạn làm luôn đi"):
  - chép LoRA sang `Training_model/runs/t1/h2/q15b_ck1872/` (sha `0b257e72…`);
  - `b2/gen_live_h2.py` trỏ sang thư mục đó; tiêu đề báo cáo và `explanation_model` lấy theo tên run;
  - kiểm: chạy lại phiên 27/10 bằng script đã sửa ra y hệt bản chấm thử (47/47), meta đúng sha;
  - PROTOCOL §8 commit `5f6a12d` (từ phiên 28/10, sinh 06:30 ngày 29/10); `team/gen_live_h2.py` trên minipc cùng sha `456a8e60…`;
  - ghi chú ở `FROZEN.md` ("SAU TEST"), `report_test.md`, `b2/HEAD2_LIVE.md`, `Project_proposal.md` (Pipeline, Status, Changelog).
  - Why: ck1872 tốt hơn ck800 trên inner, val (99,5% so với 97,5%) và live (98,9% so với 97,3%); đúng "bản 1 epoch" mà PROTOCOL mục 4 ghi từ đầu.
- 2026-10-28 [claude-code] Viết báo cáo chính `../BAO_CAO_CHINH.md`: bài toán, dữ liệu v4_4, head 1 MHQc, head 2 ck1872, live benchmark, hạn chế, sha, mốc. Số test (MHQc, ck800) tách khỏi số val / live (ck1872).
- 2026-10-28 [claude-code] Đẩy code + tài liệu lên minipc `~/FPT_Capstone/` (người dùng: "up lên mini PC cả về code ... và process phase"): so md5 từng file, thiếu → chép, khác mà PC1 mới hơn → chép, minipc mới hơn → không chép. 54 file chép (47 mới, 7 cập nhật: `b2/calibrate.py`, `b2/predict_live.py`, `models/MHQc_live/calib.json`, `h2/train_h2.py`, `t1/eval_head2.py`, `Training_model/task_board.md`, `process_phases/14_*.md`), md5 khớp 54/54; 53 file giống, bỏ qua. Không chép `Training_model/process_phases/README.md`: bản minipc mới hơn (có thêm dòng 15 "tin tức cho head 1" của máy zafkiel). Không đụng `Training_model_team/`, `laptop_head1_xs/`, dữ liệu, `runs/` (trừ FROZEN / report_test / head2_test).
- 2026-10-28 [claude-code] Thang model head 2 trên **cùng** 200 mẫu val (bảng v4_1, kịch bản LightGBM, cùng `sample_id` với run 3B; `runs/t1/h2/ladder_v41_{ck800,ck1872}`): 3B 99,5%, 1.5B ck1872 99,0%, 7B 98,0%, 1.5B ck800 97,5%; C7 mẫu ngược kịch bản ck1872 100% (ck800 95,3%). Đính chính câu trả lời trước: ck800 trên kịch bản LightGBM là 98,5% (mẫu v4_4), không phải 98,0%; và các số 3B / 7B cũ là trên mẫu khác. Điền vào `../BAO_CAO_CHINH.md` mục 4.
- 2026-10-28 [claude-code] T-037 đưa model lên web (người dùng chọn A + B, toàn bộ val): web FinSTAR Console (FastAPI + React, minipc `UI_UX/`) đã có trang Benchmark đọc `fin_cap.benchmark` (hệ `team` 188 dòng có lời giải thích) và trang Dự báo chỉ có run giả. (A) Thêm `FE/src/modules/benchmark/components/ForecastCard.tsx` (+ test) vào `StockDetailPage`: dùng API có sẵn `/benchmark/status` + `/benchmark/sessions/{phiên}/{mã}`, không sửa backend; chữ MẠNH HƠN / YẾU HƠN THỊ TRƯỜNG. vitest 18/18, tsc, eslint OK; `deploy/update.sh` 12:35, health ok, 4 service active; chưa commit git (repo `~/FPT_Capstone`). (B) Sinh lời giải thích ck1872 cho 5.296 mẫu val (`runs/t1/h2/web_val_ck1872`) + `b2/push_web_val.py` (tự kiểm trên 200 mẫu: 5.358 dòng, đúng cột MLOps). Không làm hướng C (chạy model theo yêu cầu trên web): minipc không có GPU, service web giới hạn 700 MB.
- 2026-10-28 [claude-code] Xoá run giả `demo_fake_signal` trên web (người dùng "ok xóa đi"): `finstar_app.mlops.runs` id `940d7662…` (DB tự xoá kèm 4.000 dự đoán, 2 chỉ số, 5 sự kiện, 1 artifact) + file `UI_UX/BE/data/artifacts/940d7662…/preds_fake.parquet`. Giữ nhóm "T0 baseline" (giờ không còn run). Sao lưu DB trước đó: `~/backups/finstar-console/finstar_app-20261028-034509.dump`.
- 2026-10-28 [claude-code] Transformer Ops: người dùng tạo token máy (lưu ở `%USERPROFILE%\.finstar_token`, không ghi vào repo). `b2/push_web_val.py --curve` đẩy run "q15b → ck1872 (train 1 epoch)" (nhóm "Head 2 (Qwen2.5-1.5B LoRA)", máy PC1): 85 sự kiện bước 1 → 1.875 (lm, lr, tốc độ mỗi 25 bước + 8 lần inner_lm), DB `finstar_app` kiểm có đủ. Run val (`--push`) chờ PC1 sinh xong.
- 2026-10-28 [claude-code] T-037 xong. Sinh lời giải thích ck1872 cho toàn bộ val (`runs/t1/h2/web_val_ck1872`, 12:31 → 15:49, 2,24 giây/mẫu; một sub agent chỉ đọc log theo dõi): 5.296 mẫu, đạt tất cả C1–C7 **99,3%** (C3 99,9%, C5 99,6%, C7 99,8%), E3 từ chối 0,1% (4 mẫu → câu từ chối), ROUGE-L 0,446; 45,5% mẫu bị coi là ngược kịch bản, trong đó đạt C7 99,6%. Head 1 MHQc_live không ra FLAT (argmax) nên chỉ có lời giải thích UP / DOWN. `push_web_val.py --push` → run `72f70609…` nhóm "FinSTAR cuối": 5.358 dự báo (62 mẫu ngoài head2_mask không có lời giải thích), server chấm val MCC 0,068 [0,043; 0,093], macro F1 0,299, IC 0,110 [0,074; 0,148]; MCC 3 lớp thấp vì không có FLAT, thước đo chính vẫn là AUC UP/DOWN 0,572 (ghi ở sự kiện của run). Trang "Dự báo & giải thích" tự chọn run này (run duy nhất có chỉ số).
- 2026-10-28 [claude-code] Mở web bằng trình duyệt (người dùng đăng nhập) để kiểm:
  - trang "Dự báo & giải thích" tự chọn run `72f70609…`, lời giải thích hiện đủ (FPT 30/06/2025: MẠNH HƠN THỊ TRƯỜNG, khớp xác suất 37/28/35);
  - thẻ "Dự báo FinSTAR" trên trang FPT hiện phiên 27/10/2026 (44,0% / 27,5% / 28,5%, lời giải thích đủ 5 mục);
  - Transformer Ops có bảng xếp hạng (MCC 0,068) và đường loss q15b 1.875 bước;
  - lỗi console duy nhất là CSP chặn script thống kê của Cloudflare, không liên quan.
  - Hai chỗ hiển thị còn lệch trên trang Dự báo: nhãn ghi TĂNG / GIẢM / ĐI NGANG thay vì so với thị trường; dòng "excess dự đoán +0.07%" thực ra là điểm hạng MHQc − 0,5, không phải lợi suất.

- 2026-10-29 [claude-code] **Phiên 28/10 lỡ head 2:**
  - head 1 chạy 21:00:08 (47 mã, DOWN 25 / UP 22);
  - PC1 bị tắt từ menu Start lúc 00:59 ngày 29/10 (sự kiện 1074, Explorer.EXE, "power off") và chỉ bật lại lúc 09:16, nên task `FinSTAR_TeamH2` 06:30 không chạy;
  - seal.py 07:36 niêm phong `team.json` chỉ có nhãn head 1 (lời giải thích null 47/47). Không sửa được file đã niêm phong;
  - `run_h2_cron.ps1` kiểm niêm phong trước khi gửi, nên lượt chạy bù (StartWhenAvailable) chỉ bỏ qua;
  - phiên đầu tiên dùng ck1872 thật sự chuyển thành 29/10 (sinh 06:30 ngày 30/10).
- 2026-10-29 [claude-code] Xử lý sau sự cố + việc nhỏ (người dùng "ok làm luôn đi"):
  - **Chạy bù head 2 phiên 28/10** (`run_h2_day.ps1 -T 2026-10-28`, 09:23 → 09:33, 115 giây sinh): 47 lời giải thích ck1872 (`lora_sha256` `0b257e72…` có trong file), C1–C7 97,9% (46/47, 1 mẫu trượt C6 độ dài), từ chối 0%, mẫu ngược kịch bản đạt C7 23/23. Chỉ để tham khảo: chép vào minipc `live_benchmark/docs/team_20261028_h2_chay_bu.json` (sha `b36d38fd…`), không đụng file niêm phong.
  - **PROTOCOL §8** ghi việc lỡ phiên + bản chạy bù: commit minipc `a422971`.
  - **WakeToRun** bật cho `FinSTAR_TeamDaily` và `FinSTAR_TeamH2` (cứu khi máy ngủ, không cứu khi tắt hẳn).
  - **Web:** trang "Dự báo & giải thích" đổi nhãn sang MẠNH HƠN / YẾU HƠN / NGANG (so với trung vị 48 mã) và đổi "excess dự đoán" thành "điểm xếp hạng" (3 chữ số, kèm chú thích). vitest 42/42, tsc, eslint OK; `deploy/update.sh`, health ok, 5 dịch vụ `finstar-console*` chạy. Commit git minipc nhánh `Web`: `395ac4d` (thẻ dự báo trang mã), `74ce7f9` (nhãn trang Dự báo); chưa push. Không commit 2 file audit chưa theo dõi của người khác và `FE/tsconfig.tsbuildinfo` (do `tsc -b` sinh ra).
  - Thẻ dự báo trang FPT giờ hiện phiên 28/10 với "Chưa có lời giải thích." (đúng với file niêm phong).
  - **Token máy:** bấm "Thu hồi" bị chặn bởi bộ phân loại quyền (ghi vào kho bí mật) → để người dùng tự bấm.
  - Dàn ý chương kết quả D4: `../CHUONG_KET_QUA_DAN_Y.md`.
- 2026-10-29 [claude-code] Người dùng: trang Benchmark "chưa thấy model của Finstar chạy".
  - **Nguyên nhân:** cột FinSTAR có đủ 47/47 cho cả 5 phiên trong DB; chỉ thiếu dòng "bắt đầu chạy lúc", vì `team.json` không có `started_at` (gemini.json có). Bảng xếp hạng trống cho mọi hệ vì chưa phiên nào đủ t+5.
  - **Sửa:** `b2/predict_live.py` ghi thêm `started_at`. Chạy thử phiên 28/10 vào scratchpad: 47 dự đoán giống hệt file niêm phong, chỉ thêm 1 khóa. Đã chép sang minipc; PROTOCOL §8 thêm 1 dòng, chưa commit.
  - **Web (`BenchmarkPage.tsx`):** FinSTAR không có giờ chạy thì ghi "file phiên này không ghi giờ chạy (có từ phiên 29/10)". Sửa đoạn "Khác biệt thông tin": agent chạy 07:30 sáng hôm sau, không phải buổi tối; FinSTAR dùng tin đến 14:15, không có bản cắt theo giờ agent. vitest benchmark 10/10, tsc, eslint OK.
  - **Deploy:** `deploy/update.sh` bị bộ phân loại quyền chặn; người dùng tự chạy (11:54). Đã kiểm: health ok, 5 dịch vụ chạy, trang Benchmark phiên 28/10 hiện dòng FinSTAR mới và đoạn "Khác biệt thông tin" mới. Lỗi console duy nhất là beacon Cloudflare bị CSP chặn (có từ trước). Chưa commit.
- 2026-10-30 [claude-code] **Kết quả chấm đầu tiên + phiên 29/10, 30/10:**
  - Phiên 22/10 chấm lúc 07:39 (1 phiên, chỉ mô tả): `team` đúng 42,6%, `gemini` 38,3%, `naive_flat` 31,9%, `naive_momentum` 23,4%. Log-loss `team` 1,078, `gemini` 1,137. AUC UP/DOWN `team` 0,413 dưới 0,5; phiên này còn lỗi tên lớp T-032.
  - **Phiên 29/10 lỡ head 2:** PC1 tắt 00:12 → 09:35; seal 07:39, lời giải thích null 47/47. Head 1 đúng giờ, `started_at` 21:00:11 đã vào DB.
  - **Phiên 30/10:** PC1 tắt 16:51 → 21:27 nên lỡ task 21:00; task tự chạy lại 21:30:38 bị Windows từ chối (`0x800710E0`). Người dùng yêu cầu chạy bù: head 1 chạy tay 21:34 (47 mã, DOWN 25 / UP 22).
  - **Head 2 phiên 30/10 chạy sớm** bằng `run_h2_cron.ps1` (21:35–21:46): ck1872 47/47, C1–C7 97,9% (PVD trượt C5), từ chối 0%, ngược kịch bản đạt C7 21/21; head 1 và `started_at` giữ nguyên; sha `eaaf80d1…`, chờ niêm phong 07:30 ngày 02/11.
  - PROTOCOL §8 thêm mục 30/10, chưa commit. Board: T-038 xong; T-027, T-032 chuyển Done; mở T-039 → T-044.
  - Cài skill `reverse-engineer-anything` (repo morluto/rea) vào `~/.claude/skills/`, chỉ phần hướng dẫn, chưa cài MCP server.
- 2026-10-30 [claude-code] **T-039, đổi lịch head 2 (người dùng duyệt):**
  - `b2/run_daily.ps1` gọi `run_h2_cron.ps1` ngay sau head 1, trả về mã thoát của head 2; task 06:30 giữ làm dự phòng.
  - Thêm chốt: phiên đã có `team_with_expl.json` thì `run_daily.ps1` bỏ qua, vì chạy lại sau head 2 sẽ ghi đè bản có lời giải thích.
  - Kiểm tra: không lỗi cú pháp; chốt chặn đúng với ssh/scp bị thay bằng hàm báo lỗi; phần nối chạy đúng trên bản sao với head 2 giả (trả về mã 7); `run_h2_cron.ps1` thật tự bỏ qua phiên 29/10 đã niêm phong. **Chưa chạy thật qua Task Scheduler**, chờ tối 02/11.
  - DB đủ dữ liệu trước 21:00: `auto-crawl@ohlcv` xong muộn nhất khoảng 20:21 trong các ngày 27–30/10.
  - Đồng bộ minipc: `b2/run_daily.ps1`, `team/run_daily.ps1`, `team/predict_live.py` (bản này trước đó còn cũ, chưa có `started_at`). PROTOCOL §8 thêm mục, chưa commit.
  - **Đính chính:** task 21:00 không bật StartWhenAvailable, chỉ task 06:30 bật (trước đó ghi cả hai). Chưa rõ cái gì kích hoạt lượt 21:30:38 bị từ chối.
  - Huỷ T-003, T-010 (máy 3050) vì head 2 đã chốt.
- 2026-10-31 [claude-code] **T-045, báo cáo phase theo form journal (người dùng yêu cầu 30/10):**
  - Đọc toàn bộ phase file PC1 + minipc, gom 10 hồ sơ dữ kiện (scratchpad phiên).
  - Benchmark hài hoà head 1 chỉ trên dev (mọi điểm đổi về hạng trong ngày, bootstrap khối 5 phiên, 19 hàng): MHQc 0,5594 [0,5416; 0,5769]; tái lập đúng AUC gốc trong nhật ký. **Không tính số mới trên test** (advisor chốt); bảng test chỉ gồm số đã ghi.
  - Xuất `Final_Capstone/Capstone_Project_FPT/Report/Phase_Reports/`: Phase 3 (20 trang, .docx + .pdf). Phase 1, 2 do agent viết nháp từ hồ sơ.
  - **Phát hiện mới, chưa quyết:** (a) 6/8 cột `mt_*` lấy giá Mỹ cùng ngày, nhìn trước tối đa một phiên Mỹ; MHQc 79 cột (chấm test) có, MHQc_live không; chưa đo riêng. (b) Fact sheet head 2 tính khối ngoại 5/20 phiên gồm phiên t (`v7_feat_market.py` rolling không shift): 8,5% fact sheet train + val, room ngoại 11,0%. Cả hai ghi vào phần hạn chế của báo cáo, chờ người dùng quyết.
  - `ecc:benchmark` đo web/API/build nên không dùng; benchmark theo chuẩn ML tài chính + skill `finstar-eval`. Slide Phase 2 `FinSTAR_DuLieu_v2.pptx` không tìm thấy trên PC1, minipc.
  - Chốt ~02:30: xuất đủ Phase 1 (17 trang), Phase 2 (27), Phase 3 (21); kiểm chéo không còn path / tên nội bộ, số chính khớp; advisor duyệt. Nguồn + hồ sơ ở `Report/Phase_Reports/_src/` (hồ sơ có path nội bộ, không commit nguyên trạng). Chưa commit. Tắt PC1 theo yêu cầu người dùng; PC1 phải bật trước 21:00 ngày 02/11.
  - 01/11: chép 3 báo cáo + `_src/` (61 file, 12 MB) lên minipc `~/FPT_Capstone/Phase_Reports/` theo yêu cầu người dùng. Chưa commit.
- 2026-10-31 [claude-code] Người dùng "tiếp tục đi":
  - Bật StartWhenAvailable cho `FinSTAR_TeamDaily` (theo đề xuất): bật máy muộn trong tối thì tự chạy; bật sang hôm sau thì T = ngày mới, phiên hôm trước vẫn phải chạy tay. Lịch 02/11 giữ nguyên, PROTOCOL §8 đã ghi, chưa commit.
  - **CH2-a trên dev** (`26_10_2026_Data_method/eval_mhqc/coverage_dev.py`, `.md`, `.csv`; không đọc test, ở 100% tái lập đúng `auc.csv`). Mỗi phiên giữ c% mã có |điểm − 0,5| lớn nhất. TB 3 fold, giữ 100% → 20%: AUC 0,561 → 0,594; đúng chiều 54,4% → 58,1%; chênh lợi suất +0,44 → +0,82 điểm %. AUC tăng so với 100% khi giữ 20%: F2023 +0,009 [−0,026; +0,043], F2024 +0,059 [+0,031; +0,086], Fval +0,030 [−0,007; +0,066]. Tỷ lệ ĐI NGANG không đổi (giữ 25,9%, bỏ 27,6%).
  - Lượt chạy đầu sai đơn vị chênh lợi suất (nhân 100 thừa, ra +43), đã sửa: `excess_return_5d` vốn ở %.
  - **CH1-b, CH1-c, CH3-e** gom vào `../CHUONG_KET_QUA_BANG.md`, không chạy lại model. Động lượng 5 phiên AUC 0,495 (`eval_mhqc/momentum_dev.py`, số mới trên dev). Nhãn v4_1 và v4_4 trùng hoàn toàn trên dev (65.717 dòng). CH3-e trên 5.296 mẫu val ck1872: trượt C5 20, C7 9, C6 7, C3 4; ví dụ chọn theo luật mẫu đầu tiên trong nhóm.
  - Sửa sau khi advisor đọc: so chênh lợi suất dev với test phải cùng cách tính. Nhóm 20% cao − 20% thấp mỗi phiên: dev +0,90 / +0,48 / +0,76 (TB +0,71), test +0,17 (NK dòng 967). Một cách tính phí: 0,4% khứ hồi mỗi chân, hai chân khoảng 0,8%. Sửa ghi chú bvol và ghi rõ biến thể `cls` trong `CHUONG_KET_QUA_BANG.md`.
  - **Bản nháp chương kết quả:** `../CHUONG_KET_QUA.md`, 3 trụ + live + hạn chế, chỉ dùng số đã có nguồn. Việc còn thiếu ghi cuối file.
  - T-041 xong: commit `fe33e63` (`~/lb_runner`), `47b453c` (nhánh `Web`), chưa push.
  - Đăng bản nháp chương thành trang riêng tư để gửi nhóm: https://claude.ai/artifact/LXXJAhGecpJ2x8hQBGLtXn (dựng từ `CHUONG_KET_QUA.md`, chưa chia sẻ). Hai quyết định 31/10 ghi ở mục Decisions.
- 2026-11-01 [claude-code] Người dùng nhờ chạy lại bản hôm trước. Kiểm: phiên 30/10 đã đủ (47/47, ck1872), chỉ 29/10 thiếu lời giải thích. Chạy bù `run_h2_day.ps1 -T 2026-10-29` (11:12–11:21): ck1872 47/47, C1–C7 97,9% (PVD trượt C5), từ chối 0%, ngược kịch bản đạt C7 19/19. Chỉ để tham khảo: minipc `live_benchmark/docs/team_20261029_h2_chay_bu.json` (sha `a14e4cd1…`), file niêm phong không đổi (`ad56d231…`). PROTOCOL §8 thêm mục, chưa commit.
- 2026-11-02 [claude-code] Người dùng hỏi vì sao FinSTAR và agent chỉ dự đoán 20/48 mã; rà toàn bộ web.
  - **Không thiếu mã:** 7 phiên, mọi hệ 47/47, trừ Gemini 23/10 (0/47, đã loại khỏi chấm). 20 và 18 là số mã **đoán đúng** phiên 22/10 (`Kết quả = FinSTAR đúng / Agent đúng` trên web). 47 mã vì ITA bị loại khỏi live; trang thị trường và trang dự đoán vẫn 48.
  - **Đối chiếu:** 38 file khớp ledger cả 2 bản chép; 1.269 dòng file = DB (nhãn, xác suất, lời giải thích, sha); nhãn thật tính lại khớp; trên web bấm đủ 7 × 47: 329 dòng mở được. Lời giải thích FinSTAR 235/329 trên web (thiếu 28, 29/10 đúng như đã ghi); Agent đủ 282/282, tính cả phiên 26/10 (bộ đếm báo 46 vì HAG có chữ "Chưa").
  - **Nhãn sai tên lớp ảnh hưởng số:** điểm chính thức 22/10 là 20/47, 23/10 là 15/47 (35/94 = 37,2%). Nếu đọc nhãn đã sửa tên (tham khảo, không phải điểm chính thức): 16/47 và 24/47 (40/94 = 42,6%).
  - T-040 xong. Phát hiện lỗi hiển thị (T-047), số fact sheet nghi sai (T-048). 5 lời giải thích trùng chữ giữa hai phiên liền nhau (BID, MBB, VCB 22→23/10; POW, VNM 23→26/10): fact sheet giống nhau + sinh greedy, không phải lỗi hiển thị.
  - Sửa `status.py` dòng 38 (`j.get('wall_s', '?')`): `KeyError` do `started_at` thêm vào `team.json` từ 29/10 làm khâu kiểm tra 07:30 mù từ đó; chạy lại đủ báo cáo. Chưa commit, có hiệu lực từ 07:30 ngày 03/11.
  - Task 06:30 bị lỡ khi PC1 tắt đã tự chạy lúc 12:00 ngày 02/11 (`cron không có phiên chờ head 2`): StartWhenAvailable của task này hoạt động.
  - Người dùng duyệt T-047. Sửa trên minipc `UI_UX/FE/src/modules/benchmark/`: ★ chỉ hiện khi đủ 40 phiên; câu so FinSTAR với Agent trên phiên chung; bộ lọc Kết quả về "Tất cả" khi đổi phiên, thêm dòng "Đang hiện n/N mã"; ghi chú lỗi tên lớp ở phiên 22, 23, 26/10; thẻ dự báo ghi 47 mã. 4 test mới đỏ trước khi sửa; sau sửa FE 45/45, tsc và eslint sạch. Người dùng deploy 12:52; kiểm trên web thật: không còn ★ nào, câu so phiên chung hiện 4,3 điểm %, phiên 22/10 lọc FinSTAR đúng hiện "20/47 mã theo bộ lọc", đổi sang 23/10 bộ lọc tự về Tất cả, ghi chú chỉ ở 22, 23, 26/10, thẻ FPT ghi 47 mã. Chương kết quả mục live vẫn ghi "mới chấm 1 phiên", cần cập nhật.
  - Làm nốt: ẩn khoảng tin cậy rộng 0 (`interval` trong `api.ts`), test đỏ rồi xanh, FE 45/45, tsc và eslint sạch. Commit `555db92` trên nhánh `Web`, chưa push. Người dùng deploy lần 2 lúc 13:24; web thật đã ẩn khoảng rộng 0. Kiểm điện thoại rộng 390px bằng cửa sổ nhỏ trên web thật: benchmark, thẻ FPT, trang dự đoán không tràn ngang; menu bên chuyển thành menu dưới; khối so sánh xếp dọc. Chỉ đo kích thước, không chụp được màn hình, chưa thử máy thật.
- 2026-11-02 [claude-code] T-049: dựng 10 mẫu slide Phase 3 từ deck Phase 2 (17 slide, 4 phần: mô hình chung T1, head 1, head 2, đánh giá và chạy thật). Người dùng chọn Mẫu 09 → bản chính thức `Report/FinSTAR_GiaiDoan3_TrainModel.pptx` + `.pdf`; số live chốt 02/11: 7 phiên niêm phong, 2 phiên đã chấm, chỉ mô tả. Người dùng xác nhận xoá 9 mẫu còn lại + file xem nhanh; giữ `Mau_09`. Chưa commit.
- 2026-11-02 [claude-code] T-049: làm lại deck theo góp ý người dùng → `Report/FinSTAR_GiaiDoan3_TrainModel_v2.pptx` + `.pdf`, 21 slide: Hướng 1 (LLM fine-tune làm cả hai việc, thua mốc LightGBM, cải tiến 5 lần), Hướng 2 head 1 LightGBM, head 2 LLM fine-tune, slide chỉ số/cách đánh giá/output. Quét 1.149 chuỗi: 0 mã nội bộ. Bản 17 slide cũ không bị ghi đè. Chưa mở bằng PowerPoint thật, chưa commit.
- 2026-11-02 [claude-code] Người dùng hỏi nhận xét toàn dự án. Đọc proposal, 3 task board, phase 01–14 + 02, FROZEN / report_test / BAO_CAO_CHINH / CHUONG_KET_QUA, paper, Report, tests. Trả lời trong chat 12 điểm: T-046(a) cần ghi rõ ở mọi báo cáo; 3 lớp trong đề bài so với 2 lớp hệ thật; "bám dữ kiện" chỉ là bám fact sheet; E4 nên làm 30–50 mẫu; thiếu test cột cấm; khoá riêng `b2/minipc_h2_key.txt` nằm trong thư mục đồng bộ; paper chưa có kết quả model cuối; README Final_Capstone 1 dòng; Training_model không git; chưa ghi survivorship / ITA. Chưa sửa gì, chờ người dùng chọn việc.
- 2026-11-02 [claude-code] T-050: dọn thư mục và dựng `main` bản cuối, hỏi advisor trước khi làm.
  - Git: `crawl_bctc` thêm 12 commit (code, tài liệu; 787 MB dữ liệu kiểm toán để lại trên máy), `Web` thêm 8 commit + 4 commit web cũ, `lb_runner` commit tại minipc 2 file. Không commit 4.561 file xoá của `BCTC_Crawler` và 64 file xoá của minipc `Web`, chờ người dùng.
  - `main` trong `D:\fc_build`: gộp thật `crawl_bctc`, `Tuan`, `Web`, `news` (không có commit rỗng), xếp lại bằng `git mv`, code `Training_model` + `New_method_training` chép riêng không kèm dữ liệu, không kèm `minipc_h2_key.txt`. Lọc 100 MB dữ liệu thô khỏi commit chưa push.
  - `python main.py`: clone sạch + venv mới chạy được, không cần DB. Head 1 khớp file niêm phong cả 7 phiên (22–26/10 so xác suất UP vì tên lớp sai, 27–30/10 so cả nhãn). `--generate` trên PC1: 47/47 lời giải thích phiên 30/10 khớp nguyên văn bản niêm phong, 106 giây, C1–C7 97,9%. Test 17 đạt, 9 bỏ qua vì thiếu bảng train. Sửa lỗi pip trên Windows không đọc được chữ tiếng Việt trong `requirements.txt`.
  - Sao lưu các thư mục sắp dọn lên minipc: `pc1_upload_20261102/pc1_folders_20261102.tar`, 1,29 GB, md5 khớp. Danh sách: `thu_muc_da_don.md`.
  - Người dùng duyệt: push `main` (fast-forward, 3 → 204 commit), xoá 6 mục ở thư mục gốc, thay `Final_Capstone` bằng clone của `main`, commit 4.561 file xoá trên `crawl_bctc` và 64 file xoá trên `Web`. Đã làm xong; web vẫn trả 200. Lịch 21:00 không đổi. Còn lại: `Capstone_Project_FPT/.pytest_cache` khoá quyền; `D:c_*` là thư mục tạm, công cụ không cho xoá ở gốc ổ.
- 2026-11-02 [claude-code] T-051: lọc .md, người dùng duyệt danh sách, hỏi advisor trước khi làm.
  - `Final_Capstone`: 259 → 176 file `.md`, không còn file trùng y hệt. Xoá 58 file trùng, gộp 7 nhóm cùng loại, bỏ `_src/dossier` + `phase1_body` + `PROGRESS`, chuyển 4 file PLAN/REVIEW sang `process_phases/training/`. Lỗi của mình: lệnh xoá thư mục `BCTC_minipc` kéo theo 30 file không phải .md, 22 file trong đó không có bản khác; đã khôi phục về `02_data/bctc/BCTC_Process/`, nội dung khớp bản gốc (chỉ khác kiểu xuống dòng). `python main.py`, test 17 đạt, 9 bỏ qua. 5 file báo cáo ở thư mục gốc giữ nguyên theo chọn của người dùng.
  - Knowledge_OS (`capstone-project`): xoá 21 thẻ model mẫu, upload 9 tài liệu `FINAL--` (00 là `FINSTAR_BAN_CUOI.md`), đặt mô tả dự án, 10 quyết định `approved` nối `DERIVED_FROM` về mục nguồn. Hệ không có cờ node chính và không dùng vector khi tìm kiếm (tìm theo từ khoá); MCP đã trả đúng quyết định và tài liệu `FINAL--`. Worker GPU embed xong 9/9 tài liệu (244 đoạn) lúc 19:43, kết quả chỉ nằm trong job; dừng thêm 2 `llama-server` còn sót để trả GPU cho lịch 21:00 (729 MiB).

## Decisions
- 2026-10-28: chỉ giữ "mã so với thị trường"; không đổi data, không train lại head 1, không làm lại GT (kiểm `run_mh_ext.labels` + câu kịch bản + cách GT nhắc VN-Index).
- 2026-10-28: head 2 live = `q15b_ck1872` từ phiên 28/10; số test 97,4% vẫn là của ck800.
- 2026-10-28: T-031 (luật chặn C7) huỷ vì ck1872 đạt 79/79 mẫu UP ngược kịch bản; mở lại nếu live trượt.
- 2026-10-30: head 2 live chạy ngay sau head 1 từ phiên 02/11, task 06:30 giữ làm dự phòng (T-039, người dùng duyệt).
- 2026-10-31: đổi trụ 2 thành "lọc theo độ rõ của điểm", không gắn với ĐI NGANG (người dùng duyệt).
- 2026-10-31: không cắt `MHQc_Ftest.parquet` theo độ phủ; trụ 2 chỉ có số dev, để không sinh số test mới (người dùng duyệt).

## Outputs
- `../BAO_CAO_CHINH.md`
- `../CHUONG_KET_QUA_DAN_Y.md` (dàn ý D4), `../CHUONG_KET_QUA_BANG.md` (bảng số), `../CHUONG_KET_QUA.md` (bản nháp)
- `Training_model/runs/t1/h2/q15b_ck1872/`, `New_method_training/Seperate_task/b2/eval_live/`
- PROTOCOL §8 `5f6a12d`

## Issues & risks
- PC1 phải bật và đăng nhập khoảng 21:00–21:15. Từ 31/10 task 21:00 tự chạy bù khi bật máy muộn trong tối; bật sang hôm sau thì phải chạy tay trước giờ niêm phong, không thì phiên thiếu cả `team`. Lần đầu ck1872 vào phép chấm giờ là phiên 30/10: kiểm sau 07:30 ngày 02/11 (T-040).
- Head 1 yếu trên test (KTC chạm 0,5); live dưới 40 phiên chỉ báo mô tả.
- Bản 7B (T-035) vẫn chờ LoRA từ PC2, không ưu tiên.

## Exit criteria / Next phase
- Done when:
  - live benchmark đủ khoảng 40 phiên và có bảng ghép cặp `team` / `gemini` / mốc ngây thơ;
  - chương kết quả D4 xong (bảng CH1 / CH2 / CH3);
  - báo cáo chính khớp model đang chạy.
- Next: 03_bao_ve
