# Đóng gói finstar_train_ready_v5

Sinh bởi `scripts/finstar/07_package_v5.py` từ v4 (sha256 `d4a062892d07…` được ghim; v1–v4 giữ nguyên 100%). 79,676 dòng × 25 cột, 2020-01-02 → 2026-09-16.

## 1. Thay đổi so với v4
| # | Lỗi (audit 2026-10-16) | Cách sửa | Số lượng |
|---|---|---|---|
| 1 | MD&A mâu thuẫn Vietcap: ghi sai đơn vị (Mã 10 / Mã 60 lệch ≥100×: 50 kỳ) hoặc ghi 0 ở dòng Mã 01/10/11/20/60/61/270/400/CFO khi Vietcap ≥ 1 tỷ (số 0 giả do OCR thiếu: 22 kỳ) | Bỏ MD&A khỏi **prompt và giải thích**, giữ fact sheet | 69 kỳ BCTC → 4,553 dòng đổi |
| 2 | BVH: "Doanh thu thuần 0 tỷ" | Doanh thu đúng bằng 0 coi như thiếu | 1,499 dòng chỉ đổi do lỗi này; tổng prompt đổi 6,052 |
| 3 | `bctc_*` theo ngày PDF, lệch tag prompt | Gán lại theo kỳ trong prompt, `bctc_available_at` = `available_at_eff`; dòng không có BCTC trong prompt → NULL | 829 dòng đổi `bctc_filing_id` |
| 4 | Cột bẩn/chết | Bỏ `revenue`, `net_profit`, `total_esg_score`, `esg_available_at`, `esg_publication_status` | 5 cột |
| 5 | `macro_tabular` chưa scale | Robust z (hoặc z nếu >5% train bị clip), fit train, clip ±5 | 12 chiều, spec ở khóa `macro` của `finstar_v5_tabular_scaler.json` |
| 6 | Không ghi tuổi BCTC | Cột `bctc_age_days` (prompt không đổi) | 1,143 dòng > 200 ngày |

Cách phát hiện MD&A mâu thuẫn: regex cũ `VND (0.0x tỷ VND)` vừa gắn cờ nhầm các số nhỏ khác 0 (lợi ích cổ đông thiểu số…) vừa bỏ sót số 0 giả. v5 đối chiếu từng dòng có mã (Mã NN, CFO) trong MD&A với Vietcap của đúng kỳ và đánh dấu kỳ vi phạm (mã: CII, DCM, DGC, DPM, DXG, FPT, HAG, HPG, ITA, NVL, PDR, VHM, VIC, VND). Kiểm tra sau khi sửa: còn 0 dòng `0 VND (0.00 tỷ VND)` trong prompt/giải thích; còn 0 dòng prompt chứa số nhỏ **khác 0** (mẫu `0.0x tỷ VND`) ở các kỳ mà mọi dòng có mã đều khớp Vietcap.

## 2. Kiểm tra (đều assert trong script)
- Dựng lại prompt v4 bằng hàm gốc → trùng từng byte trước khi áp bản sửa.
- Chỉ đổi đúng các dòng dự kiến: prompt = dòng MD&A lỗi ∪ dòng doanh thu 0; giải thích = dòng MD&A lỗi.
- Giữ nguyên so với v4: `sample_id`, `ticker`, `date`, `split`, nhãn, `excess/forward_return_5d`, `close`, `prediction_at`, `tabular_*`, `ohlcv_window`.
- `bctc_available_at ≤ prediction_at`: 0 vi phạm. Tag prompt = `bctc_filing_id` trên mọi dòng có tag.
- Số trong bullet BCTC của giải thích không có trong prompt: v4 0, v5 0.
- Giải thích và prompt trích cùng một kỳ BCTC (`[SRC: BCTC_…]`); dòng không có BCTC trong prompt thì giải thích không có tag hay bullet BCTC.
- Scaler macro nạp lại từ JSON tái tạo đúng `macro_tabular` (sai số < 1e-9).
- Token (prompt + giải thích) train p99 = 983 (đạt chuẩn ≤ 1024), nhưng lớn nhất 1029 và có 4 dòng > 1024 (v4 cũng vậy; v5 chỉ rút ngắn) → trainer phải cắt (`truncation`). Prompt riêng p99 train 369.
- Phạm vi 2020–2026 (lịch sử Vietcap 2018–2019 chỉ làm lag ở bước trước, không có dòng nào trong v5).

## 3. Số giá trị macro bị clip (|z| > 5)
| Chiều | Kiểu | train | val | test |
|---|---|---:|---:|---:|
| `brent_oil` | robust | 0 | 0 | 0 |
| `brent_ret5` | robust | 576 | 0 | 0 |
| `brent_ret20` | robust | 288 | 0 | 47 |
| `dxy` | robust | 0 | 0 | 0 |
| `dxy_ret5` | robust | 0 | 0 | 0 |
| `us10y` | robust | 0 | 0 | 0 |
| `us10y_diff5` | robust | 0 | 0 | 0 |
| `usdvnd` | robust | 0 | 0 | 0 |
| `vcb_ret5` | z | 384 | 0 | 0 |
| `mkt_ret5` | robust | 144 | 47 | 0 |
| `mkt_vol20` | robust | 0 | 0 | 0 |
| `macro_stress_index` | robust | 864 | 0 | 94 |

## 4. SHA-256
`v5`: `f529abd20b867179cf18302ed198dc01740391322f0899cb3d64fc900d2ad416`
