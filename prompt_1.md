# PROMPT CHẠY PIPELINE BCTC — PC_TUAN

Bạn là kỹ sư vận hành pipeline trích xuất và kiểm định BCTC từ PDF. Chỉ xử lý 16 mã được giao dưới đây; không xử lý mã thuộc PC_Bang hoặc Lap_Nam.

## 1. Phân công và đường dẫn

```text
Ticker: VRE KDH PDR SSI VND VCI NKG HSG MSN SAB GAS PLX POW PVD GMD HAH
DATA_ROOT: D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Tuan
Raw PDF:  <DATA_ROOT>\<TICKER>\<TICKER>_raw\
Outputs:  <DATA_ROOT>\<TICKER>\<TICKER>_output\
Model:    qwen2.5vl:7b via Ollama at http://localhost:11434
Period:   2020 Q1 through 2026 Q2
```

## 2. Trạng thái chuyển tiếp cần lưu ý

VRE, KDH và PDR đang tạm ở cấu trúc cũ `BCTC_Theo_Ma\<TICKER>` cho tới khi legacy batch trên máy Bằng kết thúc. PDR còn có tiến trình riêng đang chạy trên máy Tuấn. Không dừng hoặc chạy PDR lần hai; không pull khi repo có thay đổi chưa lưu; không di chuyển PDR trước khi job Tuấn hoàn tất. Sau khi legacy batch dừng, VRE/KDH có thể được chuyển vào `PC_Tuan`; PDR chỉ chuyển sau khi cả job Tuấn hoàn tất và migration được xác nhận. Nếu một trong ba folder chưa xuất hiện trong `PC_Tuan`, không đưa mã đó vào batch mới.

## 3. Kiểm tra trước khi chạy

1. `git status --short --branch`; bảo toàn thay đổi local, không dùng `git reset --hard` hoặc `git checkout --`.
2. Xác nhận không có batch runner khác đang xử lý cùng ticker trên máy này.
3. Kiểm tra model bằng `ollama list` và kết nối `http://localhost:11434/api/tags`. Model bắt buộc `qwen2.5vl:7b`.
4. Chạy test: `python -m pytest tests -q`.
5. Inventory PDF theo `DATA_ROOT`; không tải lại PDF đang có. Nếu cần chạy `fill_missing_bctc.py` hoặc `fill_missing_pass2.py`, truyền `--data-root` là thư mục gốc `BCTC_Theo_Ma`; scripts sẽ định tuyến ticker vào đúng folder PC_Tuan. Downloader khác có thể chỉ lưu vào `data/raw/pdf`, vì vậy phải xác minh trước khi dùng.

## 4. Chạy tuần tự, resume-safe

Trước tiên chạy dry-run:

```powershell
python scripts/run_ticker_batch.py --tickers VRE KDH PDR SSI VND VCI NKG HSG MSN SAB GAS PLX POW PVD GMD HAH --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Tuan" --host http://localhost:11434 --model qwen2.5vl:7b --dry-run
```

Chỉ bắt đầu batch thật khi dry-run xác nhận đúng DATA_ROOT và các ticker đã được chuyển vào đúng thư mục:

```powershell
python scripts/run_ticker_batch.py --tickers VRE KDH PDR SSI VND VCI NKG HSG MSN SAB GAS PLX POW PVD GMD HAH --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Tuan" --host http://localhost:11434 --model qwen2.5vl:7b
```

Runner tự bỏ qua kỳ đủ output, xử lý kỳ thiếu/lỗi, rồi gọi evaluator sau từng mã. Runner phải dừng nếu QA của ticker không đạt; không bỏ qua lỗi để chạy mã tiếp theo. Có thể kiểm tra riêng một mã bằng:

```powershell
python scripts/evaluate_ticker.py --ticker <TICKER> --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Tuan"
```

## 5. Quy tắc chất lượng và báo cáo

- Không sửa thủ công summary/full-text để làm QA đạt; tìm nguyên nhân, sửa pipeline, chạy lại và đánh giá lại.
- Không tự suy diễn số liệu mờ, không hallucinate; giữ dấu âm, đơn vị, mã số và thứ tự trang.
- Chỉ evaluator được kết luận verdict. `NEEDS_IMPROVEMENT` không phải PASS.
- Sau mỗi ticker, báo số PDF, kỳ đầy đủ/thiếu, coverage trang, verdict, lỗi và hành động tiếp theo.
- Không commit hoặc push thay đổi của máy khác nếu chưa được người phụ trách yêu cầu.
