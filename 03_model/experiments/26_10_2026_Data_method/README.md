# Dữ liệu mới cho head 1 (26/10/2026)

Lý do và nguồn tham khảo: `research/2026-10-26_data_tang_metric_head1.md` (thư mục gốc).
Mục tiêu: thêm đầu vào số **riêng theo từng mã**, dễ lấy, dùng được lúc 14:45. Thứ tự ưu tiên: tự doanh + thoả thuận → dữ liệu trong phiên → lịch cơ cấu chỉ số.

## Dùng file nào

**`merged/ready_to_train_v4_4_ext.parquet`** = `ready_to_train_v4_4` (127 cột, giữ nguyên từng ô, sha gốc `d1d3f1b7…`) + **15 cột `ext_*`**, cùng 79.676 dòng.
- sha256: `4baed21a34721ab733d0e38bd38386f98c37791183b06c03f2b5aceba944d1f6`.
- Nếu chỉ cần cột mới: `merged/ext_features.parquet` (`sample_id` + `ext_*`, sha `11190a90…`). Ghép vào bảng nào cũng được theo `sample_id`.
- Code train hiện kiểm sha của v4_4. Muốn dùng bảng ext thì ghép `ext_features.parquet` theo `sample_id` sau khi nạp, hoặc trỏ `FINSTAR_PARQUET` + manifest mới.

## Cột mới (`ext_*`)

**Luật thời điểm:**
- Số cuối ngày lấy của **phiên CafeF gần nhất trước ngày t** (không dùng số cùng ngày), cũ tối đa 15 ngày lịch.
- Sự kiện chỉ số chỉ dùng khi `first_usable_date ≤ t`.
- Script tự `assert` không có số cùng ngày hay số tương lai.

| Cột | Ý nghĩa | Nguồn | Có từ |
|---|---|---|---|
| `ext_prop_net_1d`, `ext_prop_net_5d` | Tự doanh mua ròng / tổng giá trị (khớp + thoả thuận), 1 và 5 phiên | CafeF GDTuDoanh | 11/2022 (train 2020–2022 = NaN) |
| `ext_prop_gross_1d` | Tự doanh (mua + bán) / tổng giá trị | như trên | 11/2022 |
| `ext_pt_share_1d`, `ext_pt_share_5d` | Phần giá trị thoả thuận trong tổng giá trị | CafeF PriceHistory | 2020 |
| `ext_pt_premium_1d` | Giá thoả thuận bình quân / giá đóng cửa − 1 (chỉ khi thoả thuận ≥ 1 tỷ) | như trên | 2020, khoảng 45% dòng |
| `ext_obi_1d` | (KL đặt mua − KL đặt bán) / tổng, **1 phiên** (bản có sẵn `obi5` là TB 5 phiên) | CafeF ThongKeDL | 2020 |
| `ext_obc_1d`, `ext_obc5` | Chênh **số lệnh** mua − bán / tổng, 1 và TB 5 phiên (chưa có trong model) | như trên | 2020 |
| `ext_size_ratio_1d` | ln(cỡ lệnh mua TB / cỡ lệnh bán TB), 1 phiên | như trên | 2020 |
| `ext_room_days` | log(1 + room ngoại còn lại / KL khớp TB 20 phiên): còn bao nhiêu "ngày thanh khoản" room | CafeF GDKhoiNgoai | 2020 (2020–2021 thiếu nhiều) |
| `ext_idx_add_pending`, `ext_idx_del_pending` | Số chỉ số / ETF đã công bố sẽ thêm / loại mã, chưa tới ngày hiệu lực | `index_events/` | 2020 |
| `ext_idx_days_to_eff` | Số ngày lịch tới ngày hiệu lực gần nhất (NaN nếu không có sự kiện chờ) | như trên | khoảng 1,5% dòng |
| `ext_idx_recent_eff` | +1 vào / −1 ra trong 14 ngày lịch sau ngày hiệu lực | như trên | |

**Độ phủ** (tỷ lệ không NaN):

| Nhóm cột | train | val | test |
|---|---|---|---|
| tự doanh | 43% (train từ 2023: 99,8%) | 100% | 100% |
| còn lại | 97–100% | 99–100% | 97–100% |
| `ext_room_days` | 73% (train từ 2023: 98%) | 100% | 97% |

