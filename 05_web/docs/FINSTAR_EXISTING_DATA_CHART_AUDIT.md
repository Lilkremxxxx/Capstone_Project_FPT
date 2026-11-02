# Kiểm kê biểu đồ từ dữ liệu sẵn có

_Gộp ngày 02/11/2026 từ 2 file cùng loại; nội dung giữ nguyên._

## Bản 1

_File cũ: `FINSTAR_EXISTING_DATA_CHART_AUDIT.md`_

## FinSTAR: kiểm tra dữ liệu hiện có cho biểu đồ (A1–E3)

Phiên bản 3, ngày kiểm tra 2026-10-21. Bản v2 (20/10) được giữ tại `UI_UX/docs/FINSTAR_EXISTING_DATA_CHART_AUDIT_v2_2026-10-20.md`. Bản này cập nhật trạng thái hiện tại, bổ sung các nguồn v2 chưa nêu, và đổi cách phân loại theo yêu cầu.

### 0. Tình trạng vận hành (cần duyệt trước)

**Lỗi quyền vẫn còn.** Kiểm tra trực tiếp hôm nay bằng vai trò chỉ đọc `fin_read` trên `fin_cap`:

- `has_schema_privilege('fin_read', 'finstar', 'USAGE')` = **false**. Schema `finstar` thuộc chủ sở hữu `cloud`.
- `information_schema` không liệt kê bất kỳ bảng nào trong `finstar` đối với `fin_read`.
- Các schema `public`, `news`, `esg`, `finstar_gt` vẫn đọc được.

Hệ quả: mọi endpoint đọc `finstar.*` đang lỗi. Các chỗ trong code gọi tới bảng này:

- `UI_UX/BE/app/modules/market/service.py:99, 111–129, 166, 193, 224, 242, 248, 302` (tổng quan thị trường, chi tiết mã, OHLCV ngày, khối ngoại, vĩ mô).
- `UI_UX/BE/app/modules/pipeline/service.py:18–20` (trạng thái pipeline).
- `UI_UX/BE/app/modules/predictions/router.py:78`.

Chỉ các đường đọc `market.intraday_bars` và `market.last_quotes` (`finstar_app`) còn hoạt động.

**Đề xuất khắc phục (chưa chạy, cần duyệt vì đổi quyền DB):**

```sql
GRANT USAGE ON SCHEMA finstar TO fin_read;
GRANT SELECT ON ALL TABLES IN SCHEMA finstar TO fin_read;
ALTER DEFAULT PRIVILEGES FOR ROLE cloud IN SCHEMA finstar GRANT SELECT ON TABLES TO fin_read;
```

Pipeline `finstar/pg_import.py` đổi tên schema sau khi tạo lại, nên cần chạy lại các GRANT trên sau bước đó, nếu không lỗi sẽ lặp lại ở lần chạy kế tiếp. Chưa sửa pipeline.

**Phạm vi xác minh của báo cáo này.** Không dùng vai trò `cloud` (superuser) để vượt quyền. Với các bảng `finstar.*`, số liệu lấy từ export cục bộ `Data_Folder/Data_OHLC/finstar.sqlite` (ghi lúc 20/10 18:20), mở ở chế độ `sqlite3 -readonly`, đối chiếu với `MANIFEST.json`. Các con số này không phải kết quả truy vấn DB trực tiếp hôm nay.

**Các điểm v2 cần sửa:**

1. `ohlcv_daily` export có dữ liệu đến **20/10/2026** (81.360 dòng, 48 mã), không phải 19/10. 48 dòng chênh so với v2 (81.312) đúng bằng một phiên 20/10 của 48 mã.
2. Kỳ BCTC cuối trong parquet là **2026 Q3** (v2 ghi 2026Q2). Chưa đếm có bao nhiêu mã đã có Q3.
3. `macro_series.spx` và `ref_fred_SP500` có dữ liệu đến **19/10** (v2 ghi 16/10).
4. `adj_close_pit` mô tả trong v2 là chuỗi điều chỉnh từ `return` (đã xác nhận trong code, xem mục 3.3 của v2). Chuỗi này không điều chỉnh cổ tức tiền mặt.
5. Phát hiện mới: `public.stock_ohlc` có các cột `adj_*` nhưng **bằng đúng `close` ở 100% dòng**. Đây là bản sao, không phải giá điều chỉnh.

### Phần A — Data Inventory

Ký hiệu cột "Đọc hôm nay": **Có** = vai trò `fin_read` hoặc `finstar_app` truy vấn được; **Không** = bị chặn quyền; **Export** = chỉ kiểm được từ file export ngày 20/10 18:20.

| Nguồn | Bảng / file | Phạm vi đã đo | Đọc hôm nay | Ghi chú |
|---|---|---|---|---|
| `finstar_app` | `market.intraday_bars` | 1.197.152 dòng, 47 mã, 123 phiên, 23/04/2026 → 20/10 14:45 | Có | Khớp đúng số v2 (§1.1). Cột: symbol, ts, open, high, low, close, volume. Không có tham chiếu, trần, sàn, GTGD |
| `finstar_app` | `market.last_quotes` | 47 mã, 1 dòng mỗi mã, mốc mới nhất 20/10 14:45 | Có | Cột: symbol, day, open, high, low, price, volume, ts. Không có tham chiếu, trần, sàn, GTGD |
| `finstar_app` | `market.intraday_sync_state` | Mỗi mã có trạng thái đồng bộ, lần thành công gần nhất 20/10 15:06 (mẫu 5 dòng) | Có | Dùng để kiểm độ tươi |
| `fin_cap.finstar` | `ohlcv_daily` | Export: 81.360 dòng, 48 mã, 2020-01-02 → 20/10/2026 | **Không** | 45 cột: OHLC, volume, matched_value, avg_price, ref/trần/sàn, return, adj_close_pit, deal_volume/value, khối ngoại (vol/val/room), shares_outstanding, market_cap, adv20, buy/sell order, band_pct, cờ chất lượng |
| `fin_cap.finstar` | `features_explain` | Export: 81.360 dòng; NULL rsi14 0,83%, macd_h 2,62%, pctb 1,96% | **Không** | rsi14, macd_h, pctb, ma50gap, obv20, fnet20, rng20, downvol20, ret1/20/60, obc5 |
| `fin_cap.finstar` | `features_daily` | Export: 81.360 dòng, 27 cột | **Không** | Đã liệt kê ở v2 §6, không có endpoint đọc |
| `fin_cap.finstar` | `macro_series` | Export: 22.831 dòng, 14 chuỗi (xem Phần B, E2) | **Không** | vnindex: 1.965 điểm, 03/12/2018 → 20/10/2026 |
| `fin_cap.finstar` | `macro_events` | Export: 369 dòng | **Không** | Chỉ 2 loại (xem E3) |
| `fin_cap.finstar` | `annual_summary` | Export: 336 dòng, 48 mã, 2020–2026, có cờ `is_partial_year` | **Không** | Không có trong v2. Cột: first/last_date, n_sessions, annual_return, volatility_ann, max_drawdown, avg_matched_value, fown_change |
| `fin_cap.finstar` | `dim_stock`, `labels`, `macro_daily` | Export: 48 dòng; 76.189 nhãn; 1.695 dòng | **Không** | Không dùng cho biểu đồ |
| `fin_cap.public` | `stock_ohlc` | 28.391 dòng, **29 mã** (26 mã thuộc universe, 3 mã ngoài: GVR, REE, TPB), 2023-01-03 → **02/10/2026** | Có | Có `adj_*`, ref/trần/sàn, foreign_buy/sell_vol, matched_value nhưng `adj_close` = `close` ở 100% dòng. Bảng cũ, không phải nguồn biểu đồ. **Mới so với v2** |
| `fin_cap.public` | `stock_prices_vnstock` | 119.093 dòng, 48 mã, 2016-01-04 → 23/09/2026 | Có | OHLCV thô, không có adj, không có trần/sàn. Dừng 4 tuần trước. **Mới so với v2** |
| `fin_cap.public` | `macro_indicators` | 2.677 dòng, 2016-01-04 → 23/09/2026: dxy, us10y, brent_oil, usdvnd | Có | Dừng 23/09 |
| `fin_cap.public` | `stocks` | 227 dòng (toàn thị trường HNX/HOSE/UPCOM). Với 48 mã universe: 48/48 có mặt, 22/48 có `industry_name`, 46/48 có `market_cap`, 28 mã VN30, 20 mã VNSI | Có | Cờ VN30/VNSI chỉ là trạng thái hiện tại, không có lịch sử rổ |
| `fin_cap.finstar_gt` | `ground_truth_v7`, `ground_truth_final`, `sbv_policy_rate_events` | 79.676 dòng GT (48 mã, 2020-01-02 → 16/09/2026); 17 sự kiện lãi suất SBV | Có | Dữ liệu huấn luyện, không phải nguồn biểu đồ |
| `fin_cap.news` | `news_articles_daily` | 1.189 dòng, 47 mã, 24/09 → 21/10/2026 | Có | Lịch sử ngắn |
| `fin_cap.esg` / `public` | `esg_metrics_yearly` | 293 dòng, 51 mã, 2020–2025 | Có | Không thuộc phạm vi 26 biểu đồ |
| File BCTC | `Script_auto_crawl/data/bctc/vietcap_statements_quarterly.parquet` | **1.634 dòng, 48 mã, 35 kỳ (2018 Q1 → 2026 Q3), 2.104 cột**. Ngày công bố (`income_statement_public_date`, `balance_sheet_public_date`, `cash_flow_public_date`): **0% NULL** | Không trong DB | Chưa có trong DB, chưa có endpoint. Đây là nguồn cho D1–D7 |
| Universe | `Stock_universe.json` | 48 mã, 10 nhóm tự đặt (Ngân hàng, …). **Phủ đủ 48/48** | Có (file) | Đây là nhóm ngành dùng được cho C3/D7, không phải ICB |

