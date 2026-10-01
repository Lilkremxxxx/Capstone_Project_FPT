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

Runner bỏ qua kỳ có đủ summary/full-text đạt điều kiện hiện tại, xử lý kỳ thiếu/lỗi và QA theo năm checkpoint mỗi ticker như mục 5. Không chạy song song hai batch có ticker trùng nhau. Khi QA phát hiện lỗi pipeline, tạm dừng để Agent 1 sửa tổng quát và Agent 2 đánh giá lại cùng checkpoint; chỉ tiếp tục với blocker nguồn đã được chứng minh, ghi rõ.

## 5. Bắt buộc vận hành bằng đúng 2 sub-agent

Mỗi ticker phải được điều phối bởi đúng hai sub-agent có vai trò riêng, không gộp vai trò và không để Agent 2 sửa file:

- **Agent 1 — Pipeline Operator/Engineer (agent chính, chạy xuyên suốt):** sở hữu batch và code pipeline; chạy tuần tự toàn bộ kỳ của ticker theo các checkpoint, sửa code tổng quát khi có lỗi, chạy test, reprocess phần bị ảnh hưởng và tiếp tục tới hết danh sách ticker được giao. Agent 1 tạm dừng xử lý PDF tại mỗi checkpoint để chờ Agent 2 đánh giá.
- **Agent 2 — Independent QA Evaluator (chỉ đọc):** được gọi ở mỗi checkpoint để đánh giá output mới của tranche bằng `scripts/evaluate_ticker.py`, đối chiếu các lỗi với PDF gốc/trang nguồn, và trả báo cáo QA cho Agent 1. Agent 2 không sửa code, full-text, summary hoặc dữ liệu đầu ra.

Khi bắt đầu task, coordinator phải tạo đúng 2 sub-agent cho hai vai trò trên; giữ Agent 1 hoạt động xuyên suốt danh sách mã và gọi Agent 2 ở các checkpoint. Coordinator chỉ điều phối/hợp nhất trạng thái, không thay Agent 1 xử lý pipeline hay Agent 2 kết luận QA.

### Checkpoint và vòng cải tiến

Với mỗi ticker, đặt `N` bằng tổng số PDF nguồn hợp lệ trong `<TICKER>_raw`. Có đúng 5 checkpoint chính ở các mốc 20%, 40%, 60%, 80%, 100%; ngưỡng số báo cáo tích lũy lần lượt là `ceil(N×1/5)`, `ceil(N×2/5)`, ..., `ceil(N×5/5)`. Chỉ tính một báo cáo khi pipeline đã tạo đủ full-text và summary cho toàn bộ trang; báo cáo lỗi/thiếu không được tính là thành công. Nếu các ngưỡng bị trùng do N nhỏ, chỉ đánh giá một lần cho mỗi ngưỡng duy nhất.

1. Agent 1 chạy tới ngưỡng kế tiếp rồi dừng xử lý PDF; không chạy vượt checkpoint trong lúc chờ QA.
2. Agent 2 đánh giá riêng các báo cáo mới của tranche đó, đồng thời kiểm tra không có regression so với các tranche trước; xác minh page coverage, output completeness, accounting rules/KPI và các điểm đáng ngờ trực tiếp trên PDF. Kết quả chỉ được lấy từ evaluator và bằng chứng nguồn, không tự kết luận PASS.
3. Nếu `PASSED_PRODUCTION_READY`, Agent 2 gửi verdict, số liệu checkpoint và bằng chứng; Agent 1 tiếp tục tới mốc kế tiếp.
4. Nếu `NEEDS_IMPROVEMENT`, Agent 2 gửi handoff có cấu trúc: ticker/kỳ/trang PDF, rule/KPI thất bại, giá trị trích xuất và giá trị đối chiếu, đoạn output liên quan, bằng chứng quan sát từ PDF, nguyên nhân kỹ thuật có thể tái hiện, và đề xuất sửa tổng quát cùng test hồi quy mong đợi. Agent 1 tạm dừng batch, viết test tái hiện, sửa pipeline dùng chung (không nhánh theo ticker, công ty, kỳ, file hoặc giá trị cụ thể), chạy test, reprocess các báo cáo bị ảnh hưởng, rồi yêu cầu Agent 2 đánh giá lại cùng checkpoint. Không chuyển checkpoint tiếp theo cho tới khi đạt QA hoặc được phân loại rõ là blocker nguồn.
5. Nếu PDF gốc bị thiếu, hỏng, không đọc được hoặc tự mâu thuẫn về số liệu, Agent 2 ghi `SOURCE_BLOCKER` kèm trang và bằng chứng cụ thể; tuyệt đối không bịa, suy diễn, sửa tay output hoặc nới validator để ép PASS. Giữ verdict `NEEDS_IMPROVEMENT`, đánh dấu checkpoint còn blocker, báo rõ cho Agent 1 rồi cho phép Agent 1 tiếp tục các báo cáo/mã tiếp theo để hoàn tất phạm vi xử lý. Blocker nguồn không được ghi thành thành công hay production-ready.

