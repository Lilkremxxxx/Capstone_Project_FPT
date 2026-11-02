"""Harmonised head-1 benchmark on the 3 DEV folds only (F2023, F2024, Fval).

Never reads test rows: labels and tokens are filtered to split in {train, val} at parquet read
time, and no *_Ftest file exists in the input folders. Bootstrap = fixed 5-session blocks,
1,000 draws, seed 0, same draws for every model (project convention, run_xs.paired_boot).
Every score is converted to its within-day percentile rank before scoring.
"""
import os
import numpy as np, pandas as pd, pyarrow.parquet as pq
from sklearn.metrics import f1_score, log_loss, matthews_corrcoef, roc_auc_score
from scipy.stats import rankdata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "D:/Learning/FPT/Semester 9/AI Capstone/New_method_training"
TABLE = f"{ROOT}/26_10_2026_Data_method/base/ready_to_train_v4_4.parquet"
TOK = f"{ROOT}/Seperate_task/data/token_features_v3_oblag1/token_features.parquet"
FOLDS = ["F2023", "F2024", "Fval"]
N, SEED = 1000, 0
MODELS = {  # name -> file stem
    "A_ob": "A_ob", "S_nt": "S_nt", "Q_nt": "Q_nt", "MHc": "XMH", "MHQc": "MHQc", "MHQc_live": "MHQc_live",
    "E_MHQc": "E_MHQc", "E_Q": "E_Q", "ENS2": "ENS2", "DE_MH": "DE_MH", "STACK_EQ": "STACK_EQ",
    "MHX": "MHX", "MHS": "MHS", "MHB": "MHB", "NN_NUM": "NN_NUM", "NN_NEWS": "NN_NEWS",
    "PatchTST_ens5": "n:preds_cls_patchtst_ob_lag1_ens5", "GroupsOnly_ens5": "n:preds_cls_heavy_groups_only_ob_lag1_ens5",
}


def load_labels():
    cols = ["sample_id", "ticker", "date", "split", "label_direction", "excess_return_5d", "limit_lock_t", "head1_mask"]
    t = pq.read_table(TABLE, columns=cols, filters=[("split", "in", ["train", "val"])]).to_pandas()
    assert set(t.split) <= {"train", "val"}
    return t.drop(columns="split")


def load_mom():
    t = pq.read_table(TOK, columns=["sample_id", "split", "tech"], filters=[("split", "in", ["train", "val"])]).to_pandas()
    t["mom5"] = [float(v[4]) for v in t.tech]  # tech[4] = ret5, token_spec.json
    return t[["sample_id", "mom5"]]


def read_pred(stem, fold):
    path = f"{HERE}/neural/{stem[2:]}_{fold}.parquet" if stem.startswith("n:") else f"{HERE}/preds/{stem}_{fold}.parquet"
    return pd.read_parquet(path)


def score_of(p):
    return p["score"].to_numpy() if "score" in p else (p["p_up"] - p["p_down"]).to_numpy()


def fast_auc(y, s):
    r = rankdata(s)
    n1 = y.sum()
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))


def daily_ic(df, col):
    v = []
    for _, g in df.groupby("date"):
        if len(g) >= 5 and g[col].nunique() > 1:
            v.append(g[col].rank().corr(g["excess_return_5d"].rank()))
    return np.array(v)


def spread_series(df, col):
    rows = {}
    for d, g in df[df.limit_lock_t == 0].groupby("date"):
        k = max(1, round(0.2 * len(g)))
        g = g.sort_values(col, kind="mergesort")
        rows[d] = (g.tail(k).excess_return_5d.mean() - g.head(k).excess_return_5d.mean(), set(g.tail(k).ticker), set(g.head(k).ticker))
    return rows


def portfolio(rows):
    """Non-overlapping 5-session rebalancing, averaged over the 5 start offsets."""
    days = sorted(rows)
    sh, mdd, to = [], [], []
    for off in range(5):
        sel = days[off::5]
        x = np.array([rows[d][0] for d in sel])
        sh.append(x.mean() / x.std(ddof=1) * np.sqrt(50))
        c = np.cumsum(x)
        mdd.append((np.maximum.accumulate(c) - c).max())
        for a, b in zip(sel[:-1], sel[1:]):
            to.append(1 - len(rows[a][1] & rows[b][1]) / len(rows[b][1]))
            to.append(1 - len(rows[a][2] & rows[b][2]) / len(rows[b][2]))
    return float(np.mean(sh)), float(np.mean(mdd)), float(np.mean(to))


def block_mean_ci(x):
    b = np.arange(len(x)) // 5
    idx = [np.flatnonzero(b == q) for q in range(b.max() + 1)]
    rng = np.random.default_rng(SEED)
    v = [x[np.concatenate([idx[q] for q in rng.integers(0, len(idx), len(idx))])].mean() for _ in range(N)]
    return float(np.quantile(v, .025)), float(np.quantile(v, .975))


