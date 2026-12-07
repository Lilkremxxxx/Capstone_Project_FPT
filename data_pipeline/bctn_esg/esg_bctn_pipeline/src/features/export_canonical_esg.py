"""
FE-0: official canonical raw ESG export (replaces scratch/export_esg_v3_production.py, which read the
legacy public.esg_metrics_yearly table).

    public.esg_addon + sector mapping (Universe.json, public.stocks) + repaired PIT registry
        -> data/esg_v3_1/{esg_canonical_raw.parquet, report_registry.parquet, manifest.json}

Only safe canonical normalization happens here. Engineered transforms (log1p, deltas, z-scores,
interactions, ghg_intensity) belong to FE-1+.

Run:  python -m src.features.export_canonical_esg
"""
import bisect
import hashlib
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

from src.evidence.numeric_consistency import NumericConsistencyChecker

DATASET_VERSION = "v3.1.1"  # v3.1.0 + official publication-date backfill (FE-0A)
ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "esg_v3_1"
LEGACY_REGISTRY = ROOT / "data" / "esg_v3" / "esg_report_registry.parquet"
UNIVERSE_FILE = ROOT / "Universe.json"

RAW_NUMERIC = ["board_size", "board_meetings", "total_employee_count", "training_hours_per_emp"]
COUNT_COLS = {"board_size", "board_meetings", "total_employee_count"}
RATIOS = ["independent_board_ratio", "female_board_ratio", "board_attendance_rate",
          "female_workforce_ratio", "employee_turnover_rate"]
BOOLEANS = ["has_ghg_inventory", "has_gri_standards", "has_sdgs_alignment",
            "has_renewable_energy", "has_independent_assurance"]
SCOPES = ["scope1_tco2e", "scope2_tco2e"]
# Legacy assurance detector matched "ey"/"pwc"/"kpmg" anywhere (financial auditors, substrings),
# so its TRUE is not evidence of independent ESG assurance.
UNRELIABLE_TRUE = {"has_independent_assurance"}

MODEL_FEATURES = RAW_NUMERIC + RATIOS + [b for b in BOOLEANS if b not in UNRELIABLE_TRUE]
MASK_FEATURES = [f"mask_{c}" for c in RAW_NUMERIC + RATIOS]

EXCLUDED_FIELDS = {
    "legacy_heuristic_scores": ["overall_esg_score", "e_score", "s_score", "g_esg_score",
                                "total_esg_score", "is_big4_audited", "csi100_inclusion", "vnsi_inclusion"],
    "unrecoverable_booleans": ["ceo_chair_duality", "management_change", "auditor_change"],
    "scope_emissions_model_excluded": SCOPES,
    "llm_summary_and_extraction_audit": ["summary_rationale", "key_strengths", "key_risks_or_gaps",
                                         "verified_standards", "total_evidences", "evidence_json"],
    "narrative_text_kept_in_source": ["strategy_text", "esg_environment_text", "esg_social_text",
                                      "esg_governance_text", "mda_management_text", "business_plan_text",
                                      "risk_factors_text", "capex_projects_text"],
    "empty_legacy_pit_columns": ["published_at", "available_at", "publication_status",
                                 "source_report_year", "measurement_year", "version_id"],
    "engineered_fe1_plus": ["log1p_*", "delta_*", "*_sector_zscore", "interactions", "ghg_intensity"],
}

# --- Sector ---------------------------------------------------------------------------------------
# Universe.json gives an economic group for 42/48 tickers; its 'survivorship_distressed' group is not a
# sector, so those 6 use public.stocks.industry_name matched by name to the Universe group.
SECTOR_BY_INDUSTRY = {
    "Bất động sản": "real_estate",
    "Bất động sản & Xây dựng": "real_estate",
    "Xây dựng và Vật liệu": "real_estate",      # Universe group name: "Bất động sản & Xây dựng"
    "Thực phẩm và đồ uống": "consumer_goods",   # Universe group name: "Hàng tiêu dùng & Thực phẩm"
    "Bảo hiểm": "insurance",
}
FINANCIALS = {"banking", "securities", "insurance"}

