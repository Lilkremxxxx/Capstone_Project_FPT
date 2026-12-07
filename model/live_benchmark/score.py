"""Score every sealed session whose outcome (t+5) is in the DB; cumulative table per system.

    python score.py
Per (session, system): accuracy, MCC (3 classes), macro-F1, AUC UP/DOWN (AUC of p_up - p_down on the realised UP/DOWN
tickers, as gate_v4.auc_updown), log-loss. Only tickers valid for the v4 label (traded t..t+5) are scored; a system
that skipped a ticker gets FLAT with 1/3 probabilities there (so missing answers are not free).
Cumulative: pooled over all scored rows, with a CI from a bootstrap over SESSIONS (tickers of one session move
together, so sessions are the independent units). Writes scores/per_session.csv, scores/SUMMARY.md.
"""
import glob
import json
import os
from datetime import datetime

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, matthews_corrcoef, roc_auc_score

import lib

# (session, system) left out of every score: technical failure, decided before the outcome (PROTOCOL.md §8); the sealed
# files stay as they are
EXCLUDED = {("2026-10-23", "gemini"): "agy tự cập nhật giữa lúc chạy, 0/47 (quyết định 26/10)",
            ("2026-11-10", "gemini"): "danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)",
            ("2026-11-11", "gemini"): "danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)",
            ("2026-11-12", "gemini"): "danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)",
            ("2026-11-13", "gemini"): "danh sách tài khoản agy rỗng, 0/47 (quyết định 16/11)",
            }


# From session 16/11/2026 Gemini runs on the evening of day t with web sources only before 14:15 of t (same news cut as
# the team model); before that it ran at 07:30 of t+1 and saw overnight news. The two are scored as two systems.
CLOSE_FROM = pd.Timestamp("2026-11-16")


def auc_updown(y, p):
    m = np.isin(y, ["UP", "DOWN"])
    if m.sum() < 5 or len(set(y[m])) < 2:
        return np.nan
    return roc_auc_score((y[m] == "UP").astype(int), (p[m, 2] - p[m, 1]))


def metrics(df):
    y, yh = df.y.to_numpy(), df.label.to_numpy()
    P = df[["p_flat", "p_down", "p_up"]].to_numpy(dtype=float).clip(1e-6, 1)  # an empty system file gives object columns
    P = P / P.sum(1, keepdims=True)
    # log-loss computed by hand: sklearn's log_loss assumes probability columns in sorted label order (DOWN, FLAT, UP)
    y_idx = []
    for v in y:
        y_idx.append(lib.CLASSES.index(v))
    p_true = P[np.arange(len(y)), y_idx]
    logloss = float(-np.mean(np.log(p_true)))
    return {"n": len(df), "acc": (y == yh).mean(), "mcc": matthews_corrcoef(y, yh),
            "f1_macro": f1_score(y, yh, average="macro", labels=lib.CLASSES, zero_division=0),
            "auc_updown": auc_updown(y, P),
            "logloss": logloss}


