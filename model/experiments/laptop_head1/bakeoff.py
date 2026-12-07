"""Laptop head-1 time-series bakeoff on ready_to_train_v4_1 (task.md, Laptop, Viec 1).

Built from Training_model/results/head1_v2/code (neural2.py, common2.py, head1_exp/common.py + neural.py,
bakeoff_exp/bakeoff_v2x.py), merged into one file. Changes vs v2:
  * table / tokens from FINSTAR_PARQUET / FINSTAR_TOKENS (sha256 checked); test rows never read (pyarrow filter)
  * token groups tech, trade, media, macro, cal (esg, bctc dropped)
  * folds: date boundaries on ALL train rows, THEN rows with head1_mask == 0 dropped (as finstar_train/data.py)
  * regression target excess_return_5d_clip (already +-15 pp), Huber delta 2
  * variants: no_ob (8 order-book / foreign columns removed) and ob_lag1 (same 8 columns, t-1 values)
  * early stopping / checkpoint on inner AUC UP-vs-DOWN (the task's main ranking metric), never on eval rows
  * metrics: MCC, AUC UP/DOWN (gate_v4.auc_updown point value), one-vs-rest AUC UP / DOWN, daily IC, log-loss

    python bakeoff.py --variant no_ob ob_lag1 --fold F2023 F2024 Fval --encoder groups_only gru --head cls --seeds 0 1 2
    python bakeoff.py --summary-only
"""
import argparse
import hashlib
import json
import os
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr
from sklearn.metrics import log_loss, matthews_corrcoef, roc_auc_score
from torch import nn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from encoders import AttentionPool, build  # noqa: E402  (copy of Training_model/encoders)

TASK = HERE.parent
DATA = TASK / "data"
PARQUET = Path(os.environ.get("FINSTAR_PARQUET", DATA / "ready_to_train_v4_1.parquet"))
TOK_ORIG = DATA / "token_features_v3/token_features.parquet"
TOK_LAG1 = DATA / "token_features_v3_oblag1/token_features.parquet"
OUT = Path(os.environ.get("HEAD1_OUT", TASK / "results/laptop/head1"))
SHA = {"table": "b6528a1f00781f485a81dd1174101a41e4bb6fa8a5168ff2231c7a8cb473259c",
       "tok_orig": "3630bc72ab05ce701a99a2f51954d8a712999f766cc6abf11410b452d609c5a8",
       "tok_lag1": "d0c512b1d4ecb149d57840533cf02640f1ebaeebcccff58bd5974f63ce66dc6b"}
ALLOW_TEST = os.environ.get("FINSTAR_ALLOW_TEST") == "1"  # chỉ run_test_once.py (NHAT_KY_LAPTOP.md §38)
NO_TEST = None if ALLOW_TEST else [("split", "!=", "test")]
CLASSES = np.array([-1, 0, 1])  # FLAT, DOWN, UP = order of p_flat, p_down, p_up
TOKEN_GROUPS = ["tech", "trade", "media", "macro", "cal"]  # esg, bctc dropped
# end-of-day order-book / foreign-flow columns (not published at 14:45). Names checked against token_spec.json.
OB_COLS = {"tech": ["obi5", "szr5", "fnet5", "fown", "fown_chg20", "m_foreign"],
           "trade": ["foreign_net_share", "foreign_gross_share"]}
TABLE_COLS = ["sample_id", "split", "date", "ohlcv_window", "tabular_safe_vector", "tabular_safe_mask",
              "label_direction", "excess_return_5d", "excess_return_5d_clip", "head1_mask"]
FEED = ["ohlcv", "tab", "tab_mask"] + [x for g in TOKEN_GROUPS for x in (g, f"{g}_mask")]
FOLDS = ["F2023", "F2024", "Fval"]
FOLD_CHECK = {"Fval": (52728, 5926, 5358)}