# --- PIT ------------------------------------------------------------------------------------------
# Circular 96/2020/TT-BTC: annual report due <= 20 days after the audited FS and <= 110 days after FY end.
LEGAL_AR_DEADLINE_DAYS = 110
# SBT reports on a Jul-Jun fiscal year: label N = Jul N .. Jun N+1 ("BÁO CÁO THƯỜNG NIÊN 2020-2021").
FISCAL_YEAR_END = {"SBT": (6, 30, 1)}
AR_DISCLOSURE = re.compile(r"báo cáo thường niên.{0,40}công bố|thông tin điện tử|quan hệ nhà đầu tư",
                           re.IGNORECASE | re.DOTALL)
NOT_AR_DOCUMENT = re.compile(r"báo cáo kiểm toán|bảng cân đối|báo cáo tài chính", re.IGNORECASE)


def sector_map(universe: Dict[str, Any], industry_by_ticker: Dict[str, Optional[str]]) -> pd.DataFrame:
    rows = []
    for group, info in universe["categories"].items():
        for t in info["symbols"]:
            if group == "survivorship_distressed":
                industry = industry_by_ticker.get(t)
                sector, source = SECTOR_BY_INDUSTRY.get(industry), f"public.stocks.industry_name={industry}"
            else:
                sector, source = group, "Universe.json"
            rows.append({
                "stock_id": t,
                "sector": sector,
                "sector_group": None if sector is None else ("financials" if sector in FINANCIALS else "non_financials"),
                "universe_group": group,
                "sector_source": source,
            })
    return pd.DataFrame(rows)


def _missing(v) -> bool:
    return v is None or bool(pd.isna(v))


def canonical_ratio(raw) -> Tuple[Optional[float], str]:
    """esg_addon stores ratios on the 0-100 scale (finstar_extractor computes x * 100)."""
    if _missing(raw):
        return None, "MISSING"
    v = float(raw)
    if v == 0.0:
        return 0.0, "OBSERVED"
    if 1.0 < v <= 100.0:
        return round(v / 100.0, 6), "OBSERVED"
    if 0.0 < v <= 1.0:
        return None, "AMBIGUOUS_SCALE"  # 0.75 could be 0.75% or a leaked fraction (75%)
    return None, "INVALID_RANGE"


def canonical_numeric(col: str, raw) -> Tuple[Optional[float], str]:
    if _missing(raw):
        return None, "MISSING"
    v = float(raw)
    if v < 0:
        return None, "INVALID_RANGE"
    if col in COUNT_COLS and not v.is_integer():
        return None, "REJECTED_NON_INTEGER_COUNT"  # e.g. "4.568 người" parsed as 4.568
    return v, "OBSERVED"


def boolean_state(col: str, raw) -> str:
    """Legacy False = explicit negative OR not found (check_bool_with_polarity), so it becomes UNKNOWN."""
    if col in UNRELIABLE_TRUE or _missing(raw):
        return "UNKNOWN"
    return "TRUE" if bool(raw) else "UNKNOWN"


def scope_status(raw) -> str:
    """No grounded evidence (value/unit) exists for any Scope value, so nothing can be VALIDATED."""
    if _missing(raw):
        return "MISSING"
    v = float(raw)
    if v < 10 or (v.is_integer() and 1990 <= v <= 2100):
        return "REJECTED_SUSPECT"  # "Scope 1/2" label digits or years captured as tonnage
    return "UNVALIDATED_UNGROUNDED"


def fiscal_year_end(stock_id: str, fiscal_year: int) -> date:
    month, day, offset = FISCAL_YEAR_END.get(stock_id, (12, 31, 0))
    return date(fiscal_year + offset, month, day)


def next_session(calendar: List[date], d: date) -> Optional[date]:
    i = bisect.bisect_right(calendar, d)  # strictly after the publication date
    return calendar[i] if i < len(calendar) else None


