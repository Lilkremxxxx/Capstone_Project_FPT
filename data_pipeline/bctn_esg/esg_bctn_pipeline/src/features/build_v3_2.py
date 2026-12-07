"""
FinSTAR ESG v3.2.0 — model-ready ESG data (stops BEFORE Transformer training).

    public.esg_addon + sectors + verified PIT registry (HOSE category + HOSE issuer archive + SSC)
      -> canonical raw (grounded Booleans) -> report-level features -> daily as-of (STRICT; ESTIMATED sensitivity)
      -> evidence contexts -> walk-forward folds (purge + embargo) -> fold-safe preprocessing -> model-ready tokens

Run:  python -m src.features.build_v3_2            (writes data/esg_v3_2/, never touches data/esg_v3_1/)
      python -m src.features.build_v3_2 record-tests "<pytest summary>"
"""
import json
import sys
from datetime import date, datetime, timezone

import pandas as pd

from src.evaluation.walk_forward import TimeSeriesSplit, WalkForwardSplitter
from src.evidence.boolean_grounding import GROUNDING_VERSION, ground_all
from src.evidence.numeric_consistency import NumericConsistencyChecker
from src.features import export_canonical_esg as v31
from src.features.sample_builder import build_daily, fit_fold_preprocessor, transform_model_ready
from src.features.v3_2_features import CONTINUOUS, EXCLUDED, OPTIONAL, TOKENS, report_features, token_map_json
from src.pit.publication_backfill import apply_official_dates, backfill_state_hashes
from src.retrieval.context_builder import RETRIEVAL_METHOD, build_contexts, candidate_chunks

DATASET_VERSION = "v3.2.0"
ROOT = v31.ROOT
OUT = ROOT / "data" / "esg_v3_2"
EVIDENCE = ROOT / "data" / "esg_v3" / "esg_evidence_normalized.parquet"
HORIZON, EMBARGO = 5, 5

# Folds 1-3 = original plan; fold 4 added because strict-verified ESG only exists from 2025.
FOLDS = [
    TimeSeriesSplit(1, date(2022, 12, 31), date(2023, 6, 30), date(2023, 12, 31), [2020, 2021, 2022], [2023], [2023]),
    TimeSeriesSplit(2, date(2023, 12, 31), date(2024, 6, 30), date(2024, 12, 31), [2020, 2021, 2022, 2023], [2024], [2024]),
    TimeSeriesSplit(3, date(2024, 12, 31), date(2025, 6, 30), date(2025, 12, 31), [2020, 2021, 2022, 2023, 2024], [2025], [2025]),
    TimeSeriesSplit(4, date(2025, 6, 30), date(2025, 12, 31), date(2026, 10, 7), [2020, 2021, 2022, 2023, 2024, 2025], [2025], [2026]),
]
CODE_FILES = ["src/features/build_v3_2.py", "src/features/v3_2_features.py", "src/features/sample_builder.py",
              "src/features/preprocessor.py", "src/features/export_canonical_esg.py",
              "src/evidence/boolean_grounding.py", "src/evidence/numeric_consistency.py",
              "src/pit/publication_backfill.py", "src/pit/report_registry.py", "src/pit/as_of_join.py",
              "src/retrieval/context_builder.py", "src/evaluation/walk_forward.py", "src/model/config.py"]


def coverage_class(p: float) -> str:
    return "HIGH" if p >= 80 else "MEDIUM" if p >= 40 else "LOW" if p >= 20 else "VERY_LOW"


def canonical_v32(addon, sectors, registry, grounding):
    can = v31.build_canonical(addon, sectors, registry)
    g = grounding.pivot(index="report_id", columns="feature_name", values="state")
    gid = grounding.pivot(index="report_id", columns="feature_name", values="evidence_id")
    for b in v31.BOOLEANS:
        can[b] = can["report_id"].map(g[b])  # grounded state replaces legacy keyword flag
        can[f"{b}_evidence_id"] = can["report_id"].map(gid[b])
    extra = ["first_publication_at", "revision_publication_at", "publication_source", "publication_source_type",
             "publication_source_url", "report_version", "verification_confidence"]
    return can.merge(registry[["report_id"] + extra], on="report_id", how="left")