Các file cục bộ khác: `finstar/ohlcv/out/*.parquet` (features, annual_summary, ohlcv_clean), `Data_Folder/BCTNupdate/*` (ESG, PIT). Không dùng để kết luận trong báo cáo này.

### Phần B — Chart Feasibility Matrix

Quy ước: mỗi dòng có một trạng thái theo phần chính của biểu đồ. Cột "Chạy hôm nay" cho biết biểu đồ có hiển thị được với quyền hiện tại hay không. A1 được tách thành hai dòng vì 1m/5m/15m và 1D/1W đi qua hai nguồn khác nhau.

| Biểu đồ | Dữ liệu cần | Đã có | Còn thiếu | Database/Table | Coverage | Status | Chạy hôm nay |
|---|---|---|---|---|---|---|---|
| A1-i Nến 1m/5m/15m | symbol, ts, OHLCV | Đủ OHLCV, 47 mã | Coverage 90–96% (có khoảng trống). Nến 14:45 là ATC gộp. Không có nến ATO riêng | `finstar_app.market.intraday_bars` | 47 mã, 23/04/2026 → nay | **READY** | Có |
| A1-ii Nến 1D/1W | date, OHLCV | Đủ OHLCV | Cần GRANT `finstar`. 1W cần gộp. Giá chưa điều chỉnh (cơ sở khác 1m, §1.4 v2) | `fin_cap.finstar.ohlcv_daily` | 48 mã, 2020 → 20/10 | **CALCULABLE** | Không |
| A2 Khối lượng, MA20, RVOL | volume, date | `volume`, `adv20` có sẵn trong `ohlcv_daily` | Cần GRANT `finstar`. Kiểm chứng `adv20` trước khi dùng (chưa đối chiếu công thức) | `ohlcv_daily` | 48 mã, 2020 → 20/10 | **CALCULABLE** | Không |
| A3 Hiệu suất, YTD, drawdown, 52 tuần | close, adj_close_pit, date | `adj_close_pit` điều chỉnh được quyền và thưởng qua `ref_price` | Cổ tức tiền mặt chưa kiểm chứng, không có bảng sự kiện. `public.stock_ohlc.adj_*` không dùng được (= close). Nến 1m dùng cơ sở khác | `ohlcv_daily` | 48 mã | **PARTIAL** | Không |
| A4 Bảng giá 48 mã | symbol, price, open, high, low, volume, ref, trần, sàn, GTGD, ts | price, open, high, low, volume, ts (`last_quotes`, 47 mã, 20/10 14:45) | Tham chiếu, trần, sàn (chỉ có cuối phiên trong `ohlcv_daily`). GTGD (chỉ có `matched_value` cuối phiên). Dư mua/bán trong phiên. % thay đổi cần `ref_price` | `market.last_quotes` + `ohlcv_daily` | 47 mã | **PARTIAL** | Phần giá: có. Phần %: không |
| B1 MA20/50/100/200, EMA12/26 | close, date | Đủ close | MA200 cần 200 phiên hợp lệ. Hiện đã có từ 2020 | `ohlcv_daily` | 48 mã, 2020 → 20/10 | **CALCULABLE** | Không |
| B2 RSI14 | close, date | `features_explain.rsi14` (NULL 0,83%) | Công thức rsi14 chưa kiểm chứng. Chưa có endpoint trả chuỗi (`market/service.py:99` chỉ lấy ngày cuối) | `features_explain` | 48 mã, 2020 → 20/10 | **CALCULABLE** | Không |
| B3 MACD 12/26/9 | close, date | Đủ close. `macd_h` có sẵn | Đối chiếu `macd_h` với tính lại trước khi công bố. NULL 2,62% ở đầu chuỗi | `ohlcv_daily`, `features_explain` | 48 mã | **CALCULABLE** | Không |
| B4 Bollinger | close, date | Đủ close | Không | `ohlcv_daily` | 48 mã | **CALCULABLE** | Không |
| B5 ATR14 | high, low, close, date | Có các cột (chưa đo NULL high/low) | Kiểm NULL high/low trước khi tính | `ohlcv_daily` | 48 mã | **CALCULABLE** | Không |
| B6 Đột biến KL trong phiên | volume theo phút, lịch sử phút | 123 phiên 1m, 47 mã | Baseline cùng phút qua 20 phiên, có khoảng trống 4–10%. Chưa có endpoint | `market.intraday_bars` | 47 mã, 123 phiên | **CALCULABLE** | Không có endpoint |
| C1 Độ rộng 48 mã | close, ref, trần, sàn | Đủ các cột | Phạm vi chỉ 48 mã, không phải toàn thị trường. Đếm tăng trần/giảm sàn cần so `close` với `ceiling_price`, `floor_price` | `ohlcv_daily` | 48 mã | **CALCULABLE** | Không |
| C2 Thanh khoản và MA20 | matched_value, date, sàn | `matched_value` 48 mã | Toàn sàn HNX, UPCoM, HOSE: không có. `stock_ohlc` có 29 mã và dừng 02/10 | `ohlcv_daily` | 48 mã (không toàn sàn) | **PARTIAL** | Không |
| C3 Heatmap ngành / vốn hoá / đổi giá / thanh khoản | ngành, market_cap, close, ref | Ngành: `Stock_universe.json` (10 nhóm, 48/48). Vốn hoá: `ohlcv_daily.market_cap`, `public.stocks.market_cap` (46/48). Treemap đã có trên web (v2 §7) | Ngành ICB: 22/48 mã có `industry_name`. Nên dùng nhóm tự đặt, ghi rõ | `Stock_universe.json`, `ohlcv_daily`, `public.stocks` | 48 mã | **PARTIAL** | Phần vốn hoá/đổi giá: không (cần GRANT `finstar`). Phần ngành: có |
| C4 Khối ngoại (ngày, lũy kế 5/20, top) | foreign_buy_val, foreign_sell_val, date | `ohlcv_daily.foreign_buy_val`, `foreign_sell_val` đủ 48 mã | Năm 2020 nhiều phiên bằng 0 (v2 §2). Chưa có endpoint ngày/lũy kế | `ohlcv_daily` | 48 mã, 2020 → 20/10 | **CALCULABLE** | Không |
| C5 RS so với VN-Index | close mã, vnindex, date | `vnindex`: 1.965 điểm đến 20/10. close mã đủ | `adj_close_pit` còn phụ thuộc cổ tức (A3). `rs20` chưa rõ định nghĩa, không dùng. Chưa có endpoint chuỗi VN-Index | `ohlcv_daily`, `macro_series` | 48 mã, 2018-12 → 20/10 | **PARTIAL** | Không |
| C6 Đóng góp điểm VN-Index | rổ lịch sử, vốn hoá, free-float, hệ số chia | `public.stocks.is_vn30`, `is_vnsi` chỉ là trạng thái hiện tại (28, 20 mã) | Lịch sử rổ, free-float, hệ số chia, quy tắc chỉ số. Không tính được | — | — | **MISSING** | Không |
| D1 Doanh thu, LNST theo quý | isa3, isa20/isa22, ngày công bố | Parquet: 48 mã, 35 kỳ; `isa20`, `isa22` đầy đủ; ngày công bố 0% NULL | Chưa vào DB, chưa có endpoint. `isa3` chỉ có ở 1.191/1.634 dòng (BVH không có). Ngân hàng dùng `isb38`, bảo hiểm dùng `isi*` (chưa ánh xạ) | Parquet BCTC | 48 mã, 2018 Q1 → 2026 Q3 | **PARTIAL** | Không |
| D2 Tăng trưởng YoY, QoQ | như D1 | Như D1 | Như D1. Phi ngân hàng tính được | Parquet BCTC | 36 mã phi NH | **PARTIAL** | Không |
| D3 LNST vs CFO | isa20, cfa18 | Đủ, rời rạc theo quý (v2 §3.4, heuristic) | Chỉ tính cho phi ngân hàng. Chưa vào DB | Parquet BCTC | 36 mã phi NH | **CALCULABLE** | Không |
| D4 Nợ vay, đòn bẩy | bsa56, bsa71, bsa53, bsa78 | Phi NH: đủ (bsa56 khác 0 ở 1.221 dòng, bsa71 ở 978) | Ngân hàng và bảo hiểm chưa kiểm chứng trường nợ | Parquet BCTC | Phi NH | **PARTIAL** | Không |
| D5 ROE, ROA, EPS | lợi nhuận, vốn, số cổ phiếu | `shares_outstanding` (547 lần đổi giá trị ở 44 mã, v2 §3.1) | EPS lịch sử cần điều chỉnh hồi tố, chưa kiểm chứng. ROE bình quân cần số dư đầu kỳ | `ohlcv_daily`, Parquet | 48 mã | **PARTIAL** | Không |
| D6 P/E, P/B lịch sử | market_cap, LNST TTM, vốn chủ, ngày công bố | `market_cap`; ngày công bố 0% NULL; `bsa78` | Quy tắc PIT (chỉ dùng kỳ có ngày công bố ≤ t). Điều kiện số cổ phiếu (D5). Ngân hàng và bảo hiểm chưa kiểm chứng | `ohlcv_daily`, Parquet | Phi NH | **PARTIAL** | Không |
| D7 So sánh cùng ngành | nhóm, vốn hoá, doanh thu, LNST, ROE, ROA, P/E, P/B | 10 nhóm bao 48/48; các chỉ tiêu theo quý | Chỉ so sánh được trên kỳ chung. Ngân hàng, bảo hiểm cần công thức riêng | `Stock_universe.json`, Parquet, `ohlcv_daily` | 48 mã (phi NH) | **PARTIAL** | Không |
| E1 VN-Index (đường) | date, close | `macro_series.vnindex`: 1.965 điểm, 2018-12-03 → 20/10 | Chưa có endpoint lịch sử (overview chỉ có 60 điểm, v2 §4). OHLC của chỉ số: không có (chỉ có close) | `macro_series` | 2018-12 → 20/10 | **CALCULABLE** | Không |
| E2 USD/VND, DXY, Brent, S&P 500 | value, date, unit | `macro_series`: `dxy` (2018-12 → 20/10), Brent (3 chuỗi), S&P (`spx`, `ref_fred_SP500`, đến 19/10), USD/VND (4 chuỗi, đến 20/10); `public.macro_indicators` (dừng 23/09) | Phải chọn một chuỗi chuẩn cho mỗi chỉ tiêu. `us10y` dừng 23/09 | `macro_series`, `public.macro_indicators` | 2018-12 → 20/10 | **CALCULABLE** | Không (`macro_series`). Có bản cũ `macro_indicators` |
| E3 Lịch sự kiện vĩ mô | event_date, name, category, country, source | `macro_events` 369 dòng; `sbv_policy_rate_events` 17 dòng | Chỉ 2 loại (xăng, lãi suất SBV). Các loại khác chưa có | `macro_events` (export), `finstar_gt.sbv_policy_rate_events` | 2 loại | **PARTIAL** | `macro_events`: không. `sbv`: có |

