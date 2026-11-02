"""Chuyên gia giá trần / giá sàn (NHAT_KY_LAPTOP.md §30).

python run_limits.py  ->  results/laptop/head1_xs/limits.csv
"""
import numpy as np
import pandas as pd

import run_patterns as P
import run_xs as R

HYP = {"F1_san": -1, "F2_san_kep": -1, "F3_tran": 1}


def main():
    meta = R.load_all("ob_lag1")[0]
    raw = R.load_all("ob_lag1")[2]
    d = pd.DataFrame({"ticker": raw["ticker"].to_numpy(), "date": meta["date"].to_numpy(),
                      "r": raw["raw_close"].to_numpy() / raw["raw_ref_price"].to_numpy() - 1}, index=meta.index)
    d["rx"] = d["r"].clip(-0.2, 0.2) - d.groupby("date")["r"].transform("median")
    d = d.sort_values(["ticker", "date"])
    g = d.groupby("ticker")
    d["F1_san"] = d["r"] <= -0.065
    d["F2_san_kep"] = d["F1_san"] & g["F1_san"].shift(1, fill_value=False)
    d["F3_tran"] = d["r"] >= 0.065
    for k in range(1, 6):
        d[f"d{k}"] = g["rx"].shift(-k)
    d = d.loc[meta.index]
    y_lab = meta["label_direction"].to_numpy()
    yr = meta["date"].dt.year.to_numpy()
    dates = meta["date"].to_numpy()
    up, dn = y_lab == 1, y_lab == 0
    tr = (meta["split"] == "train").to_numpy() & (meta["head1_mask"] == 1).to_numpy()
    ev = R.B.fold_split(meta, "Fval")[2]
    evm = np.zeros(len(meta), bool)
    evm[ev] = True
    sp = pd.read_parquet(R.OUT / "preds" / "S_nt_Fval.parquet").set_index("sample_id")
    s_dir = np.full(len(meta), np.nan)
    s_dir[ev] = np.sign(sp.loc[meta["sample_id"].iloc[ev], "p_up"].to_numpy() - sp.loc[meta["sample_id"].iloc[ev], "p_down"].to_numpy())
    truth = np.where(up, 1, -1)
    out = []
    for h, s in HYP.items():
        m = d[h].to_numpy()
        yrs = {}
        for y in range(2020, 2025):
            k, b = m & tr & (yr == y), tr & (yr == y)
            if k.sum() >= 10:
                yrs[y] = round(up[k].mean() - dn[k].mean() - (up[b].mean() - dn[b].mean()), 3)
        rec = {"hyp": h, "dir": "UP" if s > 0 else "DOWN", "n_train": int((m & tr).sum()), "UP_train": round(up[m & tr].mean(), 4),
               "DOWN_train": round(dn[m & tr].mean(), 4), "edge_by_year": yrs, "years_right": f"{sum(np.sign(v) == s for v in yrs.values())}/{len(yrs)}",
               "excess_day_train_pp": [round(100 * d.loc[m & tr, f"d{k}"].mean(), 2) for k in range(1, 6)],
               "excess_day_val_pp": [round(100 * d.loc[m & evm, f"d{k}"].mean(), 2) for k in range(1, 6)]}
        sel = evm & m & np.isin(y_lab, [0, 1])
        rec["n_val_updown"] = int(sel.sum())
        if sel.sum():
            hit = (truth[sel] == s).astype(float)
            lo, hi = P.boot_ci(dates[sel], hit)
            rec |= {"acc_val": round(hit.mean(), 4), "ci_lo": round(0.5 + lo, 4), "ci_hi": round(0.5 + hi, 4),
                    "acc_S_nt_same": round((s_dir[sel] == truth[sel]).mean(), 4)}
        need = 3 if h == "F2_san_kep" else 4
        rec["supported"] = bool(sum(np.sign(v) == s for v in yrs.values()) >= need and rec.get("acc_val", 0) > 0.5
                                and rec.get("acc_val", 0) > rec.get("acc_S_nt_same", 1))
        out.append(rec)
        print(rec, flush=True)
    pd.DataFrame(out).to_csv(R.OUT / "limits.csv", index=False)


if __name__ == "__main__":
    main()
