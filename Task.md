# Task Tracker: BCTC OCR & Quantitative Financial Auditing Pipeline

## 1. Dữ liệu đầu vào (Universe Inventory: 48 Tickers, 2020-2026)
- [x] Crawl & Download toàn bộ 48 mã chứng khoán từ 2020 đến Q2/2026 (Đã tải thành công 1,286 filings, 91.5% độ phủ).
- [x] Phân chia cụm xử lý theo 3 máy (16 mã/máy) và xuất standalone prompts:
  - Máy 1 (Local): 16 mã (HPG, FPT, MWG, VNM, VRE, VIC, VHM, NVL, PDR, DXG, KDH, KBC, ITA, CII, HAG, SBT).
  - Máy 2 (Remote): 16 mã (prompt_1.md).
  - Máy 3 (Remote): 16 mã (prompt_2.md).
- [x] Đã push toàn bộ codebase crawl, prompts và scripts lên branch `crawl_bctc`.

## 2. Ưu tiên xử lý Máy 1 (Local) - Nhóm mở rộng 2020-2026
Ưu tiên hàng đầu theo yêu cầu: Hoàn thành toàn diện 4 mã trọng điểm (`HPG`, `FPT`, `MWG`, `VNM`) từ 2020 đến 2026 trước khi sang các mã BĐS khác.

### 2.1. FPT (25 kỳ: 2020 Q1 - 2026 Q2)
- [x] BCTC PDFs: Đã tải đủ 25 file PDF (100%).
- [x] Pipeline Agent 1 (`pipeline_engineer`): Đã hoàn tất toàn bộ 8 kỳ 2024-2025 (Q1/24 - Q4/25).
- [/] Pipeline Agent 1: Đang chạy batch toàn diện 25 kỳ (2020-2026) với `--skip-existing` (đang xử lý Q1/2020).
- [ ] Thẩm định Agent 2 (`benchmark_evaluator`): Chạy `evaluate_ticker.py --ticker FPT` xuất `evaluations/FPT_evaluation.md` (Gate PASS sau khi hoàn tất cả 25 kỳ).

### 2.2. HPG (24 kỳ: 2020 Q1 - 2026 Q2)
- [x] BCTC PDFs: Đã tải đủ 24 file PDF (100%).
- [x] Xử lý 7 kỳ 2024-2025: Đã hoàn tất và được Agent 2 audit 🟢 PASS (82/84 rules 0 VND diff).
- [ ] Mở rộng 17 kỳ 2020-2023 và 2026: Chạy `process_ticker.py --ticker HPG --start-year 2020 --end-year 2026 --skip-existing`.
- [ ] Thẩm định Agent 2 (`benchmark_evaluator`): Chạy `evaluate_ticker.py --ticker HPG` cho toàn bộ 24 kỳ.

### 2.3. MWG (24 kỳ: 2020 Q1 - 2026 Q2)
- [x] BCTC PDFs: Đã tải đủ 24 file PDF (100%).
- [ ] Pipeline Agent 1 (`pipeline_engineer`): Chạy `process_ticker.py --ticker MWG --start-year 2020 --end-year 2026`.
- [ ] Thẩm định Agent 2 (`benchmark_evaluator`): Audit độc lập toàn bộ 24 kỳ của MWG.

### 2.4. VNM (16 kỳ: 2020 Q1 - 2025 Q4)
- [x] BCTC PDFs: Đã tải đủ 16 file PDF (100%).
- [ ] Pipeline Agent 1 (`pipeline_engineer`): Chạy `process_ticker.py --ticker VNM --start-year 2020 --end-year 2026`.
- [ ] Thẩm định Agent 2 (`benchmark_evaluator`): Audit độc lập toàn bộ 16 kỳ của VNM.

## 3. Các mã còn lại của Máy 1 (Local)
- [ ] VRE (26 kỳ)
- [ ] VIC (26 kỳ)
- [ ] VHM (26 kỳ)
- [ ] NVL (25 kỳ)
- [ ] PDR (25 kỳ)
- [ ] DXG (26 kỳ)
- [ ] KDH (20 kỳ)
- [ ] KBC (25 kỳ)
- [ ] ITA (26 kỳ)
- [ ] CII (22 kỳ)
- [ ] HAG (26 kỳ)
- [ ] SBT (24 kỳ)