def repair_registry(legacy: pd.DataFrame, calendar: List[date]) -> pd.DataFrame:
    """VERIFIED only when the document itself states the annual report's publication.
    Audit sign-off, PDF signature and other regex dates are kept as audit-only lower bounds."""
    out = []
    for r in legacy.to_dict(orient="records"):
        ev = r.get("publication_evidence") or ""
        legacy_dt = None if _missing(r["published_at"]) else pd.Timestamp(r["published_at"]).tz_convert("Asia/Ho_Chi_Minh").date()
        rec = {
            "report_id": r["report_id"], "stock_id": r["stock_id"], "fiscal_year": int(r["fiscal_year"]),
            "report_type": r["report_type"], "source_url": r["source_url"], "pdf_sha256": r["pdf_sha256"],
            "report_version": r["report_version"],
            "audit_legacy_published_at": legacy_dt,
            "audit_legacy_publication_evidence": ev or None,
            "audit_legacy_publication_precision": r["publication_precision"],
        }
        if legacy_dt and AR_DISCLOSURE.search(ev) and not NOT_AR_DOCUMENT.search(ev):
            rec.update(publication_status="VERIFIED", publication_verified=True, published_at=legacy_dt,
                       publication_precision="DAY", publication_source="IN_DOCUMENT_AR_DISCLOSURE_STATEMENT",
                       publication_evidence=ev, effective_session=next_session(calendar, legacy_dt),
                       estimated_available_at=None, estimate_basis=None, effective_session_estimated=None)
        else:
            deadline = fiscal_year_end(r["stock_id"], int(r["fiscal_year"])) + timedelta(days=LEGAL_AR_DEADLINE_DAYS)
            later_doc = legacy_dt is not None and legacy_dt > deadline
            est = legacy_dt if later_doc else deadline
            rec.update(publication_status="ESTIMATED_LEGAL_DEADLINE", publication_verified=False, published_at=None,
                       publication_precision="UNKNOWN", publication_source=None, publication_evidence=None,
                       effective_session=None, estimated_available_at=est,
                       estimate_basis="LATER_DOCUMENT_DATE" if later_doc else "LEGAL_DEADLINE_110D",
                       effective_session_estimated=next_session(calendar, est))
        out.append(rec)
    reg = pd.DataFrame(out)
    if reg.duplicated(["stock_id", "fiscal_year"]).any():
        raise ValueError("Duplicate (stock_id, fiscal_year) in registry")
    return reg


def build_canonical(addon: pd.DataFrame, sectors: pd.DataFrame, registry: pd.DataFrame) -> pd.DataFrame:
    dups = addon[addon.duplicated(["stock_id", "year"], keep=False)]
    if len(dups):
        raise ValueError(f"Duplicate ticker-year keys in esg_addon: {dups[['stock_id', 'year']].values.tolist()}")
    reg = registry.set_index(["stock_id", "fiscal_year"])
    sec = sectors.set_index("stock_id")
    pit_cols = ["publication_status", "publication_verified", "published_at", "effective_session",
                "estimated_available_at", "estimate_basis", "effective_session_estimated"]
    rows = []
    for r in addon.sort_values(["stock_id", "year"]).to_dict(orient="records"):
        key = (r["stock_id"], int(r["year"]))
        g = reg.loc[key]  # KeyError = report missing from registry; fail loudly
        row = {"report_id": g["report_id"], "stock_id": key[0], "fiscal_year": key[1]}
        row.update({c: g[c] for c in pit_cols})
        s = sec.loc[key[0]] if key[0] in sec.index else None
        for c in ["sector", "sector_group", "universe_group", "sector_source"]:
            row[c] = None if s is None else s[c]
        for c in RAW_NUMERIC:
            row[c], row[f"{c}_status"] = canonical_numeric(c, r[c])
            row[f"mask_{c}"] = int(row[c] is None)
        for c in RATIOS:
            row[c], row[f"{c}_status"] = canonical_ratio(r[c])
            row[f"mask_{c}"] = int(row[c] is None)
            row[f"audit_{c}_raw_pct"] = None if _missing(r[c]) else float(r[c])
        for c in BOOLEANS:
            row[c] = boolean_state(c, r[c])
            row[f"audit_{c}_legacy_raw"] = None if _missing(r[c]) else bool(r[c])
        for c in SCOPES:
            row[f"audit_{c}_raw"] = None if _missing(r[c]) else float(r[c])
            row[f"audit_{c}_status"] = scope_status(r[c])
        row["audit_source_table"] = "public.esg_addon"
        row["audit_extraction_status"] = r["extraction_status"]
        row["audit_source_updated_at"] = r["updated_at"]
        rows.append(row)
    df = pd.DataFrame(rows)
    float_cols = RAW_NUMERIC + RATIOS + [c for c in df.columns if c.endswith(("_raw_pct", "_tco2e_raw"))]
    df[float_cols] = df[float_cols].astype("Float64")
    df[MASK_FEATURES] = df[MASK_FEATURES].astype("Int8")
    return df


