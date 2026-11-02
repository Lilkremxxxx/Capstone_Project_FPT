"""21 feature mô hình + lớp giải trình. Mọi phép tính chỉ dùng dữ liệu tại hoặc trước phiên t.
Độ dài cửa sổ lấy từ config.yaml -> features (tên feature giữ đúng đặc tả)."""
import numpy as np
import pandas as pd

MODEL_FEATURES = ["obi5", "szr5", "hit_up5", "hit_dn5", "ret5", "ma20gap", "ma20_50", "mom_120_20",
                  "dist_hi252", "dist_lo252", "gap", "vol20", "bbw", "logval20", "volratio", "size", "beta60",
                  "rs20", "fnet5", "fown", "fown_chg20"]
EXPLAIN_FEATURES = ["rsi14", "macd_h", "pctb", "ma50gap", "obv20", "fnet20", "rng20", "downvol20", "ret1",
                    "ret20", "ret60", "obc5"]
GROUPS = {"orderbook": ["obi5", "szr5"], "foreign": ["fnet5", "fown", "fown_chg20"],
          "hilo": ["dist_hi252", "dist_lo252"]}

# (nhóm, công thức, đơn vị, ý nghĩa, xử lý NaN) — {khóa} được điền từ config.features
DOCS = {
    "obi5": ("Sổ lệnh", "TB {ob_window} phiên (min_periods={ob_min_periods}) của (B−S)/(B+S)", "tỷ lệ, [−1,1]",
             "Mất cân bằng khối lượng đặt mua/bán cả ngày; dương = phe mua đặt nhiều hơn",
             "NaN nếu < {ob_min_periods}/{ob_window} phiên có sổ lệnh hợp lệ (flag_order_bad, no_trade)"),
    "szr5": ("Sổ lệnh", "TB {ob_window} phiên (min_periods={ob_min_periods}) của ln((B/Bc)/(S/Sc))", "log-tỷ lệ",
             "Cỡ lệnh mua bình quân so với cỡ lệnh bán bình quân", "Như obi5"),
    "hit_up5": ("Sổ lệnh", "Số phiên trong {hit_window} phiên có close ≥ ceiling_price", "số phiên",
                "Số lần đóng cửa kịch trần gần đây", "NaN nếu có phiên thiếu trong cửa sổ"),
    "hit_dn5": ("Sổ lệnh", "Số phiên trong {hit_window} phiên có close ≤ floor_price", "số phiên",
                "Số lần đóng cửa kịch sàn gần đây", "Như hit_up5"),
    "ret5": ("Giá", "ln(A_t / A_{{t−{ret_short}}})", "log-lợi suất", "Lợi suất ngắn hạn",
             "NaN nếu một đầu mút thiếu"),
    "ma20gap": ("Giá", "A_t / MA{ma_short}(A) − 1", "tỷ lệ", "Khoảng cách giá với trung bình ngắn",
                "NaN nếu thiếu phiên trong cửa sổ"),
    "ma20_50": ("Giá", "MA{ma_short}(A) / MA{ma_long}(A) − 1", "tỷ lệ", "Xu hướng trung hạn",
                "NaN nếu thiếu phiên trong {ma_long} phiên"),
    "mom_120_20": ("Giá", "ln(A_{{t−{mom_skip}}} / A_{{t−{mom_long}}})", "log-lợi suất",
                   "Động lượng bỏ tháng gần nhất", "NaN nếu một đầu mút thiếu"),
    "dist_hi252": ("Giá", "A_t / max(A, {hilo_window} phiên, min_periods={hilo_min_periods}) − 1", "tỷ lệ, ≤ 0",
                   "Khoảng cách tới đỉnh 1 năm", "NaN nếu < {hilo_min_periods} phiên hợp lệ"),
    "dist_lo252": ("Giá", "A_t / min(A, {hilo_window} phiên, min_periods={hilo_min_periods}) − 1", "tỷ lệ, ≥ 0",
                   "Khoảng cách tới đáy 1 năm", "Như dist_hi252"),
    "gap": ("Giá", "ln(open_t / ref_price_t)", "log-tỷ lệ", "Khoảng trống giá mở cửa so với tham chiếu",
            "NaN ở phiên thiếu"),
    "vol20": ("Biến động", "Độ lệch chuẩn mẫu (ddof=1) {vol_window} phiên của r", "log-lợi suất/phiên",
              "Biến động ngày", "NaN nếu thiếu phiên trong cửa sổ"),
    "bbw": ("Biến động", "2·{bb_k}·std{ma_short}(A) / MA{ma_short}(A)", "tỷ lệ", "Độ rộng dải Bollinger",
            "Như ma20gap"),
    "logval20": ("Thanh khoản", "ln(TB {liq_window} phiên của matched_value)", "ln(VND)", "Thanh khoản khớp lệnh",
                 "NaN nếu thiếu phiên trong cửa sổ"),
    "volratio": ("Thanh khoản", "V_t / TB(V_{{t−{liq_window}..t−1}})", "lần", "Đột biến khối lượng",
                 "NaN nếu thiếu V_t hoặc phiên nào trong cửa sổ trước"),
    "size": ("Quy mô", "ln(market_cap)", "ln(VND)", "Quy mô vốn hóa", "NaN ở phiên thiếu"),
    "beta60": ("Thị trường", "cov(r, r_mkt) / var(r_mkt) trên {beta_window} phiên", "hệ số",
               "Beta so với chỉ số tạm r_mkt (TB đều các mã, KHÔNG phải VN-Index)", "NaN nếu thiếu phiên"),
    "rs20": ("Thị trường", "Σ{rs_window} r − Σ{rs_window} r_mkt", "log-lợi suất", "Sức mạnh tương đối",
             "NaN nếu thiếu phiên"),
    "fnet5": ("Khối ngoại", "Σ{fnet_window}(foreign_buy_vol − foreign_sell_vol) / Σ{fnet_window} V", "tỷ lệ",
              "Mua ròng khối ngoại so với khối lượng khớp", "NaN nếu thiếu phiên; xem m_foreign"),
    "fown": ("Khối ngoại", "foreign_owned_pct", "tỷ lệ (0–1)", "Tỷ lệ sở hữu nước ngoài",
             "NaN ở phiên thiếu và phiên chỉ có ở nguồn SSI"),
    "fown_chg20": ("Khối ngoại", "fown_t − fown_{{t−{fown_lag}}}", "điểm tỷ lệ", "Thay đổi sở hữu ngoại",
                   "NaN nếu một đầu mút thiếu"),
    "rsi14": ("Giải trình", "RSI Wilder: ewm(alpha=1/{rsi_window}, adjust=False) phần tăng/giảm của r; 100·G/(G+L)",
              "điểm 0–100", "Quá mua/quá bán", "NaN trước {rsi_window} phiên"),
    "macd_h": ("Giải trình", "(EMA{macd_fast}(A) − EMA{macd_slow}(A) − EMA{macd_signal} của hiệu) / A", "tỷ lệ",
               "Histogram MACD chuẩn hóa", "NaN trước {macd_slow} phiên hoặc A_t thiếu"),
    "pctb": ("Giải trình", "(A − (MA{ma_short} − {bb_k}sd)) / (2·{bb_k}sd)", "tỷ lệ", "%B Bollinger", "Như bbw"),
    "ma50gap": ("Giải trình", "A_t / MA{ma_long}(A) − 1", "tỷ lệ", "Khoảng cách với MA dài", "NaN nếu thiếu"),
    "obv20": ("Giải trình", "Σ{explain_window} sign(r)·V / Σ{explain_window} V", "tỷ lệ, [−1,1]", "OBV chuẩn hóa",
              "NaN nếu thiếu"),
    "fnet20": ("Giải trình", "Σ{explain_window}(foreign_buy_vol − foreign_sell_vol) / Σ{explain_window} V", "tỷ lệ",
               "Mua ròng ngoại dài hơn", "NaN nếu thiếu"),
    "rng20": ("Giải trình", "TB {explain_window} phiên của ln(high/low)", "log-tỷ lệ", "Biên độ trong phiên",
              "NaN nếu thiếu"),
    "downvol20": ("Giải trình", "sqrt(TB {explain_window} phiên của min(r,0)²)", "log-lợi suất",
                  "Biến động chiều giảm", "NaN nếu thiếu"),
    "ret1": ("Giải trình", "r_t = ln(1+return_t)", "log-lợi suất", "Lợi suất ngày", "NaN ở phiên thiếu"),
    "ret20": ("Giải trình", "ln(A_t / A_{{t−{ret_mid}}})", "log-lợi suất", "Lợi suất 1 tháng", "NaN nếu đầu mút thiếu"),
    "ret60": ("Giải trình", "ln(A_t / A_{{t−{ret_long}}})", "log-lợi suất", "Lợi suất 3 tháng",
              "NaN nếu đầu mút thiếu"),
    "obc5": ("Giải trình", "TB {ob_window} phiên (min_periods={ob_min_periods}) của (Bc−Sc)/(Bc+Sc)", "tỷ lệ, [−1,1]",
             "Mất cân bằng số lệnh mua/bán", "Như obi5"),
}

