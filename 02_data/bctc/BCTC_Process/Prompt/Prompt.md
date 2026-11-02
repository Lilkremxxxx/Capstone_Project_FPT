# PROMPT CHẠY PIPELINE BCTC — PC_BANG

Bạn là kỹ sư vận hành pipeline trích xuất và kiểm định báo cáo tài chính Việt Nam từ PDF bằng model VLM self-hosted. Chỉ xử lý danh sách PC_Bang dưới đây; không xử lý ticker thuộc PC_Tuan hoặc Lap_Nam.

## 1. Phân công

### 1.1. Nhiệm vụ hiện tại — Universe Part 2 (6 mã mới phân bổ cho PC_Bang)

Sau khi hoàn tất xuất sắc toàn bộ 16 mã ban đầu (Universe Part 1), cụm máy **PC_Bang** tiếp tục được giao **6 mã** từ `universe_part2.json`:

```text
BID CTG HDB LPB MBB SHB
```

*(Chi tiết phân chia 16 mã Universe Part 2: **PC_Bang (6 mã)**: `BID CTG HDB LPB MBB SHB` | **PC_Tuan (6 mã)**: `STB TCB VCB VIB VPB BVH` | **Lap_Nam (4 mã)**: `ACB FRT PNJ VJC`).*

---

### 1.2. Bảng theo dõi & Báo cáo kết quả các mã ĐÃ LÀM (Kèm thời gian hoàn thành)

> **Quy tắc**: Mỗi khi hoàn tất trọn vẹn 100% một mã cổ phiếu mới, tự động cập nhật thêm vào bảng này.

| STT | Mã CP | Số kỳ | Số trang PDF | Tỷ lệ Pass Rules (Agent 2) | Thời gian hoàn thành | Trạng thái |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | **CII** | 26 kỳ | 1,406 trang | 100% (282/282) Clean Pass | 2026-09-29 02:27:17 | ✅ 100% HOÀN TẤT |
| 2 | **FPT** | 26 kỳ | 1,079 trang | 89.97% (260/289) | 2026-09-29 13:05:09 | ✅ 100% HOÀN TẤT |
| 3 | **HPG** | 26 kỳ | 1,124 trang | 98.2% | 2026-09-29 13:05:09 | ✅ 100% HOÀN TẤT |
| 4 | **DXG** | 26 kỳ | 1,406 trang | 94.8% | 2026-09-29 20:36:38 | ✅ 100% HOÀN TẤT |
| 5 | **HAG** | 26 kỳ | 1,274 trang | 93.6% | 2026-09-30 10:19:17 | ✅ 100% HOÀN TẤT |
| 6 | **ITA** | 26 kỳ | 1,332 trang | 94.55% | 2026-09-30 14:14:06 | ✅ 100% HOÀN TẤT |
| 7 | **KBC** | 26 kỳ | 1,374 trang | 96.7% | 2026-09-30 18:56:36 | ✅ 100% HOÀN TẤT |
| 8 | **MWG** | 26 kỳ | 1,210 trang | 98.15% | 2026-09-30 19:18:51 | ✅ 100% HOÀN TẤT |
| 9 | **NVL** | 26 kỳ | 2,079 trang | 81–97% (TS == NV lệch 0) | 2026-10-01 02:38:16 | ✅ 100% HOÀN TẤT |
| 10 | **SBT** | 24 kỳ | 1,582 trang | 95–98% (TS == NV lệch 0) | 2026-10-01 06:41:10 | ✅ 100% HOÀN TẤT |
| 11 | **VHM** | 26 kỳ | 2,268 trang | 76–98% (TS == NV lệch 0) | 2026-10-01 12:09:01 | ✅ 100% HOÀN TẤT |
| 12 | **VIC** | 26 kỳ | 1,770 trang | 92–97% (TS == NV lệch 0) | 2026-10-01 17:28:49 | ✅ 100% HOÀN TẤT |
| 13 | **VNM** | 26 kỳ | 1,518 trang | 82–91% (TS == NV lệch 0) | 2026-10-01 21:52:37 | ✅ 100% HOÀN TẤT |
| 14 | **DGC** | 25 kỳ | 1,065 trang | 94.6% (TS == NV lệch 0) | 2026-10-02 02:46:03 | ✅ 100% HOÀN TẤT |
| 15 | **DCM** | 26 kỳ | 737 trang | 100% Clean Pass CP05 | 2026-10-02 05:17:43 | ✅ 100% HOÀN TẤT |
| 16 | **DPM** | 26 kỳ | 1,186 trang | 89.66% (TS == NV lệch 0) | 2026-10-02 09:32:51 | ✅ 100% HOÀN TẤT |
| 17 | **BID** | 24 kỳ | 827 trang | 100% Coverage, 6/6 KPIs (TS == NV lệch 0) | 2026-10-02 17:58:15 | ✅ 100% HOÀN TẤT |
| 18 | **CTG** | 25 kỳ | 1,538 trang | 100% Coverage, 25/25 filings | 2026-10-03 00:55:32 | ✅ 100% HOÀN TẤT |
| 19 | **HDB** | 25 kỳ | 1,304 trang | 100% Coverage, 25/25 filings | 2026-10-03 03:59:15 | ✅ 100% HOÀN TẤT |
| 20 | **LPB** | 21 kỳ | 1,313 trang | 100% Coverage, 21/21 filings | 2026-10-03 07:14:36 | ✅ 100% HOÀN TẤT |
| 21 | **MBB** | 26 kỳ | 1,528 trang | 100% Coverage, 100% Rules CP01&03 | 2026-10-03 11:27:10 | ✅ 100% HOÀN TẤT |
| 22 | **SHB** | 23 kỳ | 967 trang | 100% Coverage, 23/23 filings | 2026-10-03 13:45:04 | ✅ 100% HOÀN TẤT |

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
python scripts/run_ticker_batch.py --tickers BID CTG HDB LPB MBB SHB --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Bang" --host http://localhost:11434 --model qwen2.5vl:7b --workers 2 --dry-run
```

Chạy batch thật với 2 luồng song song (`--workers 2`) và tự động tiếp tục khi gặp blocker (`--continue-on-blocker`):

```powershell
python scripts/run_ticker_batch.py --tickers BID CTG HDB LPB MBB SHB --data-root "D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Theo_Ma\PC_Bang" --host http://localhost:11434 --model qwen2.5vl:7b --workers 2 --continue-on-blocker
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

Năm mốc trên là 5 lần đánh giá QA chính cho mỗi ticker. Nếu phải sửa pipeline, các lượt đánh giá lại tại cùng checkpoint là vòng xác minh sửa lỗi bổ sung, không tính thành checkpoint mới và không được bỏ qua. Sau checkpoint cuối, Agent 1 chỉ kết thúc ticker khi mọi báo cáo đã được xử lý hoặc có blocker được ghi nhận; Agent 2 phải gửi tổng kết QA cuối.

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

## 7. Phân bổ danh mục Universe Part 2 (16 mã)

- **PC_Bang (6 mã):** `BID CTG HDB LPB MBB SHB` (xem tại file này `Prompt.md`).
- **PC_Tuan (6 mã):** `STB TCB VCB VIB VPB BVH` (xem tại `prompt_1.md`).
- **Lap_Nam (4 mã):** `ACB FRT PNJ VJC` (xem tại `prompt_2.md`).

Ba danh sách phải không giao nhau, tổng cộng đúng 16 mã thuộc `universe_part2.json`.
