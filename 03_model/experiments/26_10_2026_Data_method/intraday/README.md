# Dữ liệu trong phiên (intraday) cho FinSTAR

Thời điểm dự báo: **14:45 ngày t** (giờ Việt Nam). HOSE: khớp liên tục đến 14:30, ATC 14:30–14:45.
Kiểm tra nguồn ngày **2026-10-26** (thứ Hai, trong giờ giao dịch).

## 1. Nguồn nào dùng được

| Nguồn | Kết quả | Ghi chú |
|---|---|---|
| **DNSE/Entrade** `services.entrade.com.vn/chart-api/v2/ohlcs/{stock\|index}?resolution=1&symbol=..&from=..&to=..` | **DÙNG ĐƯỢC** | Nến 1 phút, cả cổ phiếu và chỉ số VNINDEX, VN30. Gọi thường (không cần header đặc biệt). 1 lần gọi trả hết ~3 tháng, không giới hạn số nến. |
| VNDirect `dchart-api.vndirect.com.vn/dchart/history` | Bị chặn | 403 "Access Denied" (client thường), 406 (header trình duyệt). |
| TCBS `apipubaws.tcbs.com.vn/stock-insight/v1/intraday/...` | Bị chặn / đã tắt | Cloudflare "Just a moment..." (403), hoặc 404 "Service not found". Không có tick mua/bán chủ động. |
| SSI iBoard `iboard-query.ssi.com.vn`, `iboard-api.ssi.com.vn` | Bị chặn | Trang "Blocked - SSI" (403) với client tự động. Không lấy được khối ngoại trong phiên, sổ lệnh. |
| VPS `bgapidatafeed.vps.com.vn`, `histdatafeed.vps.com.vn` | Bị chặn | Trang lỗi "This page can't be displayed". |
| Vietcap `trading.vietcap.com.vn/api/...` | Bị chặn | 400 rỗng. |
| KBS `kbbuddywts.kbsec.com.vn` | Bị chặn | 400 "Request Blocked". |

Chúng tôi **không** giả header trình duyệt để vượt chặn. Nguồn nào chặn thì ghi lại và bỏ qua.

**Kết luận:** chỉ có nến 1 phút (DNSE). **Không có** nguồn miễn phí cho: khối ngoại mua/bán trong phiên,
giá/khối lượng dư mua dư bán (sổ lệnh), tick khớp có chiều mua/bán. (Khối ngoại theo **ngày** có ở CafeF `GDKhoiNgoai`, thư mục `../cafef/`.)

## 2. Độ sâu lịch sử (DNSE)

- Cổ phiếu: sớm nhất **2026-07-27 09:15** (~3 tháng, cửa sổ trượt — ngày cũ sẽ mất dần).
- VNINDEX, VN30: sớm nhất **2026-06-29 09:15** (~4 tháng).
- **ITA: không có dữ liệu** (DNSE trả rỗng, cả nến ngày trong 400 ngày — có thể mã đã rời HOSE).
- File `bars_1m_dnse.parquet`: 647.468 dòng, 49 mã (47 cổ phiếu + 2 chỉ số), đến 2026-10-26 14:22.
- **Ngày 2026-10-26 trong file này chưa đủ** (tải lúc 14:22, trong phiên). Chạy lại `backfill_dnse.py` từ ngày mai: file thô mới sẽ thay phần thiếu. (Chạy lại cùng ngày thì không tải lại.)

Vì lịch sử chỉ ~3 tháng, **chạy `backfill_dnse.py` định kỳ** (ví dụ mỗi tuần; mỗi lần ~28 MB thô, script đọc lại hết file thô nên chạy chậm dần — ổn trong 1 học kỳ). File thô cũ trong `raw/dnse/` được giữ, nên ngày đã trôi khỏi API vẫn còn trong parquet.

## 3. Các file

