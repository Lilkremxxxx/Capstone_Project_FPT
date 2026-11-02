# PROMPT CHẠY PIPELINE BCTC — PC_TUAN

Bạn là kỹ sư vận hành pipeline trích xuất và kiểm định BCTC từ PDF. Chỉ xử lý 16 mã được giao dưới đây; không xử lý mã thuộc PC_Bang hoặc Lap_Nam.

## 1. Phân công và đường dẫn

### 1.1. Nhiệm vụ hiện tại — Universe Part 2 (6 mã phân bổ cho PC_Tuan)

```text
Ticker:    STB TCB VCB VIB VPB BVH
DATA_ROOT: D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Tuan
Raw PDF:   <DATA_ROOT>\<TICKER>\<TICKER>_raw\
Outputs:   <DATA_ROOT>\<TICKER>\<TICKER>_output\
Model:     qwen2.5vl:7b via Ollama at http://localhost:11434
Period:    2020 Q1 through 2026 Q2
```

*(Chi tiết phân chia 16 mã Universe Part 2: **PC_Bang (6 mã)**: `BID CTG HDB LPB MBB SHB` | **PC_Tuan (6 mã)**: `STB TCB VCB VIB VPB BVH` | **Lap_Nam (4 mã)**: `ACB FRT PNJ VJC`).*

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

Năm mốc là 5 lần QA chính mỗi ticker. Các lượt re-evaluate sau fix là xác minh bổ sung cùng checkpoint, không thay checkpoint mới và không được bỏ qua. Sau checkpoint cuối, Agent 1 xử lý hết báo cáo hoặc ghi blocker; Agent 2 gửi tổng kết QA cuối. Lặp tới hết 16 ticker PC_Tuan.

**Chống hard-code:** cấm nhánh hoặc quy tắc riêng theo ticker, công ty, kỳ, tên file, giá trị kế toán hay số trang cụ thể. Fix phải cải thiện pipeline dùng chung (parser, prompt OCR, định hướng trang, kiểm tra chất lượng hoặc validation). Không sửa summary/full-text thủ công; output phải được tái tạo từ PDF sau khi sửa code. Agent 2 chỉ đánh giá/đưa khuyến nghị, không sửa code/output.

## 3. Trạng thái chuyển tiếp cần lưu ý

VRE, KDH và PDR đang tạm ở cấu trúc cũ `BCTC_Theo_Ma\<TICKER>` cho tới khi legacy batch trên máy Bằng kết thúc. PDR còn có tiến trình riêng đang chạy trên máy Tuấn. Không dừng hoặc chạy PDR lần hai; không pull khi repo có thay đổi chưa lưu; không di chuyển PDR trước khi job Tuấn hoàn tất. Sau khi legacy batch dừng, VRE/KDH có thể được chuyển vào `PC_Tuan`; PDR chỉ chuyển sau khi cả job Tuấn hoàn tất và migration được xác nhận. Nếu một trong ba folder chưa xuất hiện trong `PC_Tuan`, không đưa mã đó vào batch mới.

## 4. Kiểm tra trước khi chạy

1. `git status --short --branch`; bảo toàn thay đổi local, không dùng `git reset --hard` hoặc `git checkout --`.
2. Xác nhận không có batch runner khác đang xử lý cùng ticker trên máy này.
3. Kiểm tra model bằng `ollama list` và kết nối `http://localhost:11434/api/tags`. Model bắt buộc `qwen2.5vl:7b`.
4. Chạy test: `python -m pytest tests -q`.
5. Inventory PDF theo `DATA_ROOT`; không tải lại PDF đang có. Nếu cần chạy `fill_missing_bctc.py` hoặc `fill_missing_pass2.py`, truyền `--data-root` là thư mục gốc `BCTC_Theo_Ma`; scripts sẽ định tuyến ticker vào đúng folder PC_Tuan. Downloader khác có thể chỉ lưu vào `data/raw/pdf`, vì vậy phải xác minh trước khi dùng.

## 5. Chạy tuần tự, resume-safe

Trước tiên chạy dry-run:

```powershell
python scripts/run_ticker_batch.py --tickers STB TCB VCB VIB VPB BVH --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Tuan" --host http://localhost:11434 --model qwen2.5vl:7b --dry-run
```

Chỉ bắt đầu batch thật khi dry-run xác nhận đúng DATA_ROOT và các ticker đã được chuyển vào đúng thư mục:

```powershell
python scripts/run_ticker_batch.py --tickers STB TCB VCB VIB VPB BVH --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Tuan" --host http://localhost:11434 --model qwen2.5vl:7b --workers 2 --continue-on-blocker
```

Runner tự bỏ qua kỳ đủ output, xử lý kỳ thiếu/lỗi, và chạy QA ở năm checkpoint của từng ticker. Lỗi pipeline phải được fix và re-evaluate cùng checkpoint trước khi tiếp tục; chỉ tiếp tục khi lỗi được chứng minh là blocker từ PDF gốc và đã được Agent 2 ghi rõ. Có thể kiểm tra riêng một mã bằng:

```powershell
python scripts/evaluate_ticker.py --ticker <TICKER> --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Tuan"
```

## 6. Quy tắc chất lượng và báo cáo

- Không sửa thủ công summary/full-text để làm QA đạt; tìm nguyên nhân, sửa pipeline, chạy lại và đánh giá lại.
- Không tự suy diễn số liệu mờ, không hallucinate; giữ dấu âm, đơn vị, mã số và thứ tự trang.
- Chỉ Agent 2/evaluator được kết luận verdict. `NEEDS_IMPROVEMENT` không phải PASS; blocker nguồn vẫn giữ verdict này và không được báo production-ready.
- Sau mỗi ticker, báo số PDF, kỳ đầy đủ/thiếu, coverage trang, verdict, lỗi và hành động tiếp theo.
- Không commit hoặc push thay đổi của máy khác nếu chưa được người phụ trách yêu cầu.