**Tổng kết theo trạng thái (27 dòng, phủ 26 biểu đồ, A1 tách hai dòng):** READY 1 · CALCULABLE 13 · PARTIAL 12 · MISSING 1 (C6).

**Cột "Chạy hôm nay":** các dòng phụ thuộc `finstar.*` hiện không chạy được trên web vì lỗi quyền. Chỉ A1-i (READY) và phần giá của A4 chạy được với dữ liệu hiện có.

### Phần C — Chi tiết các trường thiếu

**Biểu đồ P/E lịch sử (D6)**
- Yêu cầu: giá lịch sử, LNST TTM tại thời điểm t, số cổ phiếu tại t, ngày công bố BCTC.
- Đã tìm thấy: `ohlcv_daily.market_cap` (export), `shares_outstanding` (export), Parquet `income_statement_public_date` (0% NULL), `isa22` (Parquet).
- Thiếu: quy tắc PIT chính thức trong code, lịch sử số cổ phiếu đã điều chỉnh hồi tố, công thức cho ngân hàng và bảo hiểm.
- Trạng thái: PARTIAL.
- Có thể tính từ dữ liệu hiện tại: Có cho phi ngân hàng nếu áp PIT. Không cho ngân hàng và bảo hiểm.
- Bằng chứng: Parquet (kiểm tra hôm nay), v2 §3.2.

**Nến 1D cùng biểu đồ với nến 1m (A1)**
- Yêu cầu: cùng cơ sở giá điều chỉnh để tránh bậc thang ở ranh giới ngày.
- Đã tìm thấy: `intraday_bars` và `ohlcv_daily.close` lệch tỷ lệ ở 2.186 cặp mã–ngày, chủ yếu năm 2026 (v2 §1.4). Ví dụ VPB lệch khoảng 22% trước 30/09.
- Thiếu: quyết định cơ sở giá thống nhất.
- Trạng thái: PARTIAL cho biểu đồ ghép. A1-i và A1-ii vẫn tách riêng được.
- Bằng chứng: v2 §1.4 (không kiểm lại hôm nay vì cần `ohlcv_daily`).

**Giá điều chỉnh cổ tức (A3, C5)**
- Yêu cầu: giá điều chỉnh đầy đủ cho quyền, thưởng và cổ tức tiền mặt.
- Đã tìm thấy: `adj_close_pit` cho quyền và thưởng qua `ref_price` (v2 §3.3). `public.stock_ohlc.adj_close` = `close` ở 100% dòng (hôm nay).
- Thiếu: bảng sự kiện cổ tức để đối chiếu.
- Trạng thái: PARTIAL, và phần cổ tức ở mức NOT_VERIFIED.
- Bằng chứng: truy vấn `adj_differs_rows = 0` trên `public.stock_ohlc`.

**Trần, sàn, tham chiếu live (A4)**
- Yêu cầu: giá tham chiếu, trần, sàn trong phiên.
- Đã tìm thấy: cuối phiên trong `ohlcv_daily` (không đọc được hôm nay). `last_quotes` không có các cột này (hôm nay).
- Thiếu: nguồn live cho trần, sàn, tham chiếu, GTGD, dư mua/bán.
- Trạng thái: PARTIAL.
- Bằng chứng: schema `market.last_quotes` (8 cột, hôm nay).

**VN-Index đóng góp (C6)**
- Yêu cầu: lịch sử rổ VN30 và VNSI theo thời điểm, free-float, hệ số chia.
- Đã tìm thấy: cờ `is_vn30`, `is_vnsi` hiện tại (`public.stocks`, hôm nay).
- Thiếu: toàn bộ lịch sử rổ, free-float, hệ số chia.
- Trạng thái: MISSING.
- Bằng chứng: schema `public.stocks` (8 cột, không có cột lịch sử).

**Ngành (C3, D7)**
- Yêu cầu: phân nhóm ngành cho toàn bộ 48 mã.
- Đã tìm thấy: `Stock_universe.json` (10 nhóm, 48/48). `public.stocks.industry_name` (22/48).
- Thiếu: ICB đầy đủ.
- Trạng thái: PARTIAL. Dùng nhóm tự đặt, ghi rõ trên biểu đồ.
- Bằng chứng: truy vấn `public.stocks` với 48 mã universe, và đọc `Stock_universe.json`.

### Phần D — Những biểu đồ có thể làm ngay

Chỉ liệt kê READY và CALCULABLE. Mọi dòng `finstar.*` cần lệnh GRANT ở mục 0 trước khi chạy trên web.

| Biểu đồ | Nguồn dữ liệu | Trường | Công thức | Mã hỗ trợ | Khoảng thời gian | API/backend có sẵn | Hạn chế |
|---|---|---|---|---|---|---|---|
| A1-i Nến 1m/5m/15m | `market.intraday_bars` | symbol, ts, open, high, low, close, volume | Gộp theo khung phút | 47 | 23/04/2026 → nay | `/market/ohlcv/{symbol}` (`router.py:26`), truy vấn intraday tại `service.py:261` | Phủ 90–96%. Không ghép với 1D |
| A1-ii Nến 1D/1W | `ohlcv_daily` | date, OHLC, volume | 1W gộp theo tuần | 48 | 2020 → 20/10 | `/market/ohlcv/{symbol}` (`router.py:26`), truy vấn ngày tại `service.py:242` | Cần GRANT. Giá chưa điều chỉnh |
| A2 Khối lượng, MA20, RVOL | `ohlcv_daily` | volume | MA20 = TB 20 phiên; RVOL = volume / MA20 | 48 | 2020 → 20/10 | Dữ liệu có trong bars | Cần GRANT. Kiểm `adv20` trước khi dùng |
| B1 MA20/50/100/200, EMA12/26 | `ohlcv_daily` | close, date | TB động, EMA | 48 | 2020 → 20/10 | Bars đã có | MA200 cần 200 phiên |
| B2 RSI14 (chuỗi) | `features_explain` | rsi14, date | Chưa kiểm chứng | 48 | 2020 → 20/10 | Chỉ ngày cuối (`market/service.py:99`) | Cần endpoint chuỗi và kiểm công thức |
| B3 MACD 12/26/9 | `ohlcv_daily`, `features_explain` | close, macd_h | EMA12 − EMA26; signal = EMA9 | 48 | 2020 → 20/10 | FE tính | Đối chiếu `macd_h` trước khi công bố |
| B4 Bollinger | `ohlcv_daily` | close | SMA20 ± 2σ | 48 | 2020 → 20/10 | FE tính | Không |
| B5 ATR14 | `ohlcv_daily` | high, low, close | TR trung bình 14 phiên | 48 | 2020 → 20/10 | FE tính | Kiểm NULL high/low |
| B6 Đột biến KL trong phiên | `market.intraday_bars` | volume theo phút | KL phút / TB cùng phút 20 phiên | 47 | 123 phiên | Chưa có endpoint | Cần thiết kế baseline cho phút có khoảng trống |
| C1 Độ rộng 48 mã | `ohlcv_daily` | close, ref, trần, sàn | Đếm tăng, giảm, đứng, tăng trần, giảm sàn | 48 | Phiên hiện tại | `/market/overview` (`market/service.py:166–193`) | Chỉ 48 mã. Cần GRANT |
| C4 Khối ngoại (tuần) | `ohlcv_daily` | foreign_buy_val, foreign_sell_val | Ròng tuần = Σ mua − Σ bán | 48 | 2020 → 20/10 | `/market/foreign-flow` (`router.py:42`) | Cần GRANT. Năm 2020 nhiều phiên 0 |
| C4 Khối ngoại (ngày, lũy kế) | `ohlcv_daily` | như trên | Ròng ngày; lũy kế 5/20 | 48 | 2020 → 20/10 | Chưa có endpoint | Cần endpoint ngày |
| D3 LNST vs CFO (phi NH) | Parquet BCTC | isa20, cfa18 | Trực tiếp theo quý | 36 | 2018 Q1 → 2026 Q3 | Chưa có | Cần ETL vào DB hoặc đọc Parquet |
| E1 VN-Index (đường) | `macro_series` | vnindex, obs_date | Đường theo ngày | Chỉ số | 2018-12 → 20/10 | Overview chỉ 60 điểm (v2 §4) | Cần endpoint lịch sử. Cần GRANT |
| E2 USD/VND, DXY, Brent, S&P 500 | `macro_series` | series, obs_date, value | Đường theo ngày | Vĩ mô | 2018-12 → 20/10 | Overview chỉ có giá trị mới nhất | Chọn chuỗi chuẩn (xem Phần B). Cần GRANT |