| File | Nội dung |
|---|---|
| `backfill_dnse.py` | Tải lịch sử 1 phút. Lưu thô `raw/dnse/<MÃ>_<ngày chạy>.json` (chạy lại cùng ngày = không gọi lại). |
| `bars_1m_dnse.parquet` | `ticker, ts, open, high, low, close, volume, kind` (`kind` = stock/index). Không trùng (ticker, ts). |
| `snapshot_1445.py` | Chụp dữ liệu hôm nay lúc ~14:46. Ghi `snapshots/<YYYY-MM-DD>/dnse.parquet` (+ cột `collected_at`). Không ghi đè: lần sau là `dnse_2.parquet`, `dnse_3.parquet`... Bỏ qua thứ Bảy, Chủ nhật. Log ở `snapshot.log`. |
| `run_snapshot.ps1` | Gói lệnh chạy snapshot cho Task Scheduler (in thêm ra `snapshot_stdout.log`). |
| `check_intraday.py` | Tự kiểm tra bằng assert: không trùng, múi giờ, ts tăng dần, khối lượng ≥ 0, OHLC hợp lệ, không có nến 14:31–14:44, `ts ≤ collected_at`. |

Đơn vị: giá cổ phiếu tính bằng **nghìn đồng** (FPT 57.4 = 57.400 đ); khối lượng tính bằng **cổ phiếu**; chỉ số tính bằng điểm.
`ts` có múi giờ `Asia/Ho_Chi_Minh` và là **giờ bắt đầu phút** (nến 14:25 = các lệnh khớp 14:25:00–14:25:59).

## 4. Nến quanh 14:30–14:45 (đã kiểm tra trên dữ liệu)

- Nến đầu ngày là **09:15** = kết quả ATO (không có nến 09:00–09:14).
- Sáng có nến đến 11:29; nến 11:30 rất hiếm (114 lần / ~3 tháng × 49 mã).
- Chiều có nến 13:00–14:29; nến **14:30** rất hiếm (138 lần).
- **Không có nến nào 14:31–14:44** (đang ATC, chỉ nhận lệnh, chưa khớp).
- **Nến 14:45 = kết quả khớp ATC**, có ở mọi ngày đủ phiên. Khối lượng rất lớn: FPT 2026-10-22 là 884.500 cp so với trung vị 25.850 cp/phút.
- Không có nến sau 14:45.
- Phút không có giao dịch thì **không có nến** (không phải nến volume 0).

Kiểm tra khối lượng: tổng volume 1 phút trong ngày **bằng đúng** khối lượng **khớp lệnh** ngày của CafeF
(FPT, HPG, SAB, 01–23/10/2026, tỉ lệ = 1,000). Không gồm giao dịch thỏa thuận.

**Độ trễ của DNSE (đo ngày 2026-10-26):**
- Nến phút thường: xuất hiện khoảng **60–80 giây sau khi phút đó kết thúc** (lúc 14:26:00 nến mới nhất là 14:24; lúc 14:26:21 mới có nến 14:25).
- Nến ATC 14:45 của **chỉ số** (VNINDEX, VN30): có lúc ~**14:46:57**.
- Nến ATC 14:45 của **cổ phiếu**: có rất muộn, giữa **15:04:39 và 15:05:39** (thử với FPT, hỏi mỗi phút). Trước đó nến mới nhất là 14:29.
- Mới đo 1 ngày; có thể khác ngày khác.

## 5. Chống rò rỉ (leakage) — quan trọng

