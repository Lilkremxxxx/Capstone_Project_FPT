# FinSTAR: kiểm tra dữ liệu hiện có cho biểu đồ (A1–E3)

Phiên bản 3, ngày kiểm tra 2026-10-21. Bản v2 (20/10) được giữ tại `UI_UX/docs/FINSTAR_EXISTING_DATA_CHART_AUDIT_v2_2026-10-20.md`. Bản này cập nhật trạng thái hiện tại, bổ sung các nguồn v2 chưa nêu, và đổi cách phân loại theo yêu cầu.

## 0. Tình trạng vận hành (cần duyệt trước)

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

## Phần A — Data Inventory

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

## Phần B — Chart Feasibility Matrix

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

## Phần C — Chi tiết các trường thiếu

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

## Phần D — Những biểu đồ có thể làm ngay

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

## Phần E — Những biểu đồ còn thiếu dữ liệu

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

## Phần F — Đề xuất thứ tự phát triển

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

## Phần G — Trả lời 10 câu hỏi kết luận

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

## Phần H — Việc cần duyệt trước khi làm tiếp

1. **Cấp quyền `fin_read` trên schema `finstar`** (lệnh GRANT ở mục 0). Đây là thay đổi DB và đang chặn web.
2. **Sửa `finstar/pg_import.py`** để chạy lại GRANT sau khi đổi tên schema.
3. **Chọn cơ sở giá thống nhất** giữa nến 1 phút và bảng ngày: (a) giữ giá thô và thêm cột điều chỉnh riêng, hoặc (b) điều chỉnh nến 1 phút theo hệ số đổi số cổ phiếu. Chưa tự chọn vì ảnh hưởng mọi biểu đồ.
4. **Chọn chuỗi chuẩn cho USD/VND, Brent, S&P 500** trong `macro_series` (có nhiều chuỗi trùng).
5. **Quyết định về ngân hàng và bảo hiểm** (D4, D6) nếu muốn đưa P/E, P/B và nợ vay vào trước.
6. **Đưa Parquet BCTC vào DB** hoặc chấp nhận đọc từ file, nếu muốn làm D1–D7.

## Phần I — Phương pháp và giới hạn

- Vai trò chỉ đọc: `fin_read` trên `fin_cap`, `finstar_app` trên `finstar_app`. Truy vấn trong transaction `default_transaction_read_only=on`, `statement_timeout` 60 giây.
- Không dùng vai trò `cloud` (superuser) để đọc số liệu.
- Số liệu `finstar.*` lấy từ export `Data_Folder/Data_OHLC/finstar.sqlite` (20/10 18:20), mở bằng `sqlite3 -readonly`. Không phải truy vấn live.
- Parquet BCTC đọc bằng `pyarrow` ở chế độ chỉ đọc.
- Các số liệu của v2 không kiểm lại hôm nay được ghi rõ là lấy từ v2 (ví dụ: độ phủ 1 phút theo tháng, 2.186 cặp lệch giá 1 phút và ngày, 547 lần đổi số cổ phiếu).
- Không gọi API bên ngoài, không tạo dữ liệu giả, không đổi database, pipeline, API hay schema, không train model, không viết code UI.
- Công thức P/E, P/B và kết quả kiểm định hình dạng BCTC là kiểm tra nội bộ, chưa đối chiếu với nguồn ngoài.
- Chưa xác minh: lịch cổ tức tiền mặt, cổ phiếu quỹ, công thức rsi14, lệnh ATO, nguồn gốc mốc 11:30 và 14:30, ánh xạ `iss*` và `isi*`.
