"""
Standalone Machine Learning Ablation Experiment for Task T10 (Worker 2)
Tests adding event-window BCTC features (bctc_event_flag, c_sue_event in 10 sessions post-disclosure) to Head 1.
Decision Gate: Only package v5 IF Val Macro-F1 increases AND Val Rank-IC does not decrease vs baseline v4.
STRICT RULE: NEVER READ TEST SPLIT (only train and val).
"""

import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import f1_score, matthews_corrcoef, roc_auc_score

sys.stdout.reconfigure(encoding="utf-8")

# Directories
REPORTS_DIR = Path(r"D:\Learning\FPT\Semester 9\AI Capstone\Herdr_Orches\reports")
BC_DIR = Path(r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler")
FINSTAR_DIR = BC_DIR / "BCTC_Done" / "finstar"
SCRIPTS_DIR = BC_DIR / "scripts" / "finstar"

V4_PATH = FINSTAR_DIR / "finstar_train_ready_v4.parquet"
OBS_PATH = FINSTAR_DIR / "05_bctc_features_obs.parquet"
F05D_PATH = FINSTAR_DIR / "05d_bctc_api_filing.parquet"
SCALER_V4_PATH = FINSTAR_DIR / "finstar_v4_tabular_scaler.json"

SEEDS = [0, 1, 2]
CLIP = 5.0
EVENT_SESSIONS = 10

# Load 06_bctc_feature_selection for newey_west_t and daily_rank_ic
spec = importlib.util.spec_from_file_location("select_mod", str(SCRIPTS_DIR / "06_bctc_feature_selection.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def fit_scaler(train_series, col_name, kind="robust"):
    x = train_series.dropna().to_numpy(dtype=float)
    if kind == "binary":
        return {"kind": "binary", "center": 0.0, "scale": 1.0}
    elif kind == "robust":
        q1, med, q3 = np.percentile(x, [25, 50, 75])
        scale = float(q3 - q1) or float(x.std()) or 1.0
        return {"kind": "robust", "center": float(med), "scale": scale}
    elif kind == "log":
        t = np.sign(x) * np.log1p(np.abs(x))
        return {"kind": "log", "center": float(t.mean()), "scale": float(t.std()) or 1.0}
    else:
        raise ValueError(f"Unknown kind {kind}")


def apply_scaler_col(series, spec):
    x = series.to_numpy(dtype=float)
    if spec["kind"] == "binary":
        z = x
    elif spec["kind"] == "log":
        t = np.sign(x) * np.log1p(np.abs(x))
        z = (t - spec["center"]) / spec["scale"]
    else:
        z = (x - spec["center"]) / spec["scale"]
    clipped = np.clip(z, -CLIP, CLIP)
    mask = ~np.isnan(clipped)
    values = np.nan_to_num(clipped, nan=0.0)
    return values, mask


def fit_eval(train, val, cols):
    """Mean val metrics over SEEDS for HistGradientBoosting on cols."""
    y_tr, y_va = train.label_direction, val.label_direction
    res = []
    for seed in SEEDS:
        clf = HistGradientBoostingClassifier(
            max_iter=300,
            learning_rate=0.05,
            max_leaf_nodes=31,
            l2_regularization=1.0,
            early_stopping=False,
            random_state=seed,
        )
        clf.fit(train[cols], y_tr)
        proba = pd.DataFrame(clf.predict_proba(val[cols]), columns=clf.classes_, index=val.index)
        pred = clf.predict(val[cols])
        # Score P(UP) - P(DOWN)
        # In clf.classes_: [-1, 0, 1]
        p_up = proba[1] if 1 in proba else 0.0
        p_down = proba[-1] if -1 in proba else proba[0]
        score = p_up - p_down

        ic = (
            pd.DataFrame({"date": val.date, "s": score, "r": val.excess_return_5d})
            .groupby("date")
            .apply(lambda g: spearmanr(g.s, g.r)[0] if len(g) > 1 else np.nan)
        )
        t_stat = mod.newey_west_t(ic.dropna().to_numpy()[::5])
        res.append(
            dict(
                macro_f1=f1_score(y_va, pred, average="macro"),
                mcc=matthews_corrcoef(y_va, pred),
                auc_up=roc_auc_score(y_va == 1, p_up),
                auc_down=roc_auc_score(y_va == -1, p_down) if -1 in clf.classes_ else roc_auc_score(y_va == 0, p_down),
                rank_ic=ic.mean(),
                rank_ic_t=t_stat,
            )
        )
    return pd.DataFrame(res).mean().to_dict(), clf


def walk_forward(train, val, cols):
    wf_res = []
    for y in [2022, 2023, 2024]:
        tr_y = train[train.date.dt.year < y]
        va_y = train[train.date.dt.year == y]
        if len(tr_y) > 0 and len(va_y) > 0:
            m, _ = fit_eval(tr_y, va_y, cols)
            wf_res.append(m)
    wf_df = pd.DataFrame(wf_res)
    val_metrics, model = fit_eval(train, val, cols)
    return {
        "wf_macro_f1": wf_df.macro_f1.mean() if len(wf_df) else np.nan,
        "wf_rank_ic": wf_df.rank_ic.mean() if len(wf_df) else np.nan,
        **{f"val_{k}": v for k, v in val_metrics.items()},
    }, model


def main():
    print("=" * 80)
    print("TASK T10: EVENT-WINDOW BCTC FEATURE ABLATION (c_sue_event)")
    print("=" * 80)

    # 1. Load v4
    print("\n[1] Loading finstar_train_ready_v4.parquet...")
    v4 = pd.read_parquet(V4_PATH)
    print(f"Loaded v4: {v4.shape}")

    # STRICT ENFORCEMENT: FILTER OUT TEST SPLIT IMMEDIATELY
    print("Splits in v4:", v4["split"].value_counts().to_dict())
    assert "test" in v4["split"].values
    df = v4[v4["split"] != "test"].copy().sort_values(["ticker", "date"]).reset_index(drop=True)
    print(f"Dataset after REMOVING TEST: {len(df):,} rows (train: {(df.split=='train').sum():,}, val: {(df.split=='val').sum():,})")
    assert "test" not in df["split"].values, "CRITICAL ERROR: test split present!"

    # 2. Extract 8 v4 scaled features from tabular_feature_vector
    v4_cols = [
        "close", "daily_return", "volume", "news_max_deal_value",
        "news_max_shares_volume", "news_yoy_growth_pct", "news_dividend_pct", "news_7d_count"
    ]
    tab_mat = np.vstack(df.tabular_feature_vector.to_numpy())
    for i, c in enumerate(v4_cols):
        df[f"v4_{c}"] = tab_mat[:, i]

    # 3. Join BCTC features from 05d / 05
    print("\n[2] Joining BCTC features from 05d / obs...")
    obs = pd.read_parquet(OBS_PATH, columns=["sample_id", "c_sue", "b_sue"])
    df = df.merge(obs, on="sample_id", how="left", validate="one_to_one")

    # 4. Compute trading session count since bctc_available_at for each ticker and filing
    print("\n[3] Computing trading sessions since disclosure for each ticker...")
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["ticker", "date"]).reset_index(drop=True)

    has_filing = df.bctc_filing_id.notna() & (df.bctc_available_at <= df.prediction_at) & (df.bctc_publication_status != "UNVERIFIED")
    df["session_rank"] = np.nan
    df.loc[has_filing, "session_rank"] = df[has_filing].groupby(["ticker", "bctc_filing_id"]).cumcount()

    # Slot 9: bctc_event_flag (1 if 0 <= session_rank <= 10, else 0)
    df["bctc_event_flag"] = np.where((df["session_rank"] >= 0) & (df["session_rank"] <= EVENT_SESSIONS), 1.0, 0.0)

    # Slot 10 Option A: c_sue_event (non-banks only, banks NaN / mask=0)
    df["c_sue_event_raw"] = np.where(df["bctc_event_flag"] == 1.0, df["c_sue"], np.nan)

    # Slot 10 Option B: sue_event_with_bank (non-bank c_sue, bank b_sue)
    banks = set(df.loc[df.b_sue.notna(), "ticker"])
    print(f"Identified {len(banks)} bank tickers: {sorted(banks)}")
    df["sue_combined_raw"] = np.where(
        df["bctc_event_flag"] == 1.0,
        np.where(df["ticker"].isin(banks), df["b_sue"], df["c_sue"]),
        np.nan
    )

    # 5. Fit Scaler on TRAIN only
    print("\n[4] Fitting scalers for new slots on TRAIN split only...")
    train_mask = df.split == "train"
    train_df = df[train_mask]

    # Scaler for Slot 9 (flag): keep as binary [0, 1]
    spec_flag = fit_scaler(train_df["bctc_event_flag"], "bctc_event_flag", kind="binary")

    # Scaler for Slot 10 (c_sue_event): robust fit on present train values
    spec_c_sue = fit_scaler(train_df["c_sue_event_raw"], "c_sue_event", kind="robust")
    spec_sue_comb = fit_scaler(train_df["sue_combined_raw"], "sue_combined", kind="robust")

    print(f"Scaler spec for bctc_event_flag: {spec_flag}")
    print(f"Scaler spec for c_sue_event:     {spec_c_sue}")
    print(f"Scaler spec for sue_combined:    {spec_sue_comb}")

    # Apply scaling
    scaled_flag, mask_flag = apply_scaler_col(df["bctc_event_flag"], spec_flag)
    scaled_c_sue, mask_c_sue = apply_scaler_col(df["c_sue_event_raw"], spec_c_sue)
    scaled_comb, mask_comb = apply_scaler_col(df["sue_combined_raw"], spec_sue_comb)

    df["scaled_event_flag"] = scaled_flag
    df["scaled_c_sue_event"] = scaled_c_sue
    df["scaled_sue_comb"] = scaled_comb

    # 6. Check correlations and event Rank-IC on Train vs Val
    print("\n[5] Rank-IC analysis of c_sue_event on Train vs Val...")
    tr_dates = np.sort(df[train_mask].date.unique())[::5]
    tr_samp = df[train_mask & df.date.isin(tr_dates)]
    va_dates = np.sort(df[df.split == "val"].date.unique())[::5]
    va_samp = df[(df.split == "val") & df.date.isin(va_dates)]

    # Non-bank event IC in Train
    tr_ev = tr_samp[tr_samp.bctc_event_flag == 1.0]
    ic_tr = mod.daily_rank_ic(tr_ev, "c_sue", target="excess_return_5d", min_names=5)
    t_tr = mod.newey_west_t(ic_tr.to_numpy()) if len(ic_tr) >= 10 else np.nan

    # Non-bank event IC in Val
    va_ev = va_samp[va_samp.bctc_event_flag == 1.0]
    ic_va = mod.daily_rank_ic(va_ev, "c_sue", target="excess_return_5d", min_names=5)
    t_va = mod.newey_west_t(ic_va.to_numpy()) if len(ic_va) >= 5 else np.nan

    print(f"Train Event c_sue Rank-IC (5d target): mean = {ic_tr.mean():.4f}, t = {t_tr:.3f}, n_dates = {len(ic_tr)}")
    print(f"Val   Event c_sue Rank-IC (5d target): mean = {ic_va.mean():.4f}, t = {t_va:.3f}, n_dates = {len(ic_va)}")

    # 7. Machine Learning Ablation with HistGradientBoosting
    print("\n" + "=" * 80)
    print("[6] RUNNING HISTGRADIENTBOOSTING ABLATION ACROSS 3 SEEDS (0, 1, 2)")
    print("=" * 80)

    train = df[df.split == "train"].copy().reset_index(drop=True)
    val = df[df.split == "val"].copy().reset_index(drop=True)

    v4_features = [f"v4_{c}" for c in v4_cols]

    configs = {
        "A. Baseline (v4 8-slots)": v4_features,
        "B. v4 + bctc_event_flag (9-slots)": v4_features + ["scaled_event_flag"],
        "C. v4 + event_flag + c_sue_event [Banks Masked] (10-slots v5 candidate)": v4_features + ["scaled_event_flag", "scaled_c_sue_event"],
        "D. v4 + event_flag + sue_event [Banks Included] (10-slots)": v4_features + ["scaled_event_flag", "scaled_sue_comb"],
        "E. v4 + c_sue_event alone [no flag] (9-slots)": v4_features + ["scaled_c_sue_event"],
    }

    ablation_results = []
    models = {}
    for name, cols in configs.items():
        print(f"\nTraining config: {name} ({len(cols)} features)...")
        metrics, model = walk_forward(train, val, cols)
        models[name] = model
        res_entry = {
            "Config": name,
            "Slots": len(cols),
            "WF Macro-F1": metrics["wf_macro_f1"],
            "WF Rank-IC": metrics["wf_rank_ic"],
            "Val Macro-F1": metrics["val_macro_f1"],
            "Val MCC": metrics["val_mcc"],
            "Val AUC UP": metrics["val_auc_up"],
            "Val AUC DOWN": metrics["val_auc_down"],
            "Val Rank-IC": metrics["val_rank_ic"],
            "Val Rank-IC t": metrics["val_rank_ic_t"],
        }
        ablation_results.append(res_entry)
        print(f" -> Val Macro-F1: {metrics['val_macro_f1']:.4f}, Val Rank-IC: {metrics['val_rank_ic']:.4f} (t={metrics['val_rank_ic_t']:.2f})")

    df_res = pd.DataFrame(ablation_results)
    print("\n" + "=" * 80)
    print("ABLATION SUMMARY TABLE:")
    print("=" * 80)
    print(df_res.round(4).to_string(index=False))

    # 8. Decision Gate Evaluation
    baseline_row = df_res[df_res.Config == "A. Baseline (v4 8-slots)"].iloc[0]
    candidate_row = df_res[df_res.Config == "C. v4 + event_flag + c_sue_event [Banks Masked] (10-slots v5 candidate)"].iloc[0]

    base_f1 = baseline_row["Val Macro-F1"]
    base_ic = baseline_row["Val Rank-IC"]
    cand_f1 = candidate_row["Val Macro-F1"]
    cand_ic = candidate_row["Val Rank-IC"]

    diff_f1 = cand_f1 - base_f1
    diff_ic = cand_ic - base_ic

    gate_f1 = cand_f1 > base_f1
    gate_ic = cand_ic >= base_ic
    decision_pass = gate_f1 and gate_ic

    print("\n" + "=" * 80)
    print("DECISION GATE VERIFICATION:")
    print("=" * 80)
    print(f"Baseline v4 (8 slots):             Val Macro-F1 = {base_f1:.4f}, Val Rank-IC = {base_ic:.4f}")
    print(f"Candidate v5 (10 slots):            Val Macro-F1 = {cand_f1:.4f}, Val Rank-IC = {cand_ic:.4f}")
    print(f"Difference (Candidate - Baseline): Delta F1     = {diff_f1:+.4f}, Delta IC     = {diff_ic:+.4f}")
    print(f"Gate 1 (Val Macro-F1 strictly increases): {'PASS' if gate_f1 else 'FAIL'} (delta = {diff_f1:+.4f})")
    print(f"Gate 2 (Val Rank-IC does not decrease):   {'PASS' if gate_ic else 'FAIL'} (delta = {diff_ic:+.4f})")
    print(f"OVERALL DECISION GATE STATUS:             {'PASS -> PROCEED TO PACKAGE V5' if decision_pass else 'FAIL -> DO NOT PACKAGE V5 (RETAIN V4)'}")

    # Save results to JSON
    out_payload = {
        "decision_pass": bool(decision_pass),
        "gate_f1": bool(gate_f1),
        "gate_ic": bool(gate_ic),
        "base_f1": float(base_f1),
        "base_ic": float(base_ic),
        "cand_f1": float(cand_f1),
        "cand_ic": float(cand_ic),
        "diff_f1": float(diff_f1),
        "diff_ic": float(diff_ic),
        "scaler_flag": spec_flag,
        "scaler_c_sue": spec_c_sue,
        "scaler_sue_comb": spec_sue_comb,
        "ablation_results": df_res.to_dict(orient="records"),
    }
    json_path = REPORTS_DIR / "t10_ablation_results.json"
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(out_payload, fh, ensure_ascii=False, indent=2)
    print(f"\nSaved raw ablation results to {json_path}")


if __name__ == "__main__":
    main()
