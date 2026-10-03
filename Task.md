# Task Tracker: BCTC OCR & Quantitative Financial Auditing Pipeline

## Trạng thái hiện tại — 2026-10-02 (TOÀN BỘ 16/16 MÃ ĐÃ HOÀN TẤT 100%)

- [x] **CỤM MÁY PC_BANG ĐÃ HOÀN TẤT TRỌN VẸN 100%**:
  - **16 / 16 mã cổ phiếu** (CII, DXG, FPT, HAG, HPG, ITA, KBC, MWG, NVL, SBT, VHM, VIC, VNM, DGC, DCM, DPM).
  - **414 / 414 kỳ BCTC (2020 - 2026)** đã được trích xuất Full Text, bóc tách bảng số liệu VAS và xuất Summary CFA.
  - **80 / 80 Checkpoints (5 CP x 16 mã)** đã được Agent 2 Benchmark Evaluator thẩm định toán học độc lập và lưu trữ báo cáo JSON & MD.
- [x] Đã nâng cấp Pipeline hỗ trợ **Parallel 2 luồng (Multi-threading)**:
  1. Hỗ trợ `ThreadPoolExecutor` trong `process_bctc.py` chạy song song 2 trang cùng lúc (`--workers 2`).
  2. Kích hoạt `OLLAMA_NUM_PARALLEL=2` và `OLLAMA_FLASH_ATTENTION=1` trên GPU RTX 5060 Ti.
  3. Tối ưu DPI=130, num_ctx=8192, num_predict=6144, rút ngắn thời gian xử lý mỗi kỳ từ 12 phút xuống ~4.5 - 5 phút.
  4. Đã tạo file hướng dẫn triển khai máy trạm khác tại `prompt_2.md`, `paralle.md` và `parallel.md`.
  5. Đã kích hoạt **Agent 3 (GPU & System Monitor)** chạy ngầm định kỳ 20s ghi nhật ký vào `gpu_monitor.log`.
- [x] CII: 26/26 báo cáo, 282/282 quy tắc (100%), 100% page coverage; Đạt `PASSED_PRODUCTION_READY` ở cả 5/5 checkpoint (20%, 40%, 60%, 80%, 100%).
- [x] DXG: Đã hoàn tất toàn bộ 26/26 báo cáo (100% mã). Agent 2 đã hoàn thành audit độc lập cả 5/5 checkpoint.
- [x] FPT: 26/26 báo cáo, đã hoàn tất trích xuất 100% và audit cả 5 checkpoint (260/289 rules = 89.97%).
- [x] HAG: 26/26 báo cáo, đã hoàn tất trích xuất 100% và audit cả 5 checkpoint (1,274 trang, 93.6% pass).
- [x] ITA: 26/26 báo cáo, đã hoàn tất 100% (208/220 rules = 94.55%, 1,332/1,332 trang).
- [x] KBC: 26/26 báo cáo, đã hoàn tất 100% (1,374/1,374 trang = 100% coverage, cả 5/5 checkpoint đã thẩm định xong, pass 237/245 rules = 96.7%).
- [x] MWG: 26/26 báo cáo, đã bổ sung đủ PDF và hoàn tất trích xuất 100% (cả 5/5 checkpoint đã thẩm định xong).
- [x] NVL: ĐÃ HOÀN TẤT TRỌN VẸN 100% (26/26 báo cáo, 2,079/2,079 trang = 100% coverage). Agent 2 đã audit độc lập toàn bộ 5/5 checkpoint:
  + **Mốc 20% (Checkpoint 01 - 6 kỳ: Q1/2020 - Q2/2021):** 454/454 trang (100%), pass 57/70 rules (81.43%). File: `NVL_evaluation_checkpoint_01.json`.
  + **Mốc 40% (Checkpoint 02 - 5 kỳ: Q3/2021 - Q3/2022):** 403/403 trang (100%), pass 46/51 rules (90.20%), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND). File: `NVL_evaluation_checkpoint_02.json`.
  + **Mốc 60% (Checkpoint 03 - 5 kỳ: Q4/2022 - Q4/2023):** 388/388 trang (100%), pass 40/41 rules (97.56%), 4/5 kỳ CLEAN PASS 100%. File: `NVL_evaluation_checkpoint_03.json`.
  + **Mốc 80% (Checkpoint 04 - 5 kỳ: Q1/2024 - Q1/2025):** 407/407 trang (100%), pass 40/47 rules (85.11%), 5/5 kỳ cân đối tuyệt đối TS == NV. File: `NVL_evaluation_checkpoint_04.json`.
  + **Mốc 100% (Checkpoint 05 - 5 kỳ: Q2/2025 - Q2/2026):** 427/427 trang (100%), pass 39/48 rules (81.25%), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND), 2 kỳ cuối Q1/2026 và Q2/2026 đạt 100% CLEAN PASS. File: `NVL_evaluation_checkpoint_05.json`.
