"""python -m pipeline.run [--input <csv>] [--out <dir>]   (mặc định lấy từ config.yaml -> paths)"""
import argparse
import hashlib
import os
import shutil
import time
from contextlib import contextmanager

import numpy as np
import pandas as pd

from . import clean, features, labels, market as mkt, phase2, report, splits, windows
from . import io as pio

OUTPUTS = ["ohlcv_clean.parquet", "features_raw.parquet", "features_z.parquet", "features_explain.parquet",
           "windows_X.npy", "samples_index.parquet", "splits.json", "scaler.json", "feature_selection.json",
           "dq_report.md", "DATA_DICTIONARY.md", "DECISIONS.md",
           "valuation_inputs.parquet", "annual_summary.parquet"]


def stable_sample_id(stock_id, date):
    """Khóa mẫu ổn định theo (mã, ngày): không đổi khi thêm phiên mới (khác chỉ số dòng). 63 bit, sha256."""
    keys = [f"{s}|{pd.Timestamp(d):%Y-%m-%d}".encode() for s, d in zip(stock_id, date)]
    return np.array([int.from_bytes(hashlib.sha256(k).digest()[:8], "big") & ((1 << 63) - 1) for k in keys],
                    dtype=np.int64)


def _rm_tree(path, tries=5):
    """Xóa thư mục, thử lại nếu bị khóa tạm (thư mục nằm trong OneDrive/antivirus có thể giữ file vài giây)."""
    for k in range(tries):
        shutil.rmtree(path, ignore_errors=True)
        if not os.path.exists(path):
            return
        time.sleep(1 + k)


@contextmanager
def atomic_dir(out_dir):
    """Ghi vào <out>.tmp, xong mới đổi tên thành <out>; bản cũ đi vào <out>.prev rồi xóa. Lỗi giữa chừng
    thì <out> cũ còn nguyên, không có file nửa vời."""
    out_dir = os.path.normpath(out_dir)
    tmp, prev = out_dir + ".tmp", out_dir + ".prev"
    _rm_tree(tmp)
    os.makedirs(tmp)
    try:
        yield tmp
    except BaseException:
        _rm_tree(tmp)
        raise
    _rm_tree(prev)
    if os.path.exists(out_dir):
        os.replace(out_dir, prev)
    os.replace(tmp, out_dir)
    _rm_tree(prev)


def build_all(raw, cfg, market=None):
    """Toàn bộ tính toán thuần (không ghi file). Dùng chung cho run và test rò rỉ.
    market: None = r_mkt TB đều các mã; Series date -> r_mkt khi chạy --market vnindex."""
    c, stats = clean.clean(raw, cfg, market)
    feat, expl = features.compute(c, cfg)
    lab = labels.compute(c, cfg)
    ch = windows.channels(c, cfg)
    ok = windows.window_ok(c, ch, cfg) & lab["label_ok"].to_numpy()
    rows = np.flatnonzero(ok)
    samples = lab.iloc[rows][["stock_id", "date", "fwd_ret_5d", "y_5d", "is_flat", "label_end_date"]]
    samples = samples.reset_index(drop=True)
    samples["row"] = rows
    samples = labels.add_relative(samples)
    calendar = pd.DatetimeIndex(np.sort(c["date"].unique()))
    samples, bounds = splits.assign(samples, calendar, cfg)
    samples.insert(0, "sample_id", stable_sample_id(samples["stock_id"], samples["date"]))
    samples.insert(1, "xrow", np.arange(len(samples), dtype=np.int64))  # vị trí mẫu trong windows_X / macro_X
    if samples["sample_id"].duplicated().any():
        raise RuntimeError("sample_id trùng: đổi hàm băm")
    X = windows.build(c, ch, rows, cfg)
    return {"clean": c, "stats": stats, "feat": feat, "explain": expl, "samples": samples, "X": X,
            "channels": ch, "calendar": calendar, "bounds": bounds, "market": market}


def run(input_path, out_dir, cfg, market=None):
    R = build_all(pio.read_input(input_path), cfg, market)
    with atomic_dir(out_dir) as tmp_dir:
        R, folds = _write(R, input_path, tmp_dir, cfg, market)
    return R, folds


