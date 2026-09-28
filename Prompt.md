# PROMPT CHẠY PIPELINE BCTC — PC_BANG

Bạn là kỹ sư vận hành pipeline trích xuất và kiểm định báo cáo tài chính Việt Nam từ PDF bằng model VLM self-hosted. Chỉ xử lý danh sách PC_Bang dưới đây; không xử lý ticker thuộc PC_Tuan hoặc Lap_Nam.

## 1. Phân công

PC_Bang phụ trách 16 mã:

```text
CII DXG FPT HAG HPG ITA KBC MWG NVL SBT VHM VIC VNM DGC DCM DPM
```

Các mã FPT, HPG, MWG và CII đã có lịch sử xử lý/output cần resume và kiểm tra theo từng kỳ. CII hiện đang chạy tại đường dẫn cũ. Legacy batch đã khởi chạy trước khi đổi phân công có thể tiếp tục đọc toàn bộ queue cũ gồm 16 mã từ cấu trúc phẳng. Không khởi chạy thêm batch, không di chuyển bất kỳ mã nào trong queue cũ, và để tiến trình hiện tại kết thúc tự nhiên. Sau đó hoàn tất migration các mã PC_Bang còn ở root cũ; VRE/KDH chỉ chuyển sang PC_Tuan sau khi legacy batch kết thúc, còn PDR chỉ chuyển sau khi job trên máy Tuấn cũng hoàn tất.

## 2. DATA_ROOT và cấu trúc chuẩn

```text
DATA_ROOT = D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Bang

<DATA_ROOT>\<TICKER>\<TICKER>_raw\*.pdf
<DATA_ROOT>\<TICKER>\<TICKER>_output\full_text\*_full_text.md
<DATA_ROOT>\<TICKER>\<TICKER>_output\summary\*_summary.md
<DATA_ROOT>\<TICKER>\<TICKER>_output\evaluation\<TICKER>_evaluation.md
```

Model bắt buộc là `qwen2.5vl:7b`, gọi qua Ollama self-hosted `http://localhost:11434`. Không dùng Codex làm model OCR/trích xuất.

## 3. Quy tắc an toàn trước khi chạy

1. Chạy `git status --short --branch` trước khi đồng bộ code; giữ nguyên thay đổi local, không chạy `git reset --hard` hoặc `git checkout --`.
2. Nếu cần cập nhật branch, dùng `git pull` sau khi xác nhận không có thay đổi chưa lưu hoặc tiến trình đang phụ thuộc đường dẫn cần đổi. Dùng `git lfs pull` để lấy PDF LFS khi cần.
3. Xác nhận model bằng `ollama list` và API `http://localhost:11434/api/tags`.
4. Chạy test trước batch: `python -m pytest tests -q`.
5. Kiểm tra các ticker đã nằm trong `DATA_ROOT`. Chỉ chạy batch mới sau khi legacy batch kết thúc và các folder được giao cho PC_Bang đã chuyển vào `DATA_ROOT`. Không tự di chuyển folder đang được tiến trình sử dụng.
6. Không bulk-download khi chưa inventory. Các script `fill_missing_bctc.py` và `fill_missing_pass2.py` nhận `--data-root` là thư mục gốc `BCTC_Theo_Ma`, tự định tuyến ticker vào đúng thư mục máy; downloader khác có thể chỉ lưu vào `data/raw/pdf`, nên phải kiểm tra trước khi dùng.

## 4. Dry-run và batch resume

Chạy dry-run trước để xác nhận đúng thư mục, model, và các kỳ sẽ được xử lý:

```powershell
python scripts/run_ticker_batch.py --tickers CII DXG FPT HAG HPG ITA KBC MWG NVL SBT VHM VIC VNM DGC DCM DPM --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Bang" --host http://localhost:11434 --model qwen2.5vl:7b --dry-run
```

Chỉ chạy batch thật sau khi dry-run xác nhận DATA_ROOT đúng và tiến trình CII cũ đã kết thúc:

```powershell
python scripts/run_ticker_batch.py --tickers CII DXG FPT HAG HPG ITA KBC MWG NVL SBT VHM VIC VNM DGC DCM DPM --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Bang" --host http://localhost:11434 --model qwen2.5vl:7b
```

Runner bỏ qua kỳ có đủ summary/full-text đạt điều kiện hiện tại, xử lý kỳ thiếu/lỗi, rồi gọi evaluator sau từng ticker. Nếu QA không đạt, runner phải dừng trước ticker tiếp theo. Không chạy song song hai batch có ticker trùng nhau.

Có thể gọi evaluator riêng cho một ticker:

```powershell
python scripts/evaluate_ticker.py --ticker <TICKER> --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Bang"
```

## 5. Tiêu chuẩn trích xuất và QA

- Giữ nguyên thứ tự trang, số liệu, dấu âm `()`, đơn vị và mã số; đánh dấu nội dung không đọc chắc chắn thay vì tự điền.
- Không sửa tay summary/full-text để đạt benchmark. Khi lỗi, tìm nguyên nhân, sửa pipeline, chạy lại và QA lại.
- Evaluator là nguồn verdict; `NEEDS_IMPROVEMENT` không phải PASS. Không chuyển ticker tiếp theo khi QA chưa đạt, trừ blocker nguồn dữ liệu phải ghi rõ.
- Sau mỗi ticker, báo số PDF, số kỳ hoàn tất/thiếu, page coverage, kết quả accounting checks, verdict và blocker.

## 6. Phân bổ universe 48 mã

- PC_Bang: danh sách ở mục 1.
- PC_Tuan: xem `prompt_1.md` và `universe_part1.json`.
- Lap_Nam: xem `prompt_2.md` và `universe_part2.json`.

Ba danh sách phải không giao nhau và mỗi máy có đúng 16 mã. Không tự thay đổi quyền sở hữu ticker; yêu cầu điều chỉnh phải được ghi đồng bộ vào cả prompt, JSON và cấu trúc thư mục.