def _fmt_args(fc):
    fast, slow, sig = fc["macd"]
    return {**fc, "macd_fast": fast, "macd_slow": slow, "macd_signal": sig}


def doc(name, cfg):
    args = _fmt_args(cfg["features"])
    return tuple(s.format(**args) for s in DOCS[name])


class _Roll:
    """Rolling theo từng mã trên lịch phiên chung (df đã sắp theo stock_id, date, đủ lưới)."""

    def __init__(self, key):
        self.key = key

    def _t(self, s, fn):
        return s.groupby(self.key, sort=False).transform(fn)

    def mean(self, s, w, mp=None):
        return self._t(s, lambda x: x.rolling(w, min_periods=mp or w).mean())

    def sum(self, s, w, mp=None):
        return self._t(s, lambda x: x.rolling(w, min_periods=mp or w).sum())

    def std(self, s, w, mp=None):
        return self._t(s, lambda x: x.rolling(w, min_periods=mp or w).std())

    def max(self, s, w, mp=None):
        return self._t(s, lambda x: x.rolling(w, min_periods=mp or w).max())

    def min(self, s, w, mp=None):
        return self._t(s, lambda x: x.rolling(w, min_periods=mp or w).min())

    def shift(self, s, k):
        return s.groupby(self.key, sort=False).shift(k)

    def ewm(self, s, mp, **kw):
        return self._t(s, lambda x: x.ewm(adjust=False, min_periods=mp, **kw).mean())


