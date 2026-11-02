# Phase 2: OHLCV, làm sạch point-in-time, đặc trưng, nhãn, cửa sổ, chia tập, nghiệm thu

**Thời gian (mốc file):** code 06/10/2026 18:27-18:41; chạy lại và sửa 07/10/2026 22:52-23:14 (thêm `--market vnindex`, `leak.py`); `out/` hoàn tất 07/10/2026 23:12-23:14.
**Thư mục:** `ohlcv/pipeline/`, `ohlcv/tests/`, `ohlcv/out/`
**Mã nguồn:** `clean.py`, `features.py`, `labels.py`, `windows.py`, `splits.py`, `report.py`, `run.py`, `leak.py`, `market.py`, `acceptance.py`; tham số tập trung ở `ohlcv/config.yaml` (code không chứa tham số cố định, D24).

## 1. Mục tiêu
Biến bảng giá hợp nhất thành đầu vào cho mô hình mà không rò rỉ thông tin tương lai.

## 2. Thực nghiệm
- **Làm sạch:** dòng `flag_no_trade` → NaN cho giá, khối lượng, sổ lệnh, khối ngoại (D2); sổ lệnh lỗi → NaN cả 4 cột (D4); giá điều chỉnh `adj_close_pit` (D1).
- **21 đặc trưng:** sổ lệnh (`obi5`, `szr5`, `hit_up5`, `hit_dn5`), giá (`ret5`, `ma20gap`, `ma20_50`, `mom_120_20`, `dist_hi252`, `dist_lo252`, `gap`), biến động (`vol20`, `bbw`), thanh khoản (`logval20`, `volratio`), quy mô (`size`), thị trường (`beta60`, `rs20`), khối ngoại (`fnet5`, `fown`, `fown_chg20`); cộng lớp giải trình 12 cột (không dùng cho mô hình).
- **Nhãn:** `y_5d` = lợi suất 5 phiên tới dương; `y_5d_rel` so với trung vị cùng ngày; |fwd| < 1e-9 quy về 0 (D19).
- **Cửa sổ:** [N, 60, 5], 5 kênh = ln(open/ref), ln(high/ref), ln(low/ref), ln(close/ref), ln(V / MA20 của V trước đó).
- **Chia tập theo thời gian:** train ≤ 31/12/2024, val 01/01-30/06/2025, test từ 01/07/2025, embargo 5 phiên (D14); 4 fold walk-forward test 2023-2026 (D15).
- **Chuẩn hóa:** cắt p1/p99, (x − median) / (1,4826 · MAD) chỉ fit trên train; MAD = 0 thì dùng độ lệch chuẩn (D9).
- **Mẫu hợp lệ (D12):** 60 phiên t−59..t và t+1..t+5 không có no_trade, cả 300 giá trị cửa sổ hữu hạn.

## 3. Số liệu thu được
| Hạng mục | Kết quả |
|---|---|
| Mẫu hợp lệ | 75.672 (kỳ vọng 75.000-77.000: Đạt) |
| `y_5d = 1` | 51,80% (train 52,83%, val 55,53%, test 46,56%) |
| `is_flat` | 2,13% (tham chiếu ~1,3%, xem D19) |
| Tách tập | train 55.274 · val 5.123 · test 14.335 · none 940 |
| Rank IC (offset 0) | `obi5` +0,0552 (t 5,55) lệch +0,0052 so với 0,050; `szr5` +0,0543 Đạt; `hit_up5` +0,0302 Đạt; `dist_lo252` +0,0365 Đạt |
| IC `obi5` theo offset 0-4 | 0,0552 / 0,0592 / 0,0452 / 0,0415 / 0,0357 |
| Walk-forward HGB (21 đặc trưng) | AUC 0,5070 / 0,5175 / 0,5115 / 0,5275, trung bình 0,5159 (Đạt); MCC lớn nhất +0,0405 (Không đạt, kỳ vọng < 0,03) |
| Tái lập | Chạy lần 2, SHA-256 mọi đầu ra trùng nhau (Đạt) |

## 4. Quyết định ngoài đặc tả (trích `ohlcv/DECISIONS.md`)
D1 (`adj_close_pit` neo phiên đầu), D2 (no_trade → NaN), D3 (loại `buy/sell_unmatched_vol` vì là cột suy ra), D5-D6 (`r_mkt`, beta bằng mô-men trượt), D7 (đầu mút NaN), D10 (mặt nạ nhóm), D12 (mẫu hợp lệ), D13-D16 (nhãn tương đối, embargo, walk-forward, thứ tự mẫu), D18 (cách tính Rank IC), D19 (nhãn đi ngang), D20 (evidence cards nén gzip, `mtime=0`).

## 5. Bằng chứng
`ohlcv/out/acceptance_report.md`, `ohlcv/out/dq_report.md`, `ohlcv/out/DATA_DICTIONARY.md`, `ohlcv/out/manifest.json`; test `test_leak.py`, `test_labels.py`, `test_formulas.py`.
