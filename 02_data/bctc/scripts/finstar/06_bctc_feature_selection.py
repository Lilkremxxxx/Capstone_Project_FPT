"""
Phase 6: select BCTC numeric features (05d: c_* non-bank, b_* bank). Text is not a tabular candidate.
Gates (fitted on TRAIN only; VAL only confirms; TEST is never read):
  1. coverage on train rows of the feature's group (bank / non-bank) >= MIN_COVERAGE, not constant
  2. daily cross-sectional Rank-IC vs excess_return_20d (quarterly statements move prices over weeks, not 5 days),
     sampled every 5th session; Newey-West t; Benjamini-Hochberg FDR <= FDR_Q across candidates and same sign in
     >= 3 of the 4 yearly folds 2021-2024. IC is computed within the group, banks need >= MIN_NAMES_BANK names/day.
     The 5d IC in the first EVENT_DAYS after disclosure is reported (not gated): the 5d label only sees BCTC there.
  2b. within-ticker IC (ticker mean removed) must keep the sign
  3. redundancy: Spearman |rho| > MAX_RHO -> keep the feature with the larger |t|
  4. block ablation with HistGradientBoosting: walk-forward (train years < Y -> Y) and train -> val
Outputs: reports/bctc_feature_registry.csv, reports/bctc_feature_selection.md
"""