def compute(c, cfg):
    """c: DataFrame từ clean.clean. Trả về (features_raw, features_explain) cùng khóa (stock_id, date)."""
    p = cfg["features"]
    R = _Roll(c["stock_id"])
    A, r, V = c["adj_close_pit"], c["r"], c["volume"]
    B, S = c["buy_order_vol"], c["sell_order_vol"]
    Bc, Sc = c["buy_order_count"], c["sell_order_count"]
    fb, fs = c["foreign_buy_vol"], c["foreign_sell_vol"]
    close = c["close"]
    ob, obm = p["ob_window"], p["ob_min_periods"]

    f = pd.DataFrame({"stock_id": c["stock_id"], "date": c["date"]})
    f["obi5"] = R.mean((B - S) / (B + S), ob, obm)
    f["szr5"] = R.mean(np.log((B / Bc) / (S / Sc)), ob, obm)
    up = (close >= c["ceiling_price"]).astype(float).where(close.notna() & c["ceiling_price"].notna())
    dn = (close <= c["floor_price"]).astype(float).where(close.notna() & c["floor_price"].notna())
    f["hit_up5"] = R.sum(up, p["hit_window"])
    f["hit_dn5"] = R.sum(dn, p["hit_window"])
    f["ret5"] = np.log(A / R.shift(A, p["ret_short"]))
    ma_s, ma_l, sd_s = R.mean(A, p["ma_short"]), R.mean(A, p["ma_long"]), R.std(A, p["ma_short"])
    f["ma20gap"] = A / ma_s - 1
    f["ma20_50"] = ma_s / ma_l - 1
    f["mom_120_20"] = np.log(R.shift(A, p["mom_skip"]) / R.shift(A, p["mom_long"]))
    f["dist_hi252"] = A / R.max(A, p["hilo_window"], p["hilo_min_periods"]) - 1
    f["dist_lo252"] = A / R.min(A, p["hilo_window"], p["hilo_min_periods"]) - 1
    f["gap"] = np.log(c["open"] / c["ref_price"])
    f["vol20"] = R.std(r, p["vol_window"])
    f["bbw"] = 2 * p["bb_k"] * sd_s / ma_s
    f["logval20"] = np.log(R.mean(c["matched_value"], p["liq_window"]))
    f["volratio"] = V / R.shift(R.mean(V, p["liq_window"]), 1)
    f["size"] = np.log(c["market_cap"])
    rm = c["r_mkt"].where(r.notna())
    n = p["beta_window"]
    exy, ex, ey, eyy = R.mean(r * rm, n), R.mean(r, n), R.mean(rm, n), R.mean(rm * rm, n)
    f["beta60"] = (exy - ex * ey) / (eyy - ey * ey)
    f["rs20"] = R.sum(r, p["rs_window"]) - R.sum(rm, p["rs_window"])
    f["fnet5"] = R.sum(fb - fs, p["fnet_window"]) / R.sum(V, p["fnet_window"])
    f["fown"] = c["foreign_owned_pct"]
    f["fown_chg20"] = c["foreign_owned_pct"] - R.shift(c["foreign_owned_pct"], p["fown_lag"])

    e = pd.DataFrame({"stock_id": c["stock_id"], "date": c["date"]})
    k = p["rsi_window"]
    g = R.ewm(r.clip(lower=0), k, alpha=1 / k)
    lo = R.ewm((-r).clip(lower=0), k, alpha=1 / k)
    e["rsi14"] = 100 * g / (g + lo)
    fast, slow, sig = p["macd"]
    d = R.ewm(A, fast, span=fast) - R.ewm(A, slow, span=slow)
    d = d.where(R._t(A, lambda x: x.notna().cumsum()) >= slow)
    e["macd_h"] = (d - R.ewm(d, sig, span=sig)) / A
    e["pctb"] = (A - (ma_s - p["bb_k"] * sd_s)) / (2 * p["bb_k"] * sd_s)
    e["ma50gap"] = A / ma_l - 1
    w = p["explain_window"]
    e["obv20"] = R.sum(np.sign(r) * V, w) / R.sum(V, w)
    e["fnet20"] = R.sum(fb - fs, w) / R.sum(V, w)
    e["rng20"] = R.mean(np.log(c["high"] / c["low"]), w)
    e["downvol20"] = np.sqrt(R.mean(r.clip(upper=0) ** 2, w))
    e["ret1"] = r
    e["ret20"] = np.log(A / R.shift(A, p["ret_mid"]))
    e["ret60"] = np.log(A / R.shift(A, p["ret_long"]))
    e["obc5"] = R.mean((Bc - Sc) / (Bc + Sc), ob, obm)

    f["m_orderbook"] = f[GROUPS["orderbook"]].isna().any(axis=1).astype("int8")
    m_recent = R.sum(c["m_foreign"].astype(float), p["fnet_window"], 1) > 0
    f["m_foreign"] = (f[GROUPS["foreign"]].isna().any(axis=1) | m_recent).astype("int8")
    # Cờ warm-up: không đưa vào mô hình, chỉ để mô hình/người dùng biết NaN do thiếu lịch sử
    f["m_hilo"] = f[GROUPS["hilo"]].isna().any(axis=1).astype("int8")
    f["m_mom"] = f["mom_120_20"].isna().astype("int8")

    for col in MODEL_FEATURES:
        f[col] = f[col].replace([np.inf, -np.inf], np.nan).astype("float32")
    for col in EXPLAIN_FEATURES:
        e[col] = e[col].replace([np.inf, -np.inf], np.nan).astype("float32")
    return f, e


