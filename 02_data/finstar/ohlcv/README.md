# FinSTAR — dữ liệu giá & pipeline feature cho 48 cổ phiếu Việt Nam (2020 → nay)

Hai phần, chạy nối tiếp:

1. **`datafetch/`** — tải dữ liệu ngày từ **Vietcap** (nguồn VCI mà vnstock dùng) và **SSI iBoard**, đối chiếu
   từng ô, sửa lỗi nguồn → `data/ohlcv_vn_2020_now_final.csv`.
2. **`pipeline/`** — làm sạch point-in-time, 21 feature + lớp giải trình, nhãn 5 phiên, cửa sổ `[N, 60, 5]`,
   chia tập theo thời gian, chuẩn hóa, báo cáo, và giai đoạn 2 (định giá, nghiên cứu sự kiện, evidence cards)
   → thư mục `out/`.

Mọi tham số (mã, ngày, URL, đường dẫn, ngưỡng, cửa sổ, mốc chia tập, kỳ vọng nghiệm thu) nằm trong
**`config.yaml`**. Code không chứa tham số cố định.

## Cài đặt

```bash
cd finstar
pip install -r requirements.txt
# chỉ cần nếu muốn tải lại dữ liệu (vnstock đã rời PyPI):
pip install --extra-index-url https://vnstocks.com/api/simple vnai vnstock
```

## Chạy

Mọi lệnh chạy từ thư mục `finstar/`.

| Bước | Lệnh | Thời gian |
|---|---|---|
| 1. Dữ liệu (dùng cache, chỉ tải mã thiếu) | `python -m datafetch.run` | vài giây (có cache) |
| 1'. Tải mới hoàn toàn đến hôm nay | `python -m datafetch.run --refresh` | ~10 phút |
| 1''. Chỉ dựng lại file từ cache | `python -m datafetch.run --skip-download` | ~30 giây |
| 2. Kiểm tra đầu vào | `python validate_ohlcv.py` | vài giây |
| 3. Pipeline (giai đoạn 1 + 2) | `python -m pipeline.run` | ~1 phút |
| 3'. Bản beta60/rs20 theo VN-Index (cần `../macro/out_macro/vni_returns.parquet`) | `python -m pipeline.run --market vnindex` → `out_vnindex/` + `market_compare.json` | ~1 phút |
| 4. Test (rò rỉ, nhãn, công thức, giai đoạn 2) | `python -m pytest tests -q` | ~4 phút |
| 5. Nghiệm thu (IC, walk-forward, tái lập) | `python -m pipeline.acceptance` | ~3 phút |

`pipeline.run` và `pipeline.acceptance` nhận thêm `--input <csv> --out <dir>` (mặc định lấy từ `config.yaml → paths`).
Bước 5 tự chạy lại bước 3 và chạy thêm một lần vào thư mục tạm để so sha256.

Đổi danh sách mã: sửa `fetch.tickers` (để `[]` = toàn thị trường), rồi `python -m datafetch.run --refresh`.

## Đầu ra

### `data/` (bước 1)

| File | Nội dung |
|---|---|
| `data/ohlcv_vn_2020_now_final.csv` | **File dữ liệu chính.** `;`, utf-8-sig. 48 mã × 1.684 phiên = 80.832 dòng, 02/01/2020 → 05/10/2026. 20 cột yêu cầu + 30 cột bổ sung + cột nguồn/cờ |
| `data/reconcile_report.txt` | Nhật ký hợp nhất: tỷ lệ khớp 2 nguồn, từng ô bị sửa và lý do |
| `data/interim/ohlcv_vietcap.csv` | Bảng Vietcap gộp (đầu vào của bước hợp nhất) |
| `data/raw/vietcap/`, `data/raw/ssi/`, `data/raw/symbols.csv` | Cache thô từng mã (xóa để tải lại) |

### `out/` (bước 3–5)

