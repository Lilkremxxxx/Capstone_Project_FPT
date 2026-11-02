"""Danh mục long-only top 20%, giữ 5 phiên, trừ phí (NHAT_KY_LAPTOP.md §19), từ dự báo đã có.

python backtest.py  ->  results/laptop/head1_xs/backtest.csv
"""
import numpy as np
import pandas as pd

import run_xs as R

TOP, H = 0.2, 5
COSTS = (0.4, 0.2)  # % khứ hồi
HB = R.TASK / "results/laptop/head1"


def scores(name, fold, ids):
    if name == "PatchTST":
        P = np.mean([pd.read_parquet(HB / f"preds_cls_patchtst_ob_lag1_s{s}_{fold}.parquet").set_index("sample_id")
                     .loc[ids, ["p_flat", "p_down", "p_up"]].to_numpy() for s in range(5)], axis=0)
        return P[:, 2] - P[:, 1]
    return pd.read_parquet(R.OUT / "preds" / f"{name}_{fold}.parquet").set_index("sample_id").loc[ids, "pred_excess"].to_numpy()


def run(d, cost):
    """d: date, ticker, score, fwd (điểm %). Trả chuỗi lợi suất vượt mốc (điểm %) của từng kỳ, gộp 5 offset."""
    days = np.sort(d["date"].unique())
    res = []
    for off in range(H):
        prev, rows = set(), []
        for t in days[off::H]:
            g = d[d["date"] == t]
            k = max(1, int(round(TOP * len(g))))
            pick = g.nlargest(k, "score")
            hold = set(pick["ticker"])
            turnover = 1.0 if not prev else len(hold - prev) / len(hold)
            r = pick["fwd"].mean() - cost * turnover
            rows.append({"date": t, "offset": off, "port": r, "bench": g["fwd"].mean(), "turnover": turnover})
            prev = hold
        res.append(pd.DataFrame(rows))
    return pd.concat(res)


def main():
    meta = R.load_all("ob_lag1")[0]
    fwd = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "forward_return_5d", "ticker"], filters=R.B.NO_TEST).set_index("sample_id")
    out = []
    for fold in R.B.FOLDS:
        fit, inner, ev = R.B.fold_split(meta, fold)
        ids = meta["sample_id"].to_numpy()[ev]
        base = pd.DataFrame({"date": meta["date"].to_numpy()[ev], "ticker": fwd.loc[ids, "ticker"].to_numpy(),
                             "fwd": fwd.loc[ids, "forward_return_5d"].to_numpy()})
        X = R.load_all("ob_lag1")[1]
        names = ["A_ob", "S_nt", "Q_nt", "E_Q", "ENS2", "PatchTST", "momentum5"]
        for name in names:
            sc = X["tech.ret5"].to_numpy()[ev] if name == "momentum5" else scores(name, fold, ids)
            d = base.assign(score=np.nan_to_num(sc, nan=-np.inf))
            for cost in COSTS:
                r = run(d, cost)
                ex = r["port"] - r["bench"]
                per = ex.groupby(r["offset"]).agg(["mean", "std", "count"])
                t = (per["mean"] / per["std"] * np.sqrt(per["count"])).mean()
                out.append({"model": name, "fold": fold, "cost_pct": cost, "excess_per_5d_pct": round(ex.mean(), 3),
                            "excess_annual_pct": round(ex.mean() * 50, 1), "sharpe_excess": round(ex.mean() / ex.std() * np.sqrt(50), 2),
                            "win_rate": round((ex > 0).mean(), 3), "t_stat": round(t, 2), "turnover": round(r["turnover"].mean(), 2),
                            "bench_annual_pct": round(r["bench"].mean() * 50, 1), "n_periods": len(r) // H})
                print(out[-1], flush=True)
    o = pd.DataFrame(out)
    o.to_csv(R.OUT / "backtest.csv", index=False)
    for cost in COSTS:
        t = o[o.cost_pct == cost].pivot(index="model", columns="fold", values="excess_annual_pct")[["F2023", "F2024", "Fval"]]
        s = o[o.cost_pct == cost].pivot(index="model", columns="fold", values="sharpe_excess")[["F2023", "F2024", "Fval"]]
        print(f"\nphí {cost}%: lợi suất vượt rổ 48 mã, %/năm  |  Sharpe phần vượt")
        print(t.join(s, rsuffix="_sh").to_string())


if __name__ == "__main__":
    main()
