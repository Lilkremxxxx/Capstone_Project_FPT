"""Thư viện pattern từ cột có sẵn, chấm trên dòng có pattern bật (NHAT_KY_LAPTOP.md §26).

python run_patterns.py  ->  results/laptop/head1_xs/{patterns_kept.csv, patterns_eval.csv}
"""
import numpy as np
import pandas as pd

import ev_features as EV
import run_own
import run_tone
import run_xs as R

PH8 = R.TASK.parents[1] / "News/v2/process/phase_8_official_risk_events/events_hose.parquet"
MIN_N, MIN_EDGE, MIN_YR_N = 100, 0.08, 15


def window_flags(meta, raw, items, names):
    """items: ticker, i (vị trí phiên hiệu lực), cờ bool theo tên -> cờ 'có ≥ 1 mục trong t−4..t' cho từng dòng."""
    n_cal = int(meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).max()) + 1
    tick = sorted(raw["ticker"].unique())
    tpos = {t: j for j, t in enumerate(tick)}
    pos = meta["date"].map({t: i for i, t in enumerate(np.sort(meta["date"].unique()))}).to_numpy()
    rows = raw["ticker"].map(tpos).to_numpy()
    out = {}
    for c in names:
        grid = np.zeros((len(tick), n_cal + 5), int)
        sub = items[items[c] & items["ticker"].isin(tpos)]
        for k in range(5):
            np.add.at(grid, (sub["ticker"].map(tpos).to_numpy(), sub["i"].to_numpy() + k), 1)
        out[c] = grid[rows, pos] > 0
    return pd.DataFrame(out, index=meta.index)


def session_index(cal, ts):
    """Giờ đăng -> phiên hiệu lực: trước 14:15 thuộc phiên của ngày đó (nếu là phiên), còn lại phiên kế tiếp."""
    d = ts.dt.tz_localize(None).dt.normalize().to_numpy()
    late = (ts.dt.hour * 60 + ts.dt.minute >= 14 * 60 + 15).to_numpy()
    i = np.searchsorted(cal, d, side="left")
    i = np.where(late & (i < len(cal)) & (cal[np.minimum(i, len(cal) - 1)] == d), i + 1, i)
    return i


def build_events(meta, X, raw):
    cal = np.sort(meta["date"].unique())
    pos = {t: i for i, t in enumerate(cal)}
    ev = EV.ev_block(raw, EV.load_events())
    own = run_own.own_block(meta, raw)
    tone = run_tone.tone_block(meta, raw)
    E = pd.DataFrame(index=meta.index)
    E["E1_stockdiv_ahead"] = ev["ev.stock_ratio5"].fillna(0).to_numpy() > 0
    E["E2_post_ex"] = ev["ev.sess_since_ex"].to_numpy() <= 3
    E["E3_own_dec"] = own["own.dec5"].to_numpy() > 0.1
    E["E4_own_inc"] = own["own.inc5"].to_numpy() > 0.1
    E["E5_tone_strongneg"] = tone["tone.strong_neg5"].to_numpy() == 1
    E["E6_tone_pos_today"] = tone["tone.today"].to_numpy() >= 1
    # bài tin theo loại (catalyst_group, growth_direction_fixed), cửa sổ t−4..t theo effective_trade_date
    a = pd.read_csv(run_tone.D / "titles.csv", usecols=["article_id", "ticker", "effective_trade_date"]).merge(
        pd.read_csv(run_tone.D / "existing_fields.csv"), on="article_id")
    a["effective_trade_date"] = pd.to_datetime(a["effective_trade_date"])
    a = a[a["effective_trade_date"].isin(set(cal))]
    a["i"] = a["effective_trade_date"].map(lambda d: pos[np.datetime64(d)])
    cg, gd = a["catalyst_group"], a["growth_direction_fixed"]
    a["legal_news"] = cg == "legal_penalty"
    a["E8_earn_pos"] = (cg == "earnings_release") & (gd == "positive")
    a["E9_earn_neg"] = (cg == "earnings_release") & (gd == "negative")
    a["E10_equity_iss"] = cg == "equity_issuance"
    a["E11_debt"] = cg.isin(["debt_issuance", "debt_redemption"])
    a["E12_mna"] = cg == "m_and_a"
    a["E13_mgmt"] = cg == "management_change"
    W = window_flags(meta, raw, a, ["legal_news", "E8_earn_pos", "E9_earn_neg", "E10_equity_iss", "E11_debt", "E12_mna", "E13_mgmt"])
    h = pd.read_parquet(PH8)
    h = h[h["type"].isin(["court", "criminal"])].copy()
    h["i"] = session_index(cal, h["time"])
    h = h[h["i"] < len(cal)]
    h["legal_off"] = True
    Wh = window_flags(meta, raw, h, ["legal_off"])
    E["E7_legal"] = (W["legal_news"] | Wh["legal_off"]).to_numpy()
    for c in W.columns.drop("legal_news"):
        E[c] = W[c].to_numpy()
    # bối cảnh: tam phân vị trong ngày
    C = {"all": np.ones(len(meta), bool)}
    for col, short in (("tech.rs20", "rs20"), ("tech.logval20", "liq")):
        r = X[col].groupby(meta["date"]).rank(pct=True).to_numpy()
        C[f"{short}_lo"], C[f"{short}_hi"] = r <= 1 / 3, r > 2 / 3
    f = X["tech.fnet5"].to_numpy()
    C["fnet_neg"], C["fnet_pos"] = f < 0, f > 0
    return E, C


