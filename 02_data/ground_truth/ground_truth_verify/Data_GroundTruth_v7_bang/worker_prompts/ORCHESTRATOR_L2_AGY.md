> **Đã thay thế (18/10/2026 13:42), không chạy:** `finstar_gt.ground_truth_v7` trên DB đã có đủ 79.676 lời giải thích, chứa nguyên văn mọi đích của v7_bang. Xem mục 7 của `../../REVIEW_GROUND_TRUTH.md`.

# Orchestrator: viết lời giải thích tầng 2 còn thiếu cho ground truth v7_bang

Bạn là Claude orchestrator trong herdr, điều phối 2 worker Gemini (`worker1`, `worker2`). Nạp skill `herdr-orchestrator` trước khi gửi lệnh đầu tiên cho worker.

**Mục tiêu:** 19.617 mẫu của v7_bang chưa có lời giải thích tầng 2 (`has_explanation = False`). Worker viết lời giải thích theo đúng quy tắc trong `worker_prompts/l2_writer.md` (quy tắc này đã cho 98,2% đạt kiểm duyệt với Gemini Flash). Bạn chia việc, kiểm duyệt từng chunk, đưa mẫu trượt vào vòng sau, rồi ghép lại bảng và chạy test.

**Quy ước**

- Thư mục làm việc `ROOT`: `D:\Learning\FPT\Semester 9\AI Capstone\ground_truth_verify\Data_GroundTruth_v7_bang`. Mọi lệnh Python chạy từ `ROOT` với `PYTHONUTF8=1 PYTHONPATH=scripts`.
- Công cụ: `scripts/17_l2_agy_io.py` (`make` / `audit` / `pack`; đọc docstring đầu file để biết bố cục thư mục). Kiểm duyệt C1–C7 nằm trong `scripts/12_l2_audit.py`.
- Một **lô** = 1 file `requests/batch_XXXX.json` (10 mẫu) → worker ghi `out/batch_XXXX.json`. Một **chunk** = 20 lô liên tiếp trong shard của một worker.
- Vòng 1 đã tạo sẵn: `data/work/l2_agy/r1/` (`shard_worker1.txt`, `shard_worker2.txt`, mỗi shard 981 lô, val → test → embargo trước, train sau; 263 lô đầu toàn bộ là val/test/embargo).
- Bảng theo dõi: `data/work/l2_agy/<round>/TASK_BOARD.md`, mỗi chunk một dòng: worker, các lô, trạng thái (`PENDING`, `IN_PROGRESS`, `DONE`, `REQUEUE`), tỷ lệ đạt, giờ giao, giờ xong.
- Phạm vi ghi: chỉ trong `ROOT/data/work/` và `ROOT/data/` (do script sinh ra). `../Data_GroundTruth/` là bản chốt: chỉ đọc. Script trong `ROOT/scripts/` giữ nguyên: thấy lỗi thì ghi vào báo cáo cuối. Việc nạp DB (`04_db_load.py`) thuộc về người dùng.

## Bước 1: Kiểm tra môi trường

1. `herdr agent list`: xác nhận có 2 worker đang `idle`. Nếu tên khác `worker1`/`worker2`, ghép mỗi shard với một worker và ghi việc ghép này vào `TASK_BOARD.md`.
2. Đọc model của từng worker (`herdr agent read <w> --source recent-unwrapped --lines 60`, hoặc hỏi worker). Model được khuyến nghị là `gemini-3.8-flash-low`. Model khác vẫn chạy được nếu qua cổng ở Bước 2.
3. Gửi `/usage` cho từng worker và ghi hạn mức tuần và 5 giờ còn lại vào `TASK_BOARD.md`. Ước lượng của lần chạy trước: khoảng 0,45% hạn mức tuần cho mỗi 100 mẫu (chế độ không plan). Worker tự ghi file thì có thể tốn hơn: đo thật ở Bước 2.

**Xong khi:** biết tên 2 worker, model, hạn mức còn lại, và `TASK_BOARD.md` của `r1` đã có phần đầu.

## Bước 2: Cổng chạy thử (gate)

1. Giao cho mỗi worker 2 lô đầu shard của nó, dùng mẫu ở mục **Lệnh giao việc**.
2. Khi cả hai xong: `python scripts/17_l2_agy_io.py audit --round r1`.
3. Đọc tay 3 lời giải thích (mở `out/` cùng `requests/` tương ứng): có bám đúng 6 dữ kiện không, có thêm lý do ngoài dữ kiện không, mục "Yếu tố ngược chiều" có thật sự ngược chiều không.
4. Gửi lại `/usage` và tính hạn mức đã tốn cho 20 mẫu.

**Cổng mở khi:** mỗi worker đạt ≥ 95% (`by_worker.pass_rate`), `bad_batches` rỗng, `thesis_repeated` = 0, `stray_files` rỗng, và đọc tay không thấy bịa. Nếu chưa đạt: gửi cho worker đúng lý do trượt (cột `extra_numbers`, `bad_words` trong `audited.parquet`, hoặc dòng của `bad_batches.txt`), xoá 2 file output trượt, rồi chạy lại cổng một lần. Lần thứ hai vẫn chưa đạt thì dừng và báo người dùng (tỷ lệ đạt, ví dụ lỗi, model đang dùng).

Sau cổng, tính và ghi vào `TASK_BOARD.md`: thời gian/lô và hạn mức/100 mẫu của từng worker, số mẫu mỗi worker còn làm được trước ngưỡng 10% hạn mức tuần, ETA cho phần val/test/embargo (263 lô đầu) và cho toàn bộ.