def main():
    p = lib.prices(400)
    rows, pooled, outcome_frames = [], [], []
    for d in sorted(glob.glob(os.path.join(lib.HERE, "predictions", "*"))):
        day = pd.Timestamp(os.path.basename(d))
        lab = lib.labels_for(p, day)
        if lab is None:
            continue
        outcome_frames.append((day.date(), lab))
        for f in sorted(glob.glob(os.path.join(d, "*.json"))):
            if f.endswith("_raw.json") or (f"{day.date()}", os.path.basename(f)[:-5]) in EXCLUDED:
                continue
            js = json.load(open(f))
            pr = pd.DataFrame(js["predictions"]).set_index("ticker") if js["predictions"] else pd.DataFrame()
            df = lab[["label"]].rename(columns={"label": "y"}).join(pr[["label", "p_flat", "p_down", "p_up"]] if len(pr) else
                                                                   pd.DataFrame(columns=["label", "p_flat", "p_down", "p_up"]))
            miss = df["label"].isna()
            df.loc[miss, ["label", "p_flat", "p_down", "p_up"]] = ["FLAT", 1 / 3, 1 / 3, 1 / 3]
            sysname = os.path.basename(f)[:-5]
            if sysname == "gemini" and day >= CLOSE_FROM:  # end-of-session Gemini is a separate system (PROTOCOL §8)
                sysname = "gemini_close"
            rows.append({"session": day.date(), "system": sysname, "missing": int(miss.sum()), **metrics(df)})
            pooled.append(df.rename_axis("ticker").reset_index().assign(session=day.date(), system=sysname))
    if not rows:
        print("no session has its outcome yet (needs t+5 sessions in the DB)")
        return
    R = pd.DataFrame(rows)
    os.makedirs(os.path.join(lib.HERE, "scores"), exist_ok=True)
    R.to_csv(os.path.join(lib.HERE, "scores", "per_session.csv"), index=False)
    A = pd.concat(pooled)
    rng = np.random.default_rng(0)
    lines = [f"# Live benchmark: kết quả cộng dồn (cập nhật {datetime.now():%d/%m/%Y %H:%M})", "",
             f"Số phiên đã chấm: {A.session.nunique()} ({min(A.session)} → {max(A.session)}). KTC 95%: bootstrap theo phiên.", "",
             *[f"Loại khỏi chấm: {s} {sy} ({why})." for (s, sy), why in EXCLUDED.items()], "",
             "| Hệ | n | acc | MCC [KTC] | F1 macro | AUC UP/DOWN | log-loss |", "|---|---|---|---|---|---|---|"]
    cum_rows, pair_rows = [], []
    for s, g in A.groupby("system"):
        m = metrics(g)
        days = g.session.unique()
        bs = []
        for _ in range(1000):
            pick = rng.choice(days, len(days))
            picked = []
            for x in pick:
                picked.append(g[g.session == x])
            boot = pd.concat(picked)
            y_true, y_pred = boot[["y", "label"]].to_numpy().T
            bs.append(matthews_corrcoef(y_true, y_pred))
        lo, hi = np.quantile(bs, [.025, .975])
        cum_rows.append({"system": s, "n_sessions": g.session.nunique(), **m, "mcc_lo": lo, "mcc_hi": hi})
        lines.append(f"| {s} | {m['n']} | {m['acc']:.3f} | {m['mcc']:.3f} [{lo:.3f}; {hi:.3f}] | {m['f1_macro']:.3f} | "
                     f"{m['auc_updown']:.3f} | {m['logloss']:.3f} |")
    one_row_per_ticker = A.drop_duplicates(['session', 'ticker'])
    true_counts = one_row_per_ticker.groupby('session')['y'].value_counts().unstack(fill_value=0)
    lines += ["", "Nhãn thật theo phiên: " + str(true_counts.to_dict('index'))]
    # primary endpoint: paired differences (same ticker, same session), bootstrap over sessions
    A["correct"] = (A.y == A.label).astype(float)
    P = A[["p_flat", "p_down", "p_up"]].to_numpy(dtype=float).clip(1e-6, 1)
    P = P / P.sum(1, keepdims=True)
    A["nll"] = -np.log(P[np.arange(len(A)), A.y.map({c: i for i, c in enumerate(lib.CLASSES)}).to_numpy()])
    systems = sorted(A.system.unique())
    pairs = [(a, b) for a in systems for b in ("naive_flat", "naive_momentum") if a != b and b in systems]
    if {"gemini", "team"} <= set(systems):
        pairs.append(("team", "gemini"))
    if {"gemini_close", "team"} <= set(systems):
        pairs.append(("team", "gemini_close"))
    lines += ["", "## Chênh lệch ghép cặp (kết quả chính; KTC 95% bootstrap theo phiên)", "",
              "| Hệ − mốc | số phiên | Δ độ chính xác [KTC] | Δ log-loss [KTC] (âm = tốt hơn) |", "|---|---|---|---|"]
    for a_, b_ in pairs:
        w = A[A.system.isin([a_, b_])].pivot_table(index=["session", "ticker"],
                                                   columns="system", values=["correct", "nll"])
        w = w.dropna()
        if w.empty:
            continue
        dc = (w["correct"][a_] - w["correct"][b_]).groupby(level=0).agg(["sum", "count"])
        dn = (w["nll"][a_] - w["nll"][b_]).groupby(level=0).agg(["sum", "count"])
        ss = dc.index.to_numpy()
        bc, bn = [], []
        for _ in range(2000):
            pick = rng.choice(len(ss), len(ss))
            correct_sum = dc["sum"].to_numpy()[pick].sum()
            correct_count = dc["count"].to_numpy()[pick].sum()
            bc.append(correct_sum / correct_count)
            nll_sum = dn["sum"].to_numpy()[pick].sum()
            nll_count = dn["count"].to_numpy()[pick].sum()
            bn.append(nll_sum / nll_count)
        mc = dc["sum"].sum() / dc["count"].sum()
        mn = dn["sum"].sum() / dn["count"].sum()
        pair_rows.append({"system": a_, "baseline": b_, "n_sessions": len(ss), "d_acc": mc, "d_acc_lo": np.quantile(bc, .025),
                          "d_acc_hi": np.quantile(bc, .975), "d_logloss": mn, "d_logloss_lo": np.quantile(bn, .025),
                          "d_logloss_hi": np.quantile(bn, .975)})
        lines.append(f"| {a_} − {b_} | {len(ss)} | {mc:+.3f} [{np.quantile(bc, .025):+.3f}; {np.quantile(bc, .975):+.3f}] | "
                     f"{mn:+.3f} [{np.quantile(bn, .025):+.3f}; {np.quantile(bn, .975):+.3f}] |")
    pd.DataFrame(cum_rows).to_csv(os.path.join(lib.HERE, "scores", "cumulative.csv"), index=False)
    pd.DataFrame(pair_rows).to_csv(os.path.join(lib.HERE, "scores", "paired.csv"), index=False)
    outcome_parts = []
    for d, labels in outcome_frames:
        outcome_parts.append(labels.assign(session=d))
    outcomes = pd.concat(outcome_parts)
    outcomes.to_csv(os.path.join(lib.HERE, "scores", "outcomes.csv"), index_label="ticker")
    if A.session.nunique() < 40:
        lines += ["", f"_Mới {A.session.nunique()} phiên (< 40): chỉ đọc mô tả, chưa kết luận (PROTOCOL.md mục 6)._"]
    summary = "\n".join(lines) + "\n"
    open(os.path.join(lib.HERE, "scores", "SUMMARY.md"), "w", encoding="utf-8").write(summary)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
