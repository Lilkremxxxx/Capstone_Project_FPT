"""Nghiệm thu mục 10.4–10.6: rank IC, tỷ lệ nhãn, walk-forward HGB, tái lập, kiểm tra đầu vào.
python -m pipeline.acceptance [--input <csv>] [--out <dir>]
Kết quả: <out>/acceptance_report.md, <out>/acceptance_results.json (không nằm trong manifest).
"""
import argparse
import json
import os
import shutil
import sys
import tempfile

import numpy as np

from . import io as pio
from . import splits
from .features import MODEL_FEATURES
from .run import run


def rank_ic(feat, samples, calendar, cfg, offset=0):
    step, min_n = cfg["checks"]["ic_step"], cfg["checks"]["ic_min_names"]
    dates = set(calendar[offset::step])
    s = samples[samples["date"].isin(dates)]
    F = feat.iloc[s["row"].to_numpy()][MODEL_FEATURES].reset_index(drop=True)
    F["date"] = s["date"].to_numpy()
    F["fwd"] = s["fwd_ret_5d"].to_numpy()
    out = {}
    for col in MODEL_FEATURES:
        ics = np.array([g[col].rank().corr(g["fwd"].rank())
                        for _, g in F[["date", col, "fwd"]].dropna().groupby("date")
                        if len(g) >= min_n and g[col].nunique() > 1])
        out[col] = {"mean_ic": float(ics.mean()), "t": float(ics.mean() / ics.std(ddof=1) * np.sqrt(len(ics))),
                    "n_dates": int(len(ics))}
    return out


def hgb_walk_forward(feat, samples, cfg):
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import matthews_corrcoef, roc_auc_score
    X = feat.iloc[samples["row"].to_numpy()][MODEL_FEATURES].to_numpy(np.float64)
    y = samples["y_5d"].to_numpy()
    res = []
    for f in splits.walk_forward(samples, cfg):
        m = HistGradientBoostingClassifier(**cfg["checks"]["hgb"]).fit(X[f["train_mask"]], y[f["train_mask"]])
        p = m.predict_proba(X[f["test_mask"]])[:, 1]
        yt = y[f["test_mask"]]
        res.append({"test_year": f["test_year"], "n_train": f["n_train"], "n_test": f["n_test"],
                    "auc": float(roc_auc_score(yt, p)), "mcc": float(matthews_corrcoef(yt, p > cfg["checks"]["mcc_threshold"])),
                    "base_rate": float(yt.mean())})
    return res


