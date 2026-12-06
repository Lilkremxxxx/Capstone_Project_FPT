"""Nhãn head 1 v4 trên nền gói FinSTAR_data_v3 (xem process_phases/14_de_xuat_nhan_v4.md).

Thay đổi so với nhãn v3 (= v2, vnstock, ±1 điểm %):
- giá `adj_close_pit` của export Data_OHLC (không dùng giá điều chỉnh ngược của vnstock);
- 5 phiên theo lịch sàn, mẫu có phiên ngừng giao dịch ở t..t+5 -> head1_mask = 0
  (chép logic `label_ok` của finstar/ohlcv/pipeline/labels.py trên minipc);
- mốc = trung vị cùng ngày của các mẫu hợp lệ (như `add_relative`);
- ngưỡng FLAT = k * sigma_idio60 * sqrt(5), k fit trên train để giữ tỷ lệ FLAT train cũ.

Mã hoá giữ như cũ: -1 FLAT, 0 DOWN, 1 UP; đơn vị điểm %.
Dòng head1_mask = 0 giữ nhãn / lợi nhuận cũ để code cũ không gặp NaN; không dùng chúng để train hay chấm.

Chạy: python data_v4/build_labels_v4.py  (từ Training_model/, env finstar)
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OHLCV = ROOT / "sources/Data_OHLC/ohlcv_daily.csv"
OHLCV_SHA = "d82a1fc4f88c86a1bc4e4a57c880237e020c46498cba23b99c371e5bfbea5564"  # MANIFEST.json của Data_OHLC
FEATURES = ROOT / "sources/Data_OHLC/features_daily.csv"  # chỉ dùng vol20 để tự kiểm
TABLE_V3 = ROOT / "FinSTAR_data_v3_2026-10-21/data/finstar_train_table_v3.parquet"
TABLE_V3_SHA = "d09dd785c6b2513dd4e589d037884e3f29696f50e07c17fa101fcce7f1683a94"
OUT = ROOT / "data_v4/labels_v4.parquet"

H = 5             # phiên
SIGMA_WIN = 60    # phiên cho độ dao động riêng
SIGMA_MIN = 20    # ít hơn thì chưa đủ lịch sử -> head1_mask = 0
CLIP = 15.0       # điểm %


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    assert sha256(OHLCV) == OHLCV_SHA, "ohlcv_daily.csv khác bản đã khoá"
    assert sha256(TABLE_V3) == TABLE_V3_SHA, "bảng v3 khác bản đã khoá"

    c = pd.read_csv(OHLCV, usecols=["stock_id", "date", "close", "ceiling_price", "floor_price",
                                    "return", "adj_close_pit", "flag_no_trade"])
    c["date"] = pd.to_datetime(c["date"])
    c = c.sort_values(["stock_id", "date"]).reset_index(drop=True)
    n_dates = c["date"].nunique()
    # lưới đủ (mọi mã cùng số phiên) thì dịch theo dòng = dịch theo phiên
    assert (c.groupby("stock_id").size() == n_dates).all(), "lưới phiên không đủ"

    g = c.groupby("stock_id", sort=False)
    A = c["adj_close_pit"]
    fwd = g["adj_close_pit"].shift(-H) / A - 1
    fwd = fwd.mask(fwd.abs() < 1e-9, 0.0)  # A dựng từ exp(cumsum): đi ngang cho ±1e-16
    nt = c["flag_no_trade"].astype(float)
    nt_fwd = sum(g["flag_no_trade"].shift(-k).astype(float) for k in range(1, H + 1))
    label_ok = fwd.notna() & (nt_fwd == 0) & (nt == 0)

    # độ dao động riêng: std 60 phiên của (r - trung vị r cùng ngày), chỉ dùng dữ liệu đến hết t
    res = c["return"] - c.groupby("date")["return"].transform("median")
    sigma = res.groupby(c["stock_id"], sort=False).transform(
        lambda s: s.rolling(SIGMA_WIN, min_periods=SIGMA_MIN).std())

    lab = pd.DataFrame({
        "ticker": c["stock_id"], "date": c["date"],
        "fwd": fwd * 100, "sigma_idio60": sigma * 100,  # điểm %
        "label_ok": label_ok, "label_end_date": g["date"].shift(-H),
        "limit_lock_t": ((c["close"] >= c["ceiling_price"]) | (c["close"] <= c["floor_price"])).astype("int8"),
    })

    t = pd.read_parquet(TABLE_V3, columns=["sample_id", "ticker", "date", "split",
                                           "label_direction", "excess_return_5d", "forward_return_5d"])
    t["date"] = pd.to_datetime(t["date"])
    d = t.merge(lab, on=["ticker", "date"], how="left", validate="1:1")
    assert d["label_ok"].notna().all(), "có mẫu không tìm thấy trong ohlcv_daily"

    d["head1_mask"] = (d["label_ok"] & d["sigma_idio60"].notna() & (d["sigma_idio60"] > 0)).astype("int8")
    ok = d["head1_mask"] == 1
    med = d["fwd"].where(ok).groupby(d["date"]).transform("median")
    ex = d["fwd"] - med
    band_z = (ex / (d["sigma_idio60"] * np.sqrt(H))).abs()

    tr = ok & (d["split"] == "train")
    flat_share_old = float((d.loc[tr, "label_direction"] == -1).mean())
    k = float(np.quantile(band_z[tr], flat_share_old))
    new_lab = np.select([band_z < k, ex > 0], [-1, 1], 0)

    out = pd.DataFrame({"sample_id": d["sample_id"]})
    out["label_v3_old"] = d["label_direction"].astype("int8")
    out["label_direction"] = np.where(ok, new_lab, d["label_direction"]).astype("int8")
    out["forward_return_5d"] = np.where(ok, d["fwd"], d["forward_return_5d"])
    out["excess_return_5d"] = np.where(ok, ex, d["excess_return_5d"])
    out["excess_return_5d_clip"] = out["excess_return_5d"].clip(-CLIP, CLIP)
    out["sigma_idio60"] = d["sigma_idio60"]
    out["head1_mask"] = d["head1_mask"]
    out["limit_lock_t"] = d["limit_lock_t"]
    fr = out["forward_return_5d"]
    out["label_abs_5d"] = np.select([fr >= 1, fr <= -1], [1, 0], -1).astype("int8")  # chỉ lưu, không train
    out["label_end_date"] = d["label_end_date"]

    # --- tự kiểm ---
    assert len(out) == 79676 and out["sample_id"].is_unique
    assert out.loc[ok, ["forward_return_5d", "excess_return_5d", "sigma_idio60"]].notna().all().all()
    assert ex[ok].groupby(d.loc[ok, "date"]).median().abs().max() < 1e-9, "trung vị excess cùng ngày phải = 0"
    assert set(out["label_direction"].unique()) <= {-1, 0, 1}
    nf = ok & (out["label_direction"] != -1)
    assert ((out.loc[nf, "label_direction"] == 1) == (ex[nf] > 0)).all(), "ngoài dải FLAT: UP <=> excess > 0"
    # cổng theo vol20 (biến mà FLAT ±1 điểm % bị phụ thuộc: 35,6 -> 17,9%); theo sigma chỉ ghi lại
    f20 = pd.read_csv(FEATURES, usecols=["stock_id", "date", "vol20"]).rename(columns={"stock_id": "ticker"})
    f20["date"] = pd.to_datetime(f20["date"])
    vol20 = d[["ticker", "date"]].merge(f20, on=["ticker", "date"], how="left")["vol20"]
    is_flat = out["label_direction"] == -1
    flat_by_q = is_flat[tr].groupby(pd.qcut(vol20[tr], 5, labels=False)).mean()
    flat_by_sig = is_flat[tr].groupby(pd.qcut(d.loc[tr, "sigma_idio60"], 5, labels=False)).mean()
    assert flat_by_q.max() - flat_by_q.min() <= 0.03, f"FLAT còn phụ thuộc vol20: {flat_by_q.round(3).tolist()}"

    scale = float(out.loc[tr, "excess_return_5d_clip"].std())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT, index=False)
    sha = sha256(OUT)

    changed = (out.loc[ok, "label_direction"] != out.loc[ok, "label_v3_old"]).mean()
    last = d["date"] == d["date"].max()
    report = {
        "version": "labels_v4", "rows": len(out), "sha256": sha,
        "sources": {"ohlcv_daily.csv": OHLCV_SHA, "finstar_train_table_v3.parquet": TABLE_V3_SHA},
        "horizon_sessions": H, "sigma_window": SIGMA_WIN, "sigma_min_periods": SIGMA_MIN,
        "k": round(k, 6), "flat_share_train_target": round(flat_share_old, 6), "clip_pct": CLIP,
        "excess_scale_train": round(scale, 6),
        "head1_mask_0": int((~ok).sum()), "head1_mask_0_by_split": d.loc[~ok, "split"].value_counts().to_dict(),
        "label_changed_share_masked1": round(float(changed), 4),
        "limit_lock_t_share": round(float(out["limit_lock_t"].mean()), 4),
        "label_mix_by_split": {s: out.loc[ok & (d["split"] == s), "label_direction"].value_counts(normalize=True).round(4).to_dict()
                               for s in ["train", "val", "test"]},
        "flat_train_by_vol20_quintile": flat_by_q.round(4).tolist(),
        "flat_train_by_sigma_quintile": flat_by_sig.round(4).tolist(),
        "last_date": str(d["date"].max().date()),
        "last_date_masked": int((last & ~ok).sum()), "last_date_rows": int(last.sum()),
        "last_date_abs_diff_vs_v3_pp_median": round(float((out.loc[last & ok, "forward_return_5d"] - d.loc[last & ok, "forward_return_5d"]).abs().median()), 4),
        "encoding": {"-1": "FLAT", "0": "DOWN", "1": "UP"}, "units": "điểm %",
    }
    (OUT.parent / "labels_v4.manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
