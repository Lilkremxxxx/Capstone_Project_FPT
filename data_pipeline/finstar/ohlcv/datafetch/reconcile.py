"""Hợp nhất Vietcap + SSI -> data/ohlcv_vn_2020_now_final.csv

 - Lưới đầy đủ: mỗi mã 1 dòng cho mọi phiên của thị trường từ phiên đầu có dữ liệu. Phiên không giao dịch
   (chuyển sàn, ngừng GD, hủy niêm yết) -> flag_no_trade=1, giá = close gần nhất, volume = 0, return = 0.
 - OHLC: 2 nguồn khớp -> giữ; lệch -> nguồn hợp lệ (low ≤ open/close ≤ high); cả 2 hợp lệ -> nguồn có close
   bằng ref phiên sau, hoặc nguồn có volume lớn hơn rõ rệt (nguồn kia thiếu ATC). Giá khớp -> giữ volume
   Vietcap (gồm lô lẻ).
 - Tham chiếu/trần/sàn: chọn nguồn có trần/sàn > 0, bao high/low và ref = trung điểm; trần/sàn hợp lệ nhưng ref
   lệch (chưa trừ cổ tức tiền) -> ref = trung điểm; cả 2 hỏng -> tính lại từ ref theo biên độ và bước giá.
 - Khối ngoại: so phần khớp lệnh hoặc tổng; tổng lấy Vietcap (khớp + thỏa thuận); Vietcap = 0, SSI > 0 -> SSI.
 - Lợi suất: biên độ thường HOSE/HNX -> close/ref − 1; UPCoM và ngày chuyển sàn -> lợi suất điều chỉnh
   close-to-close của nhà cung cấp. Giá điều chỉnh tự dựng lùi từ phiên cuối.
"""
import glob
import os

import numpy as np
import pandas as pd

from pipeline import io as pio

from . import common

OHLCV = ["open", "high", "low", "close", "volume", "matched_value"]
BAND = ["ref_price", "ceiling_price", "floor_price"]
FOREIGN = ["foreign_buy_vol", "foreign_sell_vol", "foreign_buy_val", "foreign_sell_val"]
OTHER = ["avg_price", "deal_volume", "deal_value", "buy_order_count", "buy_order_vol",
         "sell_order_count", "sell_order_vol", "foreign_current_room"]
SSI_MAP = {
    "tradingDate": "Ngay", "symbol": "stock_id",
    "openRaw": "open", "highRaw": "high", "lowRaw": "low", "closeRaw": "close",
    "totalMatchVol": "volume", "totalMatchVal": "matched_value",
    "refPrice": "ref_price", "ceilingPrice": "ceiling_price", "floorPrice": "floor_price",
    "foreignBuyVolTotal": "foreign_buy_vol", "foreignSellVolTotal": "foreign_sell_vol",
    "foreignBuyValTotal": "foreign_buy_val", "foreignSellValTotal": "foreign_sell_val",
    "avgPrice": "avg_price", "totalDealVol": "deal_volume", "totalDealVal": "deal_value",
    "totalBuyTrade": "buy_order_count", "totalBuyTradeVol": "buy_order_vol",
    "totalSellTrade": "sell_order_count", "totalSellTradeVol": "sell_order_vol",
    "foreignCurrentRoom": "foreign_current_room",
    "foreignBuyVolMatched": "foreign_buy_vol_matched_ssi",
}
VC_ONLY = ["foreign_net_vol", "foreign_net_val", "foreign_buy_vol_matched", "foreign_sell_vol_matched",
           "foreign_buy_vol_deal", "foreign_sell_vol_deal", "foreign_total_room", "foreign_owned_shares",
           "foreign_owned_pct", "foreign_room_limit_pct", "buy_unmatched_vol", "sell_unmatched_vol",
           "shares_outstanding"]
FFILL = ["shares_outstanding", "foreign_total_room", "foreign_room_limit_pct"]
MAIN = ["Ngay", "stock_id", "open", "high", "low", "close", "adj_open", "adj_high", "adj_low", "adj_close",
        "volume", "return", "log_return", "thaydoi", "ref_price", "ceiling_price", "floor_price",
        "foreign_buy_vol", "foreign_sell_vol", "matched_value"]
EXTRA = ["avg_price", "deal_volume", "deal_value", "foreign_buy_val", "foreign_sell_val"] + VC_ONLY + \
        ["foreign_current_room", "buy_order_count", "buy_order_vol", "sell_order_count", "sell_order_vol",
         "market_cap", "adj_factor", "exchange_current", "board_inferred", "band_pct"]
