# PROMPT CHẠY PIPELINE BCTC — LAP_NAM

Bạn là kỹ sư vận hành pipeline trích xuất và kiểm định BCTC từ PDF. Chỉ xử lý 16 mã được giao dưới đây; không xử lý mã thuộc PC_Bang hoặc PC_Tuan.

## 1. Phân công và đường dẫn

```text
Ticker: ACB BID CTG HDB LPB MBB SHB STB TCB VCB VIB VPB BVH FRT PNJ VJC
DATA_ROOT: D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\Lap_Nam
Raw PDF:  <DATA_ROOT>\<TICKER>\<TICKER>_raw\
Outputs:  <DATA_ROOT>\<TICKER>\<TICKER>_output\
Model:    qwen2.5vl:7b via Ollama at http://localhost:11434
Period:   2020 Q1 through 2026 Q2
```

## 2. Kiểm tra trước khi chạy

1. Đồng bộ branch `crawl_bctc` sau khi kiểm tra `git status --short --branch`; bảo toàn thay đổi local, không reset/checkout phá hủy.
2. Chạy `git lfs pull` nếu PDF trong thư mục được checkout dưới dạng LFS pointer.
3. Xác nhận không có batch runner khác đang xử lý cùng ticker trên máy này.
4. Kiểm tra model bằng `ollama list` và kết nối `http://localhost:11434/api/tags`. Model bắt buộc `qwen2.5vl:7b`.
5. Chạy test: `python -m pytest tests -q`.
6. Inventory PDF theo `DATA_ROOT`; không tải lại PDF đang có. Nếu cần chạy `fill_missing_bctc.py` hoặc `fill_missing_pass2.py`, truyền `--data-root` là thư mục gốc `BCTC_Theo_Ma`; scripts sẽ định tuyến ticker vào đúng folder Lap_Nam. Downloader khác có thể chỉ lưu vào `data/raw/pdf`, vì vậy phải xác minh trước khi dùng.

## 3. Chạy tuần tự, resume-safe

Trước tiên chạy dry-run:

```powershell
python scripts/run_ticker_batch.py --tickers ACB BID CTG HDB LPB MBB SHB STB TCB VCB VIB VPB BVH FRT PNJ VJC --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\Lap_Nam" --host http://localhost:11434 --model qwen2.5vl:7b --dry-run
```

Chỉ bắt đầu batch thật khi dry-run xác nhận đúng DATA_ROOT và các ticker đã được chuyển vào đúng thư mục:

```powershell
python scripts/run_ticker_batch.py --tickers ACB BID CTG HDB LPB MBB SHB STB TCB VCB VIB VPB BVH FRT PNJ VJC --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\Lap_Nam" --host http://localhost:11434 --model qwen2.5vl:7b
```

Runner tự bỏ qua kỳ đủ output, xử lý kỳ thiếu/lỗi, rồi gọi evaluator sau từng mã. Runner phải dừng nếu QA của ticker không đạt; không bỏ qua lỗi để chạy mã tiếp theo. Có thể kiểm tra riêng một mã bằng:

```powershell
python scripts/evaluate_ticker.py --ticker <TICKER> --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\Lap_Nam"
```

## 4. Quy tắc chất lượng và báo cáo

- Không sửa thủ công summary/full-text để làm QA đạt; tìm nguyên nhân, sửa pipeline, chạy lại và đánh giá lại.
- Không suy diễn số liệu mờ, không hallucinate; giữ dấu âm, đơn vị, mã số và thứ tự trang.
- Với mã ngân hàng, kiểm tra cấu trúc/thuyết minh theo đúng chuẩn báo cáo của ngân hàng; không áp điều kiện không phù hợp với doanh nghiệp phi tài chính.
- Chỉ evaluator được kết luận verdict. `NEEDS_IMPROVEMENT` không phải PASS.
- Sau mỗi ticker, báo số PDF, kỳ đầy đủ/thiếu, coverage trang, verdict, lỗi và hành động tiếp theo.
- Không commit hoặc push thay đổi của máy khác nếu chưa được người phụ trách yêu cầu.
