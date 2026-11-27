# Từ điển dữ liệu FinSTAR

Ký hiệu: A = `adj_close_pit` (giá điều chỉnh dựng xuôi từ `return`, neo 1 ở phiên đầu mỗi mã — chỉ dùng tỷ lệ), r = ln(1+return), V = volume (khớp lệnh, cổ phiếu), B/S = buy/sell_order_vol, Bc/Sc = buy/sell_order_count, r_mkt = TB đều r của các mã có giao dịch thật ở ngày t (chỉ số tạm, cần thay bằng VN-Index).

Mọi rolling chạy theo từng mã trên lịch phiên chung; `min_periods` = độ dài cửa sổ trừ khi ghi khác. Phiên `flag_no_trade` được coi là thiếu (NaN), không forward-fill. Không điền 0/trung bình cho NaN. Độ dài cửa sổ lấy từ `config.yaml → features`.

## 21 feature mô hình

| Tên | Nhóm | Công thức | Đơn vị | Ý nghĩa | Xử lý NaN |
|---|---|---|---|---|---|
| `obi5` | Sổ lệnh | TB 5 phiên (min_periods=4) của (B−S)/(B+S) | tỷ lệ, [−1,1] | Mất cân bằng khối lượng đặt mua/bán cả ngày; dương = phe mua đặt nhiều hơn | NaN nếu < 4/5 phiên có sổ lệnh hợp lệ (flag_order_bad, no_trade) |
| `szr5` | Sổ lệnh | TB 5 phiên (min_periods=4) của ln((B/Bc)/(S/Sc)) | log-tỷ lệ | Cỡ lệnh mua bình quân so với cỡ lệnh bán bình quân | Như obi5 |
| `hit_up5` | Sổ lệnh | Số phiên trong 5 phiên có close ≥ ceiling_price | số phiên | Số lần đóng cửa kịch trần gần đây | NaN nếu có phiên thiếu trong cửa sổ |
| `hit_dn5` | Sổ lệnh | Số phiên trong 5 phiên có close ≤ floor_price | số phiên | Số lần đóng cửa kịch sàn gần đây | Như hit_up5 |
| `ret5` | Giá | ln(A_t / A_{t−5}) | log-lợi suất | Lợi suất ngắn hạn | NaN nếu một đầu mút thiếu |
| `ma20gap` | Giá | A_t / MA20(A) − 1 | tỷ lệ | Khoảng cách giá với trung bình ngắn | NaN nếu thiếu phiên trong cửa sổ |
| `ma20_50` | Giá | MA20(A) / MA50(A) − 1 | tỷ lệ | Xu hướng trung hạn | NaN nếu thiếu phiên trong 50 phiên |
| `mom_120_20` | Giá | ln(A_{t−20} / A_{t−120}) | log-lợi suất | Động lượng bỏ tháng gần nhất | NaN nếu một đầu mút thiếu |
| `dist_hi252` | Giá | A_t / max(A, 252 phiên, min_periods=200) − 1 | tỷ lệ, ≤ 0 | Khoảng cách tới đỉnh 1 năm | NaN nếu < 200 phiên hợp lệ |
| `dist_lo252` | Giá | A_t / min(A, 252 phiên, min_periods=200) − 1 | tỷ lệ, ≥ 0 | Khoảng cách tới đáy 1 năm | Như dist_hi252 |
| `gap` | Giá | ln(open_t / ref_price_t) | log-tỷ lệ | Khoảng trống giá mở cửa so với tham chiếu | NaN ở phiên thiếu |
| `vol20` | Biến động | Độ lệch chuẩn mẫu (ddof=1) 20 phiên của r | log-lợi suất/phiên | Biến động ngày | NaN nếu thiếu phiên trong cửa sổ |
| `bbw` | Biến động | 2·2·std20(A) / MA20(A) | tỷ lệ | Độ rộng dải Bollinger | Như ma20gap |
| `logval20` | Thanh khoản | ln(TB 20 phiên của matched_value) | ln(VND) | Thanh khoản khớp lệnh | NaN nếu thiếu phiên trong cửa sổ |
| `volratio` | Thanh khoản | V_t / TB(V_{t−20..t−1}) | lần | Đột biến khối lượng | NaN nếu thiếu V_t hoặc phiên nào trong cửa sổ trước |
| `size` | Quy mô | ln(market_cap) | ln(VND) | Quy mô vốn hóa | NaN ở phiên thiếu |
| `beta60` | Thị trường | cov(r, r_mkt) / var(r_mkt) trên 60 phiên | hệ số | Beta so với chỉ số tạm r_mkt (TB đều các mã, KHÔNG phải VN-Index) | NaN nếu thiếu phiên |
| `rs20` | Thị trường | Σ20 r − Σ20 r_mkt | log-lợi suất | Sức mạnh tương đối | NaN nếu thiếu phiên |
| `fnet5` | Khối ngoại | Σ5(foreign_buy_vol − foreign_sell_vol) / Σ5 V | tỷ lệ | Mua ròng khối ngoại so với khối lượng khớp | NaN nếu thiếu phiên; xem m_foreign |
| `fown` | Khối ngoại | foreign_owned_pct | tỷ lệ (0–1) | Tỷ lệ sở hữu nước ngoài | NaN ở phiên thiếu và phiên chỉ có ở nguồn SSI |
| `fown_chg20` | Khối ngoại | fown_t − fown_{t−20} | điểm tỷ lệ | Thay đổi sở hữu ngoại | NaN nếu một đầu mút thiếu |

