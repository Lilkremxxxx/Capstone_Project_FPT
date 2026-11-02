"""Mạng nhỏ đọc từng bài tin bằng attention (NHAT_KY_LAPTOP.md §23). Biến thể NUM / NEWS / PLACEBO, 3 fold × 3 seed.
Nhánh số = token ob_lag1 (tech, trade, media, macro, cal, tab: giá trị + mask) + embedding ngành (không ticker).
Nhánh tin = bài trong news_idx của mẫu (t−4..t, dựng sẵn ở build_token_features.py), tối đa 16 bài gần nhất; mỗi bài:
PCA 32 của bge-m3 (fit trên bài thuộc phần fit của fold), loại tin, chiều số liệu, 11 cột số + mask, tuổi tin.

python run_newsnn.py  ->  results/laptop/head1_xs/{newsnn.csv, newsnn_paired.csv, newsnn_epochs.csv} + preds/NN_<variant>_<fold>.parquet
python run_newsnn.py --tone  ->  thêm one-hot tone Gemini (5 mức) vào mỗi bài (§23c), file hậu tố _tone
"""
import sys
import time

import numpy as np
import pandas as pd
import torch
from sklearn.decomposition import PCA
from torch import nn

import run_xs as R

K, D_PCA, SEEDS, EPOCHS, PATIENCE, BS = 16, 32, (0, 1, 2), 30, 5, 512
DEV = "cuda" if torch.cuda.is_available() else "cpu"
TOK = R.B.tokens_path("ob_lag1")[0]
TONE = "--tone" in sys.argv
SFX = "_tone" if TONE else ""


class Net(nn.Module):
    def __init__(self, d_num, n_sec, n_cat, n_dir, d_art, use_news):
        super().__init__()
        self.use_news = use_news
        self.sec = nn.Embedding(n_sec, 8)
        self.num = nn.Sequential(nn.Linear(d_num + 8, 128), nn.GELU(), nn.Dropout(0.2), nn.Linear(128, 128), nn.GELU())
        self.cat, self.dir, self.age = nn.Embedding(n_cat, 8), nn.Embedding(n_dir, 4), nn.Embedding(5, 4)
        self.art = nn.Sequential(nn.Linear(d_art + 8 + 4 + 4, 64), nn.GELU(), nn.Dropout(0.2))
        self.q = nn.Parameter(torch.randn(64) * 0.02)
        self.head = nn.Sequential(nn.Linear(128 + 64 + 1, 128), nn.GELU(), nn.Dropout(0.2), nn.Linear(128, 3))

    def forward(self, xnum, sec, idx, age, A):
        h = self.num(torch.cat([xnum, self.sec(sec)], 1))
        if self.use_news:
            valid = idx >= 0
            ii = idx.clamp(min=0)
            a = torch.cat([A["feat"][ii], self.cat(A["cat"][ii]), self.dir(A["dir"][ii]), self.age(age.clamp(min=0))], -1)
            e = self.art(a)
            s = (e @ self.q / 8.0).masked_fill(~valid, -1e9)
            w = torch.softmax(s, 1) * valid
            p = (w.unsqueeze(-1) * e).sum(1)
            has = valid.any(1, keepdim=True).float()
        else:
            p = torch.zeros(len(h), 64, device=h.device)
            has = torch.zeros(len(h), 1, device=h.device)
        return self.head(torch.cat([h, p, has], 1))


def load():
    meta, base = R.B.load_table()
    tok, cols = R.B.load_tokens(meta, "ob_lag1")
    parts = [base["tab"], base["tab_mask"]] + [tok[g] for g in R.B.TOKEN_GROUPS] + [tok[f"{g}_mask"] for g in R.B.TOKEN_GROUPS]
    xnum = np.concatenate(parts, 1).astype(np.float32)
    t = pd.read_parquet(TOK, columns=["sample_id", "sector_id", "news_idx", "news_age"], filters=R.B.NO_TEST)
    assert t["sample_id"].tolist() == meta["sample_id"].tolist()
    idx = np.full((len(t), K), -1, np.int64)
    age = np.full((len(t), K), -1, np.int64)
    for i, (ix, ag) in enumerate(zip(t["news_idx"], t["news_age"])):
        if len(ix):
            o = np.argsort(ag, kind="stable")[:K]
            idx[i, :len(o)], age[i, :len(o)] = np.asarray(ix)[o], np.asarray(ag)[o]
    z = np.load(TOK.parent.parent / "token_features_v3/news_items.npz", allow_pickle=True)
    assert idx.max() < len(z["emb"])
    return meta, xnum, t["sector_id"].to_numpy().astype(np.int64), idx, age, z


def placebo(idx, age, dates, seed=0):
    """Mỗi mẫu nhận bộ bài của một mẫu khác cùng ngày (hoán vị cố định)."""
    rng = np.random.default_rng(seed)
    src = np.arange(len(idx))
    for ix in pd.Series(np.arange(len(idx))).groupby(dates).groups.values():
        ix = np.asarray(ix)
        src[ix] = ix[rng.permutation(len(ix))]
    return idx[src], age[src]


def article_table(z, fit_end):
    d = pd.to_datetime(z["effective_trade_date"]).to_numpy()
    E = z["emb"].astype(np.float32)
    pca = PCA(D_PCA, random_state=0).fit(E[d < fit_end])          # chỉ bài thuộc phần fit
    parts = [pca.transform(E), np.nan_to_num(z["num"]), z["num_mask"]]
    if TONE:
        g = pd.read_parquet(R.TASK / "data/news_tone/tone_gemini.parquet").set_index("article_id")["tone"]
        tone = g.reindex(z["article_id"]).to_numpy()
        assert not np.isnan(tone).any()
        parts.append(np.eye(5)[tone.astype(int) + 2])
    feat = np.concatenate(parts, 1).astype(np.float32)
    return {"feat": torch.tensor(feat, device=DEV), "cat": torch.tensor(z["cat"].astype(np.int64), device=DEV),
            "dir": torch.tensor(z["dir"].astype(np.int64), device=DEV)}


