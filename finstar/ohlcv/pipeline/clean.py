"""Làm sạch: đánh dấu thiếu (no_trade), lỗi sổ lệnh, mặt nạ khối ngoại, giá điều chỉnh point-in-time."""
import numpy as np
import pandas as pd

PRICE_COLS = ["open", "high", "low", "close", "adj_open", "adj_high", "adj_low", "adj_close", "ref_price",
              "ceiling_price", "floor_price", "return", "log_return", "thaydoi", "avg_price", "market_cap",
              "adj_factor"]
VOLUME_COLS = ["volume", "matched_value", "deal_volume", "deal_value"]
ORDER_COLS = ["buy_order_vol", "sell_order_vol", "buy_order_count", "sell_order_count"]
FOREIGN_COLS = ["foreign_buy_vol", "foreign_sell_vol", "foreign_buy_val", "foreign_sell_val", "foreign_net_vol",
                "foreign_net_val", "foreign_buy_vol_matched", "foreign_sell_vol_matched", "foreign_buy_vol_deal",
                "foreign_sell_vol_deal", "foreign_owned_shares", "foreign_owned_pct", "foreign_current_room",
                "foreign_total_room", "foreign_room_limit_pct"]
# Cột suy ra (order_vol - volume), không phải dư mua/bán cuối phiên -> loại khỏi bản sạch
DROP_COLS = ["buy_unmatched_vol", "sell_unmatched_vol"]


def clean(raw, cfg, market=None):
    """raw: kết quả io.read_input. Trả về (clean_df, mask_stats).
    market: None = r_mkt là TB đều các mã (mặc định); Series date -> r_mkt (vd ln(1 + ret VN-Index), xem market.py)."""
    df = raw.copy()
    no_trade = df["flag_no_trade"].astype(int) == 1

    # Giá điều chỉnh point-in-time: neo bằng 1 ở phiên ĐẦU mỗi mã, chỉ dùng return quá khứ.
    # Tỷ lệ A_t/A_s trùng adj_close của file (sai số ~1e-14) nhưng không phụ thuộc phiên cuối.
    lr = np.log1p(df["return"].fillna(0.0))
    df["adj_close_pit"] = np.exp(lr.groupby(df["stock_id"], sort=False).cumsum())

    # 1. no_trade = thiếu: xóa giá/khối lượng/lệnh/ngoại, không forward-fill
    cols = [c for c in PRICE_COLS + VOLUME_COLS + ORDER_COLS + FOREIGN_COLS + ["adj_close_pit"] if c in df.columns]
    df.loc[no_trade, cols] = np.nan

    # 2. Sổ lệnh lỗi
    B, S = df["buy_order_vol"], df["sell_order_vol"]
    Bc, Sc = df["buy_order_count"], df["sell_order_count"]
    V = df["volume"]
    bad_dates = pd.to_datetime(cfg["clean"]["order_bad_dates"])
    r_nonpos = (B <= 0) | (S <= 0) | (Bc <= 0) | (Sc <= 0) | B.isna() | S.isna() | Bc.isna() | Sc.isna()
    r_lt_vol = (B < V) | (S < V)
    r_date = df["date"].isin(bad_dates)
    order_bad = ~no_trade & (r_nonpos | r_lt_vol | r_date)
    df["flag_order_bad"] = order_bad.astype("int8")
    df.loc[order_bad, ORDER_COLS] = np.nan

    # 4. Mặt nạ khối ngoại: 0 mua và 0 bán mà không được 2 nguồn xác nhận
    zero = (df["foreign_buy_vol"] == 0) & (df["foreign_sell_vol"] == 0)
    df["m_foreign"] = (~no_trade & zero & (df["foreign_zero_confirmed"] != 1)).astype("int8")

    # 3. Biên độ theo từng dòng (không dùng exchange_current)
    df["band_row"] = df["ceiling_price"] / df["ref_price"] - 1

    df = df.drop(columns=[c for c in DROP_COLS if c in df.columns])

    # Lợi suất log và chỉ số thị trường tạm (trung bình đều các mã có giao dịch thật)
    df["r"] = np.log1p(df["return"])
    df["r_mkt"] = df.groupby("date")["r"].transform("mean")
    if market is not None:
        df["r_mkt"] = df["date"].map(market).astype("float64")
        miss = df.loc[df["r_mkt"].isna(), "date"].unique()
        if len(miss):
            raise ValueError(f"r_mkt thị trường thiếu {len(miss)} phiên, ví dụ {pd.Timestamp(miss[0]).date()}")

    stats = {
        "no_trade_rows": int(no_trade.sum()),
        "no_trade_by_stock": df.loc[no_trade, "stock_id"].value_counts().sort_index().to_dict(),
        "order_bad_rows": int(order_bad.sum()),
        "order_bad_reason_nonpositive_or_missing": int((~no_trade & r_nonpos).sum()),
        "order_bad_reason_order_vol_lt_volume": int((~no_trade & r_lt_vol).sum()),
        "order_bad_reason_bad_date": int((~no_trade & r_date).sum()),
        "m_foreign_rows": int(df["m_foreign"].sum()),
    }
    return df, stats
