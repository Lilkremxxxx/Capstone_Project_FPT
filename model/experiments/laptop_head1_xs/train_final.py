"""Model cuối MHQc, đóng băng cho live benchmark (NHAT_KY_LAPTOP.md §39).

Train 5 kỳ hạn × 5 seed trên mọi dòng có nhãn (train + val + test, đến 16/09/2026), giống bản quý cuối của
run_rolling.rolling: inner = 10% ngày cuối, purge 5. Lưu booster + manifest (sha256, cột, danh mục sector).

python train_final.py            ->  Seperate_task/models/MHQc_final/{h{h}_s{s}.txt, manifest.json}
Dùng: import train_final as TF; TF.predict(F, dates) với F cùng cột manifest["features"] (A_ob bỏ ticker).
"""
import hashlib
import json
import os

os.environ["FINSTAR_ALLOW_TEST"] = "1"

import lightgbm as lgb  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import run_mh_ext as MX  # noqa: E402
import run_rolling as RR  # noqa: E402
import run_xs as R  # noqa: E402

LIVE = os.environ.get("MHQC_LIVE") == "1"  # bản 65 cột cho live benchmark (26_10_2026_Data_method/eval_mhqc/RESULTS.md)
DIR = R.TASK / ("models/MHQc_live" if LIVE else "models/MHQc_final")


def live_cols(cols):
    """Bỏ 14 cột không dựng được cho phiên sau 16/09: tab_0..5 và macro.mt_*."""
    return [c for c in cols if not (c.startswith("tab_") or c.startswith("macro.mt_"))]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def predict(F, dates, root=DIR):
    """F: DataFrame cột manifest["features"], sector là Categorical cùng danh mục. -> điểm MHQc (TB hạng trong ngày)."""
    man = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert list(F.columns) == man["features"]
    assert list(F["sector"].cat.categories) == man["sector_categories"]
    ranks = []
    for h in man["horizons"]:
        P = 0
        for s in man["seeds"]:
            f = root / f"h{h}_s{s}.txt"
            assert sha(f) == man["sha256"][f.name], f"sha256 {f.name} khác manifest"
            booster = lgb.Booster(model_file=str(f))
            seed_pred = booster.predict(F)
            P = P + seed_pred / len(man["seeds"])
        ranks.append(pd.Series(P[:, 2] - P[:, 1]).groupby(np.asarray(dates)).rank(pct=True).to_numpy())
    return np.mean(ranks, 0)


def main():
    DIR.mkdir(parents=True, exist_ok=True)
    meta, X = R.build("A_ob")
    raw = R.load_all("ob_lag1")[2]
    F = X.drop(columns=["ticker"])
    if LIVE:
        F = F[live_cols(F.columns)]
    R.XS.assert_allowed(F.columns)
    sig = pd.read_parquet(R.B.PARQUET, columns=["sample_id", "sigma_idio60"]).set_index("sample_id").loc[meta["sample_id"].to_numpy()]
    sigma = pd.Series(sig["sigma_idio60"].to_numpy(), index=meta.index)
    L = MX.labels(meta, MX.daily(meta, raw), sigma, (1, 2, 3, 4, 5), False)
    dates = meta["date"].to_numpy()
    in_head1 = meta["head1_mask"].to_numpy() == 1
    in_splits = np.isin(meta["split"].to_numpy(), ["train", "val", "test"])
    ok_rows = in_head1 & in_splits
    journal = "NHAT_KY_LAPTOP.md §34b, §38b, §39"
    if LIVE:
        model_name = "MHQc_live"
        journal = journal + " + eval_mhqc/RESULTS.md (MHQc_live)"
    else:
        model_name = "MHQc"
    sector_categories = []
    for c in F["sector"].cat.categories:
        sector_categories.append(int(c))
    man = {"model": model_name, "journal": journal, "horizons": [1, 2, 3, 4, 5], "seeds": list(R.SEEDS),
           "params": R.PARAMS, "features": list(F.columns), "sector_categories": sector_categories,
           "table": str(R.B.PARQUET.name), "table_sha256": R.B.SHA["table"], "tokens_sha256": R.B.SHA["tok_lag1"],
           "label": "h=5: label_direction; h<5: run_mh_ext.labels(resid=False), FLAT nếu |excess cộng dồn| < 0,270749·σ_idio60·√h",
           "score": "TB 5 kỳ hạn của hạng trong ngày của (p_up − p_down), TB 5 seed", "fit": {}, "sha256": {}}
    for h in man["horizons"]:
        valid = ok_rows & (L[h] != -9)
        y = np.searchsorted(R.B.CLASSES, np.where(valid, L[h], -1))
        bd = np.sort(np.unique(dates[valid]))
        n_base_dates = len(bd)
        n_in = int(np.ceil(RR.FRAC * n_base_dates))
        inner_start, fit_end = bd[-n_in], bd[-n_in - RR.PURGE]
        fit, inner = np.flatnonzero(valid & (dates < fit_end)), np.flatnonzero(valid & (dates >= inner_start))
        class_counts = np.bincount(y[fit], minlength=3)
        w = len(fit) / (3 * class_counts)
        iters = []
        for s in R.SEEDS:
            d_f = lgb.Dataset(F.iloc[fit], y[fit], weight=w[y[fit]], categorical_feature=["sector"])
            d_i = lgb.Dataset(F.iloc[inner], y[inner], weight=w[y[inner]], reference=d_f)
            b = lgb.train(R.PARAMS | {"seed": s}, d_f, 3000, valid_sets=[d_i], callbacks=[lgb.early_stopping(100, verbose=False)])
            f = DIR / f"h{h}_s{s}.txt"
            b.save_model(str(f), num_iteration=b.best_iteration)
            man["sha256"][f.name] = sha(f)
            iters.append(b.best_iteration)
        fit_first_day = str(dates[fit].min())
        fit_last_day = str(dates[fit].max())
        inner_first_day = str(dates[inner].min())
        inner_last_day = str(dates[inner].max())
        man["fit"][h] = {"fit_rows": len(fit), "fit_dates": [fit_first_day[:10], fit_last_day[:10]],
                         "inner_rows": len(inner), "inner_dates": [inner_first_day[:10], inner_last_day[:10]],
                         "best_iter": iters}
        print(h, man["fit"][h], flush=True)
    (DIR / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    last = np.flatnonzero(dates == dates.max())                          # tự kiểm: nạp lại từ file, dự báo phiên cuối
    s = predict(F.iloc[last], dates[last])
    print("phiên", str(dates.max())[:10], "điểm", np.round(s[:5], 3), "khác nhau", len(np.unique(s)))


if __name__ == "__main__":
    main()