def run_one(variant, seed, T, fit, inner, ev, y, y_lab, A, n_sec, n_cat, n_dir, log):
    torch.manual_seed(seed)
    np.random.seed(seed)
    m = Net(T["x"].shape[1], n_sec, n_cat, n_dir, A["feat"].shape[1], variant != "NUM").to(DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-2)
    freq = np.bincount(y[fit], minlength=3)
    ce = nn.CrossEntropyLoss(weight=torch.tensor(freq.sum() / (3 * freq), dtype=torch.float32, device=DEV))
    yt = torch.tensor(y, device=DEV)
    ix_t = {k: torch.tensor(v, device=DEV) for k, v in (("fit", fit), ("inner", inner), ("ev", ev))}

    def predict(rows):
        m.eval()
        with torch.no_grad():
            out = [torch.softmax(m(T["x"][b], T["sec"][b], T["idx"][b], T["age"][b], A), 1) for b in rows.split(2048)]
        m.train()
        return torch.cat(out).cpu().numpy()

    best, best_state, bad = -1.0, None, 0
    for ep in range(1, EPOCHS + 1):
        perm = ix_t["fit"][torch.randperm(len(fit), device=DEV)]
        for b in perm.split(BS):
            loss = ce(m(T["x"][b], T["sec"][b], T["idx"][b], T["age"][b], A), yt[b])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(m.parameters(), 1.0)
            opt.step()
        P = predict(ix_t["inner"])
        auc = R.auc_s(y_lab[inner], P[:, 2] - P[:, 1])
        log.append({"variant": variant, "seed": seed, "epoch": ep, "inner_auc": round(auc, 5)})
        if auc > best:
            best, bad, best_state = auc, 0, {k: v.detach().clone() for k, v in m.state_dict().items()}
        else:
            bad += 1
            if bad >= PATIENCE:
                break
    m.load_state_dict(best_state)
    return predict(ix_t["ev"]), best, ep


def main():
    meta, xnum, sec, idx, age, z = load()
    dates, exc = meta["date"].to_numpy(), meta["excess_return_5d"].to_numpy()
    y_lab = meta["label_direction"].to_numpy()
    y = np.searchsorted(R.B.CLASSES, y_lab)
    idx_p, age_p = placebo(idx, age, dates)
    n_sec, n_cat, n_dir = int(sec.max()) + 1, int(z["cat"].max()) + 1, int(z["dir"].max()) + 1
    base_T = {"x": torch.tensor(xnum, device=DEV), "sec": torch.tensor(sec, device=DEV)}
    rows, prows, log = [], [], []
    for fold in R.B.FOLDS:
        fit, inner, ev = R.B.fold_split(meta, fold)
        A = article_table(z, dates[fit].max() + np.timedelta64(1, "D"))
        sc = {}
        for variant in ("NUM", "NEWS", "PLACEBO"):
            ii, aa = (idx_p, age_p) if variant == "PLACEBO" else (idx, age)
            T = base_T | {"idx": torch.tensor(ii, device=DEV), "age": torch.tensor(aa, device=DEV)}
            t0, Ps, info = time.time(), [], []
            for seed in SEEDS:
                P, best, ep = run_one(variant, seed, T, fit, inner, ev, y, y_lab, A, n_sec, n_cat, n_dir, log)
                Ps.append(P)
                info.append(f"{best:.3f}@{ep}")
                log[-1]["fold"] = fold
            P = np.mean(Ps, 0)
            sc[variant] = P[:, 2] - P[:, 1]
            R.B.write_preds(meta, ev, P, sc[variant], R.OUT / "preds" / f"NN{SFX}_{variant}_{fold}.parquet")
            r = R.B.score(y_lab[ev], P, sc[variant], dates[ev], exc[ev])
            rows.append({"variant": variant, "fold": fold, **{k: round(r[k], 5) for k in ("AUC_UPDOWN", "IC", "MCC", "logloss")},
                         "inner_best@epoch": " ".join(info), "runtime_s": round(time.time() - t0)})
            print(rows[-1], flush=True)
        for v in ("NEWS", "PLACEBO"):
            lo, hi = R.paired_boot(y_lab[ev], dates[ev], sc[v], sc["NUM"])
            prows.append({"variant": v, "vs": "NUM", "fold": fold, "d_auc": round(R.auc_s(y_lab[ev], sc[v]) - R.auc_s(y_lab[ev], sc["NUM"]), 5),
                          "ci_lo": round(lo, 5), "ci_hi": round(hi, 5)})
            print(prows[-1], flush=True)
    pd.DataFrame(rows).to_csv(R.OUT / f"newsnn{SFX}.csv", index=False)
    pd.DataFrame(prows).to_csv(R.OUT / f"newsnn{SFX}_paired.csv", index=False)
    pd.DataFrame(log).to_csv(R.OUT / f"newsnn{SFX}_epochs.csv", index=False)
    t = pd.DataFrame(rows).pivot(index="variant", columns="fold", values="AUC_UPDOWN")[["F2023", "F2024", "Fval"]]
    t["mean"] = t.mean(1)
    print(t.round(4))
    print(pd.DataFrame(prows).groupby("variant").d_auc.agg(mean="mean", n_better=lambda x: int((x > 0).sum())))


if __name__ == "__main__":
    main()
