"""Head-1 v2 neural runs on a fold (see common2.py). Fit on fit rows, early stop on inner only, eval scored once.

Heads:
  cls       : CE 3 classes (class-weighted) + 0.1 * Huber(delta 2) on excess (clip +-20); early stop on inner MCC
  cls_heavy : same with lambda 1.0 on the Huber term
  rawreg    : Huber(delta 2) on raw excess_return_5d clipped +-15 (pp). Two checkpoints from one run:
              A1 = best inner MCC with fixed thresholds +-1 pp; A2 = best inner MCC with two thresholds fit on inner.
              Probabilities = softmax-distance, T fit on inner. Stop when neither improved for `patience` epochs.
Variant no_macro drops the macro token group.

    python neural2.py --fold Fval --encoder groups_only gru itransformer --head rawreg cls_heavy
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
sys.path.insert(0, str(HERE.parent / "head1_exp"))
sys.path.insert(0, str(HERE.parent / "bakeoff_exp"))
import common2 as K  # noqa: E402
from bakeoff_v2x import load_data  # noqa: E402
from encoders import build  # noqa: E402
from neural import Model  # noqa: E402

torch.set_num_threads(2)


def batch_of(X, b):
    """X lives on the GPU; b is a device index tensor -> on-device gather, no host copies."""
    return {k: v[b] for k, v in X.items()}


@torch.no_grad()
def predict(model, X, idx, device, bs=1024):
    model.eval()
    ix = torch.from_numpy(np.asarray(idx)).to(device)
    out = [model(batch_of(X, ix[i:i + bs])).float().cpu() for i in range(0, len(ix), bs)]
    model.train()
    return torch.cat(out).numpy()

C, metrics = K.C, K.metrics
CLIP_RAW = 15.0


def run(fold, name, head, variant, seed, a, meta, X, y, r, widths, labels, device, idx):
    fit, inner, ev = idx
    torch.manual_seed(seed), np.random.seed(seed)
    model = Model(build(name, widths, d=a.d), a.d, 1 if head == "rawreg" else 4).to(device)
    freq = np.bincount(y[fit].cpu().numpy(), minlength=3)
    ce = nn.CrossEntropyLoss(weight=torch.tensor(freq.sum() / (3 * freq), dtype=torch.float32, device=device))
    huber = nn.HuberLoss(delta=2.0)
    lam = 1.0 if head == "cls_heavy" else 0.1
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=a.wd)
    y_lab = meta["label_direction"].to_numpy()
    exc = meta["excess_return_5d"].to_numpy()
    dates = meta["date"].to_numpy()
    rr = torch.from_numpy(np.clip(exc.astype(np.float32), -CLIP_RAW, CLIP_RAW)).to(device)
    crits = ["A1", "A2"] if head == "rawreg" else ["mcc"]
    best = {c: (-np.inf, None, 0) for c in crits}
    bad, t0 = 0, time.time()
    for epoch in range(1, a.epochs + 1):
        rng = np.random.default_rng(seed + epoch)
        perm = rng.permutation(fit)
        perm_d = torch.from_numpy(perm).to(device)
        for i in range(0, len(perm), a.bs):
            b = perm_d[i:i + a.bs]
            out = model(batch_of(X, b))
            if head == "rawreg":
                loss = huber(out[:, 0], rr[b])
            else:
                loss = ce(out[:, :3], y[b]) + lam * huber(out[:, 3], r[b])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        o = predict(model, X, inner, device)
        if head == "rawreg":
            vals = {"A1": K.mcc_A1(o[:, 0], y_lab[inner]), "A2": C.fit_thresholds(o[:, 0], y_lab[inner])[2]}
        else:
            vals = {"mcc": C.mcc(y_lab[inner], metrics.CLASSES[o[:, :3].argmax(1)])}
        improved = False
        for c, v in vals.items():
            if v > best[c][0]:
                best[c] = (v, {k: t.detach().clone() for k, t in model.state_dict().items()}, epoch)
                improved = True
        print(f"  {fold} {name}/{head}/{variant} s{seed} ep {epoch}: " +
              " ".join(f"{c} {v:+.4f}" for c, v in vals.items()), flush=True)
        bad = 0 if improved else bad + 1
        if bad >= a.patience:
            break
    secs = time.time() - t0
    sid = meta["sample_id"].to_numpy()
    vt = "" if variant == "plain" else f"_{variant}"
    for c in crits:
        model.load_state_dict(best[c][1])
        o_in, o_ev = predict(model, X, inner, device), predict(model, X, ev, device)
        info = {}
        if head == "rawreg":
            fn = K.preds_A1 if c == "A1" else C.score_to_preds
            p_in, p_ev, info = fn(sid[inner], o_in[:, 0], y_lab[inner], sid[ev], o_ev[:, 0])
            hname = f"rawreg{c}"
        else:
            pr = []
            for ix, o in ((inner, o_in), (ev, o_ev)):
                P = torch.softmax(torch.from_numpy(o[:, :3]), -1).numpy()
                pr.append(pd.DataFrame({"sample_id": sid[ix], "p_flat": P[:, 0], "p_down": P[:, 1],
                                        "p_up": P[:, 2], "pred_excess": o[:, 3]}))
            p_in, p_ev = pr
            hname = head
        tag = f"{hname}_{name}{vt}_s{seed}"
        K.save(p_in, fold, tag, "inner")
        K.save(p_ev, fold, tag, "eval")
        res = metrics.evaluate(p_ev, labels, "eval", a.n_boot)
        al = res["all"]
        inner_mcc = C.mcc(y_lab[inner], metrics.CLASSES[p_in[metrics.PROB_COLS].to_numpy().argmax(1)])
        inner_ic = C.daily_ic(dates[inner], p_in["pred_excess"].to_numpy(), exc[inner])
        res["run"] = {"fold": fold, "encoder": name, "head": hname, "variant": variant, "seed": seed,
                      "best_epoch": best[c][2], "epochs_run": epoch, "inner_mcc": inner_mcc, "inner_ic": inner_ic,
                      "secs": round(secs, 1), **info}
        (K.out_dir(fold) / f"metrics_{tag}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        print(f"{fold} {tag}: ep {best[c][2]}, inner MCC {inner_mcc:+.4f} IC {inner_ic:+.4f} | eval MCC "
              f"{al['mcc']['value']:+.4f} F1 {al['macro_f1']['value']:.4f} IC {al['ic_mean_daily']['value']:+.4f} "
              f"{info.get('t_lo', ''):} {info.get('t_hi', '')} ({secs:.0f}s)", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fold", nargs="+", default=["Fval"], choices=K.FOLDS)
    ap.add_argument("--encoder", nargs="+", required=True)
    ap.add_argument("--head", nargs="+", default=["cls"], choices=["cls", "cls_heavy", "rawreg"])
    ap.add_argument("--variant", default="plain", choices=["plain", "no_macro"])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--d", type=int, default=128)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--patience", type=int, default=5)
    ap.add_argument("--bs", type=int, default=256)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--wd", type=float, default=1e-2)
    ap.add_argument("--n-boot", type=int, default=1000)
    a = ap.parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    meta0, X, y, r, widths = load_data(C.D / "data", str(C.D / "data/token_features_v2"), "plain")
    if a.variant == "no_macro":
        del X["macro"], X["macro_mask"], widths["macro"]
        print("no_macro widths:", widths, flush=True)
    X = {k: v.to(device) for k, v in X.items()}
    y, r = y.to(device), r.to(device)
    meta = C.load_meta()
    assert meta["sample_id"].tolist() == meta0["sample_id"].tolist()
    for fold in a.fold:
        idx = K.fold_split(meta, fold)
        print(K.describe(meta, idx, fold), flush=True)
        labels = K.fold_labels(meta, idx)
        for head in a.head:
            for name in a.encoder:
                for seed in a.seeds:
                    run(fold, name, head, a.variant, seed, a, meta, X, y, r, widths, labels, device, idx)


if __name__ == "__main__":
    main()