def mine(E, C, y_lab, yr, rows):
    up, dn = y_lab == 1, y_lab == 0
    base = up[rows].mean() - dn[rows].mean()
    kept, allc = [], []
    for e in E.columns:
        for c, cm in C.items():
            m = np.zeros(len(y_lab), bool)
            m[rows] = (E[e].to_numpy() & cm)[rows]
            n = int(m.sum())
            if n == 0:
                continue
            edge = up[m].mean() - dn[m].mean() - base
            yrs = [(y, up[m & (yr == y)].mean() - dn[m & (yr == y)].mean() - base) for y in np.unique(yr[m]) if (m & (yr == y)).sum() >= MIN_YR_N]
            same = len(yrs) >= 2 and all(np.sign(v) == np.sign(edge) for _, v in yrs)
            rec = {"pattern": f"{e}&{c}", "n": n, "edge": round(edge, 4), "years_ok": f"{sum(np.sign(v) == np.sign(edge) for _, v in yrs)}/{len(yrs)}",
                   "keep": n >= MIN_N and abs(edge) >= MIN_EDGE and same}
            allc.append(rec)
            if rec["keep"]:
                kept.append((e, c, int(np.sign(edge))))
    return kept, allc


def boot_ci(dates, a, b=None, n=1000, seed=0):
    rng = np.random.default_rng(seed)
    ud = np.unique(dates)
    gi = {d: np.flatnonzero(dates == d) for d in ud}
    out = []
    for _ in range(n):
        ix = np.concatenate([gi[d] for d in rng.choice(ud, len(ud))])
        out.append(a[ix].mean() - (b[ix].mean() if b is not None else 0.5))
    return np.percentile(out, [2.5, 97.5])


def main():
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    E, C = build_events(meta, X, raw)
    y_lab = meta["label_direction"].to_numpy()
    yr = meta["date"].dt.year.to_numpy()
    dates = meta["date"].to_numpy()
    print("tỷ lệ dòng bật theo E (toàn bộ, không test):", E.mean().round(4).to_dict())
    kept_rows, ev_rows = [], []
    for fold in R.B.FOLDS:
        fit, inner, ev = R.B.fold_split(meta, fold)
        mrows = np.concatenate([fit, inner])
        kept, allc = mine(E, C, y_lab, yr, mrows)
        for r in allc:
            kept_rows.append({"fold": fold, **r})
        print(f"\n{fold}: giữ {len(kept)}/{len(allc)} pattern:", [f"{e}&{c}:{'UP' if s > 0 else 'DOWN'}" for e, c, s in kept], flush=True)
        vote = np.zeros(len(meta))
        nvote = np.zeros(len(meta))
        for e, c, s in kept:
            m = E[e].to_numpy() & C[c]
            vote[m] += s
            nvote[m] += 1
        fired = (nvote > 0) & (np.abs(vote) == nvote)          # bật và không mâu thuẫn
        conflict = (nvote > 0) & ~fired
        sp = pd.read_parquet(R.OUT / "preds" / f"S_nt_{fold}.parquet").set_index("sample_id")
        s_dir = np.full(len(meta), np.nan)
        loc = meta["sample_id"].iloc[ev].to_numpy()
        s_dir[ev] = np.sign(sp.loc[loc, "p_up"].to_numpy() - sp.loc[loc, "p_down"].to_numpy())
        evm = np.zeros(len(meta), bool)
        evm[ev] = True
        sel = evm & fired & np.isin(y_lab, [0, 1])
        truth = np.where(y_lab == 1, 1, -1)
        hit_p = (np.sign(vote) == truth)[sel].astype(float)
        hit_s = (s_dir == truth)[sel].astype(float)
        rec = {"fold": fold, "n_kept": len(kept), "n_eval": int(evm.sum()), "n_fired": int((evm & fired).sum()),
               "frac_fired": round((evm & fired).mean() / evm.mean(), 4), "n_conflict": int((evm & conflict).sum()), "n_updown_fired": int(sel.sum())}
        if sel.sum():
            lo, hi = boot_ci(dates[sel], hit_p)
            dlo, dhi = boot_ci(dates[sel], hit_p, hit_s)
            rec |= {"acc_pattern": round(hit_p.mean(), 4), "ci_lo": round(0.5 + lo, 4), "ci_hi": round(0.5 + hi, 4),
                    "acc_S_nt_same_rows": round(hit_s.mean(), 4), "d_vs_S_nt": round(hit_p.mean() - hit_s.mean(), 4),
                    "d_ci_lo": round(dlo, 4), "d_ci_hi": round(dhi, 4)}
            for e, c, s in kept:                                  # mô tả từng pattern (không dùng để chọn)
                m = sel & E[e].to_numpy() & C[c]
                if m.sum():
                    rec[f"{e}&{c}"] = f"n={int(m.sum())} acc={(np.sign(s) == truth[m]).mean():.3f}"
        ev_rows.append(rec)
        print(rec, flush=True)
    pd.DataFrame(kept_rows).to_csv(R.OUT / "patterns_kept.csv", index=False)
    pd.DataFrame(ev_rows).to_csv(R.OUT / "patterns_eval.csv", index=False)


if __name__ == "__main__":
    main()