torch.set_num_threads(2)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def tokens_path(variant):
    """no_ob: original v3 tokens with the 8 columns removed; ob_lag1: oblag1 tokens (FINSTAR_TOKENS if set)."""
    if variant == "no_ob":
        return TOK_ORIG, SHA["tok_orig"]
    if variant == "ob_lag1":
        return Path(os.environ.get("FINSTAR_TOKENS", TOK_LAG1)), SHA["tok_lag1"]
    raise ValueError(variant)


def load_table():
    assert sha256(PARQUET) == SHA["table"], f"sha256 of {PARQUET} differs"
    gt = pd.read_parquet(PARQUET, columns=TABLE_COLS, filters=NO_TEST)
    assert ALLOW_TEST or not (gt["split"] == "test").any()
    gt["date"] = pd.to_datetime(gt["date"])
    windows = []
    for w in gt["ohlcv_window"]:
        windows.append(np.stack(w))
    ohlcv = np.stack(windows).astype(np.float32)
    tab = np.stack(gt["tabular_safe_vector"]).astype(np.float32)
    tab_mask = np.stack(gt["tabular_safe_mask"]).astype(np.float32)
    base = {"ohlcv": np.nan_to_num(ohlcv),
            "tab": np.nan_to_num(tab),
            "tab_mask": tab_mask}
    meta = gt.drop(columns=["ohlcv_window", "tabular_safe_vector", "tabular_safe_mask"]).reset_index(drop=True)
    return meta, base


def load_tokens(meta, variant):
    """-> dict group -> values, group_mask -> mask (float32), only TOKEN_GROUPS, OB columns handled per variant."""
    path, want = tokens_path(variant)
    assert sha256(path) == want, f"sha256 of {path} differs from {want[:8]}"
    spec = json.loads((path.parent / "token_spec.json").read_text())
    tf = pd.read_parquet(path, filters=NO_TEST,
                         columns=["sample_id"] + TOKEN_GROUPS + [f"{g}_mask" for g in TOKEN_GROUPS])
    assert tf["sample_id"].tolist() == meta["sample_id"].tolist(), "row order of table and tokens differs"
    out, cols = {}, {}
    for g in TOKEN_GROUPS:
        v, m = np.stack(tf[g]).astype(np.float32), np.stack(tf[f"{g}_mask"]).astype(np.float32)
        names = list(spec["groups"][g]["columns"])
        assert v.shape[1] == len(names)
        if variant == "no_ob" and g in OB_COLS:
            keep = [i for i, n in enumerate(names) if n not in OB_COLS[g]]
            assert len(names) - len(keep) == len(OB_COLS[g]), f"{g}: OB column names not found"
            v, m, names = v[:, keep], m[:, keep], [names[i] for i in keep]
        out[g], out[f"{g}_mask"], cols[g] = np.nan_to_num(v), m, names
    return out, cols


def fold_split(meta, fold, frac=0.1, purge=5):
    """Boundaries from ALL train rows (head1_mask 0 included), then head1_mask == 0 rows dropped.
    Fval : base = all train dates; eval = val split.
    FY   : base = train dates of years < Y; eval = train rows of year Y minus its first `purge` sessions.
    inner = last 10% of base dates; fit = base dates before inner minus a `purge`-session gap."""
    split, dates = meta["split"].to_numpy(), meta["date"].to_numpy()
    yr = meta["date"].dt.year.to_numpy()
    ok = meta["head1_mask"].to_numpy() == 1
    tr = split == "train"
    if fold == "Fval":
        base_rows = tr
        ev = (split == "val") & ok
    elif fold == "Ftest":
        assert ALLOW_TEST
        base_rows = tr | (split == "val")
        ev = (split == "test") & ok
    else:
        year = int(fold[1:])
        base_rows = tr & (yr < year)
        ev_dates = np.sort(np.unique(dates[tr & (yr == year)]))
        ev = tr & (yr == year) & (dates >= ev_dates[purge]) & ok
    base = np.sort(np.unique(dates[base_rows]))
    n_base_dates = len(base)
    k = int(n_base_dates * (1 - frac))
    inner_start, purge_start = base[k], base[k - purge]
    fit = base_rows & (dates < purge_start) & ok
    inner = base_rows & (dates >= inner_start) & ok
    fit_idx = np.where(fit)[0]
    inner_idx = np.where(inner)[0]
    ev_idx = np.where(ev)[0]
    return fit_idx, inner_idx, ev_idx