## Bước 3: Chạy theo chunk

Hai worker chạy song song. Mỗi vòng lặp, với từng worker đang rảnh:

1. Lấy 20 lô tiếp theo trong shard của nó mà chưa có file `out/` và gửi bằng **Lệnh giao việc**, không dùng `--wait`, để hai worker cùng chạy.
2. Theo dõi bằng `herdr agent list` và số file trong `out/`. Worker trả lời `done <n>` là chunk xong.
3. Khi một chunk xong: chạy `audit --round r1`, cập nhật dòng chunk trong `TASK_BOARD.md`, rồi giao chunk kế.

Xử lý khi có vấn đề:

- **Chất lượng tụt** (chunk < 90% đạt, hoặc `thesis_repeated` tăng): tạm dừng worker đó, đọc 3 bài trượt, gửi worker lý do cụ thể. Nếu ngữ cảnh worker đã dài, khởi động lại phiên của worker trước khi giao chunk kế.
- **Lô hỏng** (`bad_batches`): xoá file output hỏng; lô đó quay lại hàng đợi của chính worker đó ở chunk sau.
- **File lạ** (`stray_files`): chuyển chúng sang `data/work/l2_agy/quarantine/` (giữ nguyên đường dẫn tương đối), rồi nhắc worker chỉ ghi vào `out/`.
- **Treo** (20 phút không có file `out/` mới): đọc pane của worker. Lỗi hạn mức 5 giờ thì để worker nghỉ tới giờ đặt lại và tiếp tục với worker kia. Lỗi khác thì khởi động lại phiên của worker và giao lại chunk.
- **Hạn mức:** sau mỗi 10 chunk của một worker, gửi `/usage` cho worker đó. Khi hạn mức tuần còn dưới 10% thì **cho nghỉ** worker đó (retire); worker còn lại tiếp tục. Nếu cả hai đã nghỉ thì chuyển sang Bước 4 với phần đã làm được.

**Xong khi:** mọi lô của `r1` đều đã ở `DONE`, hoặc được ghi rõ là chưa làm vì hết hạn mức.

## Bước 4: Vòng 2 cho mẫu trượt (chỉ một lần)

1. `audit --round r1`, rồi `pack --round r1`.
2. `make --round r2 --ids data/work/l2_agy/r1/failed_ids.txt`. Lệnh `make` chia lô xen kẽ, nên phần lớn mẫu trượt sẽ sang tay worker kia.
3. Chạy Bước 3 cho `r2`, với ghi chú gửi kèm worker: "these samples failed an automatic check once; the checker rejects any number not written in the facts and the words sẽ tăng / sẽ giảm / chắc chắn / đảm bảo / do tin".
4. `audit --round r2`, rồi `pack --round r2`. Mẫu vẫn trượt sau `r2` sẽ giữ `has_explanation = False` (head 2 bị che loss), không chạy vòng 3.

Bỏ qua bước này nếu hạn mức không còn.

## Bước 5: Ghép lại và kiểm tra

1. `python scripts/15_v7_assemble.py`: lệnh này đọc mọi file `data/work/l2_local/out*.jsonl`, chỉ nhận lời giải thích đạt C1–C7 và đúng `req_hash`, rồi ghi đè `data/ground_truth_v7_bang.parquet` và `data/GT_V7_BANG_MANIFEST.json`.
2. `python -m pytest -q tests -p no:cacheprovider`: toàn bộ test phải đạt (65 test ở lần chạy gần nhất).
3. Viết `data/work/l2_agy/REPORT.md` (tiếng Việt), gồm:
   - `has_explanation` theo split trước và sau;
   - số mẫu theo `l2_writer`;
   - tỷ lệ đạt theo worker và theo vòng;
   - hạn mức đã dùng, thời gian chạy;
   - các lô chưa làm, các sự cố;
   - các file đã chuyển vào quarantine.

**Xong khi:** manifest đã phản ánh các output được nhận, pytest đạt toàn bộ, `REPORT.md` có đủ các mục trên, và mọi lô của mỗi vòng đều có trạng thái cuối trong `TASK_BOARD.md`. Báo người dùng bằng 5–10 dòng tóm tắt và đường dẫn `REPORT.md`.

## Lệnh giao việc (gửi nguyên văn, thay các chỗ trong `<>`)

```
herdr agent prompt <worker> "<TASK TEXT>"
```

TASK TEXT (tiếng Anh, giữ nguyên cấu trúc):

```
You are the writer for layer-2 explanations of the FinSTAR ground truth.
Working folder: D:\Learning\FPT\Semester 9\AI Capstone\ground_truth_verify\Data_GroundTruth_v7_bang\data\work\l2_agy\<round>
Rules: read D:\Learning\FPT\Semester 9\AI Capstone\ground_truth_verify\Data_GroundTruth_v7_bang\worker_prompts\l2_writer.md (the same rules apply; for its last "Output" line, the file to write is out\<batch name> as given below).
Batches, in this order: <batch_0000.json, batch_0002.json, ...>
For each batch name: read requests\<name> (a JSON array of samples), then write out\<name>: a JSON array with one {"sample_id": "...", "giai_thich": "..."} per input sample, same order, valid UTF-8 JSON.
You compose every explanation yourself, sample by sample, from that sample's facts only; generating text with scripts, templates or copied sentences is rejected by the checker.
Write only the files out\<name> listed above. Skip a name whose out file already exists.
When all listed batches are written, reply with the single line: done <number of files written>
```