### Phần E — Những biểu đồ còn thiếu dữ liệu

**C6 Đóng góp điểm VN-Index (MISSING)**
- Thiếu: lịch sử rổ VN30 và VNSI theo thời điểm, free-float, hệ số chia, quy tắc tính chỉ số.
- Bổ sung từ DB hiện tại: không.
- Cần bổ sung: dữ liệu rổ chỉ số theo ngày, free-float, hệ số chia, từ nguồn chính thức của sàn hoặc nhà cung cấp chỉ số.

**E1 VN-Index OHLC (ghi chú trong E1)**
- Thiếu: open, high, low, volume của chỉ số.
- Bổ sung từ DB hiện tại: không.
- Cần bổ sung: chuỗi OHLC của VN-Index.

**C2 toàn sàn (PARTIAL)**
- Thiếu: dữ liệu HNX, UPCoM và toàn HOSE.
- Bổ sung từ DB hiện tại: không. `public.stock_ohlc` có 29 mã và dừng 02/10, không đủ.
- Cần bổ sung: dữ liệu khớp lệnh toàn sàn theo ngày.

**A4 phần live (PARTIAL)**
- Thiếu: trần, sàn, tham chiếu, GTGD trong phiên, dư mua/bán trong phiên.
- Bổ sung từ DB hiện tại: không. `market.last_quotes` chỉ có OHLC và khối lượng theo phút.
- Cần bổ sung: nguồn bảng giá live, hoặc chấp nhận dữ liệu cuối phiên cho các trường này.

**D1, D2, D4, D5, D6, D7 (PARTIAL)**
- Thiếu: BCTC theo quý chưa vào DB; ánh xạ cho ngân hàng và bảo hiểm (`isb*`, `isi*`); lịch sử số cổ phiếu đã điều chỉnh; quy tắc PIT đã kiểm chứng.
- Bổ sung từ DB hiện tại: một phần. Parquet có đủ số liệu cho phi ngân hàng. Chưa có cho ngân hàng và bảo hiểm.
- Cần bổ sung: đưa Parquet vào DB hoặc endpoint đọc Parquet; công thức riêng cho ngân hàng và bảo hiểm.

**E3 Lịch sự kiện (PARTIAL)**
- Thiếu: các loại sự kiện khác ngoài xăng và lãi suất SBV.
- Bổ sung từ DB hiện tại: không.
- Cần bổ sung: lịch sự kiện theo loại mới, nếu muốn mở rộng.

### Phần F — Đề xuất thứ tự phát triển

Thứ tự này áp dụng sau khi GRANT được duyệt và thực hiện. Trước đó, mọi biểu đồ phụ thuộc `finstar.*` đều không chạy được trên web.

1. **Bollinger và MA100/MA200 chồng lên nến (B1, B4).** Dữ liệu đủ, chỉ cần FE tính từ bars 1D. Không đổi backend.
2. **ATR14 (B5).** Tính từ high, low, close. Kiểm NULL high/low trước.
3. **Khối lượng MA20 và RVOL (A2).** Dùng `volume`, đối chiếu `adv20`.
4. **MACD với histogram (B3).** Đối chiếu `macd_h` với tính lại trước khi công bố.
5. **Đếm tăng trần và giảm sàn trong độ rộng (C1).** Đã có `ceiling_price`, `floor_price`.
6. **Khối ngoại theo ngày và lũy kế 5/20 phiên (C4 mở rộng).** Cần một endpoint chuỗi ngày. Đây là backend nhỏ.
7. **RSI14 theo chuỗi (B2).** Cần endpoint chuỗi và kiểm công thức rsi14 trước.
8. **Doanh thu, LNST theo quý và YoY (D1, D2).** Cần ETL Parquet vào DB. Chỉ làm sau khi chốt ánh xạ ngân hàng và bảo hiểm.

Không đề xuất trong giai đoạn này: P/E, P/B lịch sử (PARTIAL), hiệu suất và drawdown (PARTIAL), C6 và toàn sàn (MISSING).

### Phần G — Trả lời 10 câu hỏi kết luận

**1. FinSTAR hiện có những nhóm dữ liệu tài chính nào?**
- Giá và khối lượng: 1 phút (47 mã, 23/04 → nay), ngày (48 mã, 2020 → 20/10, trong export), các bảng cũ `public.stock_ohlc` (29 mã, dừng 02/10) và `public.stock_prices_vnstock` (48 mã, dừng 23/09).
- Khối ngoại: mua và bán theo giá trị, trong `ohlcv_daily`.
- Chỉ báo kỹ thuật: `features_explain` (rsi14, macd_h, pctb, ma50gap, obv20, fnet20 và các cột khác) và `features_daily` (27 cột).
- Vĩ mô: 14 chuỗi trong `macro_series`, bản cũ trong `public.macro_indicators`.
- Sự kiện: `macro_events` (369), `sbv_policy_rate_events` (17).
- Năm: `annual_summary` (336 dòng, 2020–2026), ESG năm (293 dòng).
- Quý: BCTC Parquet (1.634 dòng, 48 mã, 2018 Q1 → 2026 Q3).
- Tin tức: 1.189 dòng, 24/09 → 21/10.

**2. READY:** 1 (A1-i).

**3. CALCULABLE:** 13 (A1-ii, A2, B1, B2, B3, B4, B5, B6, C1, C4, D3, E1, E2).

**4. PARTIAL:** 12 (A3, A4, C2, C3, C5, D1, D2, D4, D5, D6, D7, E3).

**5. MISSING:** 1 (C6).

**6. NOT_VERIFIED:**
- A3, C5: cổ tức tiền mặt. Không có bảng sự kiện để đối chiếu.
- B2: công thức rsi14 trong `features_explain`.
- D5: EPS lịch sử đã điều chỉnh hồi tố hay chưa.
- D4, D6: số liệu ngân hàng và bảo hiểm.
- E3: các loại sự kiện chưa có (nếu cần).

**7. Nên xây frontend trước:** B1, B4 (Bollinger, MA100/200), B5 (ATR14), A2 (MA20 và RVOL), C1 (tăng trần, giảm sàn). Đều là FE tính từ dữ liệu có sẵn, không cần đổi backend. Điều kiện: GRANT đã được thực hiện.

**8. Dữ liệu quan trọng đang thiếu:**
- Quyền đọc `finstar` cho `fin_read`. Đây là nguyên nhân chính khiến web lỗi.
- Cơ sở giá thống nhất giữa 1 phút và 1 ngày.
- Giá điều chỉnh cổ tức tiền mặt. `adj_*` trong `stock_ohlc` không dùng được.
- Trần, sàn, tham chiếu, GTGD trong phiên (live).
- BCTC chưa vào DB; ánh xạ ngân hàng và bảo hiểm.
- Lịch sử rổ VN30 và VNSI, free-float, hệ số chia (C6).
- Toàn sàn HNX và UPCoM (C2).
- Dữ liệu OHLC của VN-Index.

**9. Dữ liệu đã có nhưng web chưa dùng:**
- `features_daily` (27 cột, không endpoint nào đọc).
- `macro_daily` (fx, dầu, S&P, VN-Index returns và drawdown).
- `ohlcv_daily.buy_order_*`, `sell_order_*` (chỉ hiện ở chi tiết mã), `ohlcv_daily.adv20`, `adj_close_pit` (không endpoint nào trả).
- `public.stock_prices_vnstock` (2016 → 23/09). Lịch sử dài hơn `ohlcv_daily`, nhưng dừng sớm hơn.
- `public.macro_indicators` (2016 → 23/09).
- `public.stocks.is_vn30`, `is_vnsi`.
- `finstar_gt.sbv_policy_rate_events` (17).
- Parquet BCTC theo quý.
- Các mục khác đã liệt kê ở v2 §6.

**10. File, function và API nội bộ có thể tái sử dụng:**
- `UI_UX/BE/app/modules/market/router.py:16, 21, 26, 37, 42, 49, 54`: overview, quotes, ohlcv, stocks, foreign-flow, events, news/similar.
- `UI_UX/BE/app/modules/market/service.py:39`: hàm thuần `last_rows` và `hist_rows` (có thể tái dùng cho tính chỉ báo).
- `UI_UX/BE/app/modules/market/service.py:261, 284`: truy vấn `intraday_bars`.
- `UI_UX/BE/app/modules/pipeline/service.py:18–20`: bảng freshness (cần sửa khi đổi schema).
- `Stock_universe.json`: 48 mã và 10 nhóm.
- `finstar/db_export/load_postgres.sql` và `finstar/pg_import.py`: nơi tạo schema và nơi cần thêm GRANT sau khi đổi tên.
- `Script_auto_crawl/data/bctc/vietcap_statements_quarterly.parquet`: nguồn BCTC theo quý.
- `Data_Folder/Data_OHLC/finstar.sqlite` và `MANIFEST.json`: export để đối chiếu khi quyền bị chặn.

### Phần H — Việc cần duyệt trước khi làm tiếp

1. **Cấp quyền `fin_read` trên schema `finstar`** (lệnh GRANT ở mục 0). Đây là thay đổi DB và đang chặn web.
2. **Sửa `finstar/pg_import.py`** để chạy lại GRANT sau khi đổi tên schema.
3. **Chọn cơ sở giá thống nhất** giữa nến 1 phút và bảng ngày: (a) giữ giá thô và thêm cột điều chỉnh riêng, hoặc (b) điều chỉnh nến 1 phút theo hệ số đổi số cổ phiếu. Chưa tự chọn vì ảnh hưởng mọi biểu đồ.
4. **Chọn chuỗi chuẩn cho USD/VND, Brent, S&P 500** trong `macro_series` (có nhiều chuỗi trùng).
5. **Quyết định về ngân hàng và bảo hiểm** (D4, D6) nếu muốn đưa P/E, P/B và nợ vay vào trước.
6. **Đưa Parquet BCTC vào DB** hoặc chấp nhận đọc từ file, nếu muốn làm D1–D7.

