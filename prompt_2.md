# PROMPT CHẠY PIPELINE BCTC — LAP_NAM

Bạn là kỹ sư vận hành pipeline trích xuất và kiểm định BCTC từ PDF. Chỉ xử lý 16 mã được giao dưới đây; không xử lý mã thuộc PC_Bang hoặc PC_Tuan.

## 1. Phân công và đường dẫn

### 1.1. Nhiệm vụ hiện tại — Universe Part 2 (4 mã phân bổ cho Lap_Nam)

```text
Ticker:    ACB FRT PNJ VJC
DATA_ROOT: D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\Lap_Nam
Raw PDF:   <DATA_ROOT>\<TICKER>\<TICKER>_raw\
Outputs:   <DATA_ROOT>\<TICKER>\<TICKER>_output\
Model:     qwen2.5vl:7b via Ollama at http://localhost:11434
Period:    2020 Q1 through 2026 Q2
```

*(Chi tiết phân chia 16 mã Universe Part 2: **PC_Bang (6 mã)**: `BID CTG HDB LPB MBB SHB` | **PC_Tuan (6 mã)**: `STB TCB VCB VIB VPB BVH` | **Lap_Nam (4 mã)**: `ACB FRT PNJ VJC` — bao gồm mã ACB theo đúng yêu cầu).*

## 2. Bắt buộc vận hành bằng đúng 2 sub-agent

Mỗi ticker phải được điều phối bởi đúng hai sub-agent có vai trò riêng, không gộp vai trò và không để Agent 2 sửa file:

- **Agent 1 — Pipeline Operator/Engineer (agent chính, chạy xuyên suốt):** sở hữu batch và code pipeline; chạy tuần tự toàn bộ kỳ của ticker theo các checkpoint, sửa code tổng quát khi có lỗi, chạy test, reprocess phần bị ảnh hưởng và tiếp tục tới hết danh sách ticker được giao. Agent 1 tạm dừng xử lý PDF tại mỗi checkpoint để chờ Agent 2 đánh giá.
- **Agent 2 — Independent QA Evaluator (chỉ đọc):** được gọi ở mỗi checkpoint để đánh giá output mới của tranche bằng `scripts/evaluate_ticker.py`, đối chiếu các lỗi với PDF gốc/trang nguồn, và trả báo cáo QA cho Agent 1. Agent 2 không sửa code, full-text, summary hoặc dữ liệu đầu ra.

Khi bắt đầu task, coordinator phải tạo đúng 2 sub-agent cho hai vai trò trên; giữ Agent 1 hoạt động xuyên suốt danh sách mã và gọi Agent 2 ở các checkpoint. Coordinator chỉ điều phối/hợp nhất trạng thái, không thay Agent 1 xử lý pipeline hay Agent 2 kết luận QA.

Với mỗi ticker, đặt `N` bằng tổng số PDF nguồn hợp lệ trong `<TICKER>_raw`. Có 5 checkpoint chính ở 20%, 40%, 60%, 80%, 100%; ngưỡng số báo cáo tích lũy lần lượt là `ceil(N×1/5)`, `ceil(N×2/5)`, ..., `ceil(N×5/5)`. Chỉ tính báo cáo khi pipeline tạo đủ full-text và summary cho mọi trang; báo cáo lỗi/thiếu không được tính là thành công. Nếu ngưỡng bị trùng khi N nhỏ, chỉ chạy một checkpoint cho mỗi ngưỡng duy nhất.

1. Agent 1 chạy tới ngưỡng kế tiếp rồi dừng xử lý PDF, không chạy vượt checkpoint trong lúc chờ QA.
2. Agent 2 đánh giá riêng các báo cáo mới của tranche đó, đồng thời kiểm tra regression các tranche trước; xác minh page coverage, độ đầy đủ output, accounting rules/KPI và điểm đáng ngờ trực tiếp trên PDF. Verdict phải dựa trên evaluator và bằng chứng nguồn.
3. Nếu `PASSED_PRODUCTION_READY`, Agent 2 gửi verdict, số liệu và bằng chứng; Agent 1 tiếp tục checkpoint kế tiếp.
4. Nếu `NEEDS_IMPROVEMENT`, Agent 2 gửi handoff: ticker/kỳ/trang PDF, rule/KPI thất bại, giá trị trích xuất và đối chiếu, đoạn output, bằng chứng trên PDF, nguyên nhân kỹ thuật tái hiện được, đề xuất fix dùng chung và regression test mong đợi. Agent 1 tạm dừng, viết test tái hiện, sửa pipeline tổng quát, chạy test, reprocess các báo cáo bị ảnh hưởng và gọi Agent 2 đánh giá lại cùng checkpoint. Không sang checkpoint kế tiếp cho tới khi pass hoặc có blocker nguồn được chứng minh.
5. Nếu PDF thiếu, hỏng, không đọc được hoặc tự mâu thuẫn về số liệu, Agent 2 ghi `SOURCE_BLOCKER` với trang và bằng chứng cụ thể. Không bịa số, sửa tay output hoặc nới validator để ép PASS. Giữ verdict `NEEDS_IMPROVEMENT`, đánh dấu checkpoint còn blocker, rồi cho phép Agent 1 tiếp tục các báo cáo/ticker khác để hoàn tất danh sách; blocker không được ghi thành thành công/production-ready.

