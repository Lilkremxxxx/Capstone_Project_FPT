# Task Tracker: BCTC OCR & Quantitative Financial Auditing Pipeline

## 1. Dữ liệu đầu vào (Universe Inventory: 48 Tickers, 2020-2026)
- [x] Crawl & Download toàn bộ 48 mã chứng khoán từ 2020 đến Q2/2026 (Đã tải thành công 1,286 filings, 91.5% độ phủ).
- [x] Phân chia cụm xử lý theo 3 máy (16 mã/máy) và xuất standalone prompts:
  - PC_Bang (`Prompt.md`): CII, DXG, FPT, HAG, HPG, ITA, KBC, MWG, NVL, SBT, VHM, VIC, VNM, DGC, DCM, DPM.
  - PC_Tuan (`prompt_1.md`, `universe_part1.json`): VRE, KDH, PDR, SSI, VND, VCI, NKG, HSG, MSN, SAB, GAS, PLX, POW, PVD, GMD, HAH.
  - Lap_Nam (`prompt_2.md`, `universe_part2.json`): ACB, BID, CTG, HDB, LPB, MBB, SHB, STB, TCB, VCB, VIB, VPB, BVH, FRT, PNJ, VJC.
- [x] Đã commit codebase crawl, prompts và scripts trên branch local `crawl_bctc` (chưa push lên remote).

## 2. Ưu tiên xử lý Máy 1 (Local) - Nhóm mở rộng 2020-2026
Ưu tiên hàng đầu theo yêu cầu: Hoàn thành toàn diện 4 mã trọng điểm (`HPG`, `FPT`, `MWG`, `VNM`) từ 2020 đến 2026 trước khi sang các mã BĐS khác.

### 2.1. FPT (25 kỳ: 2020 Q1 - 2026 Q2)
- [x] BCTC PDFs: Đã tải đủ 25 file PDF (100%).
- [x] Pipeline Agent 1 (`pipeline_engineer`): Đã hoàn tất 25/25 kỳ (1,079 trang đạt 100% page coverage).
- [x] Thẩm định độc lập Agent 2 (`benchmark_evaluator`): Đã hoàn tất audit độc lập 25 kỳ (`evaluations/FPT_evaluation.md` & `FPT_evaluation.json`).
- [/] Nâng cấp Pipeline v2.1: Đã triển khai bộ lọc trang hành chính, từ điển ngữ nghĩa VAS, hỗ trợ Mã 280 (Báo cáo tình hình tài chính), và sửa lỗi false pass. Q1/2026 đã pass 100% sạch, Q4/2023 khôi phục đúng LNST 2,051 tỷ VND. Tỷ lệ pass quy tắc tăng lên 89.5%.

### 2.2. HPG (24 kỳ: 2020 Q1 - 2026 Q2)
- [x] BCTC PDFs: Đã tải đủ 24 file PDF (100%).
- [x] Đã hoàn thành 18/24 kỳ (7 kỳ 2024-2025 và 11 kỳ 2020-2022) - đạt 12/12 quy tắc kế toán cân đối ở 16/18 kỳ.
- [/] Mở rộng các kỳ còn lại (6 kỳ: Q1-Q4/2023, Q1-Q2/2026): Agent 1 đang chạy `process_ticker.py --ticker HPG`, hiện đang xử lý Q1/2023 trang 14/33.
- [ ] Thẩm định Agent 2 (`benchmark_evaluator`): Chạy `evaluate_ticker.py --ticker HPG` cho toàn bộ 24 kỳ ngay khi Agent 1 hoàn tất.

### 2.3. MWG (24 kỳ: 2020 Q1 - 2026 Q2)
- [x] BCTC PDFs: Đã tải đủ 24 file PDF (100%).
- [ ] Pipeline Agent 1 (`pipeline_engineer`): Chạy `process_ticker.py --ticker MWG --start-year 2020 --end-year 2026`.
- [ ] Thẩm định Agent 2 (`benchmark_evaluator`): Audit độc lập toàn bộ 24 kỳ của MWG.

### 2.4. VNM (16 kỳ: 2020 Q1 - 2025 Q4)
- [x] BCTC PDFs: Đã tải đủ 16 file PDF (100%).
- [ ] Pipeline Agent 1 (`pipeline_engineer`): Chạy `process_ticker.py --ticker VNM --start-year 2020 --end-year 2026`.
- [ ] Thẩm định Agent 2 (`benchmark_evaluator`): Audit độc lập toàn bộ 16 kỳ của VNM.

## 3. Các mã còn lại của Máy 1 (PC_Bang)
- [ ] VIC (26 kỳ)
- [ ] VHM (26 kỳ)
- [ ] NVL (25 kỳ)
- [ ] DXG (26 kỳ)
- [ ] KBC (25 kỳ)
- [ ] ITA (26 kỳ)
- [ ] CII (22 kỳ)
- [ ] HAG (26 kỳ)
- [ ] SBT (24 kỳ)
- [ ] DGC
- [ ] DCM
- [ ] DPM