Lịch sự kiện: dùng 154 sự kiện thêm / loại của 48 mã. Bỏ 47 dòng có nguồn là dự báo (broker, hoặc ngày công bố = ngày bài dự báo): dự báo chỉ được ghi là add / delete khi sau này đúng, nên dùng ngày dự báo là biết trước kết quả. Nếu trùng, giữ dòng HOSE đã xác minh. Các dòng nguồn "news" (237, chưa xác minh) vẫn giữ.

**Đã làm sạch:**
- Đặt NaN cho các giá trị không thể xảy ra:
  - tự doanh ròng > tổng giá trị, hoặc mua + bán > 2 lần tổng giá trị (khoảng 20 dòng);
  - chênh giá thoả thuận ngoài ±15% (88 dòng; HOSE giới hạn giá thoả thuận trong biên độ).
- Thoả thuận nhỏ hơn 1 tỷ không tính chênh giá, vì CafeF làm tròn giá trị tới 10 triệu đồng.

**Kiểm độ lùi 1 phiên:** `obi5` tự tính lại từ `ext_obi_1d` (TB 5 phiên) khớp với `obi5` bản `ob_lag1` của nhóm, Spearman 0,99 trên 79.102 dòng. Nếu lệch 1 phiên thì chỉ còn 0,89. Vậy cách lùi giống `lag_ob_v4.py`. Điều này cũng có nghĩa `ext_obi_1d` gần như trùng thông tin với `obi5`.

**Cột cấm cũ vẫn giữ nguyên.** Các cột `ext_*` không chứa nhãn hay số tương lai.

## Thư mục

| Thư mục | Là gì | Chi tiết |
|---|---|---|
| `base/` | `ready_to_train_v4_4.parquet` + manifest, chép từ minipc, sha khớp | |
| `cafef/` | Crawl CafeF 48 mã 2020→26/10/2026: tự doanh, giá + thoả thuận, thống kê đặt lệnh, khối ngoại / room. Có file thô, script crawl / dựng / kiểm | `cafef/README.md` |
| `index_events/` | Lịch cơ cấu VN30, VNDiamond, VNFin, FTSE Vietnam, MarketVector, VN100, VNX50, 2020→2026 (2.102 dòng) | `index_events/README.md` |
| `intraday/` | Nến 1 phút DNSE (47 mã + VNINDEX/VN30, cổ phiếu từ 27/07/2026), script chụp lúc 14:46 | `intraday/README.md` |
| `merged/` | Bảng ghép + manifest (sha từng đầu vào, độ phủ) | |
| `merge_ext.py` | Dựng `merged/` từ các thư mục trên | |

## Chưa làm / lưu ý

- **Chưa ghép dữ liệu trong phiên:** chỉ có từ 27/07/2026, nằm trong test và sau đó, không train được. Phải chụp hằng ngày từ nay. Lịch 14:46 T2–T6 đã chạy bằng cron trên minipc (`intraday/README.md` §6).
- **Chưa train / chấm.** Bước tiếp theo: LightGBM MHQc + `ext_*` trên dev 3 fold, theo luật §10 (AUC TB +0,005 và tốt hơn ≥ 2/3 fold). Không chạm test.
- Tự doanh chỉ có từ 11/2022: fold 2023 chỉ có khoảng 2 tháng train có số → thực chất chỉ chấm được fold 2024 và val.
- Ước tính dòng tiền ETF của các công ty chứng khoán (`estimated_etf_flow`) chưa đưa vào cột, vì đơn vị lẫn lộn và nhiều bản cho mỗi sự kiện.
- Chạy lại: crawl `cafef/crawl_cafef.py` → `cafef/build_tables.py` → `cafef/check_tables.py` → `python merge_ext.py`.
- **Trên minipc** (`Seperate_task/26_10_2026_Data_method/`) không có `base/`, vì minipc đã có bảng gốc ở `~/FPT_Capstone/New_method_training/ready_to_train_v4_4.parquet`. Muốn chạy lại `merge_ext.py` ở đó thì tạo `base/` và chép (hoặc symlink) file đó vào; script tự kiểm sha.