- Dự báo lúc 14:45 ngày t **chỉ được dùng** dữ liệu có `ts` và `collected_at` **≤ 14:45 ngày t**.
- Vì `ts` là giờ bắt đầu phút, nến M chỉ "xong" lúc M+1 phút. Quy tắc an toàn: dùng nến có `ts + 1 phút ≤ giờ cắt`.
- **Nến 14:45 (ATC):** kết quả ATC chỉ có sau 14:45 (trên DNSE: chỉ số ~14:47, cổ phiếu ~15:05). Nếu mốc dự báo đúng là 14:45:00 thì **không dùng** nến 14:45 → chỉ dùng nến đến 14:30. Nếu quyết định dự báo sau khi biết giá ATC (ví dụ 14:50) thì mới được dùng nến 14:45. Phải chọn một cách và giữ nguyên cho cả train và test.
- Giá đóng cửa ngày t = giá ATC. Không được dùng giá đóng cửa / volume cả ngày t nếu mốc cắt là trước ATC.
- Nến lịch sử (backfill) là bản cuối của ngày; snapshot thì ghi lại đúng những gì nhìn thấy lúc `collected_at`.
- Đã kiểm tra: nến đã đăng thì **không bị sửa** sau đó (9.679 nến trùng giữa snapshot 14:26 và 14:46, 9.527 nến trùng giữa backfill 14:22 và snapshot 14:46: 0 nến khác). Vậy dùng backfill + cắt theo `ts` là an toàn như snapshot (mới đo 1 ngày).

## 6. Lên lịch chạy snapshot

**Đang chạy trên minipc (từ 26/10/2026):** cron `46 14 * * 1-5` gọi `run_snapshot.sh` (python của `~/FPT_Capstone/finstar/.venv`).
- Thư mục: `~/FPT_Capstone/New_method_training/Seperate_task/26_10_2026_Data_method/intraday/`; file mới nằm ở `snapshots/` trên minipc.
- Log: `snapshot.log`, `snapshot_stdout.log`.
- Xem lịch: `crontab -l`; tắt: xoá dòng `run_snapshot.sh` bằng `crontab -e`.
- Không đặt lịch trên PC1 nữa. Phần Windows bên dưới chỉ giữ để tham khảo.

Chạy lúc **14:46** (như kế hoạch). Lúc này snapshot có nến cổ phiếu đến 14:29/14:30 (đúng phần được dùng khi cắt ở 14:45)
và nến ATC 14:45 của chỉ số. Nến ATC của cổ phiếu chưa có (DNSE đưa lên ~15:05) — không sao, `backfill_dnse.py` chạy hôm sau sẽ có.
Script mất ~1 phút cho 50 mã (1 lệnh/giây).

Mở PowerShell rồi dán (một dòng):

```powershell
schtasks /Create /TN "FinSTAR_Snapshot1445" /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 14:46 /TR "pwsh -NoProfile -ExecutionPolicy Bypass -File \"D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\26_10_2026_Data_method\intraday\run_snapshot.ps1\""
```

- Máy phải bật và đã đăng nhập lúc 14:46. Ngày lễ: script chạy nhưng không có nến → không ghi file, chỉ ghi log.
- Xóa lịch: `schtasks /Delete /TN "FinSTAR_Snapshot1445" /F`
- Chạy tay: `pwsh -File "...\intraday\run_snapshot.ps1"`

## 7. Lần chạy thử snapshot (2026-10-26)

Chạy 3 lần qua `run_snapshot.ps1`, tất cả exit 0, không mã nào lỗi, `check_intraday.py` đều OK:

| File | Chạy lúc | Dòng | Mã | Nến mới nhất |
|---|---|---|---|---|
| `snapshots/2026-10-26/dnse.parquet` | 14:25:58–14:26:52 (trong phiên) | 9.679 | 49 | 14:24 hoặc 14:25 |
| `snapshots/2026-10-26/dnse_2.parquet` | 14:46:02–14:46:58 (giờ lên lịch) | 9.882 | 49 | cổ phiếu 14:29/14:30; chỉ số 14:45 |
| `snapshots/2026-10-26/dnse_3.parquet` | 14:47:22–14:48:17 | 9.882 | 49 | như trên (cổ phiếu chưa có ATC) |

File thứ 2, 3 được đặt tên `_2`, `_3` → xác nhận không ghi đè.