## Mặt nạ

| Tên | Ý nghĩa |
|---|---|
| `m_orderbook` | 1 nếu `obi5` hoặc `szr5` NaN (sổ lệnh lỗi/thiếu) |
| `m_foreign` (features) | 1 nếu một feature khối ngoại NaN hoặc trong cửa sổ fnet có dòng khối ngoại = 0 chưa được xác nhận |
| `m_foreign` (ohlcv_clean) | 1 nếu foreign_buy_vol = foreign_sell_vol = 0 và foreign_zero_confirmed ≠ 1 |
| `m_hilo` | 1 nếu `dist_hi252` hoặc `dist_lo252` NaN (thiếu lịch sử 252 phiên, min_periods 200). Không đưa vào mô hình |
| `m_mom` | 1 nếu `mom_120_20` NaN (thiếu lịch sử 120 phiên). Không đưa vào mô hình |
| `flag_order_bad` | 1 nếu sổ lệnh ≤ 0/thiếu, order_vol < volume, hoặc ngày trong `config.clean.order_bad_dates` |

## Lớp giải trình (KHÔNG đưa vào mô hình)

| Tên | Công thức | Đơn vị | Ý nghĩa | Xử lý NaN |
|---|---|---|---|---|
| `rsi14` | RSI Wilder: ewm(alpha=1/14, adjust=False) phần tăng/giảm của r; 100·G/(G+L) | điểm 0–100 | Quá mua/quá bán | NaN trước 14 phiên |
| `macd_h` | (EMA12(A) − EMA26(A) − EMA9 của hiệu) / A | tỷ lệ | Histogram MACD chuẩn hóa | NaN trước 26 phiên hoặc A_t thiếu |
| `pctb` | (A − (MA20 − 2sd)) / (2·2sd) | tỷ lệ | %B Bollinger | Như bbw |
| `ma50gap` | A_t / MA50(A) − 1 | tỷ lệ | Khoảng cách với MA dài | NaN nếu thiếu |
| `obv20` | Σ20 sign(r)·V / Σ20 V | tỷ lệ, [−1,1] | OBV chuẩn hóa | NaN nếu thiếu |
| `fnet20` | Σ20(foreign_buy_vol − foreign_sell_vol) / Σ20 V | tỷ lệ | Mua ròng ngoại dài hơn | NaN nếu thiếu |
| `rng20` | TB 20 phiên của ln(high/low) | log-tỷ lệ | Biên độ trong phiên | NaN nếu thiếu |
| `downvol20` | sqrt(TB 20 phiên của min(r,0)²) | log-lợi suất | Biến động chiều giảm | NaN nếu thiếu |
| `ret1` | r_t = ln(1+return_t) | log-lợi suất | Lợi suất ngày | NaN ở phiên thiếu |
| `ret20` | ln(A_t / A_{t−20}) | log-lợi suất | Lợi suất 1 tháng | NaN nếu đầu mút thiếu |
| `ret60` | ln(A_t / A_{t−60}) | log-lợi suất | Lợi suất 3 tháng | NaN nếu đầu mút thiếu |
| `obc5` | TB 5 phiên (min_periods=4) của (Bc−Sc)/(Bc+Sc) | tỷ lệ, [−1,1] | Mất cân bằng số lệnh mua/bán | Như obi5 |

## Nhãn

| Tên | Định nghĩa |
|---|---|
| `fwd_ret_5d` | A_{t+5}/A_t − 1 (theo chỉ số phiên của mã); |x| < 1e-09 → 0 |
| `y_5d` | 1 nếu fwd_ret_5d > 0, ngược lại 0 |
| `is_flat` | 1 nếu fwd_ret_5d == 0 (vẫn mang nhãn 0) |
| `y_5d_rel` | 1 nếu fwd_ret_5d > trung vị fwd_ret_5d của các mẫu hợp lệ cùng ngày t |
| `label_end_date` | Ngày của phiên t+5 |

## Cửa sổ `windows_X.npy` [N, 60, 5] float32

Kênh: ln(open/ref), ln(high/ref), ln(low/ref), ln(close/ref), ln(V_k / MA20(V)_{k−1}). Không chuẩn hóa thêm. Thứ tự trùng `samples_index.parquet`.

## Giai đoạn 2

| File | Nội dung |
|---|---|
| `valuation_inputs.parquet` | stock_id, date, close, shares_outstanding, market_cap, adv20 (TB matched_value) |
| `annual_summary.parquet` | theo (stock_id, year): lợi suất năm, biến động năm hóa, sụt giảm tối đa, thanh khoản TB, thay đổi foreign_owned_pct, số phiên |
| `evidence_cards.jsonl` | mỗi mẫu 1 dòng: facts {id, field, value, unit, as_of, source, text_vi} |