def _write(R, input_path, out_dir, cfg, market):
    c, feat, expl, samples, X = R["clean"], R["feat"], R["explain"], R["samples"], R["X"]
    folds = splits.walk_forward(samples, cfg)
    F = features.MODEL_FEATURES

    train_rows = samples.loc[samples["split"] == "train", "row"].to_numpy()
    sc_main = report.fit_scaler(feat.iloc[train_rows][F], cfg)
    sc_folds = {str(f["test_year"]): report.fit_scaler(feat.iloc[samples.loc[f["train_mask"], "row"]][F], cfg)
                for f in folds}
    Z = report.apply_scaler(feat[F], sc_main)
    feat_z = pd.concat([feat[["stock_id", "date"]], Z, feat[["m_orderbook", "m_foreign", "m_hilo", "m_mom"]]], axis=1)

    j = lambda name: os.path.join(out_dir, name)  # noqa: E731
    pio.write_parquet(c, j("ohlcv_clean.parquet"))
    pio.write_parquet(feat, j("features_raw.parquet"))
    pio.write_parquet(feat_z, j("features_z.parquet"))
    pio.write_parquet(expl, j("features_explain.parquet"))
    np.save(j("windows_X.npy"), X)
    pio.write_parquet(samples[["sample_id", "xrow", "row", "stock_id", "date", "y_5d", "y_5d_rel", "fwd_ret_5d", "is_flat",
                               "label_end_date", "split"]], j("samples_index.parquet"))
    wf_cfg = {**cfg["splits"]["walk_forward"], "test_years": [f["test_year"] for f in folds]}  # năm đã phân giải
    pio.write_json({"bounds": R["bounds"], "cfg": {**cfg["splits"], "walk_forward": wf_cfg},
                    "walk_forward": [{k: v for k, v in f.items() if not k.endswith("_mask")} for f in folds],
                    "counts": samples["split"].value_counts().sort_index().to_dict()}, j("splits.json"))
    pio.write_json({"main": sc_main, "folds": sc_folds, "method": cfg["scaler"]}, j("scaler.json"))
    pio.write_json(report.feature_selection(feat.iloc[train_rows][F], Z.iloc[train_rows], cfg),
                   j("feature_selection.json"))
    pio.write_text(report.dq_report(c, R["stats"], feat, samples, folds, R["bounds"],
                                            pd.to_datetime(cfg["clean"]["order_bad_dates"])), j("dq_report.md"))
    pio.write_text(features.data_dictionary_md(cfg), j("DATA_DICTIONARY.md"))
    shutil.copyfile(pio.path(cfg, "decisions"), j("DECISIONS.md"))
    n_cards, n_facts = phase2.build(R, cfg, out_dir)

    pio.write_json({"input": {"path": os.path.basename(input_path), "sha256": pio.sha256_file(input_path)},
                    "outputs": {p: pio.sha256_file(j(p)) for p in OUTPUTS + [phase2.evidence_name(cfg)]},
                    "config_sha256": pio.sha256_file(pio.CONFIG), "versions": report.versions(),
                    "seed": cfg["seed"], "n_samples": int(len(samples)), "windows_shape": list(X.shape),
                    "market": "ew" if market is None else market.name,
                    "evidence": {"cards": n_cards, "facts": n_facts}}, j("manifest.json"))
    return R, folds


def main():
    pio.utf8_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--config", default=None)
    ap.add_argument("--market", choices=["ew", "vnindex"], default="ew",
                    help="ew = TB đều các mã (mặc định, ghi out/); vnindex = ln(1 + ret VN-Index), ghi out_vnindex/ + so sánh")
    a = ap.parse_args()
    cfg = pio.load_config(a.config)
    np.random.seed(cfg["seed"])
    inp = a.input or pio.path(cfg, "final_csv")
    market = mkt.load_vnindex(cfg) if a.market == "vnindex" else None
    out = a.out or pio.path(cfg, "out_dir_vnindex" if market is not None else "out_dir")
    R, _ = run(inp, out, cfg, market)
    if market is not None:
        cmp = mkt.compare(R, cfg, inp)
        pio.write_json(cmp, os.path.join(out, "market_compare.json"))
        print(mkt.compare_text(cmp))
    s = R["samples"]
    print(f"Mẫu: {len(s):,} | windows {R['X'].shape} | split {s['split'].value_counts().to_dict()}")
    print(f"y_5d=1 {s.y_5d.mean():.2%} | is_flat {s.is_flat.mean():.2%} -> {os.path.abspath(out)}")


if __name__ == "__main__":
    main()
