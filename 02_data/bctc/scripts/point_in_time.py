"""Evidence-bound publication metadata and causal joins. Never infer from report year."""

import hashlib
import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

LOCAL_TZ = "Asia/Ho_Chi_Minh"
VERIFIED_STATUSES = {"VERIFIED_OFFICIAL_PDF", "VERIFIED_PDF_DISCLOSURE"}
# Provider dates are a separate, opt-in tier: never mixed into VERIFIED_STATUSES.
PROVIDER_STATUSES = {"PROVIDER_CONSENSUS"}
ALL_PIT_STATUSES = VERIFIED_STATUSES | PROVIDER_STATUSES
PUBLICATION_COLUMNS = {
    "published_at", "published_precision", "available_at", "publication_status",
    "publication_source_url", "publication_evidence", "publication_evidence_page",
    "pdf_sha256", "payload_sha256", "version_id", "pit_eligible", "availability_policy",
    "publication_pdf_path", "publication_checked_at",
}
# Vietcap API columns merged in by scripts/finstar/08 are derived, not part of the filing's own payload.
DERIVED_PREFIXES = ("api_", "c_", "b_", "ocr_api_")
DERIVED_COLUMNS = {"available_at_eff"}


def nullable_evidence_page(value):
    """HTML evidence has no PDF page; pandas NaN must become SQL NULL, never an int cast."""
    if isinstance(value, bool):
        raise ValueError('Evidence page must be a positive integer or null.')
    if value is None or pd.isna(value):
        return None
    number = float(value)
    if not number.is_integer() or not 1 <= number <= 2147483647:
        raise ValueError('Evidence page must be a positive PostgreSQL integer or null.')
    return int(number)


def available_at(published, precision, sessions):
    """First eligible close in the supplied observed trading calendar, returned in UTC."""
    if published is None or pd.isna(published) or precision not in {"date", "timestamp"}:
        return None
    stamp = pd.Timestamp(published)
    if precision == "timestamp" and stamp.tzinfo is None:
        raise ValueError("Publication timestamp requires a timezone.")
    if stamp.tzinfo is None:
        stamp = stamp.tz_localize(LOCAL_TZ)
    stamp = stamp.tz_convert(LOCAL_TZ)
    dates = sorted({pd.Timestamp(d).date() for d in sessions})
    for day in dates:
        decision = pd.Timestamp(f"{day} 14:45:00", tz=LOCAL_TZ)
        if precision == "date":
            eligible = day > stamp.date()
        else:
            eligible = decision >= stamp
        if eligible:
            return decision.tz_convert("UTC")
    return None


def prediction_times(dates):
    return pd.to_datetime(dates).dt.normalize().dt.tz_localize(LOCAL_TZ).add(
        pd.Timedelta(hours=14, minutes=45)
    ).dt.tz_convert("UTC")


def payload_hash(row):
    """Bind publication to the actual numeric/text snapshot, excluding derived PIT metadata."""
    clean = {}
    for key, value in dict(row).items():
        if key in PUBLICATION_COLUMNS or key in DERIVED_COLUMNS or key.startswith(DERIVED_PREFIXES):
            continue
        if value is None or (not isinstance(value, (list, dict)) and pd.isna(value)):
            clean[key] = None
        elif hasattr(value, "item"):
            clean[key] = value.item()
        else:
            clean[key] = value
    encoded = json.dumps(clean, sort_keys=True, ensure_ascii=False, allow_nan=False, default=str)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def extract_disclosure_dates(text):
    """Only explicit issuer statements, never signature, period end or deadline dates."""
    normalized = unicodedata.normalize("NFKD", text.replace("đ", "d").replace("Đ", "D"))
    normalized = normalized.encode("ascii", "ignore").decode().lower()
    normalized = re.sub(r"\s+", " ", normalized)
    # Preserve explicit statement context while normalizing Vietnamese written dates.
    normalized = re.sub(r"(\d{1,2})\s+thang\s+(\d{1,2})\s+nam\s+(20\d{2})", r"\1/\2/\3", normalized)
    pattern = re.compile(
        r"(?:thong tin nay\s+(?:(?:da\s+)?(?:duoc|dugc|dyc|ducic|duqc|diroc)"
        r"|dttiduq'c|dil\s+duq'c)\s*cong\s*b(?:o|[056])?\s+(?:tren|tai).{0,210}?"
        r"(?:vao ngay|ngay)|(?:information|report)\s+(?:was|has been)\s+published on.{0,80}?)"
        r"\s*[:\-]?\s*(\d{1,2})\s*[/.-]\s*(\d{1,2})\s*[/.-]\s*(20\d{2})"
    )
    results = []
    for match in pattern.finditer(normalized):
        clause = match.group(0)
        # Future plans, denied publications and obligations are not completed disclosure.
        prefix = clause.split("cong", 1)[0] if "cong" in clause else clause.split("published", 1)[0]
        if re.search(r"\b(?:se|chua|phai|khong|will|not|must|never|should)\b|du kien|du dinh|cham nhat", prefix):
            continue
        day, month, year = map(int, match.groups())
        try:
            date = pd.Timestamp(year=year, month=month, day=day).strftime("%Y-%m-%d")
        except ValueError:
            continue
        results.append({"date": date, "quote": match.group(0)})
    return results


