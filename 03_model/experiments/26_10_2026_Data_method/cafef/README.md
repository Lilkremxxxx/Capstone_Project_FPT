# Dữ liệu CafeF theo từng mã (2020-01-01 → 2026-10-26)

Thư mục này lấy dữ liệu ngày cho 48 mã trong `Stock_universe.json` từ 4 API (không chính thức) của CafeF,
rồi làm sạch thành 4 file parquet. Chi tiết về API (tham số, đơn vị gốc) xem `ENDPOINTS.md`.
Chưa tạo feature cho model, chưa train gì.

## Các file

| File | Là gì |
|---|---|
| `crawl_cafef.py` | Tải dữ liệu thô, lưu vào `raw/<endpoint>/<mã>_<từ ngày>_<đến ngày>.json` (mỗi file = 1 mã × 1 năm, chứa mọi trang). Có file rồi thì bỏ qua → chạy lại được. Lỗi ghi vào `crawl.log`. |
| `build_tables.py` | Đọc `raw/`, đổi tên cột, đổi đơn vị, bỏ dòng trùng → 4 file parquet. |
| `check_tables.py` | Kiểm tra bằng `assert` + so với bảng train cũ; in bảng độ phủ, ghi `coverage_<bảng>.csv`. |
| `tu_doanh.parquet` | Tự doanh (công ty chứng khoán mua/bán cho chính họ) — từ `GDTuDoanh`. |
| `price_putthrough.parquet` | Giá, khớp lệnh, thỏa thuận — từ `PriceHistory`. |
| `order_stats.parquet` | Thống kê đặt lệnh (số lệnh mua/bán, khối lượng đặt) — từ `ThongKeDL`. |
| `foreign_room.parquet` | Khối ngoại mua/bán, room còn lại, tỷ lệ sở hữu — từ `GDKhoiNgoai`. |
| `coverage_*.csv` | Ngày đầu / ngày cuối / % ngày giao dịch có dữ liệu, theo từng mã. |
| `crawl_start.txt` | Thời điểm (unix) bắt đầu lần crawl đầy đủ, chỉ để tính thời gian chạy. |

## Cột chung (mọi bảng)

- `ticker`: mã cổ phiếu. `date`: ngày giao dịch (datetime64, không có giờ).
- `n_raw_rows`: CafeF trả bao nhiêu dòng cho ngày đó (thường là 1; >1 là có dòng trùng đã gộp).
- `available_at`: lúc dữ liệu được coi là **đã biết** (giờ Việt Nam, `Asia/Ho_Chi_Minh`):
  - giá, thỏa thuận, thống kê lệnh, khối ngoại: **15:30 của chính ngày giao dịch** (sau khi đóng cửa);
  - tự doanh: **08:00 của ngày lịch kế tiếp** (vì số liệu tự doanh được công bố sau giờ đóng cửa,
    thường tối hoặc sáng hôm sau). Ví dụ thứ Sáu → 08:00 thứ Bảy.
  - Khi ghép vào model: chỉ dùng dòng có `available_at <= prediction_at`.

Đơn vị nằm trong tên cột: `_vnd` = đồng, `_shares` = cổ phiếu, `_pct` = phần trăm, `_count` = số lệnh.
Mọi số đã là số thực (float); `NaN` = không có dữ liệu.

## Cột từng bảng

**`tu_doanh.parquet`** — `prop_buy_volume_shares`, `prop_sell_volume_shares`, `prop_buy_value_vnd`, `prop_sell_value_vnd`,
`prop_net_volume_shares` = mua − bán, `prop_net_value_vnd` = mua − bán (2 cột net do mình tính).

**`price_putthrough.parquet`** — `close_vnd` (giá đóng cửa **chưa điều chỉnh**), `adj_close_vnd` (đã điều chỉnh theo chia cổ tức/thưởng,
CafeF tính lại khi có sự kiện mới → giá trị cũ có thể đổi), `open_vnd`, `high_vnd`, `low_vnd`, `change_vnd`, `change_pct`,
`matched_volume_shares`, `matched_value_vnd` (khớp lệnh), `pt_volume_shares`, `pt_value_vnd` (thỏa thuận).
CafeF chỉ cho giá trị theo tỷ đồng với 2 số lẻ → `matched_value_vnd`, `pt_value_vnd` chỉ chính xác tới 10 triệu đồng.