def describe(meta, idx, fold):
    d = meta["date"]
    parts = []
    for n, ix in zip(("fit", "inner", "eval"), idx):
        part_dates = d.iloc[ix]
        first_day = part_dates.min().date()
        last_day = part_dates.max().date()
        parts.append(f"{n} {len(ix)} rows/{part_dates.nunique()} dates {first_day}..{last_day}")
    return f"[{fold}] " + "; ".join(parts)


class Model(nn.Module):  # = head1_exp/neural.py Model
    def __init__(self, encoder, d, n_out):
        super().__init__()
        self.encoder, self.pool = encoder, AttentionPool(d)
        self.head = nn.Sequential(nn.Linear(d, d), nn.GELU(), nn.Dropout(0.1), nn.Linear(d, n_out))

    def forward(self, batch):
        return self.head(self.pool(self.encoder(batch)))


def batch_of(X, b):
    return {k: v[b] for k, v in X.items()}


@torch.no_grad()
def predict(model, X, idx, device, bs=2048):
    model.eval()
    ix = torch.from_numpy(np.asarray(idx)).to(device)
    out = []
    for i in range(0, len(ix), bs):
        logits = model(batch_of(X, ix[i:i + bs]))
        out.append(logits.float().cpu())
    model.train()
    return torch.cat(out).numpy()


def softmax(L):
    L = L - L.max(1, keepdims=True)
    P = np.exp(L)
    return P / P.sum(1, keepdims=True)


def daily_ic(dates, score, target):  # = metrics._daily_ic mean
    vals = []
    for _, ix in pd.Series(np.arange(len(dates))).groupby(dates).groups.items():
        ix = np.asarray(ix)
        if len(ix) >= 5 and np.ptp(score[ix]) > 0:
            vals.append(spearmanr(score[ix], target[ix]).statistic)
    return float(np.nanmean(vals)) if vals else float("nan")


def auc_updown(y, P):
    """gate_v4.auc_updown point value: AUC of p_up - p_down, rows with true UP or DOWN only."""
    m = y != -1
    s = P[m, 2] - P[m, 1]
    return float(roc_auc_score(y[m] == 1, s)) if np.ptp(s) > 0 else 0.5


def score(y, P, pred_excess, dates, exc):
    return {"MCC": float(matthews_corrcoef(y, CLASSES[P.argmax(1)])), "AUC_UPDOWN": auc_updown(y, P),
            "AUC_UP": float(roc_auc_score(y == 1, P[:, 2])), "AUC_DOWN": float(roc_auc_score(y == 0, P[:, 1])),
            "IC": daily_ic(dates, pred_excess, exc),
            "logloss": float(log_loss(np.searchsorted(CLASSES, y), np.clip(P, 1e-12, 1), labels=[0, 1, 2]))}


def tag_of(head, enc, variant, seed):
    return f"{head}_{enc}_{variant}_s{seed}"


def write_preds(meta, ix, P, pe, path):
    sample_ids = meta["sample_id"].to_numpy()[ix]
    splits = meta["split"].to_numpy()[ix]
    df = pd.DataFrame({"sample_id": sample_ids, "split": splits,
                       "p_flat": P[:, 0], "p_down": P[:, 1], "p_up": P[:, 2], "pred_excess": pe})
    assert df["sample_id"].is_unique and np.allclose(df[["p_flat", "p_down", "p_up"]].sum(1), 1, atol=1e-3)
    df.to_parquet(path, index=False)