import importlib.util
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from scipy.stats import norm
from sklearn.metrics import f1_score, matthews_corrcoef, roc_auc_score

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DATA = os.path.join(BASE_DIR, "BCTC_Done", "finstar")
REPORTS = os.path.join(BASE_DIR, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports")
SKELETON = os.path.join(DATA, "01_labels_skeleton.parquet")
FEATURES_OBS = os.path.join(DATA, "05_bctc_features_obs.parquet")
CANONICAL_V1 = os.path.join(DATA, "finstar_train_ready_v1.parquet")
REGISTRY = os.path.join(DATA, "bctc_feature_registry.csv")
REPORT = os.path.join(REPORTS, "bctc_feature_selection.md")

MIN_COVERAGE, FDR_Q, MIN_FOLDS, MAX_RHO = 0.30, 0.10, 3, 0.8
MIN_WITHIN_T = 1.0
TARGET, EVENT_DAYS = "excess_return_20d", 10
WALK_FORWARD_YEARS = [2022, 2023, 2024]
FOLD_YEARS = [2021, 2022, 2023, 2024]
MIN_NAMES, MIN_NAMES_BANK = 15, 8  # tickers with a value on a date for its IC to count (12 banks in the universe)
SEEDS = [0, 1, 2]
V1_BCTC_SLOTS = {3: "revenue", 6: "net_profit", 7: "total_assets", 8: "total_liabilities", 9: "equity", 10: "roe", 11: "roa"}
MACRO_NAMES = ["brent_oil", "brent_ret5", "brent_ret20", "dxy", "dxy_ret5", "us10y", "us10y_diff5", "usdvnd",
               "vcb_ret5", "mkt_ret5", "mkt_vol20", "macro_stress_index"]


def kind(name):
    return {"b_": "bank", "c_": "non-bank"}.get(name[:2], "all")


def benjamini_hochberg(p, q):
    """True where H0 is rejected at false discovery rate q (NaN p never rejected)."""
    p = np.asarray(p, dtype=float)
    ok = ~np.isnan(p)
    order = np.argsort(np.where(ok, p, np.inf))
    passed = np.where(ok, p, np.inf)[order] <= q * np.arange(1, len(p) + 1) / max(ok.sum(), 1)
    out = np.zeros(len(p), dtype=bool)
    if passed.any():
        out[order[:np.nonzero(passed)[0].max() + 1]] = True
    return out


def daily_rank_ic(df, col, target=TARGET, min_names=MIN_NAMES):
    """Spearman IC per date (dates with >= min_names values)."""
    sub = df[["date", col, target]].dropna()
    sizes = sub.groupby("date")[col].transform("size")
    sub = sub[sizes >= min_names]
    if sub.empty:
        return pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    ranked = sub.groupby("date")[[col, target]].rank()
    ranked["date"] = sub.date
    ic = ranked.groupby("date").apply(lambda g: g[col].corr(g[target]))
    return ic.dropna()


def newey_west_t(x, lags=12):
    # IC is sampled every 5 sessions but a filing's features persist ~60 sessions: 12 lags cover that.
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 10:
        return np.nan
    e = x - x.mean()
    var = e @ e / n
    for k in range(1, lags + 1):
        var += 2 * (1 - k / (lags + 1)) * (e[k:] @ e[:-k]) / n
    return x.mean() / np.sqrt(var / n) if var > 0 else np.nan


def price_features(skel):
    """Past-only price features from the label skeleton (OHLCV-only baseline)."""
    s = skel.sort_values(["ticker", "date"]).copy()
    g = s.groupby("ticker")
    logc = np.log(s.close)
    s["ret1"] = g.close.pct_change()
    s["ret5"] = logc - g.close.shift(5).pipe(np.log)
    s["ret20"] = logc - g.close.shift(20).pipe(np.log)
    s["vol20"] = s.groupby("ticker").ret1.transform(lambda r: r.rolling(20, min_periods=10).std())
    s["volu_ratio"] = np.log1p(s.volume) - s.groupby("ticker").volume.transform(
        lambda v: np.log1p(v).rolling(20, min_periods=5).mean())
    s["range"] = (s.high - s.low) / s.close
    # 20-session forward excess return vs the daily median; NaN when the horizon leaves the row's split.
    fwd = g.close.shift(-20) / s.close - 1
    fwd = fwd.where(g.split.shift(-20).eq(s.split))
    s["excess_return_20d"] = fwd - fwd.groupby(s.date).transform("median")
    return s[["sample_id", "ret1", "ret5", "ret20", "vol20", "volu_ratio", "range", "excess_return_20d"]]


def load():
    skel = pd.read_parquet(SKELETON)
    feats = pd.read_parquet(FEATURES_OBS).drop(columns=["ticker", "date", "split"])
    v1 = pd.read_parquet(CANONICAL_V1, columns=["sample_id", "macro_tabular", "tabular_feature_vector",
                                                "tabular_mask_vector"])
    macro = pd.DataFrame(np.vstack(v1.macro_tabular.to_numpy()), columns=MACRO_NAMES)
    tab = np.vstack(v1.tabular_feature_vector.to_numpy())
    mask = np.vstack(v1.tabular_mask_vector.to_numpy())
    raw = pd.DataFrame({f"v1_{n}": np.where(mask[:, i] > 0, tab[:, i], np.nan) for i, n in V1_BCTC_SLOTS.items()})
    v1 = pd.concat([v1[["sample_id"]], macro, raw], axis=1)
    df = (skel.merge(price_features(skel), on="sample_id", validate="one_to_one")
              .merge(feats, on="sample_id", validate="one_to_one")
              .merge(v1, on="sample_id", validate="one_to_one"))
    df["date"] = pd.to_datetime(df.date)
    return df.sort_values(["ticker", "date"]).reset_index(drop=True)


def candidates(df):
    skip = {"sample_id", "prediction_at", "bctc_filing_id", "bctc_available_at", "bctc_pit_status"}
    obs_cols = pd.read_parquet(FEATURES_OBS).columns
    return [c for c in obs_cols if c not in skip | {"ticker", "date", "split"}]


def univariate(train, val, cands, banks):
    dates = np.sort(train.date.unique())[::5]  # sampled every 5 sessions; NW lags cover the 20d overlap
    tr = train[train.date.isin(dates)]
    vdates = np.sort(val.date.unique())[::5]
    va = val[val.date.isin(vdates)]
    rows = []
    for c in cands:
        group = {"bank": train.ticker.isin(banks), "non-bank": ~train.ticker.isin(banks)}.get(kind(c), train.ticker.notna())
        x = train.loc[train.bctc_filing_id.notna() & group, c]
        names = MIN_NAMES_BANK if kind(c) == "bank" else MIN_NAMES
        ic = daily_rank_ic(tr, c, min_names=names)
        folds = [ic[ic.index.year == y].mean() for y in FOLD_YEARS]
        sign = np.sign(ic.mean()) if len(ic) else 0
        vic = daily_rank_ic(va, c, min_names=names)
        event_ic = daily_rank_ic(tr[tr.days_since_disclosure <= EVENT_DAYS], c, target="excess_return_5d",
                                 min_names=max(5, names // 2))
        # Ticker-level means rarely persist (train vs val), so the signal must survive removing each ticker's mean.
        past_mean = train.groupby("ticker")[c].transform(lambda s: s.expanding().mean().shift())  # train is date-sorted
        within = daily_rank_ic(tr.assign(**{c: tr[c] - past_mean.loc[tr.index]}), c, min_names=names)
        ticker_share = (x.groupby(train.loc[x.index, "ticker"]).transform("mean").var() / x.var()) if x.var() > 0 else np.nan
        t = newey_west_t(ic.to_numpy())
        rows.append(dict(
            ticker_var_share=ticker_share, within_ic_mean=within.mean(), within_ic_tstat=newey_west_t(within.to_numpy()),
            name=c, kind=kind(c), coverage_train=x.notna().mean(), n_unique=x.nunique(),
            ic_mean=ic.mean(), ic_std=ic.std(), ic_days=len(ic), ic_tstat=t, ic_pvalue=2 * norm.sf(abs(t)),
            folds_sign_consistent=int(sum(np.sign(f) == sign for f in folds if pd.notna(f))),
            **{f"ic_{y}": f for y, f in zip(FOLD_YEARS, folds)},
            event_ic5_mean=event_ic.mean(), event_ic5_days=len(event_ic),
            val_ic_mean=vic.mean(), val_ic_days=len(vic),
        ))
    reg = pd.DataFrame(rows)
    reg["gate_coverage"] = (reg.coverage_train >= MIN_COVERAGE) & (reg.n_unique > 1)
    reg["fdr_reject"] = benjamini_hochberg(reg.ic_pvalue.where(reg.gate_coverage), FDR_Q)
    reg["gate_ic"] = reg.fdr_reject & (reg.folds_sign_consistent >= MIN_FOLDS)
    reg["gate_within"] = (np.sign(reg.within_ic_mean) == np.sign(reg.ic_mean)) & (reg.within_ic_tstat.abs() >= MIN_WITHIN_T)
    return reg


def deduplicate(train, reg):
    passed = reg[reg.gate_coverage & reg.gate_ic & reg.gate_within].sort_values("ic_tstat", key=np.abs, ascending=False)
    rho = train[passed.name.tolist()].corr(method="spearman") if len(passed) else pd.DataFrame()
    keep, rep = [], {}
    for name in passed.name:
        twin = next((k for k in keep if abs(rho.loc[name, k]) > MAX_RHO), None)
        if twin is None:
            keep.append(name)
            rep[name] = name
        else:
            rep[name] = twin
    reg["redundant_with"] = reg.name.map(lambda n: rep.get(n) if rep.get(n) not in (None, n) else "")
    reg["selected"] = reg.name.isin(keep)
    return reg, rho


def walk_forward(train, val, cols):
    """fit_eval on folds (train years < Y -> year Y) and train -> val; walk-forward means plus val metrics."""
    wf = pd.DataFrame([fit_eval(train[train.date.dt.year < y], train[train.date.dt.year == y], cols)[0]
                       for y in WALK_FORWARD_YEARS])
    val_metrics, model = fit_eval(train, val, cols)
    return {"wf_macro_f1": wf.macro_f1.mean(), "wf_rank_ic": wf.rank_ic.mean(),
            **{f"val_{k}": v for k, v in val_metrics.items()}}, model


def fit_eval(train, val, cols):
    """Mean val metrics over SEEDS for a HistGradientBoosting direction model on `cols`."""
    y_tr, y_va = train.label_direction, val.label_direction
    res = []
    for seed in SEEDS:
        clf = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31,
                                             l2_regularization=1.0, early_stopping=False, random_state=seed)
        clf.fit(train[cols], y_tr)
        proba = pd.DataFrame(clf.predict_proba(val[cols]), columns=clf.classes_, index=val.index)
        pred = clf.predict(val[cols])
        score = proba[1] - proba[0]  # P(UP) - P(DOWN)
        ic = (pd.DataFrame({"date": val.date, "s": score, "r": val.excess_return_5d})
              .groupby("date").apply(lambda g: spearmanr(g.s, g.r)[0]))
        res.append(dict(macro_f1=f1_score(y_va, pred, average="macro"), mcc=matthews_corrcoef(y_va, pred),
                        auc_up=roc_auc_score(y_va == 1, proba[1]), auc_down=roc_auc_score(y_va == 0, proba[0]),
                        rank_ic=ic.mean(), rank_ic_t=newey_west_t(ic.to_numpy()[::5])))
    return pd.DataFrame(res).mean().to_dict(), clf


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    df = load()
    train, val = df[df.split == "train"].copy(), df[df.split == "val"].copy()
    banks = set(df.loc[df.b_npl_ratio.notna(), "ticker"])
    cands = candidates(df)
    reg = univariate(train, val, cands, banks)
    reg, rho = deduplicate(train, reg)

    base = ["ret1", "ret5", "ret20", "vol20", "volu_ratio", "range"] + MACRO_NAMES
    v1_raw = [f"v1_{n}" for n in V1_BCTC_SLOTS.values()]
    sel_num = reg[reg.selected].name.tolist()
    blocks = {
        "A. price + macro (baseline)": base,
        "B. A + BCTC thô v1": base + v1_raw,
        "C. A + BCTC đã chọn": base + sel_num,
        "E. A + toàn bộ ứng viên": base + cands,
    }
    ablation, models = {}, {}
    for name, cols in blocks.items():
        ablation[name], models[name] = walk_forward(train, val, cols)
        print(name, {k: round(v, 4) for k, v in ablation[name].items()})
    ablation = pd.DataFrame(ablation).T

    final = "C. A + BCTC đã chọn"
    pi = permutation_importance(models[final], val[blocks[final]], val.label_direction, scoring="f1_macro",
                                n_repeats=5, random_state=0)
    imp = pd.Series(pi.importances_mean, index=blocks[final])
    reg["val_perm_importance"] = reg.name.map(imp)

    def reason(r):
        if not r.gate_coverage:
            return f"coverage {r.coverage_train:.0%} < {MIN_COVERAGE:.0%}" if r.coverage_train < MIN_COVERAGE else "constant"
        if not r.gate_ic:
            fdr = "qua" if r.fdr_reject else "trượt"
            return f"IC 20d yếu: t={r.ic_tstat:.2f} (FDR {fdr}), cùng dấu {r.folds_sign_consistent}/4 năm"
        if not r.gate_within:
            return f"chỉ là danh tính mã: IC trong mã t={r.within_ic_tstat:.2f} ({r.ticker_var_share:.0%} phương sai do mã)"
        if r.redundant_with:
            return f"trùng với {r.redundant_with} (|rho|>{MAX_RHO})"
        return f"chọn: t={r.ic_tstat:.2f}, cùng dấu {r.folds_sign_consistent}/4, val IC {r.val_ic_mean:+.3f}"
    reg["reason"] = reg.apply(reason, axis=1)
    reg = reg.assign(_t=reg.ic_tstat.abs()).sort_values(["selected", "_t"], ascending=False).drop(columns="_t")
    reg.to_csv(REGISTRY, index=False, encoding="utf-8")

    y = val.label_direction
    naive = dict(macro_f1=f1_score(y, np.full(len(y), train.label_direction.mode()[0]), average="macro"))
    dist_tr = train.label_direction.value_counts(normalize=True).rename({1: "UP", 0: "DOWN", -1: "FLAT"})
    dist_va = y.value_counts(normalize=True).rename({1: "UP", 0: "DOWN", -1: "FLAT"})
    status = df.groupby("split").bctc_pit_status.value_counts(normalize=True).unstack().fillna(0)

    cols = ["name", "kind", "coverage_train", "ic_mean", "ic_tstat", "ic_pvalue", "folds_sign_consistent",
            "within_ic_tstat", "ticker_var_share", "event_ic5_mean", "val_ic_mean", "val_perm_importance", "reason"]
    fmt = lambda d: d.to_markdown(index=False, floatfmt=".3f")  # noqa: E731
    report = f"""# Chọn feature BCTC số (Vietcap IQ, tách ngân hàng / phi ngân hàng)

Sinh bởi `scripts/06_bctc_feature_selection.py`. Train: {len(train):,} quan sát, val: {len(val):,}; test **không đọc**.
Seeds {SEEDS}. Target IC: `excess_return_20d` (so với median 48 mã, không vượt ranh giới split). Label ablation: `label_direction` 5 phiên (±1%).

> **Cấu hình: {"VERIFIED + PROVIDER_CONSENSUS" if (df.bctc_pit_status == "PROVIDER_CONSENSUS").any() else "chỉ VERIFIED"}.**
> PROVIDER_CONSENSUS (Vietcap + CafeF, `BCTC_Process/09_Provider_Consensus_Dates/RESULTS.md`) chưa được xác minh độc lập:
> backtest trên 60 kỳ verified cho 0 kỳ sớm hơn ngày thật, nhưng 1.061 kỳ còn lại chưa kiểm PDF. Không báo cáo kết
> quả này như thể đã xác minh. Rerun `05c → 06` nếu có thêm kỳ VERIFIED. Số liệu BCTC lấy từ Vietcap IQ
> (số quý), OCR chỉ để đối chứng: `reports/bctc_ocr_vs_api_reconciliation.md`. Giá trị API là bản mới nhất của
> nhà cung cấp, có thể đã điều chỉnh hồi tố; ngày hiệu lực lấy muộn hơn giữa ngày công bố và publicDate API.

## Trạng thái nguồn ngày công bố (tỷ lệ dòng)
{fmt(status.reset_index())}

## Phân phối nhãn
Train: {dist_tr.round(3).to_dict()} · Val: {dist_va.round(3).to_dict()}

## Cổng lọc
1. Coverage trên dòng train có BCTC **trong nhóm của feature** (`b_*` ngân hàng, `c_*` phi ngân hàng) ≥ {MIN_COVERAGE:.0%}.
2. Rank-IC 20 phiên theo ngày, trong nhóm (mỗi 5 phiên, ≥{MIN_NAMES} mã/ngày; ngân hàng ≥{MIN_NAMES_BANK}), p-value Newey-West,
   Benjamini-Hochberg FDR ≤ {FDR_Q:.0%} trên toàn bộ ứng viên, cùng dấu ≥ {MIN_FOLDS}/4 năm 2021–2024.
   `event_ic5_mean`: IC 5 phiên trong {EVENT_DAYS} ngày đầu sau công bố (chỉ báo cáo).
2b. IC sau khi trừ trung bình train của từng mã phải cùng dấu và |t| ≥ {MIN_WITHIN_T} (thứ hạng lợi nhuận vượt trội
   theo mã không lặp lại train→val, nên feature chỉ mã hóa "mã nào" sẽ không tổng quát hóa).
3. Spearman |rho| > {MAX_RHO} → giữ feature |t| lớn hơn.
4. Ablation HistGradientBoosting: walk-forward theo năm {WALK_FORWARD_YEARS} (train các năm trước → năm đó) và train → val (trung bình {len(SEEDS)} seed).

Ứng viên: {len(cands)} · qua cổng 1: {int(reg.gate_coverage.sum())} · qua cổng 2: {int((reg.gate_coverage & reg.gate_ic).sum())} · qua cổng 2b: {int((reg.gate_coverage & reg.gate_ic & reg.gate_within).sum())} · **được chọn: {int(reg.selected.sum())}** ({int((reg.selected & (reg.kind == 'bank')).sum())} ngân hàng, {int((reg.selected & (reg.kind == 'non-bank')).sum())} phi ngân hàng).

## Feature được chọn
{fmt(reg[reg.selected][cols])}

## Ablation (walk-forward + val)
Naive (luôn đoán lớp phổ biến nhất của train): macro-F1 {naive['macro_f1']:.3f}.

{fmt(ablation.reset_index().rename(columns={'index': 'block'}))}

## Toàn bộ ứng viên
{fmt(reg[cols])}

Không chứng nhận toàn bộ mô hình không leakage; xem `reports/bctc_features_join_summary.json` cho số vi phạm PIT.
"""
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write(report)
    print(f"Wrote {REGISTRY} and {REPORT}")
    print(reg[cols].to_string())


if __name__ == "__main__":
    main()