def data_dictionary_md(cfg):
    L = ["# Từ điển dữ liệu FinSTAR", "",
         "Ký hiệu: A = `adj_close_pit` (giá điều chỉnh dựng xuôi từ `return`, neo 1 ở phiên đầu mỗi mã — chỉ dùng "
         "tỷ lệ), r = ln(1+return), V = volume (khớp lệnh, cổ phiếu), B/S = buy/sell_order_vol, Bc/Sc = "
         "buy/sell_order_count, r_mkt = TB đều r của các mã có giao dịch thật ở ngày t (chỉ số tạm, cần thay bằng "
         "VN-Index).", "",
         "Mọi rolling chạy theo từng mã trên lịch phiên chung; `min_periods` = độ dài cửa sổ trừ khi ghi khác. "
         "Phiên `flag_no_trade` được coi là thiếu (NaN), không forward-fill. Không điền 0/trung bình cho NaN. "
         "Độ dài cửa sổ lấy từ `config.yaml → features`.",
         "", "## 21 feature mô hình", "",
         "| Tên | Nhóm | Công thức | Đơn vị | Ý nghĩa | Xử lý NaN |", "|---|---|---|---|---|---|"]
    for k in MODEL_FEATURES:
        grp, fm, unit, mean, na = doc(k, cfg)
        L.append(f"| `{k}` | {grp} | {fm} | {unit} | {mean} | {na} |")
    L += ["", "## Mặt nạ", "", "| Tên | Ý nghĩa |", "|---|---|",
          "| `m_orderbook` | 1 nếu `obi5` hoặc `szr5` NaN (sổ lệnh lỗi/thiếu) |",
          "| `m_foreign` (features) | 1 nếu một feature khối ngoại NaN hoặc trong cửa sổ fnet có dòng khối ngoại = 0 "
          "chưa được xác nhận |",
          "| `m_foreign` (ohlcv_clean) | 1 nếu foreign_buy_vol = foreign_sell_vol = 0 và foreign_zero_confirmed ≠ 1 |",
          "| `m_hilo` | 1 nếu `dist_hi252` hoặc `dist_lo252` NaN (thiếu lịch sử 252 phiên, min_periods 200). Không đưa vào mô hình |",
          "| `m_mom` | 1 nếu `mom_120_20` NaN (thiếu lịch sử 120 phiên). Không đưa vào mô hình |",
          "| `flag_order_bad` | 1 nếu sổ lệnh ≤ 0/thiếu, order_vol < volume, hoặc ngày trong "
          "`config.clean.order_bad_dates` |",
          "", "## Lớp giải trình (KHÔNG đưa vào mô hình)", "",
          "| Tên | Công thức | Đơn vị | Ý nghĩa | Xử lý NaN |", "|---|---|---|---|---|"]
    for k in EXPLAIN_FEATURES:
        _, fm, unit, mean, na = doc(k, cfg)
        L.append(f"| `{k}` | {fm} | {unit} | {mean} | {na} |")
    h, wl = cfg["horizon"], cfg["window"]
    L += ["", "## Nhãn", "", "| Tên | Định nghĩa |", "|---|---|",
          f"| `fwd_ret_5d` | A_{{t+{h}}}/A_t − 1 (theo chỉ số phiên của mã); |x| < {cfg['labels']['flat_tol']} → 0 |",
          "| `y_5d` | 1 nếu fwd_ret_5d > 0, ngược lại 0 |",
          "| `is_flat` | 1 nếu fwd_ret_5d == 0 (vẫn mang nhãn 0) |",
          "| `y_5d_rel` | 1 nếu fwd_ret_5d > trung vị fwd_ret_5d của các mẫu hợp lệ cùng ngày t |",
          f"| `label_end_date` | Ngày của phiên t+{h} |",
          "", f"## Cửa sổ `windows_X.npy` [N, {wl['length']}, 5] float32", "",
          f"Kênh: ln(open/ref), ln(high/ref), ln(low/ref), ln(close/ref), ln(V_k / MA{wl['vol_ma']}(V)_{{k−1}}). "
          "Không chuẩn hóa thêm. Thứ tự trùng `samples_index.parquet`.",
          "", "## Giai đoạn 2", "",
          "| File | Nội dung |", "|---|---|",
          f"| `valuation_inputs.parquet` | stock_id, date, close, shares_outstanding, market_cap, adv{cfg['phase2']['adv_window']}"
          " (TB matched_value) |",
          "| `annual_summary.parquet` | theo (stock_id, year): lợi suất năm, biến động năm hóa, sụt giảm tối đa, "
          "thanh khoản TB, thay đổi foreign_owned_pct, số phiên |",
          "| `evidence_cards.jsonl` | mỗi mẫu 1 dòng: facts {id, field, value, unit, as_of, source, text_vi} |"]
    return "\n".join(L) + "\n"