def run(fold, enc, head, variant, seed, a, meta, X, y, r, widths, device, idx):
    fit, inner, ev = idx
    torch.manual_seed(seed), np.random.seed(seed)
    model = Model(build(enc, widths, d=a.d), a.d, 4).to(device)
    n_params = 0
    for p in model.parameters():
        n_params += p.numel()
    freq = np.bincount(y[fit].cpu().numpy(), minlength=3)
    class_w = freq.sum() / (3 * freq)
    class_weight = torch.tensor(class_w, dtype=torch.float32, device=device)
    ce = nn.CrossEntropyLoss(weight=class_weight)
    huber = nn.HuberLoss(delta=2.0)
    lam = 1.0 if head == "cls_heavy" else 0.1
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=a.wd)
    y_lab = meta["label_direction"].to_numpy()
    exc, dates = meta["excess_return_5d"].to_numpy(), meta["date"].to_numpy()
    best, best_state, best_epoch, bad, hist = -np.inf, None, 0, 0, []
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    for epoch in range(1, a.epochs + 1):
        perm = torch.from_numpy(np.random.default_rng(seed + epoch).permutation(fit)).to(device)
        for i in range(0, len(perm), a.bs):
            b = perm[i:i + a.bs]
            out = model(batch_of(X, b))
            cls_loss = ce(out[:, :3], y[b])
            reg_loss = huber(out[:, 3], r[b])
            loss = cls_loss + lam * reg_loss
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        if not torch.isfinite(loss):
            raise FloatingPointError(f"loss {loss.item()} at epoch {epoch}")
        o = predict(model, X, inner, device)
        P = softmax(o[:, :3])
        crit = auc_updown(y_lab[inner], P)
        mcc_in = float(matthews_corrcoef(y_lab[inner], CLASSES[P.argmax(1)]))
        hist.append({"epoch": epoch, "inner_auc_updown": round(crit, 5), "inner_mcc": round(mcc_in, 5)})
        print(f"  {fold} {tag_of(head, enc, variant, seed)} ep {epoch}: inner AUC {crit:.4f} MCC {mcc_in:+.4f}",
              flush=True)
        if crit > best:
            best, best_epoch, bad = crit, epoch, 0
            best_state = {}
            for k, v in model.state_dict().items():
                best_state[k] = v.detach().clone()
        else:
            bad += 1
            if bad >= a.patience:
                break
    secs = time.time() - t0
    if device == "cuda":
        vram = torch.cuda.max_memory_allocated() / 2 ** 30
    else:
        vram = float("nan")
    model.load_state_dict(best_state)
    o_in, o_ev = predict(model, X, inner, device), predict(model, X, ev, device)
    tag = tag_of(head, enc, variant, seed)
    P_in, P_ev = softmax(o_in[:, :3]), softmax(o_ev[:, :3])
    write_preds(meta, ev, P_ev, o_ev[:, 3], OUT / f"preds_{tag}_{fold}.parquet")
    write_preds(meta, inner, P_in, o_in[:, 3], OUT / "inner" / f"preds_{tag}_{fold}_inner.parquet")
    np.savez_compressed(OUT / "logits" / f"{tag}_{fold}.npz", inner_idx=inner, eval_idx=ev,
                        inner=o_in.astype(np.float32), eval=o_ev.astype(np.float32))
    res = {"status": "ok", "model": f"{head}_{enc}", "encoder": enc, "head": head, "variant": variant, "fold": fold,
           "seed": seed, "params": n_params, "best_epoch": best_epoch, "epochs_run": epoch,
           "runtime_s": round(secs, 1), "peak_vram_gb": round(vram, 3),
           "n_fit": len(fit), "n_inner": len(inner), "n_eval": len(ev),
           **score(y_lab[ev], P_ev, o_ev[:, 3], dates[ev], exc[ev]),
           **{f"inner_{k}": v for k, v in score(y_lab[inner], P_in, o_in[:, 3], dates[inner], exc[inner]).items()},
           "history": hist}
    (OUT / "runs" / f"{tag}_{fold}.json").write_text(json.dumps(res, indent=1))
    print(f"{fold} {tag}: ep {best_epoch}/{epoch} | eval MCC {res['MCC']:+.4f} AUC {res['AUC_UPDOWN']:.4f} "
          f"IC {res['IC']:+.4f} LL {res['logloss']:.4f} ({secs:.0f}s, {vram:.2f} GB)", flush=True)