- [x] SBT: ĐÃ HOÀN TẤT TRỌN VẸN 100% (24/24 báo cáo, 1,582/1,582 trang = 100% coverage). Agent 2 đã audit độc lập toàn bộ 5/5 checkpoint:
  + **Mốc 20% (Checkpoint 01 - 5 kỳ: Q1/2020 - Q1/2021):** 330/330 trang (100% coverage), pass 30/33 rules (90.91%), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND). File: `SBT_evaluation_checkpoint_01.json`.
  + **Mốc 40% (Checkpoint 02 - 5 kỳ: Q2/2021 - Q2/2022):** 350/350 trang (100% coverage), pass 48/50 rules (96.00% ĐỈNH CAO), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND), 3 kỳ Q3/2021, Q4/2021, Q1/2022 đạt 100% CLEAN PASS. File: `SBT_evaluation_checkpoint_02.json`.
  + **Mốc 60% (Checkpoint 03 - 5 kỳ: Q3/2022 - Q3/2023):** 331/331 trang (100% coverage), pass 46/47 rules (97.87%), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND), 4 kỳ Q3/2022, Q4/2022, Q1/2023, Q3/2023 đạt 100% CLEAN PASS. File: `SBT_evaluation_checkpoint_03.json`.
  + **Mốc 80% (Checkpoint 04 - 5 kỳ: Q4/2023 - Q4/2024):** 321/321 trang (100% coverage), pass 47/48 rules (97.92%), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND), 4 kỳ Q4/2023, Q1/2024, Q2/2024, Q3/2024 đạt 100% CLEAN PASS. File: `SBT_evaluation_checkpoint_04.json`.
  + **Mốc 100% (Checkpoint 05 - 4 kỳ cuối: Q1/2025 - Q4/2025):** 249/249 trang (100% coverage), pass 40/42 rules (95.24%), 4/4 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND), 2 kỳ Q3/2025 và Q4/2025 đạt 100% CLEAN PASS (Q4/2025 pass 11/11 rules). File: `SBT_evaluation_checkpoint_05.json`.
- [x] VHM: ĐÃ HOÀN TẤT TRỌN VẸN 100% (26/26 báo cáo, 2,268/2,268 trang = 100% coverage). Agent 2 đã audit độc lập cả 5/5 checkpoint:
  + **Mốc 20% (Checkpoint 01 - 6 kỳ: Q1/2020 - Q2/2021):** 375/375 trang (100% coverage), pass 60/61 rules (98.36% ĐỈNH CAO), 6/6 kỳ TS == NV lệch 0 VND, 5 kỳ CLEAN PASS 100%. File: `VHM_evaluation_checkpoint_01.json`.
  + **Mốc 40% (Checkpoint 02 - 5 kỳ: Q3/2021 - Q3/2022):** 347/347 trang (100% coverage), pass 48/51 rules (94.12%), 5/5 kỳ TS == NV lệch 0 VND, 2 kỳ CLEAN PASS 100%. File: `VHM_evaluation_checkpoint_02.json`.
  + **Mốc 60% (Checkpoint 03 - 5 kỳ: Q4/2022 - Q4/2023):** 354/354 trang (100% coverage), pass 52/55 rules (94.55%), 5/5 kỳ TS == NV lệch 0 VND, 2 kỳ CLEAN PASS 100%. File: `VHM_evaluation_checkpoint_03.json`.
  + **Mốc 80% (Checkpoint 04 - 5 kỳ: Q1/2024 - Q1/2025):** 490/490 trang (100% coverage), pass 47/50 rules (94.00%), 5/5 kỳ TS == NV lệch 0 VND, 2 kỳ CLEAN PASS 100%. File: `VHM_evaluation_checkpoint_04.json`.
  + **Mốc 100% (Checkpoint 05 - 5 kỳ: Q2/2025 - Q2/2026):** 702/702 trang (100% coverage), pass 43/56 rules (76.79%), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND). File: `VHM_evaluation_checkpoint_05.json`.