### Phần I — Phương pháp và giới hạn

- Vai trò chỉ đọc: `fin_read` trên `fin_cap`, `finstar_app` trên `finstar_app`. Truy vấn trong transaction `default_transaction_read_only=on`, `statement_timeout` 60 giây.
- Không dùng vai trò `cloud` (superuser) để đọc số liệu.
- Số liệu `finstar.*` lấy từ export `Data_Folder/Data_OHLC/finstar.sqlite` (20/10 18:20), mở bằng `sqlite3 -readonly`. Không phải truy vấn live.
- Parquet BCTC đọc bằng `pyarrow` ở chế độ chỉ đọc.
- Các số liệu của v2 không kiểm lại hôm nay được ghi rõ là lấy từ v2 (ví dụ: độ phủ 1 phút theo tháng, 2.186 cặp lệch giá 1 phút và ngày, 547 lần đổi số cổ phiếu).
- Không gọi API bên ngoài, không tạo dữ liệu giả, không đổi database, pipeline, API hay schema, không train model, không viết code UI.
- Công thức P/E, P/B và kết quả kiểm định hình dạng BCTC là kiểm tra nội bộ, chưa đối chiếu với nguồn ngoài.
- Chưa xác minh: lịch cổ tức tiền mặt, cổ phiếu quỹ, công thức rsi14, lệnh ATO, nguồn gốc mốc 11:30 và 14:30, ánh xạ `iss*` và `isi*`.

## Bản 2, 20/10/2026

_File cũ: `FINSTAR_EXISTING_DATA_CHART_AUDIT_v2_2026-10-20.md`_

## FinSTAR: kiểm tra dữ liệu hiện có cho 26 biểu đồ (A1–E3)

Phiên bản 2. Thay thế bản 1. Ngày kiểm tra 2026-10-20, dữ liệu tới phiên 19/10 (bảng ngày) và 14:45 20/10 (nến 1 phút).

### 0. Tình trạng hiện tại và các sửa so với bản 1

**Lỗi đang xảy ra trên web (cần duyệt trước khi làm gì tiếp).** Từ khoảng 18:21 ngày 20/10, các endpoint đọc schema `finstar` trả lỗi 500 (`permission denied for schema finstar`), đã kiểm với `/market/overview`, `/market/stocks/FPT`, `/market/foreign-flow`. Nguyên nhân quan sát được: pipeline hằng ngày (`finstar/pg_import.py`) tạo lại schema `finstar` rồi đổi tên; chủ sở hữu hiện là `cloud`, ACL trống, nên role `fin_read` mất `USAGE` và `SELECT`. Schema `finstar_gt` và `news` vẫn đọc được. Chưa xác minh riêng các endpoint khác dùng `finstar` (ohlcv, quotes, events, macro).

Đề xuất khắc phục (chưa chạy, cần duyệt, vì đổi quyền DB):

```sql
GRANT USAGE ON SCHEMA finstar TO fin_read;
GRANT SELECT ON ALL TABLES IN SCHEMA finstar TO fin_read;
ALTER DEFAULT PRIVILEGES FOR ROLE cloud IN SCHEMA finstar GRANT SELECT ON TABLES TO fin_read;
```

Pipeline cũng cần sửa để không lặp lại ở lần chạy 20:00 và sáng mai: sau bước `RENAME` trong `pg_import.py` phải chạy lại các lệnh GRANT trên. Đây là thay đổi pipeline, chưa làm.

**Các chỗ bản 1 nói sai hoặc chưa đủ bằng chứng:**
1. "225 nến/phiên" không đúng cho toàn bộ dữ liệu. Trung bình là 207,1 nến/mã/phiên, trung vị 223, và 225–226 chỉ là mức của những phiên đầy đủ nhất.
2. "Không có nến trong giờ nghỉ trưa" đúng với giờ nghỉ 11:30–13:00 nói chung, nhưng có 103 nến mốc đúng 11:30 và 103 nến mốc đúng 14:30 (xem mục 1.3).
3. "ATO gộp vào nến 09:15" chưa được kiểm chứng. Nến đầu tiên của các phiên nằm trong khoảng 09:15–09:21, không có nến 09:00–09:14.
4. `adj_close_pit` được mô tả là "chuỗi điều chỉnh". Đúng hơn là chuỗi tích luỹ từ `return` (xem mục 3.3), và lệch với nến 1 phút ở một số mã (xem mục 1.4). Bản 1 chưa nêu điều này.
5. Bản 1 không nêu lệch cơ sở giá giữa nến 1 phút và bảng ngày. Đây là phát hiện quan trọng nhất của lần kiểm tra này.

### 1. Tính nhất quán của nến 1 phút

#### 1.1 Đối chiếu tổng số

Dữ liệu: `finstar_app.market.intraday_bars`, 1.197.152 dòng, 47 mã, 123 phiên/mã (5.781 cặp mã–ngày), không trùng khoá.

| Đại lượng | Giá trị |
|---|---|
| Số cặp mã–ngày | 5.781 |
| Số nến tối đa mỗi phiên (đầy đủ) | 226 (xem 1.2) |
| Kỳ vọng nếu mọi phiên đều đầy đủ | 5.781 × 226 = 1.306.506 |
| Thực tế | 1.197.152 |
| Thiếu | 109.354 nến (8,37%) |
| Trung bình nến/cặp mã–ngày | 207,1 |
| Trung vị | 223 |
| Cặp có dưới 200 nến | 1.230 (21%) |
| Cặp có dưới 100 nến | 138 (2,4%) |
| Số nến tối thiểu một cặp | 17 |

Độ phủ theo tháng (nến trung bình / 226): tháng 4: 96,3%; tháng 5: 94,1%; tháng 6: 90,1%; tháng 7: 91,2%; tháng 8: 91,0%; tháng 9: 91,1%; tháng 10: 91,6%. Độ phủ không suy giảm theo thời gian.

#### 1.2 Vì sao con số kỳ vọng là 226

Phân bố số nến theo phút: mỗi phút từ 09:15 đến 11:29 có khoảng 5.030–5.770 nến (135 phút); mỗi phút từ 13:00 đến 14:29 có khoảng 5.280–5.640 nến (90 phút). Các phút 14:30–14:44 không có nến riêng: giao dịch ATC được gộp vào một nến mốc 14:45 có mặt ở tất cả 5.781 cặp. Tổng: 135 + 90 + 1 = 226.

#### 1.3 Các nến mốc 11:30 và 14:30

Có 103 nến mốc 11:30 (khối lượng trung bình 28.804) và 103 nến mốc 14:30 (khối lượng trung bình 59.377), không có nến nào khối lượng 0. Đây là mốc kết thúc phiên sáng và đầu ATC, không phải phút giao dịch thông thường. Số lượng nhỏ và không đều (chỉ 103 trên 5.781 cặp) nên chưa rõ nguồn: có thể do nhà cung cấp gắn mốc khi phiên kết thúc sớm hoặc trùng giờ nghỉ. Cần xác minh trước khi dùng chúng làm nến.

#### 1.4 Đối chiếu với bảng ngày (`fin_cap.finstar.ohlcv_daily`)

Đối chiếu từng cặp mã–ngày (5.781 cặp, khớp 1:1, không thiếu cặp nào ở hai phía):

| Trường | Kết quả |
|---|---|
| Khối lượng: tổng nến 1 phút / khối lượng ngày | Trung vị 0,9986; 99,3% cặp lệch dưới 1%; 100% cặp lệch dưới 5% |
| Giá đóng cửa: nến 14:45 / `close` ngày | Khớp chính xác 62,2% (3.595 cặp); 2.186 cặp lệch |

Toàn bộ 2.186 cặp lệch đều nằm trong năm 2026 (115 trên 123 ngày). 94% lệch trên 1%. Các trường hợp lệch có tỷ lệ ổn định theo từng mã trong một giai đoạn: HDB 1,300; GMD 1,500; KDH 1,100; FPT 1,100 (ở một số giai đoạn); VPB 1,283 rồi 1,260, và về 1,000 từ 30/09. Khoảng 60% các cặp lệch có tỷ lệ gần như không đổi trong cùng một mã (max/min < 1,01).

Tỷ lệ `close ngày / close nến 1 phút` khớp với tích các hệ số đổi số cổ phiếu sau đó trong 65% mẫu (861 cặp, sai số dưới 0,01). Phần còn lại chưa giải thích được, có thể do cổ tức bằng tiền mặt hoặc nguyên nhân khác.

**Kết luận.** Nến 1 phút (từ vnstock VCI) và bảng ngày (`ohlcv_daily`) dùng hai cơ sở điều chỉnh khác nhau cho các sự kiện quyền/cổ tức cổ phiếu. Suy luận mạnh nhất: nến 1 phút được điều chỉnh ngược về cơ sở hiện tại, còn `close` ngày là giá giao dịch thực. Chưa đối chiếu với sàn để xác nhận. Hệ quả: một biểu đồ hiển thị đồng thời 1 phút và 1 ngày sẽ có bậc thang tại ranh giới ngày với các mã có sự kiện, ví dụ VPB giảm khoảng 22% giữa hai nguồn trước 30/09. Biểu đồ đơn một khung không bị ảnh hưởng.

#### 1.5 Độ tin cậy của khối lượng và giá

- Khối lượng đối chiếu tốt (xem trên).
- Giá đóng cửa lệch do cơ sở điều chỉnh, không phải do sai số ngẫu nhiên.
- Không có cặp trùng hay thiếu phiên giữa hai nguồn.