def feature_schema(feats: pd.DataFrame, daily: pd.DataFrame) -> list:
    n = len(feats)
    meta = {
        "state_": ("boolean_state", "grounded Boolean (src/evidence/boolean_grounding.py)", "TRUE=1/FALSE=0/UNKNOWN=-1", "{-1,0,1}"),
        "mask_": ("mask", "derived", "1 = missing/unknown", "{0,1}"),
        "norm_": ("ratio", "public.esg_addon (0-100 scale) -> canonical [0,1]", "fraction", "[0,1]"),
        "log_": ("count_log1p", "public.esg_addon count, range-validated", "log1p(count)", ">=0"),
        "delta_": ("yoy_delta", "consecutive fiscal years, both OBSERVED", "fraction points", "[-1,1]"),
    }
    out = []
    for token, cols in list(TOKENS.items()) + [(f"{t} (optional)", c) for t, c in OPTIONAL.items()]:
        for col in cols:
            kind = next((v for k, v in meta.items() if col.startswith(k)), None)
            if col in feats.columns:
                if col.startswith("state_"):
                    cov = float((feats[col] != -1).mean() * 100)
                elif col.startswith("mask_"):
                    cov = float((feats[col] == 0).mean() * 100)
                else:
                    cov = float(feats[col].notna().mean() * 100)
            else:
                cov = float(daily["report_available"].mean() * 100)
            out.append({
                "name": col, "token": token,
                "type": kind[0] if kind else ("report_meta" if col != "report_age_years" else "report_age"),
                "raw_source": kind[1] if kind else "PIT registry + as-of join",
                "transformation": (kind[2] if kind else "report_age_days/365.25" if col == "report_age_years" else "1 if a verified report is available")
                                  + ("; standardized fold-safe on training reports" if col in CONTINUOUS else ""),
                "unit": kind[2] if kind else "years" if col == "report_age_years" else "flag",
                "valid_range": kind[3] if kind else ">=0" if col == "report_age_years" else "{0,1}",
                "missing_policy": "mask column; value 0 after scaling when missing" if col in CONTINUOUS
                                  else "UNKNOWN=-1 + mask=1" if col.startswith("state_") else "explicit",
                "report_level_coverage_pct": round(cov, 1), "coverage_class": coverage_class(cov),
                "status": "optional_ablation" if "optional" in token else "default",
                "pit_dependency": "available only from the report's effective_session (strict: verified publication)",
                "provenance": "esg_canonical_raw.parquet (+ boolean_evidence.parquet for states)",
            })
    out += [{"name": k, "status": "excluded", "reason": v} for k, v in EXCLUDED.items()]
    return out


