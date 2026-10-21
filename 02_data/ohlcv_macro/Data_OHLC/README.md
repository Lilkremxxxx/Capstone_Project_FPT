# FinSTAR — bộ dữ liệu xuất

Xuất lúc 2026-10-20 18:20 (giờ VN). Phiên OHLCV cuối: 2026-10-20.
Chi tiết kiểm tra và checksum: MANIFEST.json. Nạp Postgres: schema_postgres.sql rồi load_postgres.sql.

| Bảng | Dòng | Cột |
|---|---:|---:|
| ohlcv_daily | 81,360 | 45 |
| dim_stock | 48 | 6 |
| features_daily | 81,360 | 27 |
| features_explain | 81,360 | 14 |
| labels | 76,189 | 9 |
| annual_summary | 336 | 13 |
| macro_daily | 1,695 | 47 |
| macro_events | 369 | 9 |
| macro_series | 22,831 | 11 |