def main():
    lab, tok = load_labels(), load_mom()
    out, boots, paired, sel = [], {}, [], []
    for fold in FOLDS:
        base = read_pred("MHQc", fold)[["sample_id"]].merge(lab, on="sample_id", validate="1:1")
        base = base[base.head1_mask == 1].sort_values(["date", "ticker"]).reset_index(drop=True)
        days = np.sort(base.date.unique())
        blk = np.searchsorted(days, base.date.to_numpy()) // 5
        nf = base.label_direction.to_numpy() != -1
        idx = [np.flatnonzero((blk == b) & nf) for b in range(blk.max() + 1)]
        rng = np.random.default_rng(SEED)
        draws = [np.concatenate([idx[b] for b in rng.integers(0, len(idx), len(idx))]) for _ in range(N)]
        y = base.label_direction.to_numpy() == 1
        print(fold, len(base), len(days), base.label_direction.value_counts(normalize=True).round(4).to_dict(), flush=True)
        df = base.merge(tok, on="sample_id", how="left")
        df["r_MOM5"] = df.groupby("date")["mom5"].rank(pct=True)
        names, rawp = ["MOM5"], {}
        for name, stem in MODELS.items():
            p = read_pred(stem, fold).drop_duplicates("sample_id")
            m = df[["sample_id"]].merge(p, on="sample_id", how="left", validate="1:1")
            df["raw_" + name] = score_of(m)
            assert df["raw_" + name].notna().all(), name
            df["r_" + name] = df.groupby("date")["raw_" + name].rank(pct=True)
            names.append(name)
            if "p_up" in p:
                rawp[name] = m[["p_flat", "p_down", "p_up"]].to_numpy()
        for name in names:
            s = df["r_" + name].fillna(0.5).to_numpy()
            a = fast_auc(y[nf], s[nf])
            b = np.array([fast_auc(y[ii], s[ii]) for ii in draws])
            boots[(fold, name)] = b
            ic = daily_ic(df, "r_" + name)
            rows = spread_series(df, "r_" + name)
            sp = np.array([rows[d][0] for d in sorted(rows)])
            sharpe, mdd, turn = portfolio(rows)
            ic_lo, ic_hi = block_mean_ci(ic)
            ls_lo, ls_hi = block_mean_ci(sp)
            rec = dict(fold=fold, model=name, n=len(df), days=len(days), auc=a, auc_lo=np.quantile(b, .025), auc_hi=np.quantile(b, .975),
                       ic=ic.mean(), ic_std=ic.std(ddof=1), icir=ic.mean() / ic.std(ddof=1), ic_t=ic.mean() / ic.std(ddof=1) * np.sqrt(len(ic) / 5),
                       ic_lo=ic_lo, ic_hi=ic_hi, ic_pos=float((ic > 0).mean()), ls=sp.mean(), ls_lo=ls_lo, ls_hi=ls_hi, sharpe=sharpe, mdd=mdd,
                       turnover=turn, breakeven_rt=sp.mean() / (2 * turn))
            if "raw_" + name in df:
                rec["auc_raw"] = roc_auc_score(y[nf], df["raw_" + name].to_numpy()[nf])
            if name in rawp:
                P = rawp[name] / rawp[name].sum(1, keepdims=True)
                yy = df.label_direction.map({-1: 0, 0: 1, 1: 2}).to_numpy()
                pred = P.argmax(1)
                rec.update(acc=float((pred == yy).mean()), mcc=matthews_corrcoef(yy, pred), macro_f1=f1_score(yy, pred, average="macro"),
                           logloss=log_loss(yy, np.clip(P, 1e-7, 1), labels=[0, 1, 2]))
            out.append(rec)
            print(f"{fold} {name:16s} AUC {a:.4f} [{rec['auc_lo']:.3f};{rec['auc_hi']:.3f}] raw {rec.get('auc_raw', float('nan')):.4f} IC {rec['ic']:+.4f} t {rec['ic_t']:+.2f} LS {rec['ls']:+.3f} Sh {sharpe:+.2f}", flush=True)
        for other in names:
            d = boots[(fold, "MHQc")] - boots[(fold, other)]
            paired.append(dict(fold=fold, model=other, d=float(np.mean(d)), d_lo=float(np.quantile(d, .025)), d_hi=float(np.quantile(d, .975))))
        # selective prediction curve of the final model (out-of-sample dev scores)
        r = df["r_MHQc"].to_numpy()
        c = np.abs(r - .5)
        for cov in [1.0, .8, .6, .4, .2]:
            k = c >= np.quantile(c, 1 - cov)
            m2 = k & nf
            sel.append(dict(fold=fold, coverage=cov, n=int(k.sum()), n_nf=int(m2.sum()), auc=fast_auc(y[m2], r[m2]), hit=float(((r > .5)[m2] == y[m2]).mean())))
    r = pd.DataFrame(out)
    r.to_csv(f"{HERE}/bench_dev.csv", index=False)
    pd.DataFrame(paired).to_csv(f"{HERE}/bench_paired.csv", index=False)
    pd.DataFrame(sel).to_csv(f"{HERE}/bench_selective.csv", index=False)
    agg = []
    for name in r.model.unique():
        b = np.mean([boots[(f, name)] for f in FOLDS], axis=0)
        dd = np.mean([boots[(f, "MHQc")] - boots[(f, name)] for f in FOLDS], axis=0)
        g = r[r.model == name]
        agg.append(dict(model=name, auc=g.auc.mean(), lo=np.quantile(b, .025), hi=np.quantile(b, .975), worst=g.auc.min(), ic=g.ic.mean(),
                        ls=g.ls.mean(), dMHQc=-np.mean(dd), d_lo=-np.quantile(dd, .975), d_hi=-np.quantile(dd, .025)))
    a = pd.DataFrame(agg).sort_values("auc", ascending=False)
    a.to_csv(f"{HERE}/bench_mean.csv", index=False)
    print(a.round(4).to_string())


if __name__ == "__main__":
    main()
