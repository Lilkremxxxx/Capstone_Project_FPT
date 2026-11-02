"""Add publication provenance without changing existing financial/text features."""

import hashlib
import json
import shutil
from pathlib import Path

import pandas as pd

from point_in_time import ALL_PIT_STATUSES, VERIFIED_STATUSES, enrich_dataset, archive_versions

ROOT = Path(__file__).resolve().parents[1]


def load_publication_inputs(root=ROOT):
    manifest_path = root / "BCTC_Done/publication_manifest.jsonl"
    if not manifest_path.exists():
        raise FileNotFoundError("Run recover_publication_metadata.py before building a PIT dataset.")
    manifest = [json.loads(line) for line in manifest_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    prices = root / "BCTC_Process/01_Phase1_Initial_Crawler_and_Database/crawler_Data/stock_prices_vnstock.csv"
    sessions = pd.read_csv(prices, usecols=["date"])["date"].dropna().unique().tolist()
    return manifest, sessions


def backup_file(path, backup_dir):
    path = Path(path)
    if not path.exists():
        return None
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    backup_dir = Path(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f"{path.stem}.{digest[:16]}{path.suffix}"
    if not backup.exists():
        shutil.copy2(path, backup)
    if hashlib.sha256(backup.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Backup checksum mismatch: {path.name}")
    return backup


def run(allowed_statuses=VERIFIED_STATUSES):
    path = ROOT / "BCTC_Done/bctc_multimodal_dataset.parquet"
    audit = ROOT / "BCTC_Process/08_Point_in_Time_Audit_2026_10_14"
    frame = pd.read_parquet(path)
    manifest, sessions = load_publication_inputs()
    enriched = enrich_dataset(frame, manifest, sessions, allowed_statuses)
    # First-run old feature columns must be byte-value equivalent, including NaNs.
    from point_in_time import PUBLICATION_COLUMNS
    original_columns = [c for c in frame if c not in PUBLICATION_COLUMNS]
    pd.testing.assert_frame_equal(frame[original_columns], enriched[original_columns])
    archive_versions(ROOT / 'BCTC_Done/bctc_multimodal_versions.parquet', enriched, allowed_statuses)
    for folder in [ROOT / "BCTC_Done", ROOT / "BCTC_Process/07_Phase7_Universal_Semantic_Summary"]:
        parquet = folder / "bctc_multimodal_dataset.parquet"
        csv = folder / "bctc_multimodal_dataset.csv"
        backup_file(parquet, audit / "backups")
        backup_file(csv, audit / "backups")
        enriched.to_parquet(parquet, index=False)
        enriched.to_csv(csv, index=False, encoding="utf-8-sig")
    stats = {"rows": len(enriched), "columns": len(enriched.columns), "pit_eligible": int(enriched.pit_eligible.sum()),
             "unknown_publication": int(enriched.published_at.isna().sum()), "original_financial_values_unchanged": True,
             "allowed_statuses": sorted(allowed_statuses),
             "eligible_by_status": enriched[enriched.pit_eligible.eq(True)].publication_status.value_counts().to_dict()}
    (audit / "enrichment_summary.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-provider", action="store_true",
                        help="also mark PROVIDER_CONSENSUS filings PIT-eligible (default: verified only)")
    run(ALL_PIT_STATUSES if parser.parse_args().include_provider else VERIFIED_STATUSES)
