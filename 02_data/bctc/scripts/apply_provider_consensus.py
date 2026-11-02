"""Promote multi-provider dates to PROVIDER_CONSENSUS in the publication manifest. Never touches VERIFIED_*.

Rule (point_in_time.consensus_publication): latest provider date on/after the PDF signing date,
sources within MAX_SPREAD_DAYS; otherwise null. Also backtests the rule against verified filings.
"""

import argparse
import json
import re
from pathlib import Path

import pandas as pd

from enrich_publication_dataset import backup_file
from point_in_time import LOCAL_TZ, VERIFIED_STATUSES, consensus_publication

ROOT = Path(__file__).resolve().parents[1]
MAX_SPREAD_DAYS = 14
PROVIDER_OUTCOMES = {"PROVIDER_CONSENSUS", "PROVIDER_CONFLICT", "PROVIDER_VERSION_MISMATCH"}


def apply_consensus(manifest, consensus):
    """Return a new manifest; only UNVERIFIED/previous PROVIDER_* entries with a local PDF hash change."""
    out = []
    for entry in manifest:
        entry = dict(entry)
        result = consensus.get(entry["filing_id"])
        updatable = entry.get("publication_status") == "UNVERIFIED" or entry.get("publication_status") in PROVIDER_OUTCOMES
        has_pdf = bool(re.fullmatch(r"[a-f0-9]{64}", entry.get("pdf_sha256") or ""))
        if result and updatable and has_pdf:
            status = result["status"] if result["status"] in PROVIDER_OUTCOMES else "UNVERIFIED"
            published = result["published_at"] if status == "PROVIDER_CONSENSUS" else None
            winner = max(result["sources"], key=result["sources"].get) if published else None
            entry.update(publication_status=status, published_at=published,
                         published_precision="date" if published else None,
                         publication_evidence=json.dumps({"rule": f"max provider date on/after signing, spread<={MAX_SPREAD_DAYS}d",
                                                          "sources": result["sources"], "urls": result.get("urls", {}),
                                                          "signing_date": result.get("signing_date")}, ensure_ascii=False)
                         if status != "UNVERIFIED" else None,
                         publication_source_url=result.get("urls", {}).get(winner) if winner else None,
                         publication_evidence_page=None)
        out.append(entry)
    return out


def signing_dates(root, manifest):
    """Latest PDF signature date per filing, only when the audited PDF hash is the manifest's PDF."""
    audit = pd.read_csv(root / "BCTC_Process/08_Point_in_Time_Audit_2026_10_14/filing_publication_audit.csv",
                        dtype=str).fillna("")
    pdf_of = {e["filing_id"]: e.get("pdf_sha256") for e in manifest}
    out = {}
    for row in audit.itertuples():
        if row.local_pdf_sha256 and row.local_pdf_sha256 == pdf_of.get(row.filing_id):
            dates = re.findall(r"20\d{2}-\d{2}-\d{2}", row.signature_timestamp_candidates)
            if dates:
                out[row.filing_id] = max(dates)
    return out


def build_consensus(provider_rows, signed):
    grouped = {}
    for row in provider_rows:
        grouped.setdefault(row["filing_id"], {})[row["source"]] = row
    consensus = {}
    for filing_id, sources in grouped.items():
        first = next(iter(sources.values()))
        period_end = (pd.Timestamp(year=first["year"], month=3 * int(first["quarter"][1]), day=1)
                      + pd.offsets.MonthEnd(0)).date().isoformat()
        result = consensus_publication({s: r["provider_dates"] for s, r in sources.items()},
                                       signed.get(filing_id), MAX_SPREAD_DAYS, period_end=period_end)
        urls = {}
        for s, r in sources.items():
            evidence = [e for e in r.get("evidence", []) if e["date"] == result["sources"].get(s)]
            urls[s] = evidence[0]["url"] if evidence else r["source_url"]
        consensus[filing_id] = {**result, "urls": urls, "signing_date": signed.get(filing_id)}
    return consensus


def backtest(manifest, consensus):
    """Compare the rule with verified dates; early = consensus date before the true publication day."""
    rows = []
    for entry in manifest:
        if entry.get("publication_status") not in VERIFIED_STATUSES or entry["filing_id"] not in consensus:
            continue
        truth = pd.Timestamp(entry["published_at"])
        truth = (truth.tz_convert(LOCAL_TZ) if truth.tzinfo else truth).date()
        got = consensus[entry["filing_id"]]
        day = pd.Timestamp(got["published_at"]).date() if got["published_at"] else None
        rows.append({"filing_id": entry["filing_id"], "verified_date": truth.isoformat(), "consensus_status": got["status"],
                     "consensus_date": day.isoformat() if day else None,
                     "lag_days": (day - truth).days if day else None, "early": bool(day and day < truth),
                     "sources": json.dumps(got["sources"])})
    return pd.DataFrame(rows)


def run(root=ROOT, dry_run=False):
    done = root / "BCTC_Done"
    out_dir = root / "BCTC_Process/09_Provider_Consensus_Dates"
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = done / "publication_manifest.jsonl"
    manifest = [json.loads(l) for l in manifest_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    provider_rows = [json.loads(l) for l in (done / "provider_publication_dates.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    signed = signing_dates(root, manifest)
    consensus = build_consensus(provider_rows, signed)
    test = backtest(manifest, consensus)
    test.to_csv(out_dir / "backtest_vs_verified.csv", index=False, encoding="utf-8-sig")
    updated = apply_consensus(manifest, consensus)
    statuses = pd.Series([e["publication_status"] for e in updated]).value_counts().to_dict()
    per_filing = pd.DataFrame([{"filing_id": e["filing_id"], "status": e["publication_status"], "published_at": e.get("published_at"),
                                "signing_date": signed.get(e["filing_id"]),
                                "sources": json.dumps(consensus.get(e["filing_id"], {}).get("sources", {}))} for e in updated])
    per_filing.to_csv(out_dir / "consensus_by_filing.csv", index=False, encoding="utf-8-sig")
    covered = test[test.consensus_date.notna()] if len(test) else test
    summary = {"filings": len(updated), "status_counts": statuses, "signing_dates_used": len(signed),
               "max_spread_days": MAX_SPREAD_DAYS,
               "backtest": {"verified_filings": len(test), "with_consensus_date": len(covered),
                            "early_vs_verified": int(test.early.sum()) if len(test) else 0,
                            "median_lag_days": float(covered.lag_days.median()) if len(covered) else None,
                            "max_lag_days": float(covered.lag_days.max()) if len(covered) else None},
               "dry_run": dry_run}
    (out_dir / "consensus_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    if not dry_run:
        backup_file(manifest_path, out_dir / "backups")
        manifest_path.write_text("".join(json.dumps(e, ensure_ascii=False, allow_nan=False) + "\n" for e in updated),
                                 encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--dry-run", action="store_true", help="compute backtest/summary without writing the manifest")
    args = parser.parse_args()
    run(args.root, args.dry_run)