### 2. Coverage thực tế theo nhóm dữ liệu

| Nhóm | Phạm vi đã đo | Kết luận |
|---|---|---|
| Nến ngày OHLCV | 48 mã, 81.312 dòng, 2020-01-02→19/10. 550 dòng không giao dịch (ITA ngừng từ 09/2024) | Đầy đủ cho 47 mã đang giao dịch. ITA chỉ có lịch sử đến 09/2024 |
| Nến 1 phút | 47 mã, 123 phiên, độ phủ 90–96% theo tháng | Đầy đủ có khoảng trống; không dùng để kết luận "đầy đủ" |
| Khối ngoại | 48 mã, 2020→; năm 2020 có 9,6% cặp mua và bán đều 0; 2025: 0,5%; 2026: 0% | Đầy đủ từ 2021, cần ghi chú cho 2020 |
| Chỉ báo (features_explain) | 48 mã, NULL: rsi14 0,8%, macd_h 2,6%, pctb 2,0% | Đầy đủ, NULL ở các phiên đầu |
| VN-Index | 1.964 điểm, 2018-12-03→19/10; phủ mọi ngày giao dịch của 48 mã | Đầy đủ, chỉ có giá đóng cửa |
| Vĩ mô | 14 chuỗi `macro_series` + `macro_indicators` (us10y dừng 23/09) | Đầy đủ, khác nhau về độ trễ |
| Sự kiện | `macro_events` (xăng, 367), `sbv_policy_rate_events` (17) | Hẹp, chỉ 2 loại |
| Danh mục | `public.stocks`: ngành ICB trống 26/48 mã; VN30 28 mã, VNSI 20 mã (hiện tại) | Thiếu ngành chuẩn |
| BCTC quý (Parquet) | 48 mã, 34–35 kỳ, 2018Q1→2026Q2 (KBC có 2026Q3); ngày công bố 100% | Đầy đủ theo kỳ, không có trong DB |

### 3. Xác minh các chỉ số tài chính

#### 3.1 Số cổ phiếu và EPS

- `ohlcv_daily.shares_outstanding` có từ 2020, và có 547 lần đổi giá trị ở 44 mã (ví dụ ACB đổi 1,30 lần ngày 20/08/2020, 1,25 lần ngày 10/06/2021). Đây là các đợt phát hành thêm và cổ phiếu thưởng.
- EPS theo kỳ = LNST công ty mẹ TTM / số cổ phiếu bình quân. Phải dùng số cổ phiếu đã điều chỉnh cho các đợt thưởng để so sánh EPS lịch sử giữa các kỳ. Chưa kiểm chứng: không thấy bảng EPS điều chỉnh trong DB hay parquet, nên chưa biết lịch sử EPS có được điều chỉnh hay không.
- **Kết luận:** EPS hiện tại có thể tính; EPS lịch sử cần điều chỉnh hồi tố, chưa xác minh được. Đưa về NHÓM 3.

#### 3.2 P/E và P/B lịch sử

- Công thức đề xuất: P/E = `market_cap` / LNST công ty mẹ TTM; P/B = `market_cap` / `bsa78` (tên mã: "Owner's Equity", "Vốn chủ sở hữu").
- Đã xác nhận `market_cap` = `close` × `shares_outstanding` (FPT 19/10: 107.675.048.700.000 so với 107.675.048.700.800, chênh 800 đồng, tức làm tròn).
- Mức hiện tại (19/10, dùng TTM 4 quý gần nhất, chưa kiểm với nguồn ngoài): FPT P/E 10,8, P/B 2,63; HPG 7,5 và 1,23; VCB 11,3 và 1,89; ACB 7,5 và 1,18; BVH 15,8 và 1,96; SSI 12,4 và 1,46; KBC 14,0 và 0,88. Trung vị P/E toàn 48 mã: 10,8.
- **Điều kiện bắt buộc để tính P/E lịch sử đúng:** LNST TTM tại ngày t chỉ được dùng các quý có `income_statement_public_date` ≤ t (tránh nhìn trước). Dữ liệu ngày công bố có đủ 100%.
- Các ngân hàng và bảo hiểm có cấu trúc báo cáo khác (xem 3.5). Chỉ số P/E, P/B cho nhóm này chưa kiểm chứng.
- **Kết luận:** tính được cho phi ngân hàng, cần quy tắc PIT và kiểm chứng số liệu. Đưa về NHÓM 3.

#### 3.3 Giá điều chỉnh và corporate actions

- `adj_close_pit` được tính trong `finstar/ohlcv/pipeline/clean.py`: `exp(cumsum(log1p(return)))`, neo bằng 1 ở phiên đầu. `return` lưu trong DB có hai nguồn (`ret_method`): `close/ref` cho 80.347 dòng và `vendor_adj` cho 415 dòng.
- Với 80.446 trên 80.762 dòng (99,6%), `return` = `close/ref_price − 1`. Giá tham chiếu `ref_price` của sàn đã điều chỉnh cho các sự kiện quyền, nên chuỗi tích luỹ phản ánh được quyền mua. Ví dụ: ACB giảm 23% ngày 20/08/2020 do sự kiện quyền, và `close/ref` cũng chỉ ra khoảng −23%.
- Có 291 ngày (45 mã) có `ref_price` lệch trên 2% so với `close` phiên trước, trong đó 154 ngày trùng với một lần đổi số cổ phiếu.
- **Kết luận:** `adj_close_pit` xử lý được quyền và cổ phiếu thưởng qua giá tham chiếu. Chưa xác minh cổ tức tiền mặt có được điều chỉnh đúng hay không (không có bảng sự kiện cổ tức để đối chiếu). Nến 1 phút dùng cơ sở khác (mục 1.4). Đưa A3 và C5 về NHÓM 3.

#### 3.4 Doanh thu, LNST, dòng tiền: theo quý riêng hay lũy kế

- Kiểm định hình dạng: với NPAT (`isa20`), tỷ lệ cặp mã–năm có Q2 ≈ 2×Q1 (dấu hiệu lũy kế) là 4,9% trên 384 cặp; tỷ lệ tăng đơn điệu Q1≤Q2≤Q3≤Q4 là 13,5%. Với CFO (`cfa18`): 3,1% và 7,6%.
- Ví dụ FPT 2024: `isa20` = 2,16T, 2,29T, 2,48T, 2,50T (không tăng gấp đôi, không luỹ kế). `cfa18` = −0,66T, 3,73T, 3,24T, 5,40T (không đơn điệu).
- **Kết luận:** phần lớn dữ liệu là theo quý rời rạc. Kiểm định này là heuristic, không đảm bảo từng mã. Trước khi làm TTM hay YoY, cần xác nhận từng mã trong danh sách bất thường. Quy tắc: TTM = tổng 4 quý liền kề, không cộng luỹ kế.

#### 3.5 Công thức theo loại doanh nghiệp

Từ mã chỉ tiêu có khác 0 trong parquet, phát hiện 4 họ mã:

| Loại | Mẫu | Họ mã đang có | Ghi chú |
|---|---|---|---|
| Phi tài chính | FPT | isa 24 mã, bsa, cfa | Doanh thu `isa3` (hoặc `isa1`), LNST `isa20`/`isa22`, CFO `cfa18`, nợ vay `bsa56`+`bsa71` (theo code) |
| Ngân hàng | ACB | isb 17 mã (`isb38` = Tổng thu nhập hoạt động, `isb39` = chi phí QLDN, `isb27` = thu nhập lãi thuần, `isb40`, `isb41` = trích lập dự phòng), isa 7 mã | `isa20`/`isa22` vẫn có ở ngân hàng, 48/48 mã. Doanh thu dùng `isb38`, không phải thu nhập lãi |
| Chứng khoán | SSI, VCI, VND | iss 37–45 mã, isa 15–17 mã | Code pipeline (`05d`) coi chứng khoán dùng `isa*`. Mẫu cho thấy họ `iss*` mới là chủ yếu. **Chưa xác minh** |
| Bảo hiểm | BVH | isi 51 mã, isa 16 mã, không có `isa3` | Pipeline ghi đúng là không có doanh thu `isa3`; doanh thu bảo hiểm nằm ở họ `isi*`, chưa ánh xạ |

Các tên trường đã đối chiếu với từ điển chính thức trong `Data_Folder/Data_BCTC/docs_phases/BCTC_Process/10_Vietcap_Statements/raw/` (HPG và VCB):
- `bsa53` Total Assets; `bsa78` Owner's Equity; `bsa56` Short-term borrowings; `bsa71` Long-term borrowings.
- `isa3` Net sales (doanh thu thuần); `isa20` NPAT; `isa22` NPAT attributable to parent; `isa5` Gross Profit.
- `cfa18` Net cash from operating activities.
- `isb38` Total Operating Income; `isb27` Net Interest Income; `isb40` Pre-provision profit; `isb41` Provision for credit losses.

**Kết luận:** công thức đầy đủ được cho phi tài chính. Ngân hàng dùng `isb*`, cần công thức riêng cho doanh thu và nợ. Chứng khoán và bảo hiểm cần ánh xạ thêm trước khi dùng. Đưa D4 (ngân hàng/bảo hiểm), D5, D6, D7 về NHÓM 3 hoặc ghi rõ phạm vi.

### 4. Matrix 26 biểu đồ với 3 mức sẵn sàng

Ký hiệu: **DA** = DATA AVAILABLE (dữ liệu gốc có thật), **CR** = COMPUTATION READY (đủ dữ liệu để tính đúng chỉ số), **AR** = API READY (backend hiện có endpoint trả dữ liệu phù hợp cho FE). Giá trị: YES, PARTIAL, NO.

