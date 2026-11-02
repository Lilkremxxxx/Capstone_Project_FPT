"""Head-1 neural runs with honest model selection: fit on train minus (inner holdout + 5-session purge), early stopping
on the inner holdout only (no refit on full train), val scored once per final config. Test rows are never loaded.

Heads:
  cls  : 3-class CE (class-weighted) + 0.1 * Huber on excess return (as bakeoff.py); early stop on inner MCC
  reg  : MSE on per-date z-score of excess_return_5d (clip +-3); early stop on inner daily IC
  rank : reg + alpha * pairwise hinge within date (Feng et al. TOIS 2019), batches of whole dates; early stop on inner IC
For reg/rank, pred_excess = score; classes from two thresholds and probabilities from a temperature, both fit on inner.

    python neural.py --encoder groups_only gru itransformer --head cls --seeds 0 1 2 3 4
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "bakeoff_exp"))
import common as C  # noqa: E402
from bakeoff_v2x import load_data, batch_of  # noqa: E402
from encoders import AttentionPool, build  # noqa: E402

metrics = C.metrics


class Model(nn.Module):
    def __init__(self, encoder, d, n_out):
        super().__init__()
        self.encoder, self.pool = encoder, AttentionPool(d)
        self.head = nn.Sequential(nn.Linear(d, d), nn.GELU(), nn.Dropout(0.1), nn.Linear(d, n_out))

    def forward(self, batch):
        return self.head(self.pool(self.encoder(batch)))


@torch.no_grad()
def predict(model, X, idx, device, bs=1024):
    model.eval()
    out = [model(batch_of(X, idx[i:i + bs], device)).float().cpu() for i in range(0, len(idx), bs)]
    model.train()
    return torch.cat(out).numpy()


def pairwise_hinge(s, z, date_code):
    """mean over same-date pairs of relu(-(s_i - s_j)(z_i - z_j))."""
    same = (date_code[:, None] == date_code[None, :]).float()
    same = torch.triu(same, diagonal=1)
    h = torch.relu(-(s[:, None] - s[None, :]) * (z[:, None] - z[None, :]))
    return (h * same).sum() / same.sum().clamp(min=1)


def run(name, head, seed, a, meta, X, y, r, z, widths, labels, device, idx):
    fit, inner, val = idx
    torch.manual_seed(seed), np.random.seed(seed)
    model = Model(build(name, widths, d=a.d), a.d, 4 if head == "cls" else 1).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    freq = np.bincount(y[fit].numpy(), minlength=3)
    ce = nn.CrossEntropyLoss(weight=torch.tensor(freq.sum() / (3 * freq), dtype=torch.float32, device=device))
    huber, mse = nn.HuberLoss(delta=2.0), nn.MSELoss()
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=a.wd)
    y_lab = meta["label_direction"].to_numpy()
    dates = meta["date"].to_numpy()
    date_code = torch.from_numpy(pd.factorize(meta["date"])[0])
    fit_dates = np.unique(date_code[fit].numpy())
    rows_of_date = pd.Series(fit).groupby(date_code[fit].numpy()).apply(np.array).to_dict()
    best, best_state, best_epoch, bad = -np.inf, None, 0, 0
    t0 = time.time()
    for epoch in range(1, a.epochs + 1):
        rng = np.random.default_rng(seed + epoch)
        if head == "rank":  # batches of whole dates
            dp = rng.permutation(fit_dates)
            batches = [np.concatenate([rows_of_date[d] for d in dp[i:i + a.dates_per_batch]])
                       for i in range(0, len(dp), a.dates_per_batch)]
        else:
            perm = rng.permutation(fit)
            batches = [perm[i:i + a.bs] for i in range(0, len(perm), a.bs)]
        for b in batches:
            b = torch.from_numpy(b)
            out = model(batch_of(X, b, device))
            if head == "cls":
                loss = ce(out[:, :3], y[b].to(device)) + 0.1 * huber(out[:, 3], r[b].to(device))
            else:
                s, zt = out[:, 0], z[b].to(device)
                loss = mse(s, zt)
                if head == "rank":
                    loss = loss + a.alpha * pairwise_hinge(s, zt, date_code[b].to(device))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        o = predict(model, X, inner, device)
        if head == "cls":
            crit = C.mcc(y_lab[inner], metrics.CLASSES[o[:, :3].argmax(1)])
        else:
            crit = C.daily_ic(dates[inner], o[:, 0], meta["excess_return_5d"].to_numpy()[inner])
        print(f"  {name}/{head} s{seed} epoch {epoch}: inner {'MCC' if head == 'cls' else 'IC'} {crit:+.4f}", flush=True)
        if crit > best:
            best, best_epoch, bad = crit, epoch, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
            if bad >= a.patience:
                break
    secs = time.time() - t0
    model.load_state_dict(best_state)
    sid = meta["sample_id"].to_numpy()
    o_in, o_va = predict(model, X, inner, device), predict(model, X, val, device)
    info = {}
    if head == "cls":
        pr = []
        for ix, o in ((inner, o_in), (val, o_va)):
            P = torch.softmax(torch.from_numpy(o[:, :3]), -1).numpy()
            pr.append(pd.DataFrame({"sample_id": sid[ix], "p_flat": P[:, 0], "p_down": P[:, 1], "p_up": P[:, 2],
                                    "pred_excess": o[:, 3]}))
        p_in, p_va = pr
    else:
        p_in, p_va, info = C.score_to_preds(sid[inner], o_in[:, 0], y_lab[inner], sid[val], o_va[:, 0])
    tag = f"{head}_{name}_s{seed}"
    C.save(p_in, tag, "inner")
    C.save(p_va, tag, "val")
    res = metrics.evaluate(p_va, labels, "val", a.n_boot)
    al = res["all"]
    # inner metrics (for choosing among configs without val)
    cls_in = metrics.CLASSES[p_in[metrics.PROB_COLS].to_numpy().argmax(1)]
    inner_mcc = C.mcc(y_lab[inner], cls_in)
    inner_ic = C.daily_ic(dates[inner], p_in["pred_excess"].to_numpy(), meta["excess_return_5d"].to_numpy()[inner])
    res["run"] = {"encoder": name, "head": head, "seed": seed, "best_epoch": best_epoch, "epochs_run": epoch,
                  "inner_mcc": inner_mcc, "inner_ic": inner_ic, **info}
    (C.OUT / f"metrics_{tag}_val.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    row = {"model": "neural", "encoder": name, "head": head, "seed": seed, "params": n_params,
           "best_epoch": best_epoch, "epochs_run": epoch, "secs": round(secs, 1),
           "inner_mcc": round(inner_mcc, 4), "inner_ic": round(inner_ic, 4),
           **{f"val_{k}": al[k]["value"] for k in ("mcc", "macro_f1", "accuracy", "ic_mean_daily")},
           "val_mcc_lo": al["mcc"]["lo"], "val_mcc_hi": al["mcc"]["hi"], **info}
    summ = C.OUT / "summary.csv"
    pd.DataFrame([row]).to_csv(summ, mode="a", header=not summ.exists(), index=False)
    print(f"{tag}: best epoch {best_epoch}, inner MCC {inner_mcc:+.4f} IC {inner_ic:+.4f} | val MCC "
          f"{al['mcc']['value']:+.4f} F1 {al['macro_f1']['value']:.4f} IC {al['ic_mean_daily']['value']:+.4f} "
          f"({secs:.0f}s)", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--encoder", nargs="+", required=True)
    ap.add_argument("--head", nargs="+", default=["cls"], choices=["cls", "reg", "rank"])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--d", type=int, default=128)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--patience", type=int, default=5)
    ap.add_argument("--bs", type=int, default=256)
    ap.add_argument("--dates-per-batch", type=int, default=5)
    ap.add_argument("--alpha", type=float, default=1.0, help="weight of the pairwise hinge (rank head)")
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--wd", type=float, default=1e-2)
    ap.add_argument("--n-boot", type=int, default=1000)
    a = ap.parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    C.OUT.mkdir(parents=True, exist_ok=True)
    meta0, X, y, r, widths = load_data(C.D / "data", str(C.D / "data/token_features_v2"), "plain")
    meta = C.load_meta()
    assert meta["sample_id"].tolist() == meta0["sample_id"].tolist()
    z = torch.from_numpy(C.z_target(meta))
    idx = C.inner_split(meta)
    print(f"fit {len(idx[0])} rows / {meta['date'].iloc[idx[0]].nunique()} dates, inner {len(idx[1])} / "
          f"{meta['date'].iloc[idx[1]].nunique()} dates ({meta['date'].iloc[idx[1]].min().date()}..), val {len(idx[2])}",
          flush=True)
    labels = C.labels()
    for head in a.head:
        for name in a.encoder:
            for seed in a.seeds:
                run(name, head, seed, a, meta, X, y, r, z, widths, labels, device, idx)


if __name__ == "__main__":
    main()