def main():
    conn = v31._connect()
    try:
        addon = v31._query_df(conn, "SELECT * FROM public.esg_addon")
        stocks = v31._query_df(conn, "SELECT stock_id, industry_name FROM public.stocks")
        calendar = sorted(v31._query_df(conn, "SELECT DISTINCT date FROM finstar.ohlcv_daily")["date"].tolist())
        labels = v31._query_df(conn, "SELECT sample_id, stock_id, date, label_end_date FROM finstar.labels ORDER BY sample_id")
    finally:
        conn.close()
    universe = json.loads(v31.UNIVERSE_FILE.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "folds").mkdir(exist_ok=True)
    (OUT / "preprocessing").mkdir(exist_ok=True)
    (OUT / "model_ready").mkdir(exist_ok=True)

    # PIT: strict verified dates (all official evidence incl. HOSE issuer archive); estimates kept separately
    registry, ambiguous = apply_official_dates(v31.repair_registry(pd.read_parquet(v31.LEGACY_REGISTRY), calendar), calendar)
    reg_path = OUT / "report_registry_verified.parquet"
    registry.to_parquet(reg_path, index=False)
    (OUT / "ambiguous_publication_events.json").write_text(json.dumps(ambiguous, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    sectors = v31.sector_map(universe, dict(zip(stocks["stock_id"], stocks["industry_name"])))
    grounding = ground_all(zip(registry["report_id"], registry["stock_id"], registry["fiscal_year"]))
    grounding.to_parquet(OUT / "boolean_evidence.parquet", index=False)
    canonical = canonical_v32(addon, sectors, registry, grounding)
    canonical.to_parquet(OUT / "esg_canonical_raw.parquet", index=False)

    feats = report_features(canonical)
    feats.to_parquet(OUT / "esg_features_report_level.parquet", index=False)

    daily = build_daily(labels, feats, reg_path, allow_estimated=False)
    daily.insert(0, "dataset_mode", "STRICT")
    daily.to_parquet(OUT / "esg_daily_asof_strict.parquet", index=False)
    est = build_daily(labels, feats, reg_path, allow_estimated=True)
    est.insert(0, "dataset_mode", "ESTIMATED_SENSITIVITY_NOT_PRIMARY")
    est.to_parquet(OUT / "esg_daily_asof_estimated_sensitivity.parquet", index=False)

    tmap = token_map_json(DATASET_VERSION)
    (OUT / "esg_token_feature_map.json").write_text(json.dumps(tmap, indent=2), encoding="utf-8")
    schema = feature_schema(feats, daily)
    (OUT / "feature_schema.json").write_text(json.dumps(schema, indent=2, ensure_ascii=False), encoding="utf-8")

    # evidence contexts (report level; a sample only sees the context of its as-of selected report)
    candidates = candidate_chunks(pd.read_parquet(EVIDENCE), grounding)
    candidates.to_parquet(OUT / "evidence_corpus.parquet", index=False)
    contexts = build_contexts(candidates, list(canonical["report_id"]))
    contexts.to_parquet(OUT / "evidence_contexts.parquet", index=False)

    # walk-forward folds + fold-safe preprocessing (strict)
    splitter = WalkForwardSplitter(FOLDS, trading_calendar=calendar, horizon_sessions=HORIZON, embargo_sessions=EMBARGO)
    samples = daily[["sample_id", "prediction_date", "label_end_date"]].to_dict(orient="records")
    fold_summary = []
    for fold in FOLDS:
        tr, va, te = splitter.split_dataset(samples, fold.split_id)
        ids = {"train": [s["sample_id"] for s in tr], "val": [s["sample_id"] for s in va], "test": [s["sample_id"] for s in te]}
        d = {k: daily[daily["sample_id"].isin(v)] for k, v in ids.items()}
        prep = fit_fold_preprocessor(d["train"], feats)
        train_reports = sorted(d["train"].loc[d["train"]["report_available"] == 1, "report_id"].unique())
        strict_esg_pct = {}
        for k, v in d.items():
            if len(v):
                strict_esg_pct[k] = round(float(v["report_available"].mean() * 100), 1)
            else:
                strict_esg_pct[k] = None
        date_ranges = {}
        for k, v in d.items():
            if len(v):
                date_ranges[k] = [str(v["prediction_date"].min()), str(v["prediction_date"].max())]
            else:
                date_ranges[k] = None
        info = {
            "fold": fold.split_id, "train_end": str(fold.train_end_date), "val_end": str(fold.val_end_date),
            "test_end": str(fold.test_end_date),
            "purge": "sample kept only if label_end_date <= its segment end (finstar.labels.label_end_date)",
            "embargo_sessions": EMBARGO,
            "embargo_windows": {"after_train": [str(fold.train_end_date), str(splitter.embargo_end(fold.train_end_date))],
                                "after_val": [str(fold.val_end_date), str(splitter.embargo_end(fold.val_end_date))]},
            "counts": {k: len(v) for k, v in ids.items()},
            "strict_esg_available_pct": strict_esg_pct,
            "date_ranges": date_ranges,
            "n_train_reports_for_fit": len(train_reports),
            "unfitted_features": [c for c in CONTINUOUS if c not in prep.stats],
        }
        (OUT / "folds" / f"fold_{fold.split_id}.json").write_text(json.dumps({**info, "sample_ids": ids}), encoding="utf-8")
        (OUT / "preprocessing" / f"fold_{fold.split_id}.json").write_text(json.dumps({
            "fold": fold.split_id, "fit_on": "unique report-level rows available to training samples",
            "train_report_ids": train_reports, "min_n_winsor": prep.min_n_winsor, "stats": prep.stats,
            "unfitted_features": info["unfitted_features"]}, indent=2), encoding="utf-8")
        parts = []
        for k, v in d.items():
            m = transform_model_ready(v, prep)
            m.insert(4, "split", k)
            parts.append(m)
        pd.concat(parts).to_parquet(OUT / "model_ready" / f"fold_{fold.split_id}.parquet", index=False)
        fold_summary.append(info)

    write_manifest(addon, labels, calendar, canonical, registry, grounding, feats, daily, est, contexts, fold_summary,
                   ambiguous)
    print(f"v3.2 written to {OUT}")


def write_manifest(addon, labels, calendar, canonical, registry, grounding, feats, daily, est, contexts, folds, ambiguous):
    arts = {}
    for p in sorted(OUT.rglob("*")):
        if p.is_file() and p.name != "manifest.json":
            entry = {"sha256": v31.sha256_file(p), "size_bytes": p.stat().st_size}
            if p.suffix == ".parquet":
                df = pd.read_parquet(p)
                entry.update(rows=len(df), columns=len(df.columns), schema_hash=v31.schema_hash(df))
            arts[p.relative_to(OUT).as_posix()] = entry
    b = grounding.pivot_table(index="feature_name", columns="state", values="report_id", aggfunc="count", fill_value=0)
    manifest = {
        "dataset_name": "FinSTAR ESG model-ready dataset",
        "dataset_version": DATASET_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generator": "python -m src.features.build_v3_2",
        "code_revision": {"method": "sha256 of source files (repository has no git)",
                          "files": {f: v31.sha256_file(ROOT / f) for f in CODE_FILES}},
        "source_tables": {"public.esg_addon": len(addon), "finstar.labels": len(labels),
                          "finstar.ohlcv_daily (sessions)": len(calendar), "Universe.json": v31.sha256_file(v31.UNIVERSE_FILE),
                          "data/esg_v3/esg_report_registry.parquet (legacy, read-only)": v31.sha256_file(v31.LEGACY_REGISTRY),
                          "data/esg_v3/esg_evidence_normalized.parquet": v31.sha256_file(EVIDENCE),
                          "publication backfill state (sha256)": backfill_state_hashes()},
        "row_counts": {"canonical_reports": len(canonical), "tickers": int(canonical["stock_id"].nunique()),
                       "fiscal_years": [int(canonical["fiscal_year"].min()), int(canonical["fiscal_year"].max())],
                       "daily_samples": len(daily)},
        "artifacts": arts,
        "parser_version": NumericConsistencyChecker.PARSER_VERSION,
        "pit_policy": {"primary": "STRICT: verified publication only; effective_session = first trading session strictly after publication",
                       "sensitivity": "ESTIMATED_SENSITIVITY (legal deadline 110 days) only in esg_daily_asof_estimated_sensitivity.parquet / allow_estimated=True",
                       "verified_status_counts": registry["publication_status"].value_counts().to_dict(),
                       "ambiguous_events": len(ambiguous),
                       "strict_daily_coverage_pct": round(float(daily["report_available"].mean() * 100), 2),
                       "estimated_daily_coverage_pct": round(float(est["report_available"].mean() * 100), 2)},
        "boolean_policy": {"version": GROUNDING_VERSION, "TRUE": "grounded positive sentence (page+quote)",
                           "FALSE": "explicit negative sentence only", "UNKNOWN": "not found / conflict / no text",
                           "counts": {f: b.loc[f].to_dict() for f in b.index}},
        "token_feature_map": {t: len(c) for t, c in TOKENS.items()},
        "default_features": [c for t in TOKENS.values() for c in t],
        "optional_ablation_features": [c for t in OPTIONAL.values() for c in t],
        "excluded_features": EXCLUDED,
        "evidence": {"retrieval_method": RETRIEVAL_METHOD, "reports_with_context": int((contexts["n_chunks"] > 0).sum()),
                     "median_chunks": float(contexts["n_chunks"].median()), "median_tokens": float(contexts["token_count"].median())},
        "folds": [{k: v for k, v in f.items()} for f in folds],
        "test_results": None,
        "known_limitations": [
            "Boolean detection is rule-based with retained quotes; spot-check precision ~83% (tuning sample) / ~95% (held-out n=20)",
            "FALSE states are absent: no explicit negative disclosures were found",
            "Evidence ranking is rule-based (no embeddings); token counts are whitespace approximations",
            "Unverified publication dates stay unavailable under STRICT",
        ],
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:2] == ["record-tests"]:
        m = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
        m["test_results"] = sys.argv[2]
        (OUT / "manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    else:
        main()
