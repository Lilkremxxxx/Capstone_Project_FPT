"""Head 1 chuỗi thời gian trên v4_1: encoder của nhóm (FinSTAR_data_v4/encoders: groups_only, lstm, gru, tcn, patchtst,
itransformer) + attention pool + đầu 4 ra (3 lớp + excess). Port từ baseline/code/head1_exp2/neural2.py, bản đó đọc cứng
bảng v2 trên máy nhóm.

- Fold, head1_mask và cách chấm giống hệt mốc LightGBM (data_v4/gate_v4.py): data.select_rows(fold=năm), metrics.py
  của gói, gate_v4.auc_updown (bootstrap khối 5 phiên). Không đọc test.
- Đầu vào: ohlcv_window [60, 5], tabular_safe_* [6], token tech/trade/media/macro/cal (bỏ esg, bctc: Seperate_task/task.md).
- Biến thể sổ lệnh + khối ngoại (8 cột lag_ob_v4.LAG, lúc 14:45 chưa công bố): no_ob = 8 cột về 0 cả giá trị lẫn mask;
  ob_lag1 = token lùi 1 phiên; orig = token gốc (số cùng ngày, chỉ để đo chênh lệch).
- Đầu cls: CE có trọng số lớp + 0,1 Huber(δ 2) trên excess_return_5d_clip; cls_heavy: hệ số Huber 1. Bỏ rawreg của v2
  (ngưỡng ±1 điểm % là định nghĩa nhãn v2). Dừng sớm theo AUC UP/DOWN trên inner.

python head1/neural_v4.py --encoder lstm groups_only --fold Fval --seeds 0 --epochs 2      (chạy thử)
python head1/neural_v4.py --encoder groups_only lstm gru tcn patchtst itransformer --variant no_ob ob_lag1
-> runs/head1/preds_<encoder>_<head>_<variant>_s<seed>_<fold>.parquet + runs/head1/summary.csv (một dòng mỗi run)
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import log_loss, roc_auc_score
from torch import nn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "data_v4"), os.path.join(ROOT, "FinSTAR_data_v4")]
from finstar_train import data  # noqa: E402
import gate_v4 as G  # noqa: E402  (auc_updown; G.L = exp_text_v2/lgbm_text: FOLDS, M = metrics.py của gói)
from lag_ob_v4 import LAG  # noqa: E402
from encoders import AttentionPool, build  # noqa: E402

torch.set_num_threads(2)
GROUPS = ["tech", "trade", "media", "macro", "cal"]
TOKENS_ORIG = data.TOKENS
TOKENS_LAG1 = os.environ.get("FINSTAR_TOKENS_LAG1") or os.path.join(os.path.dirname(ROOT), "New_method_training", "Seperate_task", "data",
                           "token_features_v3_oblag1", "token_features.parquet")
OUT = os.path.join(data.RUNS, "head1")
FVAL_N = (52728, 5926, 5358)  # fit / inner / val của fold val (task.md)


class Model(nn.Module):
    """= baseline/code/head1_exp/neural.py::Model (file đó import common.py có đường dẫn cứng của máy nhóm)."""

    def __init__(self, encoder, d, n_out=4):
        super().__init__()
        self.encoder, self.pool = encoder, AttentionPool(d)
        self.head = nn.Sequential(nn.Linear(d, d), nn.GELU(), nn.Dropout(0.1), nn.Linear(d, n_out))

    def forward(self, batch):
        return self.head(self.pool(self.encoder(batch)))


def inputs(df, variant):
    if variant == "ob_lag1" and not os.path.exists(TOKENS_LAG1):
        raise SystemExit(f"ob_lag1 needs the lagged token table: set FINSTAR_TOKENS_LAG1 (now {TOKENS_LAG1})")
    data.TOKENS = TOKENS_LAG1 if variant == "ob_lag1" else TOKENS_ORIG  # data.tokens đọc biến này lúc gọi
    t = data.tokens(df, GROUPS)
    if variant == "no_ob":
        spec_path = TOKENS_ORIG.replace("token_features.parquet", "token_spec.json")
        spec_json = json.load(open(spec_path, encoding="utf-8"))
        spec = spec_json["groups"]
        for g, cols in LAG.items():
            pos = []
            for c in cols:
                pos.append(spec[g]["columns"].index(c))
            t[g][:, pos], t[f"{g}_mask"][:, pos] = 0.0, 0.0
    X = {"ohlcv": data.array(df, "ohlcv_window"), "tab": data.array(df, "tabular_safe_vector"),
         "tab_mask": data.array(df, "tabular_safe_mask")} | {k: t[k] for g in GROUPS for k in (g, f"{g}_mask")}
    tensors = {}
    for k, v in X.items():
        tensors[k] = torch.from_numpy(np.ascontiguousarray(v))
    return tensors


def batch_of(X, b):
    return {k: v[b] for k, v in X.items()}


@torch.no_grad()
def predict(model, X, idx, dev, bs=2048):
    model.eval()
    ix = torch.from_numpy(np.asarray(idx)).to(dev)
    chunks = []
    for i in range(0, len(ix), bs):
        batch_out = model(batch_of(X, ix[i:i + bs]))
        chunks.append(batch_out.float().cpu())
    out = torch.cat(chunks).numpy()
    model.train()
    return np.concatenate([torch.softmax(torch.from_numpy(out[:, :3]), -1).numpy(), out[:, 3:]], 1)


def auc_ud(y, o):
    """AUC UP vs DOWN của p_up - p_down trên mẫu thật UP/DOWN (lớp 2 / 1)."""
    k = y != 0
    return roc_auc_score(y[k] == 2, o[k, 2] - o[k, 1])


def run(a, X, y, r, widths, df, pos, fold, enc, head, variant, seed, lab, ev_lab, dev):
    fit, inner, ev = pos
    torch.manual_seed(seed), np.random.seed(seed)
    model = Model(build(enc, widths, d=a.d), a.d).to(dev)
    freq = np.bincount(y[fit].cpu().numpy(), minlength=3)
    class_weight = freq.sum() / (3 * freq)
    ce = nn.CrossEntropyLoss(weight=torch.tensor(class_weight, dtype=torch.float32, device=dev))
    huber, lam = nn.HuberLoss(delta=2.0), (1.0 if head == "cls_heavy" else 0.1)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=a.wd)
    y_in = y[inner].cpu().numpy()
    best, bad, t0 = (-np.inf, None, 0), 0, time.time()
    torch.cuda.reset_peak_memory_stats() if dev == "cuda" else None
    for epoch in range(1, a.epochs + 1):
        perm = torch.from_numpy(np.random.default_rng(seed + epoch).permutation(fit)).to(dev)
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
        o = predict(model, X, inner, dev)
        auc = auc_ud(y_in, o)
        if auc > best[0]:
            best_state = {}
            for k, v in model.state_dict().items():
                best_state[k] = v.detach().clone()
            best = (auc, best_state, epoch)
            bad = 0
        else:
            bad += 1
        print(f"  {fold} {enc}/{head}/{variant} s{seed} ep {epoch}: inner AUC {auc:.4f}", flush=True)
        if bad >= a.patience:
            break
    secs = time.time() - t0
    model.load_state_dict(best[1])
    o = predict(model, X, ev, dev)
    ev_ids = df["sample_id"].to_numpy()[ev]
    ev_split = df["split"].to_numpy()[ev]
    p = pd.DataFrame({"sample_id": ev_ids, "split": ev_split,
                      "p_flat": o[:, 0], "p_down": o[:, 1], "p_up": o[:, 2], "pred_excess": o[:, 3]})
    G.L.M.check_preds(p, lab)
    tag = f"{enc}_{head}_{variant}_s{seed}_{fold}"
    p.to_parquet(os.path.join(OUT, f"preds_{tag}.parquet"), index=False)
    res = G.L.M.evaluate(p, lab, split="eval", n_boot=a.n_boot)["all"]
    y_ev = y[ev].cpu().numpy()
    eval_auc = round(auc_ud(y_ev, o), 4)
    eval_logloss = round(log_loss(y_ev, o[:, :3], labels=[0, 1, 2]), 4)
    pred_class = o[:, :3].argmax(1)
    pred_flat_share = round(float((pred_class == 0).mean()), 3)
    if dev == "cuda":
        peak_bytes = torch.cuda.max_memory_allocated()
        vram_gb = round(peak_bytes / 2**30, 2)
    else:
        vram_gb = None
    row = {"encoder": enc, "head": head, "variant": variant, "fold": fold, "seed": seed, "best_epoch": best[2],
           "epochs_run": epoch, "inner_auc": round(best[0], 4), "auc": eval_auc,
           "auc_ci": G.auc_updown(p, ev_lab), "mcc": G.L.M._fmt(res["mcc"]), "ic": G.L.M._fmt(res["ic_mean_daily"]),
           "macro_f1": G.L.M._fmt(res["macro_f1"]), "logloss": eval_logloss,
           "pred_flat": pred_flat_share, "n": len(ev), "secs": round(secs, 1),
           "vram_gb": vram_gb}
    path = os.path.join(OUT, "summary.csv")
    pd.DataFrame([row]).to_csv(path, mode="a", header=not os.path.exists(path), index=False)
    print(f"{tag}: ep {best[2]}/{epoch}, inner AUC {best[0]:.4f} | eval AUC {row['auc_ci']} MCC {row['mcc']} "
          f"IC {row['ic']} ({secs:.0f}s)", flush=True)


def fold_setup(fold_names):
    """{fold: ([fit, inner, eval] sample_id, nhãn cho metrics.evaluate, nhãn dòng chấm)}, như gate_v4.main. Không đọc test."""
    labels = pd.read_parquet(data.PARQUET, columns=G.L.M.LABEL_COLS, filters=[("split", "!=", "test")])
    labels["date"] = pd.to_datetime(labels["date"])
    labels = labels[labels["head1_mask"] == 1].reset_index(drop=True)
    folds = {}
    for fold in fold_names:
        ids = []
        for p in ("fit", "inner", "val"):
            part_rows = data.select_rows(p, fold=G.L.FOLDS[fold])
            ids.append(part_rows["sample_id"].to_numpy())
        if fold == "Fval":
            assert tuple(map(len, ids)) == FVAL_N, tuple(map(len, ids))
        lab = labels.assign(split=np.where(labels["sample_id"].isin(ids[2]), "eval", "other"))
        lab.loc[lab["sample_id"].isin(ids[0]), "split"] = "train"
        folds[fold] = (ids, lab, lab[lab["split"] == "eval"])
        print(f"[{fold}] fit {len(ids[0])} inner {len(ids[1])} eval {len(ids[2])}", flush=True)
    return folds


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--encoder", nargs="+", required=True)
    ap.add_argument("--head", nargs="+", default=["cls"], choices=["cls", "cls_heavy"])
    ap.add_argument("--variant", nargs="+", default=["no_ob", "ob_lag1"], choices=["no_ob", "ob_lag1", "orig"])
    ap.add_argument("--fold", nargs="+", default=list(G.L.FOLDS), choices=list(G.L.FOLDS))
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--d", type=int, default=128)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--patience", type=int, default=5)
    ap.add_argument("--bs", type=int, default=256)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--wd", type=float, default=1e-2)
    ap.add_argument("--n-boot", type=int, default=1000)
    a = ap.parse_args()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    os.makedirs(OUT, exist_ok=True)
    data.verify_parquet()
    df = data.load(["ohlcv_window", "tabular_safe_vector", "tabular_safe_mask"], splits=("train", "val"))
    row_of = pd.Series(np.arange(len(df)), index=df["sample_id"])
    y = torch.from_numpy(df["y"].to_numpy().copy()).to(dev)
    r = torch.from_numpy(df["excess_return_5d_clip"].to_numpy(np.float32)).to(dev)
    folds = fold_setup(a.fold)
    for variant in a.variant:
        X = {}
        for k, v in inputs(df, variant).items():
            X[k] = v.to(dev)
        widths = {g: X[g].shape[1] for g in ["tab"] + GROUPS}
        for fold, (ids, lab, ev_lab) in folds.items():
            pos = []
            for i in ids:
                pos.append(row_of.loc[i].to_numpy())
            for head in a.head:
                for enc in a.encoder:
                    for seed in a.seeds:
                        run(a, X, y, r, widths, df, pos, fold, enc, head, variant, seed, lab, ev_lab, dev)


if __name__ == "__main__":
    main()