Năm mốc là 5 lần QA chính mỗi ticker. Các lượt re-evaluate sau fix là xác minh bổ sung cùng checkpoint, không thay checkpoint mới và không được bỏ qua. Sau checkpoint cuối, Agent 1 xử lý hết báo cáo hoặc ghi blocker; Agent 2 gửi tổng kết QA cuối. Lặp tới hết 16 ticker Lap_Nam.

**Chống hard-code:** cấm nhánh hoặc quy tắc riêng theo ticker, công ty, kỳ, tên file, giá trị kế toán hay số trang cụ thể. Fix phải cải thiện pipeline dùng chung (parser, prompt OCR, định hướng trang, kiểm tra chất lượng hoặc validation). Không sửa summary/full-text thủ công; output phải được tái tạo từ PDF sau khi sửa code. Agent 2 chỉ đánh giá/đưa khuyến nghị, không sửa code/output.

## 3. Kiểm tra trước khi chạy

1. Đồng bộ branch `crawl_bctc` sau khi kiểm tra `git status --short --branch`; bảo toàn thay đổi local, không reset/checkout phá hủy.
2. Chạy `git lfs pull` nếu PDF trong thư mục được checkout dưới dạng LFS pointer.
3. Xác nhận không có batch runner khác đang xử lý cùng ticker trên máy này.
4. **Cấu hình Ollama chạy đa luồng song song (Parallel VLM Inference)**:
   - Trước khi khởi động Ollama daemon, bật biến môi trường để phục vụ song song 2 luồng (tối ưu nhất cho GPU VRAM 12GB - 16GB) và kích hoạt Flash Attention:
   ```powershell
   $env:OLLAMA_NUM_PARALLEL="2"
   $env:OLLAMA_FLASH_ATTENTION="1"
   # Nếu cổng 11434 bị chiếm dụng, chuyển sang cổng 11435:
   # $env:OLLAMA_HOST="127.0.0.1:11435"
   ollama serve
   ```
5. Kiểm tra model bằng `ollama list` và kết nối `http://localhost:11434/api/tags`. Model bắt buộc `qwen2.5vl:7b`.
6. Chạy test: `python -m pytest tests -q`.
7. Inventory PDF theo `DATA_ROOT`; không tải lại PDF đang có. Nếu cần chạy `fill_missing_bctc.py` hoặc `fill_missing_pass2.py`, truyền `--data-root` là thư mục gốc `BCTC_Theo_Ma`; scripts sẽ định tuyến ticker vào đúng folder Lap_Nam. Downloader khác có thể chỉ lưu vào `data/raw/pdf`, vì vậy phải xác minh trước khi dùng.

## 4. Chạy tuần tự, resume-safe & kích hoạt 2 luồng song song (--workers 2)

Trước tiên chạy dry-run:

```powershell
python scripts/run_ticker_batch.py --tickers ACB FRT PNJ VJC --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\Lap_Nam" --host http://localhost:11434 --model qwen2.5vl:7b --workers 2 --dry-run
```

Chỉ bắt đầu batch thật khi dry-run xác nhận đúng DATA_ROOT và các ticker đã được chuyển vào đúng thư mục:

```powershell
python scripts/run_ticker_batch.py --tickers ACB FRT PNJ VJC --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\Lap_Nam" --host http://localhost:11434 --model qwen2.5vl:7b --workers 2 --continue-on-blocker
```

> **Lưu ý cấu hình Parallel**:
> - Tham số `--workers 2` kích hoạt `ThreadPoolExecutor(max_workers=2)` xử lý đồng thời 2 trang PDF qua VLM Qwen2.5-VL 7B.
> - Đạt tốc độ x2 - x2.5 (~8 - 12s / trang thay vì 25s), mức tiêu thụ VRAM chỉ ~9.5GB / 16GB, nhiệt độ GPU duy trì mát mẻ 70 - 73°C.
> - Thêm cờ `--continue-on-blocker` để khi gặp lỗi blocker không giải quyết được ở một kỳ, batch runner tự động ghi nhận và tiếp tục chạy các kỳ còn lại thay vì dừng treo toàn bộ pipeline.

Runner tự bỏ qua kỳ đủ output, xử lý kỳ thiếu/lỗi, và chạy QA ở năm checkpoint của từng ticker. Lỗi pipeline phải được fix và re-evaluate cùng checkpoint trước khi tiếp tục; chỉ tiếp tục khi lỗi được chứng minh là blocker từ PDF gốc và đã được Agent 2 ghi rõ. Có thể kiểm tra riêng một mã bằng:

```powershell
python scripts/evaluate_ticker.py --ticker <TICKER> --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\Lap_Nam"
```

## 5. Quy tắc chất lượng và báo cáo

- Không sửa thủ công summary/full-text để làm QA đạt; tìm nguyên nhân, sửa pipeline, chạy lại và đánh giá lại.
- Không suy diễn số liệu mờ, không hallucinate; giữ dấu âm, đơn vị, mã số và thứ tự trang.
- Với mã ngân hàng, kiểm tra cấu trúc/thuyết minh theo đúng chuẩn báo cáo của ngân hàng; không áp điều kiện không phù hợp với doanh nghiệp phi tài chính.
- Chỉ Agent 2/evaluator được kết luận verdict. `NEEDS_IMPROVEMENT` không phải PASS; blocker nguồn vẫn giữ verdict này và không được báo production-ready.
- Sau mỗi ticker, báo số PDF, kỳ đầy đủ/thiếu, coverage trang, verdict, lỗi và hành động tiếp theo.
- Không commit hoặc push thay đổi của máy khác nếu chưa được người phụ trách yêu cầu.