AUDIT = ["ret_method", "src_ohlcv", "src_band", "src_foreign", "ref_price_src", "flag_no_trade",
         "flag_row_inserted", "flag_px_disagree", "flag_ref_fixed", "flag_band_computed",
         "flag_foreign_disagree", "foreign_zero_confirmed"]


def load(cfg, tickers):
    vc = pd.read_csv(pio.path(cfg, "vietcap_csv"), sep=";", encoding="utf-8-sig", parse_dates=["Ngay"])
    vc = vc.rename(columns={"return": "r_vendor"})
    vc = vc[["Ngay", "stock_id"] + OHLCV + BAND + FOREIGN + OTHER + VC_ONLY + ["exchange", "r_vendor"]]
    frames = [s for p in glob.glob(os.path.join(pio.path(cfg, "raw_ssi"), "*.csv"))
              if len(s := pd.read_csv(p))]
    ssi = pd.concat(frames, ignore_index=True)
    ssi = ssi[list(SSI_MAP) + ["closePriceAdjusted"]].rename(columns=SSI_MAP)
    ssi["Ngay"] = pd.to_datetime(ssi["Ngay"], format="%d/%m/%Y")
    ssi = ssi[ssi["stock_id"].isin(tickers)].sort_values(["stock_id", "Ngay"])
    ssi["r_vendor"] = ssi.groupby("stock_id")["closePriceAdjusted"].pct_change()
    return vc, ssi.drop(columns="closePriceAdjusted")


def tick(p, band, rc):
    t = rc["tick"]
    p = np.asarray(p, dtype=float)
    steps = t["hose_steps"]
    hose = np.select([p < bound for bound, _ in steps], [step for _, step in steps], np.nan)
    return np.where(band == t["hose_band"], hose, t["other_step"])


def band_from_ref(ref, band, rc):
    up, lo = ref * (1 + band), ref * (1 - band)
    t1, t2 = tick(up, band, rc), tick(lo, band, rc)
    eps = rc["tick"]["round_eps"]  # chống sai số số thực khi giá rơi đúng bước giá
    return np.floor(up / t1 + eps) * t1, np.ceil(lo / t2 - eps) * t2


def infer_band(c, f, ref, rc):
    b = (c - f) / (2 * ref)
    bands = rc["bands"]
    choices = []
    for _, v in bands:
        if v is None:
            choices.append(np.nan)
        else:
            choices.append(v)
    return np.select([b < thr for thr, _ in bands], choices, np.nan)


def pick(m, cols, use_ssi, src_name, mask_both):
    """Cột cuối: SSI ở use_ssi, còn lại Vietcap; nguồn được chọn NaN -> lấy nguồn kia."""
    for c in cols:
        v, s = m[f"{c}_vc"], m[f"{c}_ssi"]
        m[c] = np.where(use_ssi, s, v)
        m[c] = m[c].where(m[c].notna(), np.where(use_ssi, v, s))
    m[src_name] = np.select([~m["_in_vc"], ~m["_in_ssi"], use_ssi, mask_both], ["ssi", "vc", "ssi", "both"], "vc")


def stale_tickers(m, cal, max_lag):
    """Mã có phiên gần nhất cách phiên mới nhất của lưới nhiều hơn max_lag phiên -> {mã: số phiên thiếu}."""
    last_seen = m[m["_in_vc"] | m["_in_ssi"]].groupby("stock_id")["Ngay"].max()
    lag = last_seen.map(lambda d: int((cal > d).sum()))
    return lag[lag > max_lag]


