"""CH2-a (T-043): độ phủ và độ đúng của MHQc trên điểm ngoài mẫu dev (F2023, F2024, Fval). Test không đọc.

Mỗi phiên giữ c% mã có |điểm − 0,5| lớn nhất; c cố định trước nên không có ngưỡng nào phải chọn.
python coverage_dev.py  ->  coverage_dev.csv, coverage_dev.md
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DM = HERE.parent
os.environ.setdefault("FINSTAR_PARQUET", str(DM / "base" / "ready_to_train_v4_4.parquet"))
sys.path.insert(0, str(DM.parent / "Seperate_task" / "laptop_head1_xs"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

import run_xs as R  # noqa: E402

COVER = (1.0, 0.8, 0.6, 0.4, 0.2)
FEE = 0.4  # % khứ hồi, như backtest.py
N_BOOT = 1000


def keep_mask(dates, s, c):
    r = pd.Series(-np.abs(s - 0.5)).groupby(dates).rank(pct=True, method="first")
    return (r <= c + 1e-9).to_numpy()


def spread_by_day(d, s, ex):
    """Lợi suất vượt TB của mã điểm > 0,5 trừ mã điểm < 0,5, từng phiên (điểm %)."""
    g = pd.DataFrame({"d": d, "long": s > 0.5, "ex": ex}).groupby(["d", "long"])["ex"].mean().unstack()
    return (g[True] - g[False]).dropna()


def quintile_spread(d, s, ex):
    """Nhóm 20% điểm cao nhất − 20% thấp nhất từng phiên (điểm %), cùng cách tính số test +0,17 (NK dòng 967)."""
    df = pd.DataFrame({"d": d, "s": s, "ex": ex})
    k = (0.2 * df.groupby("d")["s"].transform("size")).round().clip(lower=1)
    hi = df.groupby("d")["s"].rank(method="first", ascending=False) <= k
    lo = df.groupby("d")["s"].rank(method="first") <= k
    return df[hi].groupby("d")["ex"].mean() - df[lo].groupby("d")["ex"].mean()


def block_ci(sp):
    v = sp.to_numpy()
    blk = [v[i:i + 5] for i in range(0, len(v), 5)]
    rng = np.random.default_rng(0)
    vals = [np.concatenate([blk[b] for b in rng.integers(0, len(blk), len(blk))]).mean() for _ in range(N_BOOT)]
    return np.quantile(vals, [0.025, 0.975])


def boot(d, y, s, k, sp):
    """KTC 95% của AUC nhóm giữ, của AUC nhóm giữ − AUC toàn bộ (ghép cặp) và chênh lợi suất, bootstrap khối 5 phiên."""
    m = y != -1
    d, up, s, k = d[m], y[m] == 1, s[m], k[m]
    days = np.sort(np.unique(d))
    blk = np.searchsorted(days, d) // 5
    idx = [np.flatnonzero(blk == b) for b in range(blk.max() + 1)]
    sp_blk = np.searchsorted(days, sp.index.to_numpy()) // 5
    sp_val = [sp.to_numpy()[sp_blk == b] for b in range(blk.max() + 1)]
    rng, aucs, gains, sprs = np.random.default_rng(0), [], [], []
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(idx), len(idx))
        ii = np.concatenate([idx[b] for b in pick])
        kept = ii[k[ii]]
        aucs.append(roc_auc_score(up[kept], s[kept]))
        gains.append(aucs[-1] - roc_auc_score(up[ii], s[ii]))
        sprs.append(np.concatenate([sp_val[b] for b in pick]).mean())
    q = [0.025, 0.975]
    return np.quantile(aucs, q), np.quantile(gains, q), np.quantile(sprs, q)


def main():
    want = pd.read_csv(HERE / "auc.csv").query("variant == 'MHQc'").set_index("fold")["AUC"]
    cols = ["sample_id", "date", "label_direction", "excess_return_5d"]
    base = pd.read_parquet(R.B.PARQUET, columns=cols, filters=R.B.NO_TEST).set_index("sample_id")
    rows, quint = [], []
    for fold in R.B.FOLDS:
        p = pd.read_parquet(HERE / "preds" / f"MHQc_{fold}.parquet")
        assert p["sample_id"].isin(base.index).all(), fold  # base không có dòng test, nên preds dev cũng không
        b = base.loc[p["sample_id"]]
        d, y, s = b["date"].to_numpy(), b["label_direction"].to_numpy(), p["score"].to_numpy()
        ex = b["excess_return_5d"].to_numpy()  # đã ở đơn vị %
        assert abs(R.auc_s(y, s) - want[fold]) < 1e-4, (fold, R.auc_s(y, s), want[fold])  # tái lập auc.csv
        q = quintile_spread(d, s, ex)
        quint.append((fold, q.mean(), *block_ci(q)))
        for c in COVER:
            k = keep_mask(d, s, c)
            ud = y[k] != -1
            up_share = (y[k][ud] == 1).mean()
            sp = spread_by_day(d[k], s[k], ex[k])
            (a_lo, a_hi), (g_lo, g_hi), (s_lo, s_hi) = boot(d, y, s, k, sp)
            rows.append({"fold": fold, "cover": c, "n": int(k.sum()), "days": len(np.unique(d[k])),
                         "auc": R.auc_s(y[k], s[k]), "auc_lo": a_lo, "auc_hi": a_hi,
                         "gain": R.auc_s(y[k], s[k]) - R.auc_s(y, s), "gain_lo": g_lo, "gain_hi": g_hi,
                         "hit": ((s[k] > 0.5) == (y[k] == 1))[ud].mean(), "hit_base": max(up_share, 1 - up_share),
                         "flat_keep": (y[k] == -1).mean(), "flat_drop": (y[~k] == -1).mean() if c < 1 else np.nan,
                         "spread": sp.mean(), "spread_lo": s_lo, "spread_hi": s_hi})
            print({k_: round(v, 4) if isinstance(v, float) else v for k_, v in rows[-1].items()}, flush=True)
    t = pd.DataFrame(rows)
    t.round(5).to_csv(HERE / "coverage_dev.csv", index=False)

    pc = lambda v: f"{v * 100:.1f}%"  # noqa: E731
    md = ["# CH2-a: độ phủ và độ đúng của MHQc trên dev", "",
          f"Điểm ngoài mẫu `preds/MHQc_<fold>.parquet`, mỗi phiên giữ c% mã có |điểm − 0,5| lớn nhất. Không chọn ngưỡng, không đọc test. "
          f"KTC 95% bootstrap khối 5 phiên, {N_BOOT} lần, seed 0. Lợi suất là chênh lợi suất vượt 5 phiên, chưa trừ phí; phí khứ hồi tham khảo {FEE}%.", "",
          "| Fold | Giữ | n | AUC UP/DOWN [KTC] | AUC tăng so với 100% [KTC] | Đúng chiều (mốc đoán lớp nhiều hơn) | FLAT nhóm giữ / bỏ | Chênh lợi suất, điểm % [KTC] |", "|---|---|---|---|---|---|---|---|"]
    for r in t.itertuples():
        drop = "–" if np.isnan(r.flat_drop) else pc(r.flat_drop)
        md.append(f"| {r.fold} | {r.cover:.0%} | {r.n} | {r.auc:.3f} [{r.auc_lo:.3f}; {r.auc_hi:.3f}] | {r.gain:+.3f} [{r.gain_lo:+.3f}; {r.gain_hi:+.3f}] | "
                  f"{pc(r.hit)} ({pc(r.hit_base)}) | {pc(r.flat_keep)} / {drop} | {r.spread:+.2f} [{r.spread_lo:+.2f}; {r.spread_hi:+.2f}] |")
    m = t.groupby("cover", sort=False)[["auc", "hit", "hit_base", "flat_keep", "flat_drop", "spread"]].mean()
    md += ["", "Trung bình 3 fold:", "", "| Giữ | AUC UP/DOWN | Đúng chiều (mốc) | FLAT nhóm giữ / bỏ | Chênh lợi suất, điểm % |", "|---|---|---|---|---|"]
    for c, r in m.iterrows():
        drop = "–" if np.isnan(r.flat_drop) else pc(r.flat_drop)
        md.append(f"| {c:.0%} | {r.auc:.3f} | {pc(r.hit)} ({pc(r.hit_base)}) | {pc(r.flat_keep)} / {drop} | {r.spread:+.2f} |")
    md += ["", f"Nhóm 20% điểm cao nhất − 20% thấp nhất mỗi phiên, gần như cùng cách tính số test +0,17 (test gộp toàn bộ dòng, ở đây lấy TB theo phiên; số test đã có, không chấm lại). Hai chân, phí khoảng {2 * FEE}% nếu mỗi chân {FEE}%.", "",
           "| Fold | Chênh, điểm % / 5 phiên [KTC] |", "|---|---|"]
    md += [f"| {f} | {m_:+.2f} [{lo:+.2f}; {hi:+.2f}] |" for f, m_, lo, hi in quint]
    md += [f"| TB 3 fold | {np.mean([x[1] for x in quint]):+.2f} |"]
    (HERE / "coverage_dev.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[-9:]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