| File | Nội dung |
|---|---|
| `ohlcv_clean.parquet` | Bản sạch: dòng no_trade → NaN, `flag_order_bad`, `m_foreign`, `adj_close_pit`, `r`, `r_mkt` |
| `features_raw.parquet` / `features_z.parquet` | 21 feature (float32) + `m_orderbook`, `m_foreign`; khóa `(stock_id, date)` |
| `features_explain.parquet` | Lớp giải trình (12 cột, không dùng cho mô hình) |
| `windows_X.npy` + `samples_index.parquet` | Tensor `[75.672, 60, 5]` và chỉ mục cùng thứ tự (`sample_id, stock_id, date, y_5d, y_5d_rel, fwd_ret_5d, is_flat, label_end_date, split`) |
| `splits.json`, `scaler.json` | Mốc chia tập + walk-forward; trung vị/MAD/phân vị (train và từng fold) |
| `feature_selection.json` | Spearman, VIF, cặp tương quan cao |
| `dq_report.md` | Độ phủ theo mã, dòng bị mask và lý do, tỷ lệ NaN, số mẫu theo năm/tập, tỷ lệ nhãn |
| `DATA_DICTIONARY.md`, `DECISIONS.md` | Từ điển dữ liệu (sinh từ code + config), các quyết định ngoài đặc tả |
| `valuation_inputs.parquet` | `(stock_id, date, close, shares_outstanding, market_cap, adv20)` |
| `annual_summary.parquet` | Theo `(stock_id, year)`: lợi suất, biến động, sụt giảm tối đa, thanh khoản, Δ sở hữu ngoại |
| `evidence_cards.jsonl.gz` | 75.672 thẻ, mỗi fact `{id, field, value, unit, as_of, source, text_vi}` |
| `manifest.json` | sha256 đầu vào, config và từng đầu ra; phiên bản thư viện; seed |
| `acceptance_report.md`, `acceptance_results.json` | Kết quả nghiệm thu (bước 5) |

## Dùng giai đoạn 2 trong code

```python
from pipeline.event_study import EventStudy
es = EventStudy.from_out()                         # đọc out/ohlcv_clean.parquet
es.car("FPT", "2024-07-25 16:30", (-1, 3))         # công bố sau 14:45 -> tính từ phiên kế tiếp
es.abn_vol("FPT", "2024-07-26")
es.calendar.map_to_session("2024-09-02 10:00")     # ngày nghỉ -> phiên giao dịch kế tiếp
```

```python
import pandas as pd, numpy as np
idx = pd.read_parquet("out/samples_index.parquet")
X = np.load("out/windows_X.npy", mmap_mode="r")
train = idx[idx.split == "train"]; X_train = X[train.xrow.to_numpy()]  # sample_id là khóa ổn định (hash), không dùng làm chỉ số
```

## Cấu trúc

```
finstar/
├── config.yaml          # toàn bộ tham số
├── datafetch/           # common.py, vietcap.py, ssi.py, reconcile.py, run.py
├── pipeline/            # io, clean, features, labels, windows, splits, report, run,
│                        # calendar, event_study, phase2, leak, acceptance
├── tests/               # test_leak, test_labels, test_formulas, test_phase2
├── validate_ohlcv.py    # kiểm tra file đầu vào (bản thay thế)
├── DECISIONS.md
├── data/                # dữ liệu (bước 1)
└── out/                 # đầu ra pipeline (bước 3–5)
```

## Lưu ý

- `r_mkt` của `out/` là trung bình đều các mã trong danh sách, **không phải VN-Index**. Bản dùng VN-Index thật: `--market vnindex` (DECISIONS D25–D26).
- `buy/sell_unmatched_vol` là cột suy ra (`order_vol − volume`), đã bị loại khỏi `ohlcv_clean`.
- Phiên `flag_no_trade = 1` (chuyển sàn, ITA sau 25/09/2024) là dòng điền bù trong CSV; pipeline coi là thiếu.