def consensus_publication(source_dates, signing_date=None, max_spread_days=14, period_end=None, window_days=150):
    """Conservative multi-provider date: latest source date, never before the PDF signing date.

    Q2/Q4 have an early quarterly and a later reviewed/audited release and our PDF may be either, so each
    source keeps its LATEST date inside (period_end, period_end + window_days] and on/after signing.
    """
    signed = pd.Timestamp(signing_date).date() if signing_date else None
    end = pd.Timestamp(period_end).date() if period_end else None
    had_dates, used = False, {}
    for source, dates in source_dates.items():
        days = sorted(pd.Timestamp(d).date() for d in dates if d)
        had_dates = had_dates or bool(days)
        days = [d for d in days if (signed is None or d >= signed)
                and (end is None or 0 < (d - end).days <= window_days)]
        if days:
            used[source] = days[-1].isoformat()
    if not used:
        return {"published_at": None, "status": "PROVIDER_VERSION_MISMATCH" if had_dates else "UNVERIFIED",
                "sources": {}}
    chosen = [pd.Timestamp(d) for d in used.values()]
    if (max(chosen) - min(chosen)).days > max_spread_days:
        return {"published_at": None, "status": "PROVIDER_CONFLICT", "sources": used}
    return {"published_at": max(chosen).date().isoformat(), "status": "PROVIDER_CONSENSUS", "sources": used}


def lineage_matches(row, pdf_sha256, lineage):
    digest = payload_hash(row)
    return any(record.get("filing_id") == row.get("filing_id")
               and record.get("payload_sha256") == digest and record.get("pdf_sha256") == pdf_sha256
               for record in lineage)


def archive_versions(path, current, allowed_statuses=VERIFIED_STATUSES):
    """Append verified payloads; current-period replacement cannot erase older replay inputs."""
    path = Path(path)
    eligible = current[current.pit_eligible.eq(True) & current.publication_status.isin(allowed_statuses)].copy()
    old = pd.read_parquet(path) if path.exists() else eligible.iloc[:0].copy()
    if not old.empty:
        known = {row['version_id']: row for row in old.to_dict('records')}
        for row in eligible.to_dict('records'):
            previous = known.get(row['version_id'])
            if previous and payload_hash(previous) != payload_hash(row):
                raise ValueError("An immutable version ID cannot change financial/text payload.")
            if previous:
                for column in ('published_at', 'available_at'):
                    if column in previous and column in row and pd.Timestamp(previous[column]) != pd.Timestamp(row[column]):
                        raise ValueError("Archived publication time changed; resolve provenance before PIT replay.")
    combined = pd.concat([old, eligible], ignore_index=True).drop_duplicates('version_id', keep='first')
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.parquet.tmp')
    combined.to_parquet(temp, index=False)
    temp.replace(path)
    return combined


def revalidate_archived_versions(history, manifest, sessions, allowed_statuses=VERIFIED_STATUSES):
    # The archive may hold several trust tiers; replay only the tiers the caller accepts.
    history = history[history.publication_status.isin(allowed_statuses)].reset_index(drop=True)
    checked = enrich_dataset(history, manifest, sessions, allowed_statuses)
    if not checked.pit_eligible.eq(True).all():
        raise ValueError("Archived version lost verified PDF/payload lineage or availability.")
    if not checked.version_id.equals(history.version_id):
        raise ValueError("Archived version identity changed during replay.")
    for column in ('published_at', 'available_at'):
        before = pd.to_datetime(history[column], utc=True)
        after = pd.to_datetime(checked[column], utc=True)
        # pandas 3 may parse at us resolution while the archive stores ns; compare values, not units.
        if not before.dt.as_unit("ns").equals(after.dt.as_unit("ns")):
            raise ValueError("Archived publication time changed during replay; resolve provenance first.")
    return checked