def column_groups(columns: List[str]) -> Dict[str, List[str]]:
    groups = {
        "IDENTIFIERS": ["report_id", "stock_id", "fiscal_year"],
        "PIT_METADATA": ["publication_status", "publication_verified", "published_at", "effective_session",
                         "estimated_available_at", "estimate_basis", "effective_session_estimated"],
        "CATEGORICAL": ["sector", "sector_group", "universe_group"],
        "RAW_NUMERIC": RAW_NUMERIC,
        "RATIOS_0_1": RATIOS,
        "BOOLEAN_3STATE": BOOLEANS,
        "MISSINGNESS_STATUS": [c for c in columns if c.startswith("mask_") or (c.endswith("_status") and not c.startswith(("audit_", "publication")))],
    }
    used = {c for v in groups.values() for c in v}
    groups["PROVENANCE_AUDIT"] = [c for c in columns if c not in used]
    return groups


def annual_revenue_billion_vnd(quarterly: pd.DataFrame) -> pd.DataFrame:
    """public.financial_reports_quarterly.revenue is ALREADY in billion VND (ACB Q1/2023 = 7920.15);
    the legacy exporter divided by 1e9 again. Annual value only when all 4 quarters exist.
    Not used in FE-0 (no ghg_intensity yet); kept as the corrected loader for FE-1+."""
    g = (quarterly.groupby(["stock_id", "year"])
         .agg(n_quarters=("quarter", "nunique"), revenue_billion_vnd=("revenue", "sum"))
         .reset_index())
    g["revenue_billion_vnd"] = g["revenue_billion_vnd"].astype("Float64").where(g["n_quarters"] == 4)
    return g


# --- Sample builder contract ----------------------------------------------------------------------
def index_model_features(canonical: pd.DataFrame) -> Dict[Tuple[str, int], Dict[str, Any]]:
    cols = MODEL_FEATURES + MASK_FEATURES
    keys = zip(canonical["stock_id"], canonical["fiscal_year"].astype(int))
    return dict(zip(keys, canonical[cols].to_dict(orient="records")))


def esg_sample(engine, features_by_key: Dict[Tuple[str, int], Dict[str, Any]], stock_id: str, prediction_date: date) -> Dict[str, Any]:
    """(stock_id, prediction_date) -> latest PIT-available report -> canonical model features + masks.
    No available report: report_available=False, features None, masks 1."""
    joined = engine.join_sample_esg(stock_id, prediction_date, features_by_key)
    feats = joined.pop("esg_features") or {}
    feature_values = {}
    for c in MODEL_FEATURES + MASK_FEATURES:
        if c.startswith("mask_"):
            default_value = 1
        else:
            default_value = None
        feature_values[c] = feats.get(c, default_value)
    return {**joined, **feature_values}


# --- Export ---------------------------------------------------------------------------------------
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def schema_hash(df: pd.DataFrame) -> str:
    return hashlib.sha256(json.dumps([[c, str(t)] for c, t in df.dtypes.items()]).encode()).hexdigest()


def _connect():
    import psycopg2
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    conn = psycopg2.connect(host=env["PG_HOST"], port=int(env.get("PG_PORT", 5432)), user=env["PG_USER"],
                            password=env["PG_PASSWORD"], dbname=env["PG_DATABASE"])
    conn.set_session(readonly=True)
    return conn


def _query_df(conn, sql: str) -> pd.DataFrame:
    with conn.cursor() as cur:
        cur.execute(sql)
        return pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])