def write_summary():
    rows = []
    for p in sorted((OUT / "runs").glob("*.json")):
        rows.append(json.loads(p.read_text()))
    if not rows:
        return None
    records = []
    for r in rows:
        records.append({k: v for k, v in r.items() if k != "history"})
    df = pd.DataFrame(records)
    first = ["model", "encoder", "head", "variant", "fold", "seed", "status", "MCC", "AUC_UPDOWN", "AUC_UP",
             "AUC_DOWN", "IC", "logloss", "runtime_s", "peak_vram_gb", "best_epoch", "epochs_run"]
    df = df[[c for c in first if c in df] + [c for c in df if c not in first]]
    df.to_csv(OUT / "summary.csv", index=False)
    return df


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variant", nargs="+", default=["no_ob", "ob_lag1"], choices=["no_ob", "ob_lag1"])
    ap.add_argument("--fold", nargs="+", default=FOLDS, choices=FOLDS)
    ap.add_argument("--encoder", nargs="+", default=["groups_only", "gru", "tcn", "patchtst", "itransformer"])
    ap.add_argument("--head", nargs="+", default=["cls", "cls_heavy"], choices=["cls", "cls_heavy"])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--d", type=int, default=128)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--patience", type=int, default=5)
    ap.add_argument("--bs", type=int, default=256)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--wd", type=float, default=1e-2)
    ap.add_argument("--check-only", action="store_true", help="print fold counts + fed columns, then stop")
    ap.add_argument("--summary-only", action="store_true")
    a = ap.parse_args()
    for sub in ("runs", "inner", "logits"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    if a.summary_only:
        write_summary()
        return
    device = "cuda" if torch.cuda.is_available() else "cpu"
    meta, base = load_table()
    folds = {}
    for fold in a.fold:
        folds[fold] = fold_split(meta, fold)
        print(describe(meta, folds[fold], fold), flush=True)
        if fold in FOLD_CHECK:
            sizes = []
            for i in folds[fold]:
                sizes.append(len(i))
            got = tuple(sizes)
            assert got == FOLD_CHECK[fold], f"{fold} counts {got} != {FOLD_CHECK[fold]}"
    y = torch.from_numpy(np.searchsorted(CLASSES, meta["label_direction"].to_numpy())).to(device)
    r = torch.from_numpy(meta["excess_return_5d_clip"].to_numpy(np.float32)).to(device)
    for variant in a.variant:
        tok, cols = load_tokens(meta, variant)
        X = {**base, **tok}
        assert sorted(X) == sorted(FEED), sorted(X)
        widths = {g: X[g].shape[1] for g in ["tab"] + TOKEN_GROUPS}
        print(f"[{variant}] fed inputs: ohlcv_window {X['ohlcv'].shape[1:]}, tabular_safe_vector/mask {widths['tab']}, "
              f"widths {widths}", flush=True)
        for g in ("tech", "trade"):
            print(f"[{variant}]   {g}: {cols[g]}", flush=True)
        if a.check_only:
            continue
        for k, v in X.items():
            X[k] = torch.from_numpy(v).to(device)
        for fold in a.fold:
            for head in a.head:
                for enc in a.encoder:
                    for seed in a.seeds:
                        tag = tag_of(head, enc, variant, seed)
                        rj = OUT / "runs" / f"{tag}_{fold}.json"
                        if rj.exists() and json.loads(rj.read_text())["status"] == "ok":
                            continue
                        try:
                            run(fold, enc, head, variant, seed, a, meta, X, y, r, widths, device, folds[fold])
                        except Exception as e:  # report every run, failures included
                            traceback.print_exc()
                            rj.write_text(json.dumps({"status": "fail", "model": f"{head}_{enc}", "encoder": enc,
                                                      "head": head, "variant": variant, "fold": fold, "seed": seed,
                                                      "error": f"{type(e).__name__}: {e}"}, indent=1))
                            if device == "cuda":
                                torch.cuda.empty_cache()
                        write_summary()
        del X
    write_summary()


if __name__ == "__main__":
    main()
