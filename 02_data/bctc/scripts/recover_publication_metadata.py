"""Recover explicit publication statements; keep OCR, signatures and URL guesses as candidates."""

import argparse
import hashlib
import json
import re
import unicodedata
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pymupdf

from point_in_time import extract_disclosure_dates, payload_hash, lineage_matches

ROOT = Path(__file__).resolve().parents[1]


def frozen_lineage(root, audit_dir):
    """Bootstrap only from the original audited snapshot, never certify a mutated current row."""
    path = root / 'BCTC_Done/publication_lineage.jsonl'
    if path.exists():
        return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
    original = audit_dir / 'backups/bctc_multimodal_dataset.8d2e2e5e51632710.parquet'
    if hashlib.sha256(original.read_bytes()).hexdigest() != '8d2e2e5e51632710dc03e1e58850960a5cd20d64cb1080ef8c23fee15e3145e1':
        raise ValueError('Original audited snapshot checksum mismatch; lineage needs explicit recovery.')
    rows = pd.read_parquet(original).to_dict('records')
    audit = pd.read_csv(audit_dir / 'filing_publication_audit.csv').fillna('').set_index('filing_id')
    records = []
    for row in rows:
        pdf_hashes = audit.loc[row['filing_id'], 'local_pdf_sha256'].split(' | ')
        if len(pdf_hashes) == 1 and re.fullmatch('[a-f0-9]{64}', pdf_hashes[0]):
            records.append({'filing_id': row['filing_id'], 'payload_sha256': payload_hash(row),
                            'pdf_sha256': pdf_hashes[0], 'basis': 'original_audited_dataset_and_pdf_inventory'})
    path.write_text(''.join(json.dumps(r) + '\n' for r in records), encoding='utf-8')
    return records


