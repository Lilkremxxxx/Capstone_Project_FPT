# CafeF DataHistory endpoints — probe findings (2026-10-26)

Unofficial AJAX, no auth. Base:

```
https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/<NAME>.ashx?Symbol=<TICKER>&StartDate=<MM/dd/yyyy>&EndDate=<MM/dd/yyyy>&PageIndex=<1..>&PageSize=<N>
```

Sent with a desktop browser `User-Agent` and `Referer: https://cafef.vn/`. All four answered HTTP 200 JSON, no captcha,
at ~1 request/s per worker (4 workers in parallel, ~3 req/s total) for the whole crawl.

## Request rules learned by probing

| Rule | Evidence |
|---|---|
| Request dates are `MM/dd/yyyy`; response dates are `dd/MM/yyyy`. | FPT 10/01–10/10/2026 → rows 07/10…09/10/2026. |
| **Window is silently clipped to ~1 year ending at EndDate.** | 01/01/2020–12/31/2021 → TotalCount 250, rows only 19/11–30/12/2021; 2020-01-01–2026-10-26 → 245 rows, all in 2026. → crawl in calendar-year chunks. |
| **PageSize is capped at 30** for PriceHistory, ThongKeDL, GDKhoiNgoai (100/1000/5000 all return 30). GDTuDoanh accepts larger (300 → 249). | → page with PageIndex until `sum(rows) >= TotalCount`; one year ≈ 9 pages. |
| `TotalCount` = number of rows for the window (incl. duplicate rows). | GDKhoiNgoai FPT 2020: TotalCount 378, only 41 distinct dates. |
| Rows come newest first. Empty window → `TotalCount: 0`, empty list, still `Success: true`. | |
| Envelope: `{"Data": {...}, "Message": null, "Success": true}`. Each also returns a market `TradingReport` (VNINDEX totals, ignored). | |

## 1. `GDTuDoanh.ashx` — proprietary trading (tự doanh)

Rows at `Data.Data.ListDataTudoanh[]`:

| Field | Meaning | Unit | → column |
|---|---|---|---|
| `Symbol` | ticker | | `ticker` |
| `Date` | trading date `dd/MM/yyyy` | | `date` |
| `KLcpMua` | prop. buy volume | shares | `prop_buy_volume_shares` |
| `KlcpBan` | prop. sell volume | shares | `prop_sell_volume_shares` |
| `GtMua` | prop. buy value | VND | `prop_buy_value_vnd` |
| `GtBan` | prop. sell value | VND | `prop_sell_value_vnd` |

Check: FPT 09/10/2026 54,697,960,000 / 934,500 = 58,532 VND/share ≈ close 57,900 → VND, shares.
No net field in the payload; `prop_net_*` = buy − sell is computed. HOSE only publishes per-ticker
proprietary data from 17/05/2022; CafeF has nothing before ~Nov 2022 (FPT first row 01/11/2022).

## 2. `PriceHistory.ashx` — prices, matched and put-through trading

Rows at `Data.Data[]`:

| Field | Meaning | Unit | → column |
|---|---|---|---|
| `Ngay` | trading date | | `date` |
| `GiaDongCua` | close, **unadjusted** | thousand VND | `close_vnd` (×1000) |
| `GiaDieuChinh` | close, adjusted for corporate actions | thousand VND | `adj_close_vnd` (×1000) |
| `GiaMoCua`, `GiaCaoNhat`, `GiaThapNhat` | open / high / low (unadjusted) | thousand VND | `open_vnd`, `high_vnd`, `low_vnd` |
| `ThayDoi` | `"-1,80 (-3,02%)"` change vs reference, decimal comma | thousand VND, % | `change_vnd`, `change_pct` |
| `KhoiLuongKhopLenh` | matched (order-book) volume | shares | `matched_volume_shares` |
| `GiaTriKhopLenh` | matched value | **billion VND**, 2 decimals | `matched_value_vnd` (×1e9) |
| `KLThoaThuan` | put-through volume | shares | `pt_volume_shares` |
| `GtThoaThuan` | put-through value | **billion VND**, 2 decimals | `pt_value_vnd` (×1e9) |

Check: FPT 09/10/2026 632.45e9 / 10,851,700 = 58,282 VND ≈ close 57.9k. Mar 2020: `GiaDongCua` 40.4 vs
`GiaDieuChinh` 13.09 proves the first is unadjusted. Values in billions → precision is only 10 million VND.

## 3. `ThongKeDL.ashx` — daily order statistics

Rows at `Data.Data[]`:

| Field | Meaning | Unit | → column |
|---|---|---|---|
| `Date` | trading date | | `date` |
| `ThayDoi` | `"57,90 (-3,02%)"` — **here the first number is the close price**, not the change | thousand VND, % | `close_vnd`, `change_pct` |
| `SoLenhMua` | number of buy orders | count | `buy_order_count` |
| `KLDatMua` | buy order volume (placed, not matched) | shares | `buy_order_volume_shares` |
| `KLTB1LenhMua` | average size of one buy order | shares | `avg_buy_order_size_shares` |
| `SoLenhDatBan` | number of sell orders | count | `sell_order_count` |
| `KLDatBan` | sell order volume | shares | `sell_order_volume_shares` |
| `KLTB1LenhBan` | average size of one sell order | shares | `avg_sell_order_size_shares` |
| `ChenhLechKL` | `"1.143.176"` string, dot = thousands; = buy − sell order volume | shares | `order_volume_imbalance_shares` |

Some days the stock traded but all order fields are 0 → stored as NaN (missing), see README.

## 4. `GDKhoiNgoai.ashx` — foreign trading and room

Rows at `Data.Data[]`:

| Field | Meaning | Unit | → column |
|---|---|---|---|
| `Ngay` | trading date | | `date` |
| `ThayDoi` | `"57,90 (-3,02%)"` close + % change | thousand VND, % | `close_vnd`, `change_pct` |
| `KLMua` / `KLBan` | foreign buy / sell volume (matched + put-through) | shares | `foreign_buy_volume_shares`, `foreign_sell_volume_shares` |
| `GtMua` / `GtBan` | foreign buy / sell value | VND | `foreign_buy_value_vnd`, `foreign_sell_value_vnd` |
| `KLGDRong` | net volume = buy − sell | shares | `foreign_net_volume_shares` |
| `GTDGRong` | net value | VND | `foreign_net_value_vnd` |
| `RoomConLai` | remaining foreign room | shares | `foreign_room_remaining_shares` |
| `DangSoHuu` | current foreign ownership | % of shares | `foreign_ownership_pct` |

Data quality: 2020–2021 has **duplicate rows per date** (up to 16 copies); typically one copy has volume ÷10
(old 10-share lot unit) with the same value, so implied price is 10× too high. `build_tables.py` keeps the
row with the largest buy+sell volume. 2020 is mostly empty (FPT: 41 distinct dates Apr–Sep), some months in 2021
are empty (Jun 2021). From 2022 the data is one clean row per day.
