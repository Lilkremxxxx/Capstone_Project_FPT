"""Thước đo head 1 cho mọi hướng: phân loại 3 lớp, Rank-IC theo ngày, long-short, bootstrap lấy mẫu lại theo ngày."""
import warnings

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import log_loss, roc_auc_score

FEE_PER_LEG = 0.4  # điểm %: phí mua 0,15 + phí bán 0,15 + thuế bán 0,1 cho một vòng giữ 5 phiên
QUINTILE = 0.2
HORIZON = 5  # nhãn 5 phiên chồng nhau: ngày liền kề không độc lập -> bootstrap theo khối HORIZON ngày, t chia √HORIZON
PCOLS = ["p_flat", "p_down", "p_up"]


def frame(preds, labels):
    """Ghép dự đoán với nhãn theo sample_id; giữ thứ tự (date, ticker) để bootstrap ổn định."""
    cols = ["sample_id", "date", "ticker", "split", "y", "excess_return_5d"] + [c for c in ["limit_lock_t"] if c in labels]
    d = preds.drop(columns=["split"]).merge(labels[cols], on="sample_id", how="inner", validate="one_to_one")
    assert len(d) == len(preds), "có sample_id trong preds không có nhãn"
    return d.sort_values(["date", "ticker"]).reset_index(drop=True)


def _cm(y, yhat):
    return np.bincount(y * 3 + yhat, minlength=9).reshape(3, 3).astype(float)


def mcc(cm):
    t, p, c, s = cm.sum(1), cm.sum(0), np.trace(cm), cm.sum()
    den = np.sqrt((s * s - p @ p) * (s * s - t @ t))
    return float((c * s - t @ p) / den) if den > 0 else 0.0


def macro_f1(cm):
    tp, t, p = np.diag(cm), cm.sum(1), cm.sum(0)
    t_plus_p = t + p
    f1_per_class = np.where(t_plus_p > 0, 2 * tp / np.maximum(t_plus_p, 1e-12), 0.0)
    return float(np.mean(f1_per_class))


def daily(d):
    """Mỗi ngày: Rank-IC (Spearman pred_excess vs excess) và chênh lệch top − bottom quintile (điểm %)."""
    out = []
    for date, g in d.groupby("date", sort=True):
        x, r = g["pred_excess"].to_numpy(), g["excess_return_5d"].to_numpy()
        if len(g) < 5 or np.ptp(x) == 0:
            out.append((date, np.nan, np.nan))
            continue
        ic = spearmanr(x, r).statistic
        if "limit_lock_t" in g:  # v4: đóng cửa ở trần/sàn ngày t thì không mua/bán được ở giá đó -> không vào long-short
            g = g[g["limit_lock_t"] == 0]
            x, r = g["pred_excess"].to_numpy(), g["excess_return_5d"].to_numpy()
        if len(g) < 5:
            out.append((date, ic, np.nan))
            continue
        k = int(round(len(g) * QUINTILE))  # số mã mỗi quintile
        k = max(1, k)
        order = np.argsort(x, kind="stable")
        top_mean = r[order[-k:]].mean()
        bottom_mean = r[order[:k]].mean()
        out.append((date, ic, top_mean - bottom_mean))
    return pd.DataFrame(out, columns=["date", "ic", "ls"]).set_index("date")


