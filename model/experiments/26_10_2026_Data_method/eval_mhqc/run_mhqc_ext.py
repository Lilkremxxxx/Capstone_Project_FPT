"""MHQc (model head 1 tốt nhất, NHAT_KY_LAPTOP.md §34b) có / không thêm 15 cột ext_* (26_10_2026_Data_method).

Dùng lại đúng code laptop (Seperate_task/laptop_head1_xs): nhãn đã sửa h = 1..5 (run_mh_ext.labels), train lại đầu
mỗi quý (run_rolling.rolling), 5 seed, không cột ticker, ob_lag1; điểm = TB hạng trong ngày của (p_up − p_down) 5 kỳ hạn.
Chỉ dev 3 fold (F2023, F2024, Fval); test không đọc. Luật chốt trước: RESULTS.md.

python run_mhqc_ext.py [--variants MHQc MHQc_ext]  ->  eval_mhqc/{auc.csv, paired.csv, preds/<variant>_<fold>.parquet}
"""
import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DM = HERE.parent
CODE = DM.parent / "laptop_head1_xs"  # model/experiments/laptop_head1_xs
os.environ.setdefault("FINSTAR_PARQUET", str(DM / "base" / "ready_to_train_v4_4.parquet"))
sys.path.insert(0, str(CODE))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import run_mh_ext as MX  # noqa: E402
import run_rolling as RR  # noqa: E402
import run_xs as R  # noqa: E402

LAPTOP_MHQC = {"F2023": 0.564, "F2024": 0.545, "Fval": 0.575}  # HANDOFF mục 2, để kiểm tái lập


def mhq(F, L, meta, fold, ev):
    d = meta["date"].to_numpy()[ev]
    ranks = []
    for h in range(1, 6):
        y = np.searchsorted(R.B.CLASSES, np.where(L[h] == -9, -1, L[h]))
        P = RR.rolling(F, y, ["sector"], meta, fold, ev, valid=L[h] != -9)
        ranks.append(pd.Series(P[:, 2] - P[:, 1]).groupby(d).rank(pct=True).to_numpy())
    return np.mean(ranks, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="+", default=["MHQc", "MHQc_ext", "MHQc_live"])
    a = ap.parse_args()
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F0 = X.drop(columns=["ticker"])
    ext = pd.read_parquet(DM / "merged" / "ext_features.parquet").set_index("sample_id")
    assert meta["sample_id"].isin(ext.index).all()
    ext = ext.loc[meta["sample_id"]].reset_index(drop=True)
    ext.index = F0.index
    live = [c for c in F0.columns if not (c.startswith("tab_") or c.startswith("macro.mt_"))]  # RESULTS.md: 14 cột không dựng được cho phiên mới
    assert len(live) == F0.shape[1] - 14, F0.shape
    feats = {"MHQc": F0, "MHQc_ext": pd.concat([F0, ext], axis=1), "MHQc_live": F0[live]}
    for k in a.variants:
        R.XS.assert_allowed(feats[k].columns)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sigma_idio60"], filters=R.B.NO_TEST)["sigma_idio60"]
    sig.index = meta.index
    L = MX.labels(meta, MX.daily(meta, raw), sig, (1, 2, 3, 4, 5), False)
    y5, dates, ids = meta["label_direction"].to_numpy(), meta["date"].to_numpy(), meta["sample_id"].to_numpy()
    (HERE / "preds").mkdir(exist_ok=True)
    rows, prows = [], []
    for fold in R.B.FOLDS:
        ev = R.B.fold_split(meta, fold)[2]
        sc = {}
        for k in a.variants:
            p = HERE / "preds" / f"{k}_{fold}.parquet"
            if p.exists():  # chạy lại thì dùng điểm đã có
                q = pd.read_parquet(p)
                assert q["sample_id"].tolist() == ids[ev].tolist()
                sc[k] = q["score"].to_numpy()
            else:
                print(f"== {k} {fold} {feats[k].shape}", flush=True)
                sc[k] = mhq(feats[k], L, meta, fold, ev)
                pd.DataFrame({"sample_id": ids[ev], "score": sc[k]}).to_parquet(p, index=False)
            rows.append({"variant": k, "fold": fold, "AUC": round(R.auc_s(y5[ev], sc[k]), 5), "n_feat": feats[k].shape[1]})
            print(rows[-1], flush=True)
        for k in [v for v in sc if v != "MHQc" and "MHQc" in sc]:
            lo, hi = R.paired_boot(y5[ev], dates[ev], sc[k], sc["MHQc"])
            auc_k = R.auc_s(y5[ev], sc[k])
            auc_base = R.auc_s(y5[ev], sc["MHQc"])
            prows.append({"variant": k, "vs": "MHQc", "fold": fold,
                          "d_auc": round(auc_k - auc_base, 5),
                          "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
            print(prows[-1], flush=True)
    auc_df = pd.DataFrame(rows)
    t = auc_df.pivot(index="variant", columns="fold", values="AUC")
    t = t[R.B.FOLDS]
    t["mean"] = t.mean(1)
    t.loc["laptop_MHQc"] = [*LAPTOP_MHQC.values(), np.mean(list(LAPTOP_MHQC.values()))]
    pd.DataFrame(rows).to_csv(HERE / "auc.csv", index=False)
    print(t.round(4))
    if prows:
        p = pd.DataFrame(prows)
        p.to_csv(HERE / "paired.csv", index=False)
        print(p.to_string(index=False))
        for k, g in p.groupby("variant"):
            m, n = g.d_auc.mean(), (g.d_auc > 0).sum()
            ok = m >= -0.005 if k == "MHQc_live" else (m >= 0.005 and n >= 2)  # live: không kém hơn; ext: luật §10
            print(f"{k}: TB d_auc {m:+.4f}, tốt hơn {n}/3 fold -> {'ĐẠT' if ok else 'KHÔNG ĐẠT'}")


if __name__ == "__main__":
    os.sys.stdout.reconfigure(encoding="utf-8")
    main()
