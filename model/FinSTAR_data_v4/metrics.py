"""Shared scoring for head 1 (direction + excess return). Every model writes preds_<name>.parquet and is scored here,
so all numbers in the thesis come from the same code (WORK_SPLIT_V2.md §5).

preds file columns: sample_id, p_flat, p_down, p_up (probabilities, rows sum to 1), optional pred_excess
(predicted excess return, percentage points), optional explanation. Labels come from the train table:
label_direction -1 = FLAT, 0 = DOWN, 1 = UP.

    python Training_model/metrics.py preds_lstm.parquet preds_patchtst.parquet              # val
    python Training_model/metrics.py preds_lstm.parquet --baseline preds_lgbm.parquet        # + difference vs baseline
    python Training_model/metrics.py preds_*.parquet --split test --final-test               # once, at the very end

Confidence intervals: block bootstrap over consecutive blocks of trading dates (5 sessions = the label horizon),
because 5-day labels of neighbouring dates overlap; resampling rows would give intervals that are too narrow.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
TABLE = HERE / "data/finstar_train_table_v4.parquet"
CLASSES = np.array([-1, 0, 1])  # order of p_flat, p_down, p_up
PROB_COLS = ["p_flat", "p_down", "p_up"]
LABEL_COLS = ["sample_id", "date", "split", "ticker", "label_direction", "excess_return_5d", "nguoc_kich_ban",
              "news_n_articles_5s", "head1_mask"]


def load_labels(path=TABLE):
    df = pd.read_parquet(path, columns=LABEL_COLS)
    df["date"] = pd.to_datetime(df["date"])
    return df[df["head1_mask"] == 1].reset_index(drop=True)  # v4: bỏ mẫu không có nhãn hợp lệ


def check_preds(p, labels=None):
    """Raise if a preds frame does not follow the shared format."""
    missing = [c for c in ["sample_id"] + PROB_COLS if c not in p.columns]
    assert not missing, f"missing columns {missing}"
    assert p["sample_id"].is_unique, "duplicate sample_id"
    P = p[PROB_COLS].to_numpy(float)
    assert np.isfinite(P).all() and (P >= 0).all(), "probabilities must be finite and >= 0"
    assert np.allclose(P.sum(1), 1, atol=1e-3), "p_flat + p_down + p_up must be 1"
    if labels is not None:
        unknown = ~p["sample_id"].isin(labels["sample_id"])
        assert not unknown.any(), f"{unknown.sum()} unknown sample_id, e.g. {p.loc[unknown, 'sample_id'].iloc[0]}"


def write_preds(df, path):
    """Validate and save a preds frame (for training scripts)."""
    check_preds(df, load_labels())
    keep = [c for c in ["sample_id"] + PROB_COLS + ["pred_excess", "explanation"] if c in df.columns]
    df[keep].to_parquet(path, index=False)


def _confusion(y, yhat):
    """3x3 counts, rows = true class index, cols = predicted class index (order FLAT, DOWN, UP)."""
    yi, pi = np.searchsorted(CLASSES, y), np.searchsorted(CLASSES, yhat)
    return np.bincount(yi * 3 + pi, minlength=9).reshape(3, 3)


def _scores(cm):
    n = cm.sum()
    acc = np.trace(cm) / n
    tp = np.diag(cm)
    prec = np.divide(tp, cm.sum(0), out=np.zeros(3), where=cm.sum(0) > 0)
    rec = np.divide(tp, cm.sum(1), out=np.zeros(3), where=cm.sum(1) > 0)
    f1 = np.divide(2 * prec * rec, prec + rec, out=np.zeros(3), where=(prec + rec) > 0)
    t, p = cm.sum(1), cm.sum(0)  # multiclass MCC (Gorodkin), same as sklearn.matthews_corrcoef
    num = np.trace(cm) * n - t @ p
    den_pred = np.sqrt(n ** 2 - p @ p)
    den_true = np.sqrt(n ** 2 - t @ t)
    den = den_pred * den_true
    return {"accuracy": acc, "macro_f1": f1.mean(), "mcc": num / den if den > 0 else 0.0}


def _daily_ic(dates, score, target):
    """Rank IC per trading date (cross-section of tickers); dates with < 5 tickers are skipped."""
    out = {}
    for d, idx in pd.Series(np.arange(len(dates))).groupby(dates).groups.items():
        idx = np.asarray(idx)
        if len(idx) >= 5 and np.ptp(score[idx]) > 0:
            out[d] = spearmanr(score[idx], target[idx]).statistic
    return pd.Series(out, dtype=float)


class Scorer:
    """Precomputes per-block confusion matrices and daily ICs so 1,000 bootstrap draws take a second."""

    def __init__(self, df, block_days=5):
        self.df = df.reset_index(drop=True)
        days = np.sort(self.df["date"].unique())
        self.block_of_day = {d: i // block_days for i, d in enumerate(days)}
        self.n_blocks = (len(days) + block_days - 1) // block_days
        self.block = self.df["date"].map(self.block_of_day).to_numpy()

    def parts(self, pred_class, score):
        y = self.df["label_direction"].to_numpy()
        block_cms = []
        for b in range(self.n_blocks):
            in_block = self.block == b
            block_cms.append(_confusion(y[in_block], pred_class[in_block]))
        cms = np.stack(block_cms)
        ic = _daily_ic(self.df["date"].to_numpy(), score, self.df["excess_return_5d"].to_numpy())
        ic_block = np.array([self.block_of_day[d] for d in ic.index], dtype=int)
        return cms, ic.to_numpy(), ic_block

    def point(self, parts):
        cms, ic, _ = parts
        s = _scores(cms.sum(0))
        s["ic_mean_daily"] = float(np.nanmean(ic)) if len(ic) else np.nan
        return s

    def draws(self, parts, rng_blocks):
        cms, ic, ic_block = parts
        out = []
        for blocks in rng_blocks:
            s = _scores(cms[blocks].sum(0))
            counts = np.bincount(blocks, minlength=self.n_blocks)
            w = counts[ic_block]
            if w.sum():
                ic_sum = (ic * w).sum()
                weighted_ic = ic_sum / w.sum()
                s["ic_mean_daily"] = float(weighted_ic)
            else:
                s["ic_mean_daily"] = np.nan
            out.append(s)
        return pd.DataFrame(out)


def predicted(p):
    P = p[PROB_COLS].to_numpy(float)
    cls = CLASSES[P.argmax(1)]
    score = p["pred_excess"].to_numpy(float) if "pred_excess" in p.columns else P[:, 2] - P[:, 1]
    return cls, score


def evaluate(preds, labels, split="val", n_boot=1000, seed=0, baseline=None, block_days=5):
    """-> dict of {group: {metric: {value, lo, hi}}}; with baseline also the difference model - baseline."""
    df = labels[labels["split"] == split].merge(preds, on="sample_id", how="inner")
    expected = int((labels["split"] == split).sum())
    if len(df) < expected:
        print(f"warning: preds cover {len(df)}/{expected} {split} rows; scoring only those")
    if baseline is not None:
        df = df.merge(baseline.add_prefix("b_").rename(columns={"b_sample_id": "sample_id"}), on="sample_id")
    groups = {"all": np.ones(len(df), bool), "nguoc": df["nguoc_kich_ban"].to_numpy(bool),
              "thuan": ~df["nguoc_kich_ban"].to_numpy(bool), "co_tin": df["news_n_articles_5s"].to_numpy() > 0,
              "khong_tin": df["news_n_articles_5s"].to_numpy() == 0}
    train_major = labels.loc[labels["split"] == "train", "label_direction"].mode()[0]
    rng = np.random.default_rng(seed)
    out = {"split": split, "n": len(df), "majority_class_train": int(train_major)}
    for g, m in groups.items():
        sub = df[m]
        if len(sub) < 50:
            continue
        sc = Scorer(sub, block_days)
        draws = []
        for _ in range(n_boot):
            draws.append(rng.integers(0, sc.n_blocks, sc.n_blocks))
        cls, score = predicted(sub)
        parts = sc.parts(cls, score)
        point, boot = sc.point(parts), sc.draws(parts, draws)
        res = {}
        for k in point:
            value = round(float(point[k]), 4)
            lo = round(float(boot[k].quantile(0.025)), 4)
            hi = round(float(boot[k].quantile(0.975)), 4)
            res[k] = {"value": value, "lo": lo, "hi": hi}
        res["n"] = len(sub)
        res["accuracy_majority"] = round(float((sub["label_direction"] == train_major).mean()), 4)
        if baseline is not None:
            bsub = sub[[c for c in sub.columns if c.startswith("b_")]].rename(columns=lambda c: c[2:])
            bparts = sc.parts(*predicted(bsub))
            bpoint, bboot = sc.point(bparts), sc.draws(bparts, draws)
            minus_baseline = {}
            for k in point:
                value = round(float(point[k] - bpoint[k]), 4)
                diff_boot = boot[k] - bboot[k]
                lo = round(float(diff_boot.quantile(0.025)), 4)
                hi = round(float(diff_boot.quantile(0.975)), 4)
                minus_baseline[k] = {"value": value, "lo": lo, "hi": hi}
            res["minus_baseline"] = minus_baseline
        out[g] = res
    return out


def _fmt(m):
    return f"{m['value']:+.4f} [{m['lo']:+.4f}, {m['hi']:+.4f}]"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("preds", nargs="+")
    ap.add_argument("--split", default="val", choices=["val", "test", "train"])
    ap.add_argument("--final-test", action="store_true", help="required for --split test (test is scored once)")
    ap.add_argument("--baseline", help="preds file of the baseline; adds model - baseline with CI")
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--out", default=str(HERE / "results"), help="where metrics_<name>_<split>.json go")
    a = ap.parse_args()
    if a.split == "test" and not a.final_test:
        raise SystemExit("test is scored once at the end (WORK_SPLIT_V2.md §5): add --final-test if this is that run")

    labels = load_labels()
    base = pd.read_parquet(a.baseline) if a.baseline else None
    if base is not None:
        check_preds(base, labels)
    Path(a.out).mkdir(parents=True, exist_ok=True)
    rows = []
    for f in a.preds:
        p = pd.read_parquet(f)
        check_preds(p, labels)
        name = Path(f).stem.removeprefix("preds_")
        res = evaluate(p, labels, a.split, a.n_boot, baseline=base)
        Path(a.out, f"metrics_{name}_{a.split}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        al = res["all"]
        row = {"model": name, "n": al["n"], "acc": _fmt(al["accuracy"]), "acc_majority": al["accuracy_majority"],
               "macro_f1": _fmt(al["macro_f1"]), "mcc": _fmt(al["mcc"]), "ic_daily": _fmt(al["ic_mean_daily"])}
        if base is not None:
            row["mcc_minus_baseline"] = _fmt(al["minus_baseline"]["mcc"])
        for g in ("nguoc", "thuan", "co_tin", "khong_tin"):
            if g in res:
                row[f"mcc_{g}"] = f"{res[g]['mcc']['value']:+.4f}"
        rows.append(row)
    print(f"split={a.split}, 95% CI from {a.n_boot} block-bootstrap draws (blocks of 5 trading dates)")
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
