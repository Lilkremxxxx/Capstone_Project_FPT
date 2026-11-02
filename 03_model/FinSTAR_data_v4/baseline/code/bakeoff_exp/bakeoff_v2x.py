"""Numeric-encoder bake-off (WORK_SPLIT_V2.md §2, qualifying round): encoder + attention pool + small head trained on
head 1 only (3-class direction + excess return), early stopping on val MCC. Writes preds for val AND test rows (test is
scored once at the end by PC1) and scores val with metrics.py.

    python bakeoff.py --encoder lstm                         # one encoder
    python bakeoff.py --encoder lstm gru tcn patchtst itransformer linear_patch groups_only --seeds 0 1 2
    python bakeoff.py --encoder patchtst --enc-kw '{"layers": 3, "d": 192}'
Outputs (results/bakeoff/): preds_<encoder>_s<seed>.parquet, metrics json, and one row per run in summary.csv.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn

HERE = Path.home() / "Workspace/CapstoneProject/Training_model"  # copy lives in scratch; import the repo's code
sys.path.insert(0, str(HERE))
import metrics  # noqa: E402
from encoders import AttentionPool, build  # noqa: E402

TOKEN_GROUPS = ["tech", "trade", "esg", "media", "bctc", "macro", "cal"]
GT_COLS = ["sample_id", "split", "ohlcv_window", "tabular_safe_vector", "tabular_safe_mask", "label_direction",
           "excess_return_5d"]


NO_TEST = [("split", "!=", "test")]  # test rows are never loaded in this experiment


def cs_rank(vals, mask, dates):
    """Per-date cross-sectional rank of each column over rows with mask=1, mapped to [-1, 1]; masked -> 0."""
    v = pd.DataFrame(np.where(mask > 0, vals, np.nan))
    r = v.groupby(dates).rank(method="average")
    n = v.notna().groupby(dates).transform("sum")
    out = ((r - 1) / (n - 1).where(n > 1)) * 2 - 1
    return np.nan_to_num(out.to_numpy(np.float32), nan=0.0)


def load_data(data_dir, tf_dir, variant):
    """-> (meta DataFrame, dict of float tensors for all non-test rows, group widths)."""
    gt = pd.read_parquet(data_dir / "finstar_train_table_v2.parquet", columns=GT_COLS + ["date"], filters=NO_TEST)
    tf = pd.read_parquet(Path(tf_dir) / "token_features.parquet", filters=NO_TEST,
                         columns=["sample_id"] + TOKEN_GROUPS + [f"{g}_mask" for g in TOKEN_GROUPS])
    assert gt["sample_id"].tolist() == tf["sample_id"].tolist(), "row order of the two files differs"
    X = {"ohlcv": torch.from_numpy(np.nan_to_num(np.stack([np.stack(w) for w in gt["ohlcv_window"]]).astype(np.float32))),
         "tab": torch.from_numpy(np.nan_to_num(np.stack(gt["tabular_safe_vector"]).astype(np.float32))),
         "tab_mask": torch.from_numpy(np.stack(gt["tabular_safe_mask"]).astype(np.float32))}
    for g in TOKEN_GROUPS:
        X[g] = torch.from_numpy(np.stack(tf[g]).astype(np.float32))
        X[f"{g}_mask"] = torch.from_numpy(np.stack(tf[f"{g}_mask"]).astype(np.float32))
    if variant in ("rank_replace", "rank_add"):
        dates = pd.to_datetime(gt["date"]).to_numpy()
        for g in ("tech", "trade"):
            rk = torch.from_numpy(cs_rank(X[g].numpy(), X[f"{g}_mask"].numpy(), dates))
            if variant == "rank_replace":
                X[g] = rk
            else:  # extra groups -> extra tokens
                X[f"{g}_rank"], X[f"{g}_rank_mask"] = rk, X[f"{g}_mask"].clone()
    elif variant == "no_esg":
        del X["esg"], X["esg_mask"]
    elif variant != "plain":
        raise ValueError(variant)
    groups = [g for g in ["tab"] + TOKEN_GROUPS + ["tech_rank", "trade_rank"] if g in X]
    widths = {g: X[g].shape[1] for g in groups}
    print("groups/widths:", widths, flush=True)
    y = torch.from_numpy(np.searchsorted(metrics.CLASSES, gt["label_direction"].to_numpy()))
    r = torch.from_numpy(np.clip(gt["excess_return_5d"].to_numpy(np.float32), -20, 20))
    return gt[["sample_id", "split"]].reset_index(drop=True), X, y, r, widths


class Model(nn.Module):
    def __init__(self, encoder, d):
        super().__init__()
        self.encoder, self.pool = encoder, AttentionPool(d)
        self.head = nn.Sequential(nn.Linear(d, d), nn.GELU(), nn.Dropout(0.1), nn.Linear(d, 4))

    def forward(self, batch):
        out = self.head(self.pool(self.encoder(batch)))
        return out[:, :3], out[:, 3]  # class logits (FLAT, DOWN, UP), predicted excess return


def batch_of(X, idx, device):
    return {k: v[idx].to(device, non_blocking=True) for k, v in X.items()}


@torch.no_grad()
def predict(model, X, idx, device, bs=1024):
    model.eval()
    probs, exc = [], []
    for i in range(0, len(idx), bs):
        logits, e = model(batch_of(X, idx[i:i + bs], device))
        probs.append(torch.softmax(logits, -1).cpu())
        exc.append(e.cpu())
    model.train()
    return torch.cat(probs).numpy(), torch.cat(exc).numpy()


def run(name, seed, a, meta, X, y, r, widths, labels, device):
    torch.manual_seed(seed), np.random.seed(seed)
    kw = json.loads(a.enc_kw)
    d = kw.pop("d", a.d)
    model = Model(build(name, widths, d=d, **kw), d).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    split = meta["split"].to_numpy()
    tr, va = np.where(split == "train")[0], np.where(split == "val")[0]
    out_idx = va  # val only (test is not touched here)
    if a.limit:
        tr = np.random.default_rng(seed).choice(tr, min(a.limit, len(tr)), replace=False)
    freq = np.bincount(y[tr].numpy(), minlength=3)
    ce = nn.CrossEntropyLoss(weight=torch.tensor(freq.sum() / (3 * freq), dtype=torch.float32, device=device))
    huber = nn.HuberLoss(delta=2.0)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=a.wd)
    yv = y[va].numpy()
    best, best_state, best_epoch, bad = -np.inf, None, 0, 0
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    for epoch in range(1, a.epochs + 1):
        perm = torch.from_numpy(np.random.default_rng(seed + epoch).permutation(tr))
        for i in range(0, len(perm), a.bs):
            idx = perm[i:i + a.bs]
            logits, e = model(batch_of(X, idx, device))
            loss = ce(logits, y[idx].to(device)) + a.lambda_reg * huber(e, r[idx].to(device))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        p, _ = predict(model, X, va, device)
        mcc = metrics._scores(metrics._confusion(metrics.CLASSES[yv], metrics.CLASSES[p.argmax(1)]))["mcc"]
        print(f"  {name} s{seed} epoch {epoch}: val MCC {mcc:+.4f}", flush=True)
        if mcc > best:
            best, best_epoch, bad = mcc, epoch, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
            if bad >= a.patience:
                break
    train_s = time.time() - t0
    model.load_state_dict(best_state)
    P, E = predict(model, X, out_idx, device)
    preds = pd.DataFrame({"sample_id": meta["sample_id"].to_numpy()[out_idx], "p_flat": P[:, 0], "p_down": P[:, 1],
                          "p_up": P[:, 2], "pred_excess": E})
    out = Path(a.out)
    tag = f"{a.tag}_{name}_s{seed}" if a.tag else f"{name}_s{seed}"
    metrics.write_preds(preds, out / f"preds_{tag}.parquet")
    res = metrics.evaluate(preds, labels, "val", a.n_boot)
    (out / f"metrics_{tag}_val.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    al = res["all"]
    row = {"encoder": name, "seed": seed, "enc_kw": a.enc_kw, "params": n_params, "epochs_run": epoch,
           "best_epoch": best_epoch, "train_seconds": round(train_s, 1),
           "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 2**30, 2) if device == "cuda" else None,
           **{f"val_{k}": al[k]["value"] for k in ("mcc", "macro_f1", "accuracy", "ic_mean_daily")},
           "val_mcc_lo": al["mcc"]["lo"], "val_mcc_hi": al["mcc"]["hi"],
           "val_ic_lo": al["ic_mean_daily"]["lo"], "val_ic_hi": al["ic_mean_daily"]["hi"], "limit": a.limit,
           "val_f1_lo": al["macro_f1"]["lo"], "val_f1_hi": al["macro_f1"]["hi"], "tf_dir": a.tf_dir,
           "variant": a.variant}
    summary = out / "summary.csv"
    pd.DataFrame([row]).to_csv(summary, mode="a", header=not summary.exists(), index=False)
    print(f"{tag}: val MCC {al['mcc']['value']:+.4f} [{al['mcc']['lo']:+.4f}, {al['mcc']['hi']:+.4f}], "
          f"IC {al['ic_mean_daily']['value']:+.4f}, {n_params:,} params, {train_s:.0f}s", flush=True)
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--encoder", nargs="+", required=True)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0])
    ap.add_argument("--d", type=int, default=128)
    ap.add_argument("--enc-kw", default="{}", help='JSON of encoder arguments, e.g. \'{"layers": 3}\'')
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--patience", type=int, default=5)
    ap.add_argument("--bs", type=int, default=256)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--wd", type=float, default=1e-2)
    ap.add_argument("--lambda-reg", type=float, default=0.1, help="weight of the Huber loss on excess return")
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--limit", type=int, default=0, help="train on a random subset (debugging)")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--tf-dir", default=str(HERE / "data/token_features_v2"))
    ap.add_argument("--variant", default="plain", choices=["plain", "rank_replace", "rank_add", "no_esg"])
    ap.add_argument("--tag", default="", help="prefix of output file names")
    ap.add_argument("--data", default=str(HERE / "data"))
    ap.add_argument("--out", default=str(HERE / "results/bakeoff_v2"))
    a = ap.parse_args()
    device = ("cuda" if torch.cuda.is_available() else "cpu") if a.device == "auto" else a.device
    Path(a.out).mkdir(parents=True, exist_ok=True)
    meta, X, y, r, widths = load_data(Path(a.data), a.tf_dir, a.variant)
    labels = metrics.load_labels(Path(a.data) / "finstar_train_table_v2.parquet")
    for name in a.encoder:
        for seed in a.seeds:
            run(name, seed, a, meta, X, y, r, widths, labels, device)


if __name__ == "__main__":
    main()