def run(cfg, tickers):
    rc = cfg["reconcile"]
    log = []
    vc, ssi = load(cfg, tickers)
    m = vc.merge(ssi, on=["Ngay", "stock_id"], how="outer", suffixes=("_vc", "_ssi"), indicator=True)
    m = m.sort_values(["stock_id", "Ngay"]).reset_index(drop=True)
    m["_in_vc"] = m["_merge"] != "right_only"
    m["_in_ssi"] = m["_merge"] != "left_only"
    both = m["_merge"] == "both"
    log.append(f"Vietcap: {len(vc):,} dòng | SSI: {len(ssi):,} dòng | chung: {both.sum():,} | "
               f"chỉ VC: {(m._merge == 'left_only').sum():,} | chỉ SSI: {(m._merge == 'right_only').sum():,}")
    for c in OHLCV + BAND + FOREIGN:
        a, b = m.loc[both, f"{c}_vc"], m.loc[both, f"{c}_ssi"]
        same = np.isclose(a, b, rtol=rc["match_rtol"], atol=rc["match_atol"]) | (a.isna() & b.isna())
        log.append(f"  khớp {c:18s}: {same.mean():.4%}  (lệch {(~same).sum()})")

    # ---- OHLC + khớp lệnh
    def valid(sfx):
        o, h, lo, c = (m[f"{k}_{sfx}"] for k in ("open", "high", "low", "close"))
        return (lo <= o) & (o <= h) & (lo <= c) & (c <= h) & (lo > 0)
    v_vc, v_ssi = valid("vc"), valid("ssi")
    gs = m.groupby("stock_id")
    next_ref = pd.concat([gs["ref_price_vc"].shift(-1), gs["ref_price_ssi"].shift(-1)], axis=1)
    c_vc_ok = next_ref.eq(m["close_vc"], axis=0).any(axis=1)
    c_ssi_ok = next_ref.eq(m["close_ssi"], axis=0).any(axis=1)
    same_px = both & np.all([np.isclose(m[f"{k}_vc"], m[f"{k}_ssi"]) for k in OHLCV[:4]], axis=0)
    use_ssi = both & ~same_px & (
        (~v_vc & v_ssi)
        | (v_vc & v_ssi & ~c_vc_ok & c_ssi_ok)
        | (v_vc & v_ssi & (c_vc_ok == c_ssi_ok) & (m["volume_ssi"] > m["volume_vc"] * rc["atc_volume_ratio"])))
    pick(m, OHLCV + ["avg_price", "buy_order_count", "buy_order_vol", "sell_order_count", "sell_order_vol"],
         use_ssi, "src_ohlcv", same_px)
    m["flag_px_disagree"] = (both & ~same_px).astype(int)
    for _, r in m[both & ~same_px].iterrows():
        log.append(f"[ohlcv] {r.stock_id} {r.Ngay.date()}: VC o/h/l/c/v={r.open_vc:.0f}/{r.high_vc:.0f}/"
                   f"{r.low_vc:.0f}/{r.close_vc:.0f}/{r.volume_vc:.0f} | SSI {r.open_ssi:.0f}/{r.high_ssi:.0f}/"
                   f"{r.low_ssi:.0f}/{r.close_ssi:.0f}/{r.volume_ssi:.0f} -> {r.src_ohlcv}")

    # ---- Tham chiếu / trần / sàn
    def band_ok(sfx):
        c, f, ref = m[f"ceiling_price_{sfx}"], m[f"floor_price_{sfx}"], m[f"ref_price_{sfx}"]
        ok = (c > 0) & (f > 0) & (m["high"] <= c * (1 + rc["band_tol"])) & (m["low"] >= f * (1 - rc["band_tol"]))
        return ok, ((c + f) / 2 / ref - 1).abs() <= rc["ref_mid_tol"]
    b_vc, r_vc = band_ok("vc")
    b_ssi, r_ssi = band_ok("ssi")
    b_vc = b_vc & ~((~b_vc).groupby(m["Ngay"]).transform("mean") > rc["bad_day_share"])
    b_ssi = b_ssi & ~((~b_ssi).groupby(m["Ngay"]).transform("mean") > rc["bad_day_share"])
    full_vc, full_ssi = b_vc & r_vc, b_ssi & r_ssi
    use_ssi = ~full_vc & (full_ssi | (~b_vc & b_ssi))
    pick(m, BAND, use_ssi, "src_band", both & np.isclose(m["ceiling_price_vc"], m["ceiling_price_ssi"])
         & np.isclose(m["ref_price_vc"], m["ref_price_ssi"]))
    band_valid = pd.Series(np.where(use_ssi, b_ssi, b_vc), index=m.index)
    ref_valid = pd.Series(np.where(use_ssi, r_ssi, r_vc), index=m.index)

    fix_ref = band_valid & ~ref_valid & m["ceiling_price"].notna()
    m["ref_price_src"] = m["ref_price"]
    m.loc[fix_ref, "ref_price"] = ((m["ceiling_price"] + m["floor_price"]) / 2)[fix_ref]
    m["flag_ref_fixed"] = fix_ref.astype(int)
    for _, r in m[fix_ref].iterrows():
        log.append(f"[ref] {r.stock_id} {r.Ngay.date()}: ref {r.ref_price_src:.0f} -> {r.ref_price:.0f} "
                   f"(trung điểm trần/sàn)")

    m["band_pct"] = infer_band(m["ceiling_price"], m["floor_price"], m["ref_price"], rc)
    m.loc[~band_valid.values, "band_pct"] = np.nan
    m["band_pct"] = m.groupby("stock_id")["band_pct"].transform(lambda s: s.ffill().bfill())
    calc = ~band_valid.values & m["ref_price"].notna() & m["close"].notna()
    c, f = band_from_ref(m.loc[calc, "ref_price"].values, m.loc[calc, "band_pct"].values, rc)
    m.loc[calc, "ceiling_price"], m.loc[calc, "floor_price"] = c, f
    m["flag_band_computed"] = calc.astype(int)
    for d, n in m.loc[calc, "Ngay"].value_counts().sort_index().items():
        log.append(f"[band] {d.date()}: {n} mã - trần/sàn hỏng ở cả 2 nguồn -> tính lại từ ref + bước giá")

    # ---- Khối ngoại
    eq = both & (np.isclose(m["foreign_buy_vol_matched"].fillna(0), m["foreign_buy_vol_matched_ssi"].fillna(0),
                            atol=rc["match_atol"])
                 | (np.isclose(m["foreign_buy_vol_vc"].fillna(0), m["foreign_buy_vol_ssi"].fillna(0),
                               atol=rc["match_atol"])
                    & np.isclose(m["foreign_sell_vol_vc"].fillna(0), m["foreign_sell_vol_ssi"].fillna(0),
                                 atol=rc["match_atol"])))
    vc_zero = (m["foreign_buy_vol_vc"].fillna(0) + m["foreign_sell_vol_vc"].fillna(0)) == 0
    ssi_zero = (m["foreign_buy_vol_ssi"].fillna(0) + m["foreign_sell_vol_ssi"].fillna(0)) == 0
    use_ssi = both & ~eq & vc_zero & ~ssi_zero
    pick(m, FOREIGN, use_ssi, "src_foreign", eq)
    m["flag_foreign_disagree"] = (both & ~eq & ~use_ssi).astype(int)
    m["foreign_zero_confirmed"] = (both & vc_zero & ssi_zero & (m["volume"] > 0)).astype(int)
    for c in ["deal_volume", "deal_value", "foreign_current_room"]:
        m[c] = m[f"{c}_vc"].where(m[f"{c}_vc"].notna(), m[f"{c}_ssi"])

    # ---- Lưới phiên đầy đủ
    cal = pd.Index(sorted(m["Ngay"].unique()))
    # Mã thiếu phiên gần nhất là lỗi tải (incremental bỏ sót), không phải tạm ngừng giao dịch:
    # nếu để chạy tiếp, các phiên thiếu sẽ thành dòng no-trade giả.
    susp = {s: pd.Timestamp(d) for s, d in (rc.get("suspended") or {}).items()}
    late = m[m["stock_id"].isin(susp) & (m["volume"].fillna(0) > 0)]
    late = late[[d > susp[s] for s, d in zip(late["stock_id"], late["Ngay"])]]
    if len(late):
        raise RuntimeError("Mã khai báo tạm ngừng đã có khối lượng khớp sau ngày khai báo, cần rà lại config "
                           f"reconcile.suspended: {sorted(late['stock_id'].unique())}")
    stale = stale_tickers(m, cal, rc["max_stale_sessions"])
    stale = stale.drop([s for s in stale.index if s in susp], errors="ignore")
    if len(stale):
        raise RuntimeError("Mã thiếu dữ liệu phiên gần nhất (chạy lại datafetch.incremental): "
                           + ", ".join(f"{s} thiếu {n} phiên" for s, n in stale.items()))
    out = []
    for sym, g in m.groupby("stock_id", sort=False):
        g = g.set_index("Ngay").reindex(cal[cal >= g["Ngay"].min()])
        g.index.name = "Ngay"
        g["stock_id"] = sym
        out.append(g.reset_index())
    m = pd.concat(out, ignore_index=True)

    no_trade = m["volume"].fillna(0) <= 0
    m["flag_no_trade"] = no_trade.astype(int)
    m["flag_row_inserted"] = m["_merge"].isna().astype(int)
    g = m.groupby("stock_id")
    last_close = g["close"].transform(lambda s: s.where(~no_trade[s.index]).ffill())
    for c in ["open", "high", "low", "close"]:
        m.loc[no_trade, c] = last_close[no_trade]
    m.loc[no_trade, ["volume", "matched_value"]] = 0
    for c in FFILL + ["band_pct"]:
        m[c] = g[c].ffill()
    ins = m["_merge"].isna()
    m.loc[ins, "ref_price"] = last_close[ins]
    c, f = band_from_ref(m.loc[ins, "ref_price"].values, m.loc[ins, "band_pct"].values, rc)
    m.loc[ins, "ceiling_price"], m.loc[ins, "floor_price"] = c, f
    m.loc[no_trade, FOREIGN] = m.loc[no_trade, FOREIGN].fillna(0)
    for sym, gg in m[m.flag_row_inserted == 1].groupby("stock_id"):
        log.append(f"[no trade] {sym}: chèn {len(gg)} phiên không giao dịch "
                   f"({gg.Ngay.min().date()} -> {gg.Ngay.max().date()})")

    # ---- Lợi suất
    g = m.groupby("stock_id")
    prev_close = g["close"].shift(1)
    r_ref = m["close"] / m["ref_price"] - 1
    r_vendor = m["r_vendor_vc"].where(m["r_vendor_vc"].notna(), m["r_vendor_ssi"])
    r_vendor = r_vendor.where(r_vendor.notna(), m["close"] / prev_close - 1)
    ref_based = m["band_pct"].isin(rc["ref_based_bands"]) & (m["flag_band_computed"] == 0) | \
        (m["flag_band_computed"] == 1)
    ret = np.where(no_trade, 0.0, np.where(ref_based, r_ref, r_vendor))
    m["ret_method"] = np.where(no_trade, "no_trade", np.where(ref_based, "close/ref", "vendor_adj"))
    m["return"] = ret
    m.loc[g.cumcount() == 0, "return"] = np.nan
    miss = m["return"].isna() & (g.cumcount() > 0)
    m.loc[miss, "return"] = (m["close"] / prev_close - 1)[miss]
    m["log_return"] = np.log1p(m["return"])
    m["thaydoi"] = np.where(no_trade, 0.0, m["close"] - m["ref_price"])

    # ---- Giá điều chỉnh tự dựng (lùi từ phiên cuối)
    def adj_factor(s):
        growth = np.cumprod(1 + s.fillna(0).to_numpy())
        return growth / growth[-1]
    m["adj_factor"] = m.groupby("stock_id")["return"].transform(adj_factor) * \
        m.groupby("stock_id")["close"].transform("last") / m["close"]
    for c in ["open", "high", "low", "close"]:
        m[f"adj_{c}"] = m[c] * m["adj_factor"]

    m["market_cap"] = m["close"] * m["shares_outstanding"]
    m["exchange_current"] = m["stock_id"].map(vc.groupby("stock_id")["exchange"].last())
    m["board_inferred"] = m["band_pct"].map(lambda b: rc["board_names"].get(str(b), np.nan))

    m = m.rename(columns={f"{c}_vc": c for c in VC_ONLY})
    for c in AUDIT:
        if c.startswith("flag") or c == "foreign_zero_confirmed":
            m[c] = m[c].fillna(0).astype(int)
        elif c != "ref_price_src":  # cột số: "none" làm cột lẫn kiểu, pipeline ghi parquet lỗi (05/11/2026)
            m[c] = m[c].fillna("none")
    final = m[MAIN + EXTRA + AUDIT].copy()
    final["Ngay"] = final["Ngay"].dt.date
    out_p = pio.path(cfg, "final_csv")
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    common.write_atomic(out_p, lambda tmp: final.to_csv(tmp, sep=";", index=False, encoding="utf-8-sig"))

    t = final[final.flag_no_trade == 0]
    chk = [
        "",
        f"KẾT QUẢ: {len(final):,} dòng, {final.stock_id.nunique()} mã, {final.Ngay.min()} -> {final.Ngay.max()}",
        f"Ô trống trong 20 cột chính (trừ return phiên đầu): "
        f"{final[MAIN].drop(columns=['return', 'log_return']).isna().sum().sum()}",
        f"Vi phạm OHLC: {((t.low > t.open) | (t.open > t.high) | (t.low > t.close) | (t.close > t.high)).sum()}",
        f"close ngoài trần/sàn: {((t.close > t.ceiling_price) | (t.close < t.floor_price)).sum()}",
        f"src_ohlcv: {final.src_ohlcv.value_counts().to_dict()}",
        f"src_band: {final.src_band.value_counts().to_dict()}",
        f"src_foreign: {final.src_foreign.value_counts().to_dict()}",
        f"flag_no_trade={final.flag_no_trade.sum()} flag_row_inserted={final.flag_row_inserted.sum()} "
        f"flag_ref_fixed={final.flag_ref_fixed.sum()} flag_band_computed={final.flag_band_computed.sum()} "
        f"flag_foreign_disagree={final.flag_foreign_disagree.sum()} "
        f"foreign_zero_confirmed={final.foreign_zero_confirmed.sum()}",
    ]
    pio.write_text("\n".join(log + chk) + "\n", pio.path(cfg, "reconcile_report"))
    print("\n".join(chk))
    return out_p