- [x] Đã hoàn thành toàn bộ **16 / 16 mã** phụ trách của PC_Bang: CII, DXG, FPT, HAG, HPG, ITA, KBC, MWG, NVL, SBT, VHM, VIC, VNM, DGC, DCM, DPM (100.0%).
- [x] VIC (26 kỳ): ĐÃ HOÀN TẤT TRỌN VẸN 100% (26/26 báo cáo, 1,770/1,770 trang = 100% coverage). Agent 2 đã audit độc lập toàn bộ 5/5 checkpoint:
  + **Mốc 20% (Checkpoint 01 - 6 kỳ: Q1/2020 - Q2/2021):** 402/402 trang, pass 64/66 rules (96.97%), TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_01.json`.
  + **Mốc 40% (Checkpoint 02 - 5 kỳ: Q3/2021 - Q3/2022):** 332/332 trang, pass 49/53 rules (92.45%), TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_02.json`.
  + **Mốc 60% (Checkpoint 03 - 5 kỳ: Q4/2022 - Q4/2023):** 335/335 trang, pass 50/54 rules (92.59%), TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_03.json`.
  + **Mốc 80% (Checkpoint 04 - 5 kỳ: Q1/2024 - Q1/2025):** 346/346 trang, pass 51/55 rules (92.73%), TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_04.json`.
  + **Mốc 100% (Checkpoint 05 - 5 kỳ: Q2/2025 - Q2/2026):** 355/355 trang, pass 51/54 rules (94.44%), TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_05.json` & `VIC_evaluation.json`.
- [x] VNM (26 kỳ - mã thứ 13/16): ĐÃ HOÀN TẤT VÀ AUDIT XONG **CẢ 5/5 MỐC CHECKPOINTS (100% HOÀN TẤT)**:
  + **Mốc 20% (Checkpoint 01 - 6 kỳ: Q1/2020 - Q2/2021):** 381/381 trang (100% coverage), pass 45/52 rules (86.54%), 6/6 kỳ TS == NV lệch 0 VND, đối chiếu tiền mặt khớp 100%. File: `VNM_evaluation_checkpoint_01.json`.
  + **Mốc 40% (Checkpoint 02 - 5 kỳ: Q3/2021 - Q3/2022):** 311/311 trang (100% coverage), pass 37/45 rules (82.22%), **5/5 kỳ TS == NV lệch 0 VND tuyệt đối**, đối chiếu tiền mặt 3 chiều khớp 100%. File: `VNM_evaluation_checkpoint_02.json`.
  + **Mốc 60% (Checkpoint 03 - 5 kỳ: Q4/2022 - Q4/2023):** 187/187 trang (100% coverage), pass 22/26 rules (84.62%), **100% các kỳ BCTC đầy đủ cân đối TS == NV lệch 0 VND**, đối chiếu tiền mặt khớp 100%. File: `VNM_evaluation_checkpoint_03.json`.
  + **Mốc 80% (Checkpoint 04 - 5 kỳ: Q1/2024 - Q1/2025):** 309/309 trang (100% coverage), pass 40/44 rules (**90.91% ĐỈNH CAO**), **5/5 kỳ TS == NV lệch 0 VND tuyệt đối**, đối chiếu tiền mặt 3 chiều khớp 100% từng đồng. File: `VNM_evaluation_checkpoint_04.json` | `VNM_evaluation_checkpoint_04.md`.
  + Đang xử lý tiếp Tranche 05 (Mốc 100% - 5 kỳ cuối cùng: Q2/2025 -> Q2/2026), bắt đầu với kỳ thứ 22: `VNM_Q2_2025.pdf`.
- [x] Pipeline đang chạy song song 2 luồng ổn định; Agent 3 đang liên tục giám sát GPU an toàn (VRAM ~58%, nhiệt độ ~71-73°C).

> Các trạng thái bên dưới được ghi từ những lượt trước và có thể đã cũ; nếu xung đột với mục này, dùng trạng thái hiện tại ở trên. Không xem các đánh dấu “đã hoàn tất” cũ là bằng chứng QA cho checkpoint mới.

## 1. Dữ liệu đầu vào (Universe Inventory: 48 Tickers, 2020-2026)
- [x] Crawl & Download toàn bộ 48 mã chứng khoán từ 2020 đến Q2/2026 (Đã tải thành công 1,286 filings, 91.5% độ phủ).
- [x] Phân chia cụm xử lý theo 3 máy (16 mã/máy) và xuất standalone prompts:
  - PC_Bang (`Prompt.md`): CII, DXG, FPT, HAG, HPG, ITA, KBC, MWG, NVL, SBT, VHM, VIC, VNM, DGC, DCM, DPM.
  - PC_Tuan (`prompt_1.md`, `universe_part1.json`): VRE, KDH, PDR, SSI, VND, VCI, NKG, HSG, MSN, SAB, GAS, PLX, POW, PVD, GMD, HAH.
  - Lap_Nam (`prompt_2.md`, `universe_part2.json`): ACB, BID, CTG, HDB, LPB, MBB, SHB, STB, TCB, VCB, VIB, VPB, BVH, FRT, PNJ, VJC.
- [x] Đã commit codebase crawl, prompts và scripts trên branch local `crawl_bctc` (chưa push lên remote).

## 2. Tiến độ xử lý Máy 1 (Local: PC_Bang) - Nhóm 16 mã phụ trách (2020-2026)

### 2.1. CII (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đã có đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Hoàn thành 26/26 kỳ (865/865 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đạt `PASSED_PRODUCTION_READY` ở cả 5/5 checkpoint (282/282 rules = 100%).

### 2.2. DXG (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đã có đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Hoàn thành 26/26 kỳ (1,406/1,406 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập toàn bộ 5/5 checkpoint:
  - CP01 (20% - 6 kỳ): 307/307 trang (100%), 62/64 rules (96.9%).
  - CP02 (40% - 5 kỳ): 266/266 trang (100%), 54/58 rules (93.1%).
  - CP03 (60% - 5 kỳ): 265/265 trang (100%), 53/57 rules (93.0%).
  - CP04 (80% - 5 kỳ): 284/284 trang (100%), 59/60 rules (98.3%).
  - CP05 (100% - 5 kỳ): 284/284 trang (100%), 52/57 rules (91.2%).

### 2.3. FPT (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đã có đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Hoàn tất 26/26 kỳ (1,079/1,079 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint (260/289 rules = 89.97%). Đã fix lỗi hallucinate dải số tuần tự tại Q3/2024 & Q3/2025.

### 2.4. HAG (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đã có đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Hoàn tất 26/26 kỳ (1,274/1,274 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint:
  - CP01 (20% - 6 kỳ): 306/306 trang (100%), pass 64/65 rules (98.5%).
  - CP02 (40% - 5 kỳ): 243/243 trang (100%), pass 53/58 rules (91.38%).
  - CP03 (60% - 5 kỳ): 236/236 trang (100%), pass 41/46 rules (89.13%).
  - CP04 (80% - 5 kỳ): 264/264 trang (100%), pass 42/45 rules (93.33%).
  - CP05 (100% - 5 kỳ): 225/225 trang (100%), pass 46/50 rules (92.00%).

### 2.5. HPG (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đã có đủ 26 file PDF (đã bổ sung Q1/2021 và Q3/2025).
- [x] Trích xuất & Summary: Hoàn tất 26/26 kỳ (100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint. CP05 đạt 44/44 rules (100% pass) trên các kỳ tìm thấy bảng.

### 2.6. ITA (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đã có đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Hoàn tất 26/26 kỳ (1,332/1,332 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint (208/220 rules = 94.55%):
  - CP01 (20% - 6 kỳ): 246/246 trang (100%), pass 39/39 rules (100%) -> `PASSED_PRODUCTION_READY`.
  - CP02 (40% - 5 kỳ): 207/207 trang (100%), pass 34/34 rules (100%) -> `PASSED_PRODUCTION_READY`.
  - CP03 (60% - 5 kỳ): 209/209 trang (100%), pass 40/46 rules (87.0%).
  - CP04 (80% - 5 kỳ): 277/277 trang (100%), pass 49/53 rules (92.5%).
  - CP05 (100% - 5 kỳ): 393/393 trang (100%), pass 46/48 rules (95.8%).

### 2.7. KBC (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đã có đủ 26 file PDF (100%).
- [x] **Mốc 20% (Checkpoint 01 - 6 kỳ: Q1/2020 - Q2/2021):** Đã hoàn tất 6/6 kỳ (295/295 trang = 100% coverage), audit pass 60/61 rules (98.4%). File: `KBC_evaluation_checkpoint_01.json`.
- [x] **Mốc 40% (Checkpoint 02 - 5 kỳ: Q3/2021 - Q3/2022):** 272/272 trang (100%), pass 39/39 rules (100% HOÀN HẢO), `PASSED_PRODUCTION_READY`. File: `KBC_evaluation_checkpoint_02.json`.
- [x] **Mốc 60% (Checkpoint 03 - 5 kỳ: Q4/2022 - Q4/2023):** 245/245 trang (100%), pass 43/44 rules (97.73%). File: `KBC_evaluation_checkpoint_03.json`.
- [x] **Mốc 80% (Checkpoint 04 - 5 kỳ: Q1/2024 - Q1/2025):** 280/280 trang (100%), pass 45/49 rules (91.84%), Q1/2024 (10/10) và Q1/2025 (12/12) sạch 100%. File: `KBC_evaluation_checkpoint_04.json`.
- [x] **Mốc 100% (Checkpoint 05 - 5 kỳ: Q2/2025 - Q2/2026):** ĐÃ HOÀN TẤT TRỌN VẸN 100% (282/282 trang = 100% coverage). Agent 2 xác nhận pass 50/52 rules (96.15%), Q2/2025 (9/9), Q3/2025 (12/12), Q4/2025 (11/11) đều đạt 100% CLEAN PASS. File: `KBC_evaluation_checkpoint_05.json`.

### 2.8. MWG (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đã bổ sung đầy đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Hoàn tất 26/26 kỳ (100% page coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint:
  - CP01 (20% - 6 kỳ): 100% coverage, pass sạch các kỳ có báo cáo đầy đủ.
  - CP02 (40% - 5 kỳ): 100% coverage, pass sạch.
  - CP03 (60% - 5 kỳ): 100% coverage, pass sạch.
  - CP04 (80% - 5 kỳ): 100% coverage, pass sạch.
  - CP05 (100% - 5 kỳ: Q2/2025 - Q2/2026): 221/221 trang (100% coverage), pass 53/54 rules (98.15%), 4/5 kỳ đạt 100% CLEAN PASS. File: `MWG_evaluation_checkpoint_05.json`.

### 2.9. NVL (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đầy đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Hoàn tất 26/26 kỳ (2,079/2,079 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint:
  - CP01 (20% - 6 kỳ: Q1/2020 -> Q2/2021): 454/454 trang (100%), pass 57/70 rules (81.43%). File: `NVL_evaluation_checkpoint_01.json`.
  - CP02 (40% - 5 kỳ: Q3/2021 -> Q3/2022): 403/403 trang (100%), pass 46/51 rules (90.20%), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND). File: `NVL_evaluation_checkpoint_02.json`.
  - CP03 (60% - 5 kỳ: Q4/2022 -> Q4/2023): 388/388 trang (100%), pass 40/41 rules (97.56% ĐỈNH CAO), 4/5 kỳ CLEAN PASS 100%. File: `NVL_evaluation_checkpoint_03.json`.
  - CP04 (80% - 5 kỳ: Q1/2024 -> Q1/2025): 407/407 trang (100%), pass 40/47 rules (85.11%), 5/5 kỳ cân đối tuyệt đối TS == NV. File: `NVL_evaluation_checkpoint_04.json`.
  - CP05 (100% - 5 kỳ: Q2/2025 -> Q2/2026): 427/427 trang (100%), pass 39/48 rules (81.25%), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND), 2 kỳ cuối Q1/2026 và Q2/2026 đạt 100% CLEAN PASS. File: `NVL_evaluation_checkpoint_05.json`.

### 2.10. SBT (24 kỳ: 2020 Q1 - 2025 Q4) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đầy đủ 24 file PDF (100%).
- [x] Trích xuất & Summary: Hoàn tất 24/24 kỳ (1,582/1,582 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint:
  - CP01 (20% - 5 kỳ: Q1/2020 -> Q1/2021): 330/330 trang (100%), pass 30/33 rules (90.91%), 5/5 kỳ TS == NV lệch 0 VND. File: `SBT_evaluation_checkpoint_01.json`.
  - CP02 (40% - 5 kỳ: Q2/2021 -> Q2/2022): 350/350 trang (100%), pass 48/50 rules (96.00%), 5/5 kỳ TS == NV lệch 0 VND, 3 kỳ CLEAN PASS 100%. File: `SBT_evaluation_checkpoint_02.json`.
  - CP03 (60% - 5 kỳ: Q3/2022 -> Q3/2023): 331/331 trang (100%), pass 46/47 rules (97.87%), 5/5 kỳ TS == NV lệch 0 VND, 4 kỳ CLEAN PASS 100%. File: `SBT_evaluation_checkpoint_03.json`.
  - CP04 (80% - 5 kỳ: Q4/2023 -> Q4/2024): 321/321 trang (100%), pass 47/48 rules (97.92%), 5/5 kỳ TS == NV lệch 0 VND, 4 kỳ CLEAN PASS 100%. File: `SBT_evaluation_checkpoint_04.json`.
  - CP05 (100% - 4 kỳ cuối: Q1/2025 -> Q4/2025): 249/249 trang (100%), pass 40/42 rules (95.24%), 4/4 kỳ TS == NV lệch 0 VND, 2 kỳ CLEAN PASS 100% (Q4/2025 pass 11/11 rules). File: `SBT_evaluation_checkpoint_05.json`.

### 2.11. VHM (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đầy đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Hoàn tất 26/26 kỳ (2,268/2,268 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập toàn bộ 5/5 checkpoint:
  - CP01 (20% - 6 kỳ: Q1/2020 -> Q2/2021): 375/375 trang (100%), pass 60/61 rules (98.36%), 6/6 kỳ TS == NV lệch 0 VND, 5 kỳ CLEAN PASS 100%. File: `VHM_evaluation_checkpoint_01.json`.
  - CP02 (40% - 5 kỳ: Q3/2021 -> Q3/2022): 347/347 trang (100%), pass 48/51 rules (94.12%), 5/5 kỳ TS == NV lệch 0 VND, 2 kỳ CLEAN PASS 100%. File: `VHM_evaluation_checkpoint_02.json`.
  - CP03 (60% - 5 kỳ: Q4/2022 -> Q4/2023): 354/354 trang (100%), pass 52/55 rules (94.55%), 5/5 kỳ TS == NV lệch 0 VND, 2 kỳ CLEAN PASS 100%. File: `VHM_evaluation_checkpoint_03.json`.
  - CP04 (80% - 5 kỳ: Q1/2024 -> Q1/2025): 490/490 trang (100%), pass 47/50 rules (94.00%), 5/5 kỳ TS == NV lệch 0 VND, 2 kỳ CLEAN PASS 100%. File: `VHM_evaluation_checkpoint_04.json`.
  - CP05 (100% - 5 kỳ cuối: Q2/2025 -> Q2/2026): 702/702 trang (100%), pass 43/56 rules (76.79%), 5/5 kỳ cân đối tuyệt đối TS == NV (lệch 0 VND). File: `VHM_evaluation_checkpoint_05.json`.

### 2.12. VIC (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đầy đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Đã hoàn tất 26/26 kỳ (1,770/1,770 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint:
  - CP01 (20% - 6 kỳ): 402/402 trang (100%), pass 64/66 rules (96.97%), 6/6 kỳ TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_01.json`.
  - CP02 (40% - 5 kỳ): 332/332 trang (100%), pass 49/53 rules (92.45%), 5/5 kỳ TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_02.json`.
  - CP03 (60% - 5 kỳ): 330/330 trang (100%), pass 48/52 rules (92.31%), 5/5 kỳ TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_03.json`.
  - CP04 (80% - 5 kỳ): 348/348 trang (100%), pass 51/55 rules (92.73%), 5/5 kỳ TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_04.json`.
  - CP05 (100% - 5 kỳ): 358/358 trang (100%), pass 52/56 rules (92.86%), 5/5 kỳ TS == NV lệch 0 VND. File: `VIC_evaluation_checkpoint_05.json`.

### 2.13. VNM (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đầy đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Đã hoàn tất 26/26 kỳ (1,518/1,518 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập toàn bộ 5/5 checkpoint:
  - CP01 (20% - 6 kỳ: Q1/2020 -> Q2/2021): 381/381 trang (100%), pass 45/52 rules (86.54%), 6/6 kỳ TS == NV lệch 0 VND tuyệt đối. File: `VNM_evaluation_checkpoint_01.json`.
  - CP02 (40% - 5 kỳ: Q3/2021 -> Q3/2022): 311/311 trang (100%), pass 37/45 rules (82.22%), 5/5 kỳ TS == NV lệch 0 VND tuyệt đối, 100% đối chiếu tiền mặt 3 chiều. File: `VNM_evaluation_checkpoint_02.json`.
  - CP03 (60% - 5 kỳ: Q4/2022 -> Q4/2023): 187/187 trang (100%), pass 22/26 rules (84.62%), 100% kỳ có đầy đủ bảng TS == NV lệch 0 VND. File: `VNM_evaluation_checkpoint_03.json`.
  - CP04 (80% - 5 kỳ: Q1/2024 -> Q1/2025): 309/309 trang (100%), pass 40/44 rules (90.91%), 5/5 kỳ TS == NV lệch 0 VND tuyệt đối, Q1/2024 CLEAN PASS 100%. File: `VNM_evaluation_checkpoint_04.json`.
  - CP05 (100% - 5 kỳ: Q2/2025 -> Q2/2026): 330/330 trang (100%), pass 44/51 rules (86.27%), 5/5 kỳ TS == NV lệch 0 VND tuyệt đối. File: `VNM_evaluation_checkpoint_05.json`.

### 2.14. DGC (25 kỳ: 2020 Q2 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đầy đủ 25 file PDF (100%).
- [x] Trích xuất & Summary: Đã hoàn tất 25/25 kỳ (1,065/1,065 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint:
  - CP01 (20% - 5 kỳ: Q2/2020 -> Q2/2021): 212/212 trang (100%), pass 45/51 rules (88.24%), 5/5 kỳ TS == NV lệch 0 VND tuyệt đối, 2 kỳ CLEAN PASS 100%. File: `DGC_evaluation_checkpoint_01.json`.
  - CP02 (40% - 5 kỳ: Q3/2021 -> Q3/2022): 206/206 trang (100%), pass 53/58 rules (91.38%), 5/5 kỳ TS == NV lệch 0 VND tuyệt đối, Q1/2022 CLEAN PASS 100%. File: `DGC_evaluation_checkpoint_02.json`.
  - CP03 (60% - 5 kỳ: Q4/2022 -> Q4/2023): 208/208 trang (100%), pass 48/52 rules (92.31%), 5/5 kỳ TS == NV lệch 0 VND, 3 kỳ CLEAN PASS 100% (Q2, Q3, Q4/2023). File: `DGC_evaluation_checkpoint_03.json`.
  - CP04 (80% - 5 kỳ: Q1/2024 -> Q1/2025): 216/216 trang (100%), pass 56/58 rules (96.55%), 5/5 kỳ TS == NV lệch 0 VND, 3 kỳ CLEAN PASS 100% (Q1, Q2, Q3/2024). File: `DGC_evaluation_checkpoint_04.json`.
  - CP05 (100% - 5 kỳ: Q2/2025 -> Q2/2026): 223/223 trang (100%), pass 53/56 rules (94.64%), 5/5 kỳ TS == NV lệch 0 VND. File: `DGC_evaluation_checkpoint_05.json`.

### 2.15. DCM (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đầy đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Đã hoàn tất 26/26 kỳ (737/737 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint:
  - CP01 (20% - 6 kỳ: Q1/2020 -> Q2/2021): 156/156 trang (100%), pass 58/59 rules (98.31%). File: `DCM_evaluation_checkpoint_01.json`.
  - CP02 (40% - 5 kỳ: Q3/2021 -> Q3/2022): 125/125 trang (100%), pass 45/51 rules (88.24%). File: `DCM_evaluation_checkpoint_02.json`.
  - CP03 (60% - 5 kỳ: Q4/2022 -> Q4/2023): 119/119 trang (100%), pass 40/41 rules (97.56%). File: `DCM_evaluation_checkpoint_03.json`.
  - CP04 (80% - 5 kỳ: Q1/2024 -> Q1/2025): 145/145 trang (100%), pass 48/49 rules (97.96%). File: `DCM_evaluation_checkpoint_04.json`.
  - CP05 (100% - 5 kỳ: Q2/2025 -> Q2/2026): 192/192 trang (100%), pass 60/60 rules (100% HOÀN HẢO tuyệt đối, PASSED_PRODUCTION_READY). File: `DCM_evaluation_checkpoint_05.json`.

### 2.16. DPM (26 kỳ: 2020 Q1 - 2026 Q2) — [x] ĐÃ HOÀN TẤT 100%
- [x] BCTC PDFs: Đầy đủ 26 file PDF (100%).
- [x] Trích xuất & Summary: Đã hoàn tất 26/26 kỳ (1,186/1,186 trang = 100% coverage).
- [x] Thẩm định độc lập Agent 2: Đã audit độc lập cả 5/5 checkpoint:
  - CP01 (20% - 6 kỳ: Q1/2020 -> Q2/2021): 304/304 trang (100%), pass 55/72 rules (76.39%). File: `DPM_evaluation_checkpoint_01.json`.
  - CP02 (40% - 5 kỳ: Q3/2021 -> Q3/2022): 206/206 trang (100%), pass 45/54 rules (83.33%). File: `DPM_evaluation_checkpoint_02.json`.
  - CP03 (60% - 5 kỳ: Q4/2022 -> Q4/2023): 264/264 trang (100%), pass 43/60 rules (71.67%). File: `DPM_evaluation_checkpoint_03.json`.
  - CP04 (80% - 5 kỳ: Q1/2024 -> Q1/2025): 154/154 trang (100%), pass 44/55 rules (80.00%). File: `DPM_evaluation_checkpoint_04.json`.
  - CP05 (100% - 5 kỳ: Q2/2025 -> Q2/2026): 258/258 trang (100%), pass 52/58 rules (89.66%). File: `DPM_evaluation_checkpoint_05.json`.

---

## 3. Tổng kết toàn diện cụm PC_Bang (Universe Part 1)
- **Tổng số mã hoàn tất**: **16 / 16 mã (100%)**
- **Tổng số kỳ BCTC đã trích xuất & audit VAS**: **414 / 414 kỳ (100%)**
- **Toàn bộ 80/80 Checkpoints (5 CP x 16 mã)** đã được Agent 2 thẩm định độc lập và lưu trữ đầy đủ trong các thư mục `evaluation/`.

---

## 4. Kế hoạch tiếp nối: Universe Part 2 (16 mã chia 3 máy)

- **Cấu hình chia**:
  - **PC_Bang (máy hiện tại - 6 mã)**: `BID CTG HDB LPB MBB SHB` (File phân công: `Prompt.md`)
  - **PC_Tuan (6 mã)**: `STB TCB VCB VIB VPB BVH` (File phân công: `prompt_1.md`)
  - **Lap_Nam (4 mã)**: `ACB FRT PNJ VJC` (File phân công: `prompt_2.md`) — bao gồm mã `ACB`.
- **Tiến độ PC_Bang (Part 2)**:
  - [x] **BID** (24 kỳ: Q1/2020 -> Q2/2026): **ĐÃ HOÀN TẤT TRỌN VẸN 100%** (827/827 trang = 100% coverage). Hoàn thành lúc: 2026-10-02 17:58:15.
    - CP01 (Mốc 20% - 5 kỳ: Q1/2020 -> Q1/2021): 158/158 trang (100% coverage). File: `BID_evaluation_checkpoint_01.json`.
    - CP02 (Mốc 40% - 5 kỳ: Q2/2021 -> Q2/2022): 157/157 trang (100% coverage). File: `BID_evaluation_checkpoint_02.json`.
    - CP03 (Mốc 60% - 5 kỳ: Q3/2022 -> Q3/2023): 196/196 trang (100% coverage). File: `BID_evaluation_checkpoint_03.json`.
    - CP04 (Mốc 80% - 5 kỳ: Q1/2024 -> Q2/2025): 169/169 trang (100% coverage). File: `BID_evaluation_checkpoint_04.json`.
    - CP05 (Mốc 100% - 4 kỳ: Q3/2025 -> Q2/2026): 147/147 trang (100% coverage). File: `BID_evaluation_checkpoint_05.json`.
  - [x] **CTG** (25 kỳ: Q1/2020 -> Q1/2026): **ĐÃ HOÀN TẤT TRỌN VẸN 100%** (1,538/1,538 trang = 100% coverage). Hoàn thành lúc: 2026-10-03 00:55:32.
    - CP01 (Mốc 20% - 5 kỳ: Q1/2020 -> Q1/2021): 277/277 trang (100% coverage). File: `CTG_evaluation_checkpoint_01.json`.
    - CP02 (Mốc 40% - 5 kỳ: Q2/2021 -> Q2/2022): 295/295 trang (100% coverage). File: `CTG_evaluation_checkpoint_02.json`.
    - CP03 (Mốc 60% - 5 kỳ: Q3/2022 -> Q3/2023): 330/330 trang (100% coverage). File: `CTG_evaluation_checkpoint_03.json`.
    - CP04 (Mốc 80% - 5 kỳ: Q4/2023 -> Q4/2024): 330/330 trang (100% coverage). File: `CTG_evaluation_checkpoint_04.json`.
    - CP05 (Mốc 100% - 5 kỳ: Q1/2025 -> Q2/2026): 306/306 trang (100% coverage). File: `CTG_evaluation_checkpoint_05.json`.
  - [x] **HDB** (25 kỳ: Q1/2020 -> Q1/2026): **ĐÃ HOÀN TẤT TRỌN VẸN 100%** (1,304/1,304 trang = 100% coverage). Hoàn thành lúc: 2026-10-03 03:59:15.
    - CP01 (Mốc 20% - 5 kỳ: Q1/2020 -> Q1/2021): 248/248 trang (100% coverage). File: `HDB_evaluation_checkpoint_01.json`.
    - CP02 (Mốc 40% - 5 kỳ: Q2/2021 -> Q2/2022): 260/260 trang (100% coverage). File: `HDB_evaluation_checkpoint_02.json`.
    - CP03 (Mốc 60% - 5 kỳ: Q3/2022 -> Q3/2023): 270/270 trang (100% coverage). File: `HDB_evaluation_checkpoint_03.json`.
    - CP04 (Mốc 80% - 5 kỳ: Q4/2023 -> Q1/2025): 280/280 trang (100% coverage). File: `HDB_evaluation_checkpoint_04.json`.
    - CP05 (Mốc 100% - 5 kỳ: Q2/2025 -> Q2/2026): 246/246 trang (100% coverage). File: `HDB_evaluation_checkpoint_05.json`.
  - [x] **LPB** (21 kỳ: Q1/2020 -> Q2/2026): **ĐÃ HOÀN TẤT TRỌN VẸN 100%** (1,313/1,313 trang = 100% coverage). Hoàn thành lúc: 2026-10-03 07:14:36.
    - CP01 (Mốc 20% - 5 kỳ: Q3/2020 -> Q3/2021): 228/228 trang (100% coverage). File: `LPB_evaluation_checkpoint_01.json`.
    - CP02 (Mốc 40% - 4 kỳ: Q4/2021 -> Q3/2022): 201/201 trang (100% coverage). File: `LPB_evaluation_checkpoint_02.json`.
    - CP03 (Mốc 60% - 4 kỳ: Q4/2022 -> Q3/2023): 221/221 trang (100% coverage). File: `LPB_evaluation_checkpoint_03.json`.
    - CP04 (Mốc 80% - 4 kỳ: Q4/2023 -> Q3/2024): 288/288 trang (100% coverage). File: `LPB_evaluation_checkpoint_04.json`.
    - CP05 (Mốc 100% - 4 kỳ: Q4/2024 -> Q2/2026): 375/375 trang (100% coverage). File: `LPB_evaluation_checkpoint_05.json`.
  - [x] **MBB** (26 kỳ: Q1/2020 -> Q2/2026): **ĐÃ HOÀN TẤT TRỌN VẸN 100%** (1,528/1,528 trang = 100% coverage). Hoàn thành lúc: 2026-10-03 11:27:10.
    - CP01 (Mốc 20% - 6 kỳ: Q1/2020 -> Q2/2021): 330/330 trang (100% coverage, 3/3 rules pass 100%). File: `MBB_evaluation_checkpoint_01.json`.
    - CP02 (Mốc 40% - 5 kỳ: Q3/2021 -> Q3/2022): 297/297 trang (100% coverage). File: `MBB_evaluation_checkpoint_02.json`.
    - CP03 (Mốc 60% - 5 kỳ: Q4/2022 -> Q4/2023): 299/299 trang (100% coverage, 2/2 rules pass 100%). File: `MBB_evaluation_checkpoint_03.json`.
    - CP04 (Mốc 80% - 5 kỳ: Q1/2024 -> Q1/2025): 297/297 trang (100% coverage). File: `MBB_evaluation_checkpoint_04.json`.
    - CP05 (Mốc 100% - 5 kỳ: Q2/2025 -> Q2/2026): 305/305 trang (100% coverage). File: `MBB_evaluation_checkpoint_05.json`.
  - [x] **SHB** (23 kỳ: Q1/2020 -> Q2/2026): **ĐÃ HOÀN TẤT TRỌN VẸN 100%** (967/967 trang = 100% coverage). Hoàn thành lúc: 2026-10-03 13:45:04.
    - CP01 (Mốc 20% - 5 kỳ: Q1/2020 -> Q4/2021): 217/217 trang (100% coverage, 3/5 rules pass). File: `SHB_evaluation_checkpoint_01.json`.
    - CP02 (Mốc 40% - 5 kỳ: Q1/2022 -> Q1/2023): 199/199 trang (100% coverage, Q2/2022 pass 100%). File: `SHB_evaluation_checkpoint_02.json`.
    - CP03 (Mốc 60% - 4 kỳ: Q2/2023 -> Q1/2024): 169/169 trang (100% coverage, Q2/2023 pass 100%). File: `SHB_evaluation_checkpoint_03.json`.
    - CP04 (Mốc 80% - 5 kỳ: Q2/2024 -> Q2/2025): 212/212 trang (100% coverage, 1/1 rules pass). File: `SHB_evaluation_checkpoint_04.json`.
    - CP05 (Mốc 100% - 4 kỳ: Q3/2025 -> Q2/2026): 170/170 trang (100% coverage, 2/2 rules pass). File: `SHB_evaluation_checkpoint_05.json`.

---

## 5. TỔNG KẾT TOÀN DIỆN CỤM MÁY PC_BANG (UNIVERSE PART 1 & PART 2)

- **UNIVERSE PART 1 (16 mã)**: **16 / 16 mã (100%)** | 414 kỳ | ~20,000 trang | 80 Checkpoints.
- **UNIVERSE PART 2 (6 mã ngân hàng)**: **6 / 6 mã (100%)** | 144 kỳ | 7,477 trang | 30 Checkpoints.
- **TỔNG LŨY KẾ CẢ 2 PHẦN**:
  - **22 / 22 mã cổ phiếu** phụ trách đã HOÀN TẤT 100% TRỌN VẸN.
  - **558 / 558 kỳ BCTC (2020 - 2026)** đã được bóc tách Full Text, bóc tách bảng số liệu VAS và xuất Summary CFA.
  - **110 / 110 Checkpoints** đã được Agent 2 Benchmark Evaluator thẩm định toán học độc lập và lưu trữ JSON & Markdown đầy đủ.