| # | Biểu đồ | DA | CR | AR | Nhóm | Ghi chú |
|---|---|---|---|---|---|---|
| A1 | Nến 1m / 5m / 15m / 1D / 1W | YES | YES | YES | 1 | Xem chung 1m và 1D trên cùng biểu đồ: PARTIAL (mục 1.4) → NHÓM 3 cho phần đó |
| A2 | Khối lượng, MA20, RVOL | YES | YES | PARTIAL | 1 | Khối lượng có trong bars; MA20 và RVOL tính FE |
| A3 | Hiệu suất 1W–1Y, YTD, drawdown, 52 tuần | YES | PARTIAL | NO | 3 | Cần `adj_close_pit` đã xác minh cổ tức; chưa có endpoint |
| A4 | Bảng giá 48 mã | YES | YES | PARTIAL | 1 | Có giá, KL, %, thời điểm (47 mã). Thiếu trần/sàn live, GTGD live, dư mua/bán live (NHÓM 4) |
| B1 | MA20, MA50, MA100, MA200, EMA12, EMA26 | YES | YES | YES | 1 | Chỉ MA20/MA50 đang vẽ; MA100/200 và EMA FE tính |
| B2 | RSI | YES | YES | PARTIAL | 2 | `features_explain` chỉ trả giá trị ngày cuối; cần endpoint chuỗi; công thức rsi14 chưa xác minh |
| B3 | MACD 12/26/9 | YES | YES | YES | 1 | FE tính từ close; đối chiếu với `macd_h` đã lưu |
| B4 | Bollinger | YES | YES | YES | 1 | FE tính từ close |
| B5 | ATR14 | YES | YES | YES | 1 | Có high, low, close trong bars |
| B6 | Đột biến KL trong phiên | YES | PARTIAL | NO | 2 | Cần baseline cùng mốc phút qua 123 phiên; chưa tính, chưa endpoint |
| C1 | Độ rộng 48 mã (tăng/giảm/đứng/trần/sàn) | YES | YES | YES | 1 | Overview đã có close, ref, trần, sàn từng mã. Tăng trần/giảm sàn chưa đếm |
| C2 | Thanh khoản 48 mã, MA20 | YES | YES | NO | 2 | Toàn sàn HNX/UPCoM/HOSE: NO → NHÓM 4 |
| C3 | Heatmap ngành | YES | YES | YES | 1 | Treemap đã có (đã triển khai) |
| C4 | Khối ngoại | YES | YES | PARTIAL | 1 (tuần) / 2 (ngày, lũy kế, top) | Biểu đồ tuần đã có; ngày và lũy kế cần endpoint |
| C5 | RS so với VN-Index | YES | PARTIAL | NO | 2 | `rs20` chưa xác minh định nghĩa; cần điều chỉnh (mục 3.3) và endpoint chuỗi VN-Index |
| C6 | Đóng góp điểm VN-Index | NO | NO | NO | 4 | Thiếu lịch sử rổ, free-float, hệ số chia |
| D1 | Doanh thu, LNST theo quý | YES | YES | NO | 2 | Parquet, chưa vào DB; ngân hàng/bảo hiểm cần ánh xạ (3.5) |
| D2 | Tăng trưởng YoY, QoQ | YES | YES | NO | 2 | Đủ 34 kỳ/mã, theo quý rời rạc (3.4) |
| D3 | LNST vs CFO | YES | YES | NO | 2 | CFO theo quý rời rạc, 48/48 mã |
| D4 | Nợ vay, đòn bẩy | YES | YES | NO | 2 (phi NH) / 3 (NH, BH) | Nợ vay `bsa56`+`bsa71` cho phi ngân hàng; ngân hàng chưa xác minh |
| D5 | ROE, ROA, EPS | YES | PARTIAL | NO | 3 | EPS cần số cổ phiếu điều chỉnh hồi tố (3.1) |
| D6 | P/E, P/B lịch sử | YES | PARTIAL | NO | 3 | Cần quy tắc PIT và kiểm chứng (3.2) |
| D7 | So sánh cùng ngành | YES | YES | NO | 2 | Dùng 10 nhóm `Stock_universe.json`, không dùng ICB |
| E1 | VN-Index (line / OHLC) | YES | YES (line) / NO (OHLC) | PARTIAL | 2 (line) / 4 (OHLC) | Overview chỉ có 60 điểm, cần endpoint lịch sử |
| E2 | USD/VND, DXY, Brent, S&P | YES | YES | NO | 2 | Overview chỉ có giá trị mới nhất |
| E3 | Lịch sự kiện vĩ mô | PARTIAL | PARTIAL | YES | 3 | Chỉ 2 loại; danh sách đã hiển thị, chưa chồng lên biểu đồ |

Kết quả nhóm: **NHÓM 1 = 10 dòng**, **NHÓM 2 = 11 dòng**, **NHÓM 3 = 4 dòng**, **NHÓM 4 = 1 dòng** (C6), cộng 26. Một số dòng có hai phần thuộc hai nhóm, ghi chú trong bảng.

**Mức DA/CR/AR tổng hợp (đếm từ bảng trên):** DA: YES 25, PARTIAL 1 (E3), NO 1 (C6). CR: YES 19, PARTIAL 6 (A3, B6, C5, D5, D6, E3), NO 1 (C6). AR: YES 8 (A1, B1, B3, B4, B5, C1, C3, E3), PARTIAL 5 (A2, A4, B2, C4, E1), NO 13.

### 5. Chi tiết theo nhóm

Mỗi dòng ghi: bảng/cột, đầu vào, công thức, khoảng thời gian, số mã, hạn chế.

#### NHÓM 1: có đủ dữ liệu và API, triển khai FE được ngay

| Biểu đồ | Bảng/cột | Đầu vào | Công thức | Khoảng thời gian | Số mã | Hạn chế |
|---|---|---|---|---|---|---|
| A1 nến 1D/1W | `fin_cap.finstar.ohlcv_daily`: open, high, low, close, volume | bars từ `/market/ohlcv` | 1W gộp theo tuần | 2020→19/10 | 48 (ITA dừng 09/2024) | Giá chưa điều chỉnh |
| A1 nến 1m/5m/15m | `finstar_app.market.intraday_bars` | bars từ `/market/ohlcv` | gộp theo khung phút | 23/04/2026→nay | 47 | Độ phủ 90–96%; 14:45 là nến ATC gộp |
| A2 khối lượng, MA20, RVOL | `ohlcv_daily.volume` | volume từ bars | MA20 = TB 20 phiên; RVOL = vol / MA20 | 2020→nay | 48 | Cần 20 phiên hợp lệ |
| A4 bảng giá phiên hiện tại | `intraday_bars` qua `last_quotes` | `/market/quotes` | % = giá / ref − 1 | phiên hiện tại | 47 | Thiếu trần, sàn, GTGD live |
| B1 MA20/50/100/200, EMA12/26 | `ohlcv_daily.close` | bars 1D (≤2000) | TB động | 2020→nay | 48 | MA200 cần warm-up 200 phiên |
| B3 MACD 12/26/9 | `ohlcv_daily.close` | bars 1D | EMA12 − EMA26; signal = EMA9 | 2020→nay | 48 | Đối chiếu với `features_explain.macd_h` cho 1 mã |
| B4 Bollinger | `ohlcv_daily.close` | bars 1D | SMA20 ± 2σ | 2020→nay | 48 | — |
| B5 ATR14 | `ohlcv_daily.high, low, close` | bars 1D | TR trung bình 14 phiên | 2020→nay | 48 | Phiên không giao dịch bỏ qua |
| C1 độ rộng 48 mã | `ohlcv_daily.close, ref_price, ceiling_price, floor_price` | `/market/overview` | đếm tăng, giảm, đứng, tăng trần (`close ≥ trần`), giảm sàn (`close ≤ sàn`) | phiên hiện tại | 48 | Chỉ 48 mã, không phải toàn sàn |
| C3 heatmap ngành | `market_cap, close, ref_price, matched_value`; `Stock_universe.json` | `/market/overview` | treemap | phiên hiện tại | 48 | Đã triển khai |
| C4 khối ngoại theo tuần | `ohlcv_daily.foreign_buy_val, foreign_sell_val` | `/market/foreign-flow` | ròng tuần = Σ mua − Σ bán | 16 tuần gần nhất | 48 | Đã triển khai; 2020 có nhiều phiên bằng 0 |

Hệ quả cho NHÓM 1: các biểu đồ 1D, 1W, 1m, 5m, 15m có thể làm riêng từng khung. Không đưa 1m và 1D vào cùng biểu đồ cho đến khi thống nhất cơ sở giá (mục 1.4).

#### NHÓM 2: đủ dữ liệu, cần tính toán hoặc bổ sung backend/ETL

