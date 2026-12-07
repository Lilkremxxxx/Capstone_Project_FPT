"""Bảng head 1 cho các runs/preds_<hướng>.parquet trên một split.

python -m finstar_train.report --split val --base t0a t0a t0b t0c
"""
import argparse
import os

import pandas as pd
from scipy.stats import spearmanr

from . import data, features, metrics


def _ci(v, ci):
    return "—" if v != v else f"{v:+.4f} [{ci[0]:+.4f}, {ci[1]:+.4f}]"  # v != v: NaN (dự đoán hằng, không có IC)


def table(names, split, base=None, n_boot=1000, block=metrics.HORIZON):
    labels = data.load(["ohlcv_window"], splits=(split,))
    ohlcv = data.array(labels, "ohlcv_window")
    ohlcv_feats = features.ohlcv_features(ohlcv)
    labels["range_20"] = ohlcv_feats["range_20"].to_numpy()
    labels = labels.drop(columns="ohlcv_window")
    frames = {}
    for n in names:
        p = pd.read_parquet(os.path.join(data.RUNS, f"preds_{n}.parquet"))
        frames[n] = metrics.frame(p[p["split"] == split], labels)
        range_by_id = labels.set_index("sample_id")["range_20"]
        frames[n]["range_20"] = frames[n]["sample_id"].map(range_by_id)
    head = ("| Hướng | n (ngày) | Acc (luôn UP) | Macro-F1 [CI 95%] | MCC [CI 95%] | AUC up / down | "
            "Rank-IC theo ngày [CI 95%] (t chỉnh chồng nhãn) | L-S gộp / ròng (điểm %) |")
    lines = [head, "|---" * 8 + "|"]
    delta = ["", f"**Bootstrap cặp so với `{base}`** (cùng các ngày lấy mẫu):", "",
             "| Hướng | ΔMCC [CI 95%] | ΔMacro-F1 [CI 95%] | ΔRank-IC [CI 95%] | ΔAUC chiều [CI 95%] |", "|---|---|---|---|---|"]
    split_tab = ["", "**Tách MCC**: FLAT/còn lại (≈ đoán biến động) và chiều UP/DOWN trên mẫu không FLAT. "
                 "ρ = Spearman(p_flat, −range_20): gần 1 nghĩa là p_flat chủ yếu là độ biến động.", "",
                 "| Hướng | AUC FLAT | AUC chiều [CI 95%] | MCC chiều | ρ(p_flat, −range_20) |", "|---|---|---|---|---|"]
    recall = ["", "| Hướng | Recall FLAT / DOWN / UP | Log-loss |", "|---|---|---|"]
    pts = {}
    for n, d in frames.items():
        pts[n] = metrics.point(d)
    for n, d in frames.items():
        pt, ci = pts[n], metrics.bootstrap(d, n=n_boot, block=block)
        lines.append(f"| {n} | {pt['n']} ({pt['n_days']}) | {pt['acc']:.4f} ({pt['acc_always_up']:.4f}) | "
                     f"{_ci(pt['macro_f1'], ci['macro_f1'])} | {_ci(pt['mcc'], ci['mcc'])} | "
                     f"{pt['auc_up']:.4f} / {pt['auc_down']:.4f} | {_ci(pt['rank_ic'], ci['rank_ic'])} ({pt['rank_ic_t']:.2f}) | "
                     f"{pt['ls_gross']:+.3f} / {pt['ls_net']:+.3f} |")
        rho = spearmanr(d["p_flat"], -d["range_20"]).statistic if d["p_flat"].nunique() > 1 else float("nan")
        split_tab.append(f"| {n} | {pt['auc_flat']:.3f} | {_ci(pt['auc_dir'], ci['auc_dir'])} | {pt['mcc_dir']:+.3f} | {rho:+.3f} |")
        recall.append(f"| {n} | {pt['recall_flat']:.3f} / {pt['recall_down']:.3f} / {pt['recall_up']:.3f} | {pt['logloss']:.4f} |")
        if base and n != base:
            dc, b = metrics.bootstrap(d, frames[base], n=n_boot, block=block), pts[base]
            delta.append(f"| {n} | {_ci(pt['mcc'] - b['mcc'], dc['mcc'])} | {_ci(pt['macro_f1'] - b['macro_f1'], dc['macro_f1'])} | "
                         f"{_ci(pt['rank_ic'] - b['rank_ic'], dc['rank_ic'])} | {_ci(pt['auc_dir'] - b['auc_dir'], dc['auc_dir'])} |")
    note = (f"Split `{split}`, bootstrap {n_boot} lần lấy mẫu lại theo khối {block} ngày liền nhau (nhãn {metrics.HORIZON} phiên "
            f"chồng nhau), seed 0; t của Rank-IC đã chia √{metrics.HORIZON}. "
            f"L-S: top − bottom quintile theo `pred_excess` mỗi ngày (v4: bỏ mã đóng cửa ở trần/sàn ngày t), "
            f"ròng = trừ {2 * metrics.FEE_PER_LEG} điểm % phí hai chân.")
    out = lines + recall + split_tab + (delta if base and len(names) > 1 else []) + ["", note]
    return "\n".join(out), pts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--split", default="val", choices=data.SPLITS)
    ap.add_argument("--base")
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--block", type=int, default=metrics.HORIZON)
    ap.add_argument("--out")
    a = ap.parse_args()
    md, _ = table(a.names, a.split, a.base, a.n_boot, a.block)
    print(md)
    if a.out:
        os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
        open(a.out, "w", encoding="utf-8").write(md + "\n")


if __name__ == "__main__":
    main()
