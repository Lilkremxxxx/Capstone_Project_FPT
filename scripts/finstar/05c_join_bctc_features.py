"""
Phase 5c: attach filing-level BCTC numeric features (05d, Vietcap statements) to every observation, point-in-time.
Text (05b MD&A) is not a tabular input: it reaches the explanation head through the prompt (07).
Reuses point_in_time.pit_join: an observation only sees a filing whose available_at <= prediction_at, where
available_at is 05d's available_at_eff (publication date, or the later provider date of the numbers).
Default joins verified publications only; --include-provider also joins PROVIDER_CONSENSUS dates.
Rerun this (then 06, 04) whenever bctc_multimodal_versions.parquet gains verified publication dates.
Output: BCTC_Done/finstar/05_bctc_features_obs.parquet (one row per sample_id).
"""

import argparse
import importlib.util
import json
import os
import sys

import numpy as np
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
sys.path.insert(0, os.path.join(ROOT_DIR, "BCTC_Crawler", "scripts"))
from point_in_time import ALL_PIT_STATUSES, VERIFIED_STATUSES, pit_join, prediction_times  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(BASE_DIR, "scripts", "finstar", f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


numeric = _load("05a_bctc_numeric_features")  # paths only
api = _load("05d_bctc_api_features")

SKELETON = os.path.join(BASE_DIR, "BCTC_Done", "finstar", "01_labels_skeleton.parquet")
OUTPUT = os.path.join(BASE_DIR, "BCTC_Done", "finstar", "05_bctc_features_obs.parquet")
SUMMARY = os.path.join(BASE_DIR, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports", "bctc_features_join_summary.json")
VERSION_COLS = ["filing_id", "ticker", "version_id", "period_end_date", "available_at",
                "publication_status", "pit_eligible"]


def feature_columns(filing_features):
    return [c for c in filing_features.columns if c in api.FEATURES]


def join(observations, versions, filing_features, allowed_statuses):
    """observations: sample_id, ticker, date. Returns one row per observation with PIT BCTC features."""
    obs = observations[["sample_id", "ticker", "date"]].copy()
    obs["date"] = pd.to_datetime(obs.date)
    obs["prediction_at"] = prediction_times(obs.date)
    feats = feature_columns(filing_features)
    reports = versions[VERSION_COLS].drop(columns="available_at").merge(
        filing_features[["filing_id", "available_at_eff", *feats]].rename(columns={"available_at_eff": "available_at"}),
        on="filing_id", how="left", validate="one_to_one")
    joined = pit_join(obs, reports, allowed_statuses)
    out = joined[["sample_id", "ticker", "date", "prediction_at", "filing_id", "available_at",
                  "publication_status", *feats]].rename(columns={
        "filing_id": "bctc_filing_id", "available_at": "bctc_available_at", "publication_status": "bctc_pit_status"})
    out["bctc_available_at"] = pd.to_datetime(out.bctc_available_at, utc=True)
    for c in feats:
        out[c] = pd.to_numeric(out[c], errors="coerce").astype(float)
    out["days_since_disclosure"] = (out.prediction_at - out.bctc_available_at).dt.total_seconds() / 86400
    return out


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-provider", action="store_true",
                        help="also join PROVIDER_CONSENSUS publication dates (default: verified only)")
    allowed = ALL_PIT_STATUSES if parser.parse_args(argv).include_provider else VERIFIED_STATUSES

    skeleton = pd.read_parquet(SKELETON, columns=["sample_id", "ticker", "date", "split"])
    versions = pd.read_parquet(numeric.VERSIONS, columns=VERSION_COLS)
    filing = pd.read_parquet(api.OUTPUT)
    out = join(skeleton, versions, filing, allowed).merge(skeleton[["sample_id", "split"]], on="sample_id",
                                                          validate="one_to_one")
    if len(out) != len(skeleton) or out.sample_id.duplicated().any():
        raise ValueError("Join changed the observation set.")

    has = out.bctc_filing_id.notna()
    violations = int((out.loc[has, "bctc_available_at"] > out.loc[has, "prediction_at"]).sum())
    status_leak = int((~out.loc[has, "bctc_pit_status"].isin(allowed)).sum())
    disclosure = out.bctc_available_at.dt.tz_convert("Asia/Ho_Chi_Minh").dt.tz_localize(None).dt.normalize()
    truncation = {str(cut.date()): int(((out.date <= cut) & (disclosure > cut)).sum())
                  for cut in pd.to_datetime(["2022-12-31", "2023-12-31", "2024-12-31"])}
    if violations or status_leak or any(truncation.values()):
        raise ValueError(f"PIT violations: future={violations} status={status_leak} truncation={truncation}")

    out.to_parquet(OUTPUT, index=False)
    summary = {
        "allowed_statuses": sorted(allowed), "rows": len(out),
        "bctc_coverage_pct_by_split": (out.groupby("split").bctc_filing_id.apply(lambda s: s.notna().mean() * 100)
                                       .round(2).to_dict()),
        "violations": {"available_at_gt_prediction_at": violations, "status_not_allowed": status_leak,
                       "truncation_by_cutoff": truncation},
    }
    with open(SUMMARY, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print(f"Wrote {OUTPUT}: {out.shape}")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
