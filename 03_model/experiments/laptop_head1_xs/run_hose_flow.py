"""Công bố chính thức HOSE về dòng tiền: cổ phiếu quỹ, niêm yết bổ sung (NHAT_KY_LAPTOP.md §27).

python run_hose_flow.py  ->  results/laptop/head1_xs/hose_flow.csv
(cần News/v2/process/phase_8_official_risk_events/raw/hose/*.json: fetch_sources.py --only hose)
"""
import glob
import html
import json
import re

import numpy as np
import pandas as pd

import run_patterns as P
import run_xs as R

RAW = P.PH8.parent / "raw/hose"
HYP = {"H1_cpq_mua": 1, "H2_cpq_ban": -1, "H3_niem_yet_bs": -1}


def load_hose():
    rows = []
    for f in sorted(glob.glob(str(RAW / "*.json"))):
        t = f.split("/")[-1][:-5]
        for r in json.load(open(f, encoding="utf-8")):
            rows.append((t, r["postedDate"], html.unescape(r["title"]).lower()))
    d = pd.DataFrame(rows, columns=["ticker", "posted", "title"])
    d["time"] = pd.to_datetime(d["posted"], unit="s").dt.tz_localize("Asia/Ho_Chi_Minh")  # epoch giữ giờ địa phương
    cpq = d["title"].str.contains("cổ phiếu quỹ")
    d["H1_cpq_mua"] = cpq & d["title"].str.contains(r"\bmua\b") & ~d["title"].str.contains(r"\bbán\b")
    d["H2_cpq_ban"] = cpq & d["title"].str.contains(r"\bbán\b")
    d["H3_niem_yet_bs"] = d["title"].str.contains("niêm yết bổ sung|thay đổi niêm yết|thay đổi đăng ký niêm yết")
    return d


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    cal = np.sort(meta["date"].unique())
    d = load_hose()
    d["i"] = P.session_index(cal, d["time"])
    d = d[d["i"] < len(cal)]
    print({h: int(d[h].sum()) for h in HYP}, flush=True)
    W = P.window_flags(meta, raw, d, list(HYP))
    y_lab = meta["label_direction"].to_numpy()
    yr = meta["date"].dt.year.to_numpy()
    dates = meta["date"].to_numpy()
    up, dn = y_lab == 1, y_lab == 0
    tr = (meta["split"] == "train").to_numpy() & (meta["head1_mask"] == 1).to_numpy()
    base = up[tr].mean() - dn[tr].mean()
    fit, inner, ev = R.B.fold_split(meta, "Fval")
    evm = np.zeros(len(meta), bool)
    evm[ev] = True
    sp = pd.read_parquet(R.OUT / "preds" / "S_nt_Fval.parquet").set_index("sample_id")
    s_dir = np.full(len(meta), np.nan)
    s_dir[ev] = np.sign(sp.loc[meta["sample_id"].iloc[ev], "p_up"].to_numpy() - sp.loc[meta["sample_id"].iloc[ev], "p_down"].to_numpy())
    truth = np.where(up, 1, -1)
    out = []
    for h, s in HYP.items():
        m = W[h].to_numpy()
        rec = {"hyp": h, "dir": "UP" if s > 0 else "DOWN", "n_train": int((m & tr).sum()),
               "UP_train": round(up[m & tr].mean(), 4), "DOWN_train": round(dn[m & tr].mean(), 4),
               "edge_train": round(up[m & tr].mean() - dn[m & tr].mean() - base, 4)}
        yrs = {}
        for y in range(2020, 2025):
            k = m & tr & (yr == y)
            if k.sum() >= 10:
                yrs[y] = round(up[k].mean() - dn[k].mean() - (up[tr & (yr == y)].mean() - dn[tr & (yr == y)].mean()), 3)
        rec["edge_by_year"] = yrs
        rec["years_right"] = f"{sum(np.sign(v) == s for v in yrs.values())}/{len(yrs)}"
        sel = evm & m & np.isin(y_lab, [0, 1])
        rec["n_val_updown"] = int(sel.sum())
        if sel.sum():
            hit = (truth[sel] == s).astype(float)
            lo, hi = P.boot_ci(dates[sel], hit)
            rec |= {"acc_val": round(hit.mean(), 4), "ci_lo": round(0.5 + lo, 4), "ci_hi": round(0.5 + hi, 4),
                    "acc_S_nt_same": round((s_dir[sel] == truth[sel]).mean(), 4)}
        rec["supported"] = sum(np.sign(v) == s for v in yrs.values()) >= 4 and rec.get("acc_val", 0) > 0.5
        out.append(rec)
        print(rec, flush=True)
    pd.DataFrame(out).to_csv(R.OUT / "hose_flow.csv", index=False)


if __name__ == "__main__":
    main()