def point(d):
    y, P = d["y"].to_numpy(), d[PCOLS].to_numpy()
    cm = _cm(y, P.argmax(1))
    day = daily(d)
    ic = day["ic"].dropna()
    correct = np.diag(cm)
    n_true = np.maximum(cm.sum(1), 1)
    rec = correct / n_true
    P_clip = np.clip(P, 1e-7, 1)
    P_norm = P_clip / P_clip.sum(1, keepdims=True)
    logloss = float(log_loss(y, P_norm, labels=[0, 1, 2]))
    if len(ic):
        rank_ic = float(ic.mean())
    else:
        rank_ic = np.nan
    if len(ic) > 2 and ic.std() > 0:
        rank_ic_t = float(ic.mean() / ic.std(ddof=1) * np.sqrt(len(ic) / HORIZON))
    else:
        rank_ic_t = np.nan
    ls_mean = day["ls"].mean()
    res = dict(n=len(d), n_days=d["date"].nunique(), acc=float(np.trace(cm) / cm.sum()),
               acc_always_up=float((y == 2).mean()), macro_f1=macro_f1(cm), mcc=mcc(cm),
               recall_flat=rec[0], recall_down=rec[1], recall_up=rec[2],
               logloss=logloss, rank_ic=rank_ic, rank_ic_t=rank_ic_t,
               ls_gross=float(ls_mean), ls_net=float(ls_mean - 2 * FEE_PER_LEG))
    for k, cls in ((2, "up"), (1, "down")):
        res[f"auc_{cls}"] = float(roc_auc_score(y == k, P[:, k])) if np.ptp(P[:, k]) > 0 else 0.5
    # tách MCC: phần "đoán FLAT" (thực chất là đoán biến động) và phần "đoán chiều" trên các mẫu không FLAT
    res["auc_flat"] = _auc(y == 0, P[:, 0])
    nf, s = y != 0, P[:, 2] - P[:, 1]
    res["auc_dir"] = _auc(y[nf] == 2, s[nf])
    res["mcc_dir"] = mcc(_cm((y[nf] == 2).astype(int), (s[nf] > 0).astype(int)))
    return res


def _auc(t, s):
    return float(roc_auc_score(t, s)) if 0 < t.sum() < len(t) and np.ptp(s) > 0 else 0.5


def bootstrap(d, other=None, n=1000, seed=0, block=HORIZON):
    """CI 95% cho MCC, macro-F1, acc, Rank-IC, AUC chiều (UP/DOWN trên mẫu không FLAT), lấy mẫu lại theo khối `block` ngày
    liền nhau (block = 1: theo từng ngày). Có `other` (cùng sample_id) thì trả hiệu d − other trên cùng các ngày (bootstrap cặp)."""
    frames = [d] if other is None else [d, other.set_index("sample_id").loc[d["sample_id"]].reset_index()]
    codes, dates = pd.factorize(d["date"])
    nd = len(dates)
    by_day = []
    for i in range(nd):
        by_day.append(np.flatnonzero(codes == i))
    stats = []
    for f in frames:
        day_stats = daily(f)
        ic = day_stats["ic"].reindex(dates).to_numpy()
        P = f[PCOLS].to_numpy()
        stats.append((f["y"].to_numpy(), P.argmax(1), ic, P[:, 2] - P[:, 1]))
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        starts = rng.integers(0, nd - block + 1, -(-nd // block))
        days = starts[:, None] + np.arange(block)  # [số khối, block] chỉ số ngày
        days = days.ravel()[:nd]
        idx = np.concatenate([by_day[i] for i in days])
        vals = []
        for y, yhat, ic, s in stats:
            cm = _cm(y[idx], yhat[idx])
            nf = idx[y[idx] != 0]
            ic_days = ic[days]
            if np.isfinite(ic_days).any():
                ic_mean = np.nanmean(ic_days)
            else:
                ic_mean = np.nan
            vals.append([mcc(cm), macro_f1(cm), np.trace(cm) / cm.sum(), ic_mean, _auc(y[nf] == 2, s[nf])])
        out.append(np.subtract(*vals) if other is not None else vals[0])
    out = np.asarray(out)
    warnings.filterwarnings("ignore", "All-NaN slice", RuntimeWarning)  # dự đoán hằng (T0a) không có IC
    ci = {}
    for i, m in enumerate(["mcc", "macro_f1", "acc", "rank_ic", "auc_dir"]):
        lo = float(np.nanpercentile(out[:, i], 2.5))
        hi = float(np.nanpercentile(out[:, i], 97.5))
        ci[m] = (lo, hi)
    return ci