| Biểu đồ | Bảng/cột | Đầu vào | Công thức | Khoảng thời gian | Số mã | Hạn chế |
|---|---|---|---|---|---|---|
| B2 RSI14 (chuỗi) | `fin_cap.finstar.features_explain.rsi14` | cần endpoint chuỗi | công thức rsi14 chưa xác minh | 2020→nay | 48 | NULL 0,8%; `/market/stocks` chỉ trả ngày cuối |
| B6 đột biến KL trong phiên | `finstar_app.market.intraday_bars.volume` | cần endpoint + baseline | KL phút hiện tại / TB cùng phút 20 phiên | 123 phiên | 47 | Chưa tính, cần thiết kế baseline |
| C2 thanh khoản 48 mã | `ohlcv_daily.matched_value` | cần endpoint tổng | tổng GTGD, MA20 của tổng | 2020→nay | 48 | Không có HNX, UPCoM, toàn HOSE |
| C4 ngày, lũy kế, top | `ohlcv_daily.foreign_*` | cần endpoint ngày | ròng ngày, lũy kế 5/20, top 10 | 2020→nay | 48 | 2020 có nhiều phiên bằng 0 |
| C5 RS vs VN-Index | `ohlcv_daily.close` (hoặc `adj_close_pit` sau xác minh), `macro_series.vnindex` | cần endpoint VN-Index chuỗi | RS = (1+r_mã)/(1+r_VNI), cửa sổ 1/3/6 tháng | 2018→nay (VN-Index) | 48 | Phụ thuộc mục 3.3; `rs20` chưa rõ |
| D1 doanh thu, LNST theo quý | parquet: `isa3`, `isa20`, `isa22`, ngày công bố | cần ETL vào DB và endpoint | YoY = (kỳ − cùng kỳ) / cùng kỳ | 2018→2026 | 48 (BVH không có `isa3`) | Ngân hàng dùng `isb38`; bảo hiểm cần `isi*` |
| D2 tăng trưởng YoY, QoQ | như D1 | như D1 | như D1 | như D1 | 48 | Theo quý rời rạc (3.4) |
| D3 LNST vs CFO | parquet: `isa20`, `cfa18` | như D1 | trực tiếp theo quý | như D1 | 48 | CFO theo quý rời rạc |
| D4 nợ vay, đòn bẩy (phi NH) | parquet: `bsa56`, `bsa71`, `bsa53`, `bsa78` | như D1 | (vay ngắn + dài) / vốn chủ; nợ phải trả / tổng tài sản | như D1 | 36 phi NH | Ngân hàng, bảo hiểm → NHÓM 3 |
| D7 so sánh cùng ngành | `Stock_universe.json` (10 nhóm), parquet, `ohlcv_daily.market_cap` | như D1 | bảng nhóm: vốn hoá, P/E, ROE, ... | kỳ mới nhất | 48 | Dùng 10 nhóm; ICB thiếu 26/48 |
| E1 VN-Index (line) | `macro_series.vnindex.value` | cần endpoint lịch sử | line theo ngày | 2018-12-03→nay | chỉ số | Overview chỉ có 60 điểm |
| E2 USD/VND, DXY, Brent, S&P | `macro_series.value`; `macro_indicators.us10y` | cần endpoint chuỗi | line theo ngày | theo chuỗi | vĩ mô | S&P dừng 16/10; us10y dừng 23/09 |

#### NHÓM 3: chưa đầy đủ hoặc cần xác minh trước khi dùng

| Biểu đồ | Bảng/cột | Điều kiện cần xác minh | Phạm vi tạm thời được phép |
|---|---|---|---|
| A3 hiệu suất, drawdown, 52 tuần | `ohlcv_daily.adj_close_pit` | cổ tức tiền mặt có được điều chỉnh hay chưa; so với lịch sự kiện | Hiệu suất từ giá thô, ghi rõ không điều chỉnh cổ tức |
| A1 nến 1m + 1D chung một biểu đồ | `intraday_bars` và `ohlcv_daily` | thống nhất cơ sở điều chỉnh (mục 1.4) | Không gộp chung cho đến khi thống nhất |
| C5 RS vs VN-Index (phần `rs20`) | `features_daily.rs20` | định nghĩa rs20 | Tự tính RS, không dùng rs20 |
| D4 nợ vay ngân hàng, bảo hiểm | `bsa56`, `bsa71` cho NH và BH | kiểm tra các trường nợ cho NH và BH | Chỉ phi ngân hàng |
| D5 EPS (lịch sử) | `shares_outstanding`, `isa22` | điều chỉnh số cổ phiếu hồi tố | EPS hiện tại, ghi rõ không điều chỉnh lịch sử |
| D6 P/E, P/B lịch sử | `market_cap`, `isa22` TTM, `bsa78`, ngày công bố | quy tắc PIT, kiểm chứng số liệu, ngân hàng/bảo hiểm | P/E, P/B phi NH, PIT bắt buộc |
| E3 lịch sự kiện | `macro_events`, `sbv_policy_rate_events` | các loại sự kiện khác | Chỉ xăng và lãi suất SBV |

#### NHÓM 4: thiếu dữ liệu bắt buộc, chưa triển khai được

| Biểu đồ | Thiếu gì | Có bổ sung được từ DB hiện tại không |
|---|---|---|
| C6 đóng góp VN-Index | lịch sử rổ, free-float, hệ số chia, quy tắc chỉ số | Không |
| C2 (toàn sàn) | dữ liệu HNX, UPCoM, toàn HOSE | Không |
| E1 VN-Index OHLC | open, high, low, volume của chỉ số | Không |
| A4 phần live | trần, sàn, GTGD trong phiên, dư mua/bán trong phiên | Không. Worker chỉ lưu OHLC và KL mỗi phút |

### 6. Dữ liệu có nhưng web chưa dùng

- `features_daily`: obi5, szr5, ma20gap, ma20_50, dist_hi252, dist_lo252, bbw, volratio, beta60, rs20, fnet5, fown, fown_chg20, m_orderbook, m_foreign, m_hilo, m_mom. Không endpoint nào đọc bảng này.
- `macro_daily`: fx_ret5/20, usd_ret, brent_ret, spx_ret1/5, vni_ret5/20, vni_vol20, vni_dd252. Không đọc.
- `public.macro_indicators.us10y`, `dxy`, `brent_oil`, `usdvnd`. Không đọc.
- `finstar_gt.sbv_policy_rate_events` (17). Không đọc.
- `ohlcv_daily.buy_order_count`, `buy_order_vol`, `sell_order_*`: web chỉ hiện KL đặt mua/bán ở chi tiết mã.
- `ohlcv_daily.adj_close_pit`: không endpoint nào trả.
- `public.stocks.is_vn30`, `is_vnsi`: không hiển thị.
- Parquet BCTC theo quý (48 mã, 2018→2026): không vào DB, không endpoint.

### 7. Thứ tự xây biểu đồ khuyến nghị

**Đã triển khai trên web, không xây lại:**
- Nến 1D, 1W, 1m, 5m, 15m có khối lượng, MA20, MA50 và đường trần/tham chiếu/sàn (`CandleChart.tsx`).
- Treemap ngành (`Treemap.tsx`), dải giá chạy và KPI độ rộng (`TickerTape.tsx`, `Kpi.tsx`).
- Dòng tiền khối ngoại theo tuần và sự kiện vĩ mô (`FlowAndEvents.tsx`).
- Bảng 48 mã có sắp xếp, và các tab chi tiết mã (tổng quan, kỹ thuật (số), tài chính năm, tin, ESG).
- Trang Dự báo (`PredictionsPage.tsx`).

**Chưa có, đủ dữ liệu, xây được ngay bằng FE (không đổi backend):**
1. **Bollinger và MA100/MA200 chồng lên nến** (B1, B4): mở rộng `CandleChart`, tính từ bars 1D đã có.
2. **MACD với histogram ở dưới** (B3): tính từ close; đối chiếu với `macd_h` của một mã trước khi công bố.
3. **ATR14** (B5): tính từ high, low, close.
4. **Khối lượng MA20 và RVOL** (A2): tính từ volume đã có trong bars.
5. **Đếm tăng trần và giảm sàn trong độ rộng** (C1): đã có ceiling và floor trong overview.

**Chưa có, cần backend nhỏ trước:**
6. **RSI14 theo chuỗi** (B2): một endpoint trả `features_explain` theo khoảng ngày. Trước đó cần xác minh công thức rsi14.
7. **Khối ngoại theo ngày và lũy kế 5/20 phiên** (C4 mở rộng): một endpoint chuỗi ngày.

**Cần ETL trước:**
8. **Doanh thu, LNST theo quý và tăng trưởng YoY** (D1, D2): đưa parquet vào DB và thêm endpoint. Chỉ làm sau khi thống nhất ánh xạ ngân hàng và bảo hiểm.

Không đề xuất: P/E, P/B lịch sử (NHÓM 3), hiệu suất và drawdown (NHÓM 3), C6 và toàn sàn (NHÓM 4).

### 8. Việc cần phê duyệt trước khi làm tiếp

1. **Khôi phục quyền `fin_read` trên schema `finstar`** (GRANT ở mục 0). Đây là thay đổi DB, và web đang lỗi cho đến khi có.
2. **Sửa pipeline `pg_import.py`** để GRANT lại sau khi đổi tên schema. Đây là thay đổi pipeline.
3. **Chọn cơ sở giá thống nhất** giữa nến 1 phút và bảng ngày (mục 1.4): (a) giữ giá thô và thêm cột điều chỉnh riêng, hoặc (b) điều chỉnh nến 1 phút theo hệ số đổi số cổ phiếu. Tôi không tự chọn vì ảnh hưởng đến mọi biểu đồ.
4. Quyết định về ngân hàng và bảo hiểm (NHÓM 3) nếu muốn đưa P/E, P/B và nợ vay vào trước.

### 9. Phương pháp và giới hạn

- Truy vấn read-only: `fin_read` (fin_cap) và `finstar_app` trong transaction read-only, `statement_timeout` 60 giây. Không dùng role superuser để đọc số liệu.
- Đối chiếu nến 1 phút với bảng ngày dùng `Data_Folder/Data_OHLC/ohlcv_daily.csv` (xuất 20/10 18:20). Chưa đối chiếu CSV trực tiếp với DB vì quyền `finstar` đang lỗi; cần kiểm lại sau khi GRANT.
- Không gọi API bên ngoài, không tạo dữ liệu giả, không đổi database, pipeline hay API, không train model.
- Công thức P/E, P/B và kết quả kiểm định hình dạng là kiểm tra nội bộ. Chưa đối chiếu với nguồn ngoài.
- Chưa xác minh: lịch cổ tức tiền mặt, cổ phiếu quỹ, công thức rsi14, rs20, lệnh ATO, nguồn gốc mốc 11:30 và 14:30, các mã trong họ `iss*` và `isi*`.