def recover(root=ROOT):
    done = root / "BCTC_Done"
    frame = pd.read_parquet(done / "bctc_multimodal_dataset.parquet")
    audit_dir = root / "BCTC_Process/08_Point_in_Time_Audit_2026_10_14"
    prior = json.loads((audit_dir / "pow_publication_evidence.json").read_text(encoding="utf-8"))
    lineage = frozen_lineage(root, audit_dir)
    previous_manifest = done / 'publication_manifest.jsonl'
    historical = ([json.loads(line) for line in previous_manifest.read_text(encoding='utf-8').splitlines()]
                  if previous_manifest.exists() else [])
    manifest, candidates = [], []
    cache_dir = audit_dir / "publication_pdf_scan"
    cache_dir.mkdir(exist_ok=True)
    for number, row in enumerate(frame.to_dict("records"), 1):
        filing = row["filing_id"]
        pdfs = sorted((done / row["ticker"]).glob(f"**/{filing}.pdf"))
        entry = {"filing_id": filing, "payload_sha256": payload_hash(row),
                 "publication_status": "UNVERIFIED", "published_at": None,
                 "published_precision": None, "publication_evidence": None,
                 "publication_checked_at": datetime.now(timezone.utc).isoformat()}
        if len(pdfs) == 1:
            pdf = pdfs[0]
            digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
            entry.update(pdf_sha256=digest, publication_pdf_path=str(pdf.resolve()))
            cache = cache_dir / f"{digest}.v2.json"
            if cache.exists():
                evidence = json.loads(cache.read_text(encoding="utf-8"))
            else:
                evidence = []
                try:
                    with pymupdf.open(pdf) as document:
                        for page in range(min(3, len(document))):
                            text = document[page].get_text()
                            normalized = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
                            identity = bool(re.search(rf"\b{re.escape(row['ticker'])}\b", normalized, re.I))
                            for finding in extract_disclosure_dates(text):
                                evidence.append({**finding, "page": page + 1, "ticker_present": identity})
                except Exception as error:
                    candidates.append({"filing_id": filing, "reason": type(error).__name__, "source": str(pdf)})
                cache.write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
            evidence = [finding for finding in evidence if extract_disclosure_dates(finding['quote'])]
            dates = {finding["date"] for finding in evidence}
            valid = [finding for finding in evidence if finding["ticker_present"]]
            if len(dates) == 1 and valid:
                finding = valid[0]
                # Invalid calendar/fiscal labels remain candidates rather than silently backdating.
                if row["period_end_date"] <= finding["date"] <= datetime.now().strftime("%Y-%m-%d"):
                    entry.update(publication_status="VERIFIED_PDF_DISCLOSURE", published_at=finding["date"],
                                 published_precision="date", publication_evidence=finding["quote"],
                                 publication_evidence_page=finding["page"],
                                 publication_source_url=pdf.resolve().as_uri())
            if evidence and entry["publication_status"] == "UNVERIFIED":
                candidates.append({"filing_id": filing, "reason": "AMBIGUOUS_OR_IDENTITY_OR_PERIOD_CHECK", "findings": evidence})
            if filing == "POW_Q2_2024" and digest == prior["local_pdf_sha256"] == prior["online_pdf_sha256"]:
                entry.update(publication_status="VERIFIED_OFFICIAL_PDF",
                             published_at=prior["website_display_timestamp_local"], published_precision="timestamp",
                             publication_evidence="Issuer disclosure cover states 28/08/2024; official page displays 18:00; exact online/local SHA-256 match.",
                             publication_evidence_page=1, publication_source_url=prior["primary_disclosure_page"])
            if not lineage_matches(row, digest, lineage):
                candidates.append({'filing_id': filing, 'reason': 'UNTRUSTED_PAYLOAD_PDF_LINEAGE',
                                   'payload_sha256': entry['payload_sha256'], 'pdf_sha256': digest})
                entry.update(publication_status='UNVERIFIED', published_at=None, published_precision=None,
                             publication_evidence=None)
            if entry['publication_status'].startswith('VERIFIED'):
                # Retain the exact source bytes even when the original filing filename is replaced later.
                immutable = done / 'publication_pdf_versions' / f'{digest}.pdf'
                immutable.parent.mkdir(exist_ok=True)
                if not immutable.exists():
                    shutil.copy2(pdf, immutable)
                if hashlib.sha256(immutable.read_bytes()).hexdigest() != digest:
                    raise ValueError('Immutable PDF archive hash mismatch.')
                entry['publication_pdf_path'] = str(immutable.resolve())
        else:
            candidates.append({"filing_id": filing, "reason": "PDF_MISSING_OR_AMBIGUOUS", "pdf_count": len(pdfs)})
        # VLM/OCR summaries may hallucinate; they are never promoted without independent PDF evidence.
        if entry["publication_status"] == "UNVERIFIED":
            texts = sorted((done / row["ticker"]).glob(f"**/full_text/{filing.lower()}_full_text.md"))
            for text_path in texts:
                findings = extract_disclosure_dates(text_path.read_text(encoding="utf-8", errors="replace")[:20000])
                if findings:
                    candidates.append({"filing_id": filing, "reason": "OCR_REQUIRES_VERIFICATION", "source": str(text_path), "findings": findings})
        manifest.append(entry)
        if number % 100 == 0:
            print(f"Publication scan {number}/{len(frame)}: {sum(e['publication_status'].startswith('VERIFIED') for e in manifest)} verified", flush=True)
    # Provider-tier entries come from apply_provider_consensus.py; a rescan must not erase them.
    combined = {(e['filing_id'], e['payload_sha256']): e for e in historical
                if e['publication_status'].startswith(('VERIFIED', 'PROVIDER_'))}
    for entry in manifest:
        key = (entry['filing_id'], entry['payload_sha256'])
        # Already verified historical evidence is retained; allow refreshed same-PDF path to immutable archive.
        previous = combined.get(key)
        if previous and not entry['publication_status'].startswith('VERIFIED'):
            continue
        combined[key] = entry
    for name, records in [("publication_manifest.jsonl", list(combined.values())), ("publication_candidates.jsonl", candidates)]:
        (done / name).write_text("".join(json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n" for r in records), encoding="utf-8")
    current_entries = [combined[(row['filing_id'], payload_hash(row))] for row in frame.to_dict('records')]
    stats = {"rows": len(frame), "verified": sum(e["publication_status"].startswith("VERIFIED") for e in current_entries),
             "unverified": sum(e["publication_status"] == "UNVERIFIED" for e in current_entries), "candidate_records": len(candidates)}
    (audit_dir / "publication_recovery_summary.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats), flush=True)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    recover(parser.parse_args().root)