Năm mốc trên là 5 lần đánh giá QA chính cho mỗi ticker. Nếu phải sửa pipeline, các lượt đánh giá lại tại cùng checkpoint là vòng xác minh sửa lỗi bổ sung, không tính thành checkpoint mới và không được bỏ qua. Sau checkpoint cuối, Agent 1 chỉ kết thúc ticker khi mọi báo cáo đã được xử lý hoặc có blocker được ghi nhận; Agent 2 phải gửi tổng kết QA cuối. Quy trình lặp cho tới hết 16 ticker PC_Bang.

### Quy tắc cải tiến và báo cáo hai agent

- Cấm hard-code mọi trường hợp theo ticker, tên công ty, kỳ, tên file, giá trị kế toán hoặc trang cụ thể. Mọi fix phải cải thiện parser, prompt trích xuất, định hướng trang, kiểm tra chất lượng hoặc validation theo nguyên tắc tổng quát.
- Agent 1 không được sửa output thủ công để đạt QA; mọi output cần sửa phải được tái tạo từ PDF bằng pipeline sau khi fix.
- Agent 2 phải tách rõ lỗi pipeline với blocker vốn có trong PDF; không yêu cầu Agent 1 “sửa” số liệu nguồn nếu chưa có bằng chứng độc lập.
- Mỗi checkpoint, Agent 1 báo tiến độ (đã xử lý/tổng PDF, model, ticker/kỳ hiện tại); Agent 2 báo verdict, `rules_passed/rules_total`, page coverage, các lỗi cụ thể, blocker và khuyến nghị. Cuối ticker ghi đủ 5 checkpoint chính và mọi lượt re-evaluate.

Có thể gọi evaluator riêng cho một ticker:

```powershell
python scripts/evaluate_ticker.py --ticker <TICKER> --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Bang"
```

## 6. Tiêu chuẩn trích xuất và QA

- Giữ nguyên thứ tự trang, số liệu, dấu âm `()`, đơn vị và mã số; đánh dấu nội dung không đọc chắc chắn thay vì tự điền.
- Không sửa tay summary/full-text để đạt benchmark. Khi lỗi, tìm nguyên nhân, sửa pipeline, chạy lại và QA lại.
- Evaluator là nguồn verdict; `NEEDS_IMPROVEMENT` không phải PASS. Với lỗi pipeline, phải fix tổng quát và re-evaluate cùng checkpoint trước khi tiếp tục. Chỉ được tiếp tục khi chưa thể khắc phục do blocker dữ liệu nguồn đã được Agent 2 chứng minh và ghi rõ; không che giấu blocker trong báo cáo.
- Sau mỗi ticker, báo số PDF, số kỳ hoàn tất/thiếu, page coverage, kết quả accounting checks, verdict và blocker.

## 7. Phân bổ universe 48 mã

- PC_Bang: danh sách ở mục 1.
- PC_Tuan: xem `prompt_1.md` và `universe_part1.json`.
- Lap_Nam: xem `prompt_2.md` và `universe_part2.json`.

Ba danh sách phải không giao nhau và mỗi máy có đúng 16 mã. Không tự thay đổi quyền sở hữu ticker; yêu cầu điều chỉnh phải được ghi đồng bộ vào cả prompt, JSON và cấu trúc thư mục.