def enrich_dataset(frame, manifest, sessions, allowed_statuses=VERIFIED_STATUSES):
    """Keep all original rows; unverified/mismatched records remain ineligible with null time."""
    result = frame.drop(columns=[c for c in PUBLICATION_COLUMNS if c in frame], errors="ignore").copy()
    entries = {}
    for entry in manifest:
        key = (entry.get("filing_id"), entry.get("payload_sha256"))
        if key in entries and entries[key] != entry:
            raise ValueError(f"Conflicting publication manifest entries: {key[0]}")
        entries[key] = entry
    metadata = []
    for row in result.to_dict("records"):
        digest = payload_hash(row)
        meta = {c: None for c in PUBLICATION_COLUMNS}
        meta.update(payload_sha256=digest, publication_status="UNVERIFIED", pit_eligible=False,
                    availability_policy="observed_sessions_close_14_45_date_only_next_session")
        entry = entries.get((row.get("filing_id"), digest))
        if entry:
            for col in ("pdf_sha256", "publication_pdf_path", "publication_checked_at"):
                meta[col] = entry.get(col)
            sha = entry.get("pdf_sha256", "")
            valid = (entry.get("publication_status") in allowed_statuses
                     and re.fullmatch(r"[a-f0-9]{64}", sha or "")
                     and entry.get("publication_evidence")
                     and entry.get("publication_source_url"))
            pdf_path = entry.get("publication_pdf_path")
            if not pdf_path:
                valid = False
            else:
                path = Path(pdf_path)
                valid = valid and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == sha
            if valid:
                published = entry.get("published_at")
                precision = entry.get("published_precision")
                if published and precision in {"date", "timestamp"}:
                    eligible = available_at(published, precision, sessions)
                    for col in PUBLICATION_COLUMNS - {"version_id", "pit_eligible", "available_at", "availability_policy"}:
                        if col in entry:
                            meta[col] = entry[col]
                    stamp = pd.Timestamp(published)
                    if stamp.tzinfo is None:
                        stamp = stamp.tz_localize(LOCAL_TZ)
                    meta["published_at"] = stamp.tz_convert("UTC")
                    meta["available_at"] = eligible
                    meta["pit_eligible"] = eligible is not None
                    meta["version_id"] = hashlib.sha256(f"{sha}:{digest}".encode()).hexdigest()
        metadata.append(meta)
    temporal = pd.DataFrame(metadata, index=result.index)
    for col in ["published_at", "available_at", "publication_checked_at"]:
        temporal[col] = pd.to_datetime(temporal[col], utc=True)
    for col in temporal:
        result[col] = temporal[col]
    return result


def pit_join(observations, reports, allowed_statuses=VERIFIED_STATUSES):
    """Choose newest available period, then its latest available immutable version."""
    left = observations.copy()
    left["prediction_at"] = pd.to_datetime(left.prediction_at, utc=True)
    if left.prediction_at.isna().any():
        raise ValueError("Every prediction requires a timestamp.")
    overlap = (set(left.columns) & set(reports.columns)) - {"ticker"}
    if overlap:
        raise ValueError(f"Ambiguous PIT columns: {sorted(overlap)}")
    right = reports.copy()
    right["available_at"] = pd.to_datetime(right.available_at, utc=True)
    right = right[right.pit_eligible.eq(True) & right.publication_status.isin(allowed_statuses)
                  & right.available_at.notna()].copy()
    right["period_end_date"] = pd.to_datetime(right.period_end_date)
    output = []
    # Emit changes of the best period/version; revisions to older periods cannot replace newer reports.
    for ticker, group in right.groupby("ticker"):
        best = None
        for record in group.sort_values(["available_at", "period_end_date", "version_id"]).to_dict("records"):
            rank = (record["period_end_date"], record["available_at"])
            if best is None or rank >= (best["period_end_date"], best["available_at"]):
                best = record
                output.append(record)
    if not output:
        for col in reports.columns:
            if col != "ticker":
                left[col] = pd.NaT if col == "available_at" else None
        return left
    events = pd.DataFrame(output).sort_values("available_at")
    left["_pit_order"] = range(len(left))
    merged = pd.merge_asof(left.sort_values("prediction_at"), events,
                           left_on="prediction_at", right_on="available_at", by="ticker", direction="backward")
    return merged.sort_values("_pit_order").drop(columns="_pit_order").reset_index(drop=True)