def main():
    conn = _connect()
    try:
        addon = _query_df(conn, "SELECT * FROM public.esg_addon")
        stocks = _query_df(conn, "SELECT stock_id, industry_name FROM public.stocks")
        calendar = sorted(_query_df(conn, "SELECT DISTINCT date FROM finstar.ohlcv_daily")["date"].tolist())
    finally:
        conn.close()
    universe = json.loads(UNIVERSE_FILE.read_text(encoding="utf-8"))
    legacy_reg = pd.read_parquet(LEGACY_REGISTRY)

    from src.pit.publication_backfill import apply_official_dates, backfill_state_hashes, official_events
    # v3.1.1 = HOSE category archive + SSC only (stage-2 issuer archive belongs to v3.2)
    registry, ambiguous = apply_official_dates(repair_registry(legacy_reg, calendar), calendar,
                                               official_events(include_issuer=False))
    sectors = sector_map(universe, dict(zip(stocks["stock_id"], stocks["industry_name"])))
    canonical = build_canonical(addon, sectors, registry)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    can_path, reg_path = OUT_DIR / "esg_canonical_raw.parquet", OUT_DIR / "report_registry.parquet"
    canonical.to_parquet(can_path, index=False)
    registry.to_parquet(reg_path, index=False)

    code_files = ["src/features/export_canonical_esg.py", "src/evidence/numeric_consistency.py",
                  "src/pit/report_registry.py", "src/pit/as_of_join.py", "src/pit/publication_backfill.py"]
    manifest = {
        "dataset_name": "FinSTAR ESG canonical raw input",
        "dataset_version": DATASET_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generator": "python -m src.features.export_canonical_esg",
        "code_revision": {"method": "sha256 of source files (repository has no git)",
                          "files": {f: sha256_file(ROOT / f) for f in code_files}},
        "source_tables": {
            "public.esg_addon": len(addon),
            "public.stocks (industry_name)": len(stocks),
            "finstar.ohlcv_daily (distinct trading sessions)": len(calendar),
            "Universe.json": {"sha256": sha256_file(UNIVERSE_FILE)},
            "data/esg_v3/esg_report_registry.parquet (legacy, read-only)": {"rows": len(legacy_reg), "sha256": sha256_file(LEGACY_REGISTRY)},
        },
        "artifacts": {
            name: {"file": p.name, "rows": len(df), "columns": len(df.columns), "sha256": sha256_file(p), "schema_hash": schema_hash(df)}
            for name, p, df in [("esg_canonical_raw", can_path, canonical), ("report_registry", reg_path, registry)]
        },
        "trading_calendar": {"first": str(calendar[0]), "last": str(calendar[-1])},
        "pit_policy": {
            "default": "STRICT: only publication_verified=True reports are available; effective_session = first trading session strictly after the publication date (also when HOSE posting time is known)",
            "verified_requires": "official disclosure record: HOSE listed-company disclosure (exact issuer code) or SSC disclosure portal submission (report type 'Báo cáo thường niên'), or the 3 FE-0 in-document AR disclosure statements; audit sign-off, PDF signature, company IR CMS dates and regex dates are NOT verification",
            "revisions": "if a later revision of the same report exists, availability uses the revision date (first_publication_at kept for audit)",
            "estimated": "ESTIMATED_LEGAL_DEADLINE: estimated_available_at = max(fiscal year end + 110 days [Circular 96/2020/TT-BTC], later in-document date); used only with ESGReportRegistry.load_from_parquet(allow_estimated=True)",
            "fiscal_year_end_overrides": {k: f"{m:02d}-{d:02d} of FY+{o}" for k, (m, d, o) in FISCAL_YEAR_END.items()},
        },
        "publication_backfill": {
            "status_counts": registry["publication_status"].value_counts().to_dict(),
            "ambiguous_events": len(ambiguous),
            "sources": {"HOSE": "https://api.hsx.vn/n/api/v1/1/news (public archive from ~2025)",
                        "SSC": "https://congbothongtin.ssc.gov.vn/faces/NewsSearch (public archive from ~2025)"},
            "state_files_sha256": backfill_state_hashes(),
        },
        "parser_version": NumericConsistencyChecker.PARSER_VERSION,
        "boolean_policy": "TRUE requires positive detection; legacy False (explicit negative OR not found) -> UNKNOWN; has_independent_assurance -> UNKNOWN (unreliable detector)",
        "ratio_policy": "source 0-100 scale -> [0,1]; 0 kept; values in (0,1] -> NULL status AMBIGUOUS_SCALE; raw kept in audit_*_raw_pct",
        "count_policy": "non-integer counts -> NULL status REJECTED_NON_INTEGER_COUNT",
        "scope_policy": "Scope 1/2 excluded from model features; raw kept in audit_*; status REJECTED_SUSPECT (<10 or year-like) or UNVALIDATED_UNGROUNDED; none VALIDATED",
        "sector_policy": "Universe.json group; survivorship_distressed tickers via public.stocks.industry_name name match",
        "units": {"ratios": "[0,1]", "revenue": "billion_vnd (source already billion VND; no 1e9 rescaling)"},
        "model_features": MODEL_FEATURES,
        "mask_features": MASK_FEATURES,
        "experiment_only": ["v3 disclosure scores (data/esg_v3/esg_disclosure_scores.parquet)"],
        "excluded_fields": EXCLUDED_FIELDS,
        "column_groups": column_groups(list(canonical.columns)),
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"Wrote {len(canonical)} canonical rows x {len(canonical.columns)} cols, {len(registry)} registry rows -> {OUT_DIR}")


if __name__ == "__main__":
    main()