**`order_stats.parquet`** — `buy_order_count`, `sell_order_count` (số lệnh), `buy_order_volume_shares`, `sell_order_volume_shares`
(khối lượng **đặt**, không phải khớp), `avg_buy_order_size_shares`, `avg_sell_order_size_shares`,
`order_volume_imbalance_shares` = đặt mua − đặt bán, `close_vnd`, `change_pct`.
Từ bảng này có thể tính thêm mất cân bằng số lệnh (obc) và giá trị 1 ngày.

**`foreign_room.parquet`** — `foreign_buy_volume_shares`, `foreign_buy_value_vnd`, `foreign_sell_volume_shares`, `foreign_sell_value_vnd`,
`foreign_net_volume_shares`, `foreign_net_value_vnd`, `foreign_room_remaining_shares` (room còn lại),
`foreign_ownership_pct` (% khối ngoại đang sở hữu), `close_vnd`, `change_pct`.

## Độ phủ

Chạy đủ 26/10/2026, 48 mã, mỗi endpoint 336/336 file thô, 0 lỗi.

| File | Dòng | Từ | Đến | Ghi chú |
|---|---|---|---|---|
| `tu_doanh.parquet` | 41.467 | 2022-11-01 | 2026-10-23 | CafeF không có tự doanh từng mã trước 11/2022 (HOSE công bố từ 17/5/2022) |
| `price_putthrough.parquet` | 80.698 | 2020-01-02 | 2026-10-23 | |
| `order_stats.parquet` | 80.915 | 2020-01-02 | 2026-10-23 | Khoảng 2% ngày CafeF trả toàn số 0 → lưu NaN |
| `foreign_room.parquet` | 64.785 | 2020-02-03 | 2026-10-26 | 2020–2021 thiếu nhiều và trùng (3.564 cặp mã-ngày gộp) |

Chi tiết từng mã / năm: `coverage_<bảng>.csv`.

## Chạy lại

```bash
PY=C:/Users/NhatBang/.conda/envs/finstar/python.exe
cd "New_method_training/26_10_2026_Data_method/cafef"
$PY crawl_cafef.py                                   # tải tất cả (bỏ qua file đã có)
$PY crawl_cafef.py --endpoints PriceHistory --tickers FPT HPG   # tải một phần
$PY build_tables.py                                  # tạo 4 parquet
$PY check_tables.py                                  # kiểm tra
```

- Lần đầu chạy 4 tiến trình song song (mỗi endpoint một tiến trình, mỗi tiến trình nghỉ 1 giây giữa 2 request) mất khoảng 74 phút (14:28 → 15:42, 26/10/2026), không bị chặn.
- Muốn lấy thêm ngày mới: năm hiện tại đã có file `..._20260101_20261026.json`; đổi `END` trong `crawl_cafef.py`
  sẽ tạo file năm mới với tên khác (file cũ vẫn còn, `build_tables.py` bỏ trùng theo (ticker, date), giữ dòng có
  khối lượng lớn nhất).
- Nếu bị chặn (HTTP 403/429 hoặc captcha), script nghỉ 60 s, 120 s; lần thứ 3 thì dừng hẳn (exit code 2) để không spam.

## Vấn đề đã biết

- So với bảng train (`split != test`, 65.717 dòng):
  - giá đóng cửa khớp 99,78%;
  - khối lượng khớp lệnh khớp trong ±1% ở 99,69% số dòng;
  - giá trị khớp lệnh khớp trong ±0,5% ở 99,42% số dòng.

  Chỗ lệch dồn vào vài ngày, các ngày này lệch ở gần như cả 48 mã: 19–20/01/2022, 06/03/2024, 12–13/09/2022. Có thể một trong hai nguồn ghi sai số những ngày đó; chưa điều tra.
- Khối lượng khớp chính xác tuyệt đối gần 0% từ 2023 (chỉ lệch nhỏ). Có lẽ do khác nguồn hoặc khác cách làm tròn.
- Khối ngoại:
  - giá trị mua chỉ khớp bảng train trong ±1% ở 80,6% số dòng;
  - giá suy ra (giá trị / khối lượng) lệch > 30% so với giá đóng cửa ở 2,3% số dòng (khoảng 6% năm 2021 và 2025).

  Nên dùng bản khối ngoại sẵn có của nhóm; bảng này chỉ để lấy room.
- `GtThoaThuan` / `GiaTriKhopLenh` chỉ có 2 số lẻ theo tỷ đồng, tức chính xác tới 10 triệu đồng. Thoả thuận nhỏ bị làm tròn về 0.
- 149 dòng của bảng train không có dòng giá CafeF tương ứng (rải đều các mã, khoảng 4 dòng mỗi mã).
- Đây là AJAX nội bộ của CafeF, không phải API chính thức: có thể đổi hoặc bị chặn bất kỳ lúc nào.