def reproducible(input_path, out_dir, cfg):
    tmp = tempfile.mkdtemp()
    try:
        run(input_path, tmp, cfg)
        m1 = json.load(open(os.path.join(out_dir, "manifest.json"), encoding="utf-8"))["outputs"]
        m2 = json.load(open(os.path.join(tmp, "manifest.json"), encoding="utf-8"))["outputs"]
        return m1 == m2, [k for k in m1 if m1[k] != m2.get(k)]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    pio.utf8_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    cfg = pio.load_config()
    ref = cfg["checks"]["reference"]
    inp = a.input or pio.path(cfg, "final_csv")
    out = a.out or pio.path(cfg, "out_dir")
    R, _ = run(inp, out, cfg)
    s, feat, cal = R["samples"], R["feat"], R["calendar"]
    ic = rank_ic(feat, s, cal, cfg)
    ic_off = {o: {k: rank_ic(feat, s, cal, cfg, o)[k]["mean_ic"] for k in ref["ic"]}
              for o in range(cfg["checks"]["ic_step"])}
    wf = hgb_walk_forward(feat, s, cfg)
    same, diff = reproducible(inp, out, cfg)
    from validate_ohlcv import validate
    v_err, v_warn = validate(inp, cfg)

    lo = ref["n_samples_min"]  # số mẫu tăng theo dữ liệu mới, chỉ kiểm tra cận dưới
    ok = lambda b: "ĐẠT" if b else "KHÔNG ĐẠT"  # noqa: E731
    L = ["# Nghiệm thu (tự động)", "",
         f"- Mẫu hợp lệ: {len(s):,} (kỳ vọng ≥ {lo:,}) — {ok(len(s) >= lo)}",
         f"- y_5d=1: {s.y_5d.mean():.2%} (kỳ vọng ~{ref['y_rate']:.0%})",
         f"- is_flat: {s.is_flat.mean():.2%} (tham chiếu ~{ref['is_flat']:.1%}; xem DECISIONS D19)",
         f"- Tách tập: {s.split.value_counts().sort_index().to_dict()}",
         "", f"## Rank IC theo ngày (ngày cách {cfg['checks']['ic_step']} phiên, offset 0, mọi mẫu hợp lệ)", "",
         "| Feature | IC | t | Số ngày | Tham chiếu | Lệch | Kết luận |", "|---|---|---|---|---|---|---|"]
    for col in MODEL_FEATURES:
        r = ic[col]
        if col in ref["ic"]:
            d = r["mean_ic"] - ref["ic"][col]
            L.append(f"| {col} | {r['mean_ic']:+.4f} | {r['t']:+.2f} | {r['n_dates']} | {ref['ic'][col]:.3f} | "
                     f"{d:+.4f} | {'ĐẠT' if abs(d) <= ref['ic_tol'] else 'LỆCH'} |")
        else:
            L.append(f"| {col} | {r['mean_ic']:+.4f} | {r['t']:+.2f} | {r['n_dates']} | | | |")
    L += ["", "Độ nhạy theo offset ngày bắt đầu:", "", "| Offset | " + " | ".join(ref["ic"]) + " |",
          "|---|" + "---|" * len(ref["ic"])]
    for o, v in ic_off.items():
        L.append(f"| {o} | " + " | ".join(f"{v[k]:+.4f}" for k in ref["ic"]) + " |")
    L += ["", "## Walk-forward HistGradientBoosting (21 feature thô)", "",
          "| Năm test | Train | Test | Tỷ lệ tăng | AUC | MCC |", "|---|---|---|---|---|---|"]
    for r in wf:
        L.append(f"| {r['test_year']} | {r['n_train']} | {r['n_test']} | {r['base_rate']:.3f} | {r['auc']:.4f} | "
                 f"{r['mcc']:+.4f} |")
    # Fold năm dở dang (ít mẫu test, hoặc chỉ một lớp) chỉ báo cáo; gate dùng các fold đủ dữ liệu.
    full = [r for r in wf if r["n_test"] >= cfg["checks"]["wf_min_test"] and 0 < r["base_rate"] < 1]
    partial = [r["test_year"] for r in wf if r not in full]
    aucs, mccs = [r["auc"] for r in full], [r["mcc"] for r in full]
    auc_max = max(aucs, default=float("nan"))
    mcc_max = max(mccs, default=float("nan"))
    L += ["", f"Fold dùng để gate: {[r['test_year'] for r in full]}; bị loại (năm dở dang): {partial}", "",
          f"AUC TB {np.mean(aucs) if aucs else float('nan'):.4f} (kỳ vọng {ref['auc_range'][0]}–{ref['auc_range'][1]}; "
          f"> {ref['auc_leak']} = rò rỉ) — {'ĐẠT' if auc_max < ref['auc_leak'] else 'NGHI RÒ RỈ'}; "
          f"MCC max {mcc_max:+.4f} (kỳ vọng < {ref['mcc_max']}) — {ok(mcc_max < ref['mcc_max'])}",
          "", "## Tái lập & kiểm tra đầu vào", "",
          f"- Chạy lần 2, sha256 mọi đầu ra trùng nhau: {ok(same)} {diff if diff else ''}",
          f"- validate_ohlcv.py: {'SẠCH' if not v_err else v_err}; cảnh báo: {v_warn}"]
    txt = "\n".join(L) + "\n"
    pio.write_text(txt, os.path.join(out, "acceptance_report.md"))
    fails = [k for k, good in {
        "so_mau": len(s) >= lo, "fold_du_lieu": len(full) > 0,
        "auc_ro_ri": bool(aucs) and max(aucs) < ref["auc_leak"],
        "tai_lap": same, "validate": not v_err}.items() if not good]
    # MCC: chỉ báo cáo (quyết định của chủ dự án, không nới ngưỡng); không chặn xuất dữ liệu
    mcc_warn = [] if (bool(mccs) and max(mccs) < ref["mcc_max"]) else ["mcc"]
    pio.write_json({"rank_ic": ic, "rank_ic_offsets": ic_off, "walk_forward": wf, "reproducible": same,
                    "validate_errors": v_err, "fails": fails, "cảnh_báo_chỉ_báo_cáo": mcc_warn},
                   os.path.join(out, "acceptance_results.json"))
    print(txt)
    if mcc_warn:
        print("CẢNH BÁO (chỉ báo cáo, không chặn xuất):", mcc_warn)
    if fails:  # daily.py dựa vào mã thoát để không xuất DB / không báo thành công
        print("NGHIỆM THU KHÔNG ĐẠT:", fails)
        sys.exit(1)


if __name__ == "__main__":
    main()
