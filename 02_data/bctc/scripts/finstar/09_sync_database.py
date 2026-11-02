"""
DEPRECATED 2026-10-16: the three tables below were dropped from fin_cap on purpose (replaced by finstar.train_ready_v5, see
10_sync_train_ready_v5.py). Do NOT rerun this script: it would recreate them.

Phase 9: push the final BCTC data to PostgreSQL (BCTC_Crawler/.env, database fin_cap). Run after 08.

- public.financial_reports_quarterly (only the 1,226 filings of the 48-ticker universe; other stocks untouched):
  revenue / net_profit / CFO = Vietcap quarterly values (banks: total operating income isb38); total assets / equity
  from Vietcap with OCR filling gaps (stock values only, OCR flows are often YTD). Legacy vnstock fields found to be
  fabricated (eps, pe, pb, cogs, ...) are set to NULL. available_at = available_at_eff (filing date vs API date).
- public.financial_report_features (new): API figures, the 22 candidate features, OCR-vs-API flags, PIT columns.
- public.financial_report_versions: inserts VERIFIED + PROVIDER_CONSENSUS snapshots (existing rows never changed).

Before writing, the affected rows are saved to BCTC_Process/11_Feature_Engineering_FinSTAR/backups/.
Use --dry-run to run everything inside a transaction and roll back.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import Json, execute_values

CRAWLER = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(CRAWLER, "scripts"))
from point_in_time import ALL_PIT_STATUSES, PUBLICATION_COLUMNS, nullable_evidence_page, payload_hash  # noqa: E402

DONE = os.path.join(CRAWLER, "BCTC_Done")
BACKUPS = os.path.join(CRAWLER, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "backups")
TY = 1e9
LEGACY_NULL = ["cogs", "gross_profit", "operating_profit", "cash_and_equivalents", "eps", "pe", "pb",
               "auditor_opinion", "financial_notes_summary", "earnings_call_summary"]
FEATURES = ["c_sue", "c_npat_yoy", "c_rev_yoy", "c_d_gross_margin_yoy", "c_d_roe_yoy", "c_accruals", "c_asset_yoy",
            "c_net_debt_to_equity", "c_inv_minus_sales_growth", "c_fscore", "b_sue", "b_npat_yoy", "b_ppop_yoy",
            "b_credit_growth_yoy", "b_d_nim_yoy", "b_npl_ratio", "b_d_npl_yoy", "b_credit_cost_ttm", "b_llr_coverage",
            "b_casa", "b_cost_to_income", "b_d_roe_yoy"]
API_COLS = ["api_revenue_ty_vnd", "api_npat_parent_ty_vnd", "api_revenue_yoy", "api_npat_parent_yoy", "api_cfo_q_ty_vnd",
            "api_gross_margin_ttm", "api_credit_growth_yoy", "api_npl_ratio", "api_casa"]
NUMERIC = {"revenue", "net_profit", "total_assets", "total_liabilities", "equity", "operating_cash_flow", "roa", "roe"}

FEATURES_DDL = f"""
CREATE TABLE IF NOT EXISTS public.financial_report_features (
    stock_id VARCHAR(10) NOT NULL REFERENCES public.stocks(stock_id),
    year INTEGER NOT NULL,
    quarter SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    filing_id TEXT NOT NULL,
    is_bank BOOLEAN,
    {", ".join(f"{c} DOUBLE PRECISION" for c in API_COLS + FEATURES)},
    ocr_api_checked_fields INTEGER,
    ocr_api_mismatch_n INTEGER,
    ocr_api_mismatch_fields TEXT,
    publication_status TEXT,
    published_at TIMESTAMPTZ,
    available_at TIMESTAMPTZ,
    api_available_at TIMESTAMPTZ,
    available_at_eff TIMESTAMPTZ,
    version_id VARCHAR(64),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (stock_id, year, quarter)
);
COMMENT ON TABLE public.financial_report_features IS
    'BCTC Vietcap IQ figures + 22 candidate features (c_* non-bank, b_* bank), scripts/finstar/09. None passed '
    'feature selection (BCTC_Process/11_Feature_Engineering_FinSTAR); use available_at_eff for point-in-time joins.';
"""


def clean(v):
    """NaN/NaT/NA -> None, numpy/pandas scalars -> Python."""
    if v is None:
        return None
    if not isinstance(v, (list, dict, str)) and pd.isna(v):
        return None
    if isinstance(v, pd.Timestamp):
        return v.to_pydatetime()
    return v.item() if hasattr(v, "item") else v


def first(*values):
    for v in values:
        v = clean(v)
        if v is not None:
            return v
    return None


def scaled(v):
    v = clean(v)
    return None if v is None else v / TY


def build_rows(ds, api):
    api = api.assign(quarter=api.quarter.astype(str))
    m = ds.merge(api, on=["ticker", "year", "quarter"], how="left", validate="one_to_one")
    reports, features = [], []
    for r in m.to_dict("records"):
        bank = r["sector"] == "BANKING"
        has_api = clean(r.get("bsa53")) is not None
        ta = first(scaled(r.get("bsa53")), r["total_assets_ty_vnd"])
        eq = first(scaled(r.get("bsa78")), r["equity_ty_vnd"])
        liab = round(ta - eq, 4) if ta is not None and eq is not None else first(r["liabilities_ty_vnd"])
        rev, npat, cfo = scaled(r.get("isb38" if bank else "isa3")), scaled(r.get("isa20")), scaled(r.get("cfa18"))
        q = int(r["quarter"][1])
        reports.append({
            "stock_id": r["ticker"], "year": int(r["year"]), "quarter": q,
            "revenue": rev, "net_profit": npat, "total_assets": ta, "total_liabilities": liab, "equity": eq,
            "operating_cash_flow": cfo,
            "roa": round(npat / ta * 100, 2) if npat is not None and ta else None,
            "roe": round(npat / eq * 100, 2) if npat is not None and eq and eq > 0 else None,
            "published_at": clean(r["published_at"]), "available_at": first(r["available_at_eff"], r["available_at"]),
            "published_precision": clean(r["published_precision"]),
            "publication_status": "API_SOURCED" if has_api else "OCR_ONLY",
            "publication_source_url": clean(r["publication_source_url"]),
            "publication_evidence": clean(r["publication_evidence"]),
            "pdf_sha256": clean(r["pdf_sha256"]), "payload_sha256": clean(r["payload_sha256"]),
            "version_id": clean(r["version_id"]),
        })
        features.append({
            "stock_id": r["ticker"], "year": int(r["year"]), "quarter": q, "filing_id": r["filing_id"],
            "is_bank": bank, **{c: clean(r[c]) for c in API_COLS + FEATURES},
            "ocr_api_checked_fields": clean(r["ocr_api_checked_fields"]),
            "ocr_api_mismatch_n": clean(r["ocr_api_mismatch_n"]),
            "ocr_api_mismatch_fields": clean(r["ocr_api_mismatch_fields"]),
            "publication_status": clean(r["publication_status"]), "published_at": clean(r["published_at"]),
            "available_at": clean(r["available_at"]), "api_available_at": clean(r["api_available_at"]),
            "available_at_eff": clean(r["available_at_eff"]), "version_id": clean(r["version_id"]),
        })
    return reports, features


def version_rows(versions):
    rows = []
    for r in versions[versions.publication_status.isin(ALL_PIT_STATUSES)].to_dict("records"):
        if payload_hash(r) != r["payload_sha256"]:
            raise ValueError(f"Changed financial payload: {r['filing_id']}")
        payload = json.loads(pd.DataFrame([{k: v for k, v in r.items() if k not in PUBLICATION_COLUMNS}])
                             .to_json(orient="records", force_ascii=False, date_format="iso"))[0]
        rows.append((r["version_id"], r["filing_id"], r["ticker"], int(r["year"]), int(r["quarter"][1]),
                     clean(r["period_end_date"]), r["pdf_sha256"], r["payload_sha256"], clean(r["published_at"]),
                     clean(r["available_at"]), r["published_precision"], r["publication_status"],
                     r["publication_source_url"], r["publication_evidence"],
                     nullable_evidence_page(r["publication_evidence_page"]), r["availability_policy"], Json(payload)))
    return rows


def backup(conn, keys):
    os.makedirs(BACKUPS, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM public.financial_reports_quarterly WHERE (stock_id, year, quarter) IN %s", (tuple(keys),))
        frq = pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
        cur.execute("SELECT * FROM public.financial_report_versions")
        ver = pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
    frq.to_parquet(os.path.join(BACKUPS, f"db_financial_reports_quarterly_{stamp}.parquet"), index=False)
    ver.assign(payload=ver.payload.map(json.dumps)).to_parquet(
        os.path.join(BACKUPS, f"db_financial_report_versions_{stamp}.parquet"), index=False)
    return len(frq), len(ver)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    load_dotenv(os.path.join(CRAWLER, ".env"))
    ds = pd.read_parquet(os.path.join(DONE, "bctc_multimodal_dataset.parquet"))
    api = pd.read_parquet(os.path.join(DONE, "vietcap_statements_quarterly.parquet"),
                          columns=["ticker", "year", "quarter", "bsa53", "bsa78", "isa3", "isa20", "cfa18", "isb38"])
    versions = pd.read_parquet(os.path.join(DONE, "bctc_multimodal_versions.parquet"))
    reports, features = build_rows(ds, api)
    vrows = version_rows(versions)
    keys = [(r["stock_id"], r["year"], r["quarter"]) for r in reports]

    conn = psycopg2.connect(host=os.environ["PG_HOST"], port=int(os.environ["PG_PORT"]), user=os.environ["PG_USER"],
                            password=os.environ["PG_PASSWORD"], dbname=os.environ["PG_DATABASE"], connect_timeout=10)
    try:
        if not args.dry_run:
            print("backup rows (frq, versions):", backup(conn, keys))
        with conn.cursor() as cur:
            cur.execute("SET statement_timeout = '120000'")
            with open(os.path.join(CRAWLER, "migrations", "002_provider_consensus_status.sql"), encoding="utf-8") as f:
                cur.execute(f.read())
            cur.execute(FEATURES_DDL)
            set_cols = [c for c in reports[0] if c not in ("stock_id", "year", "quarter")]
            template = "(%s, %s, %s, " + ", ".join(
                "%s::double precision" if c in NUMERIC else "%s::timestamptz" if c in ("published_at", "available_at")
                else "%s" for c in set_cols) + ")"
            all_cols = ["stock_id", "year", "quarter"] + set_cols
            sql = f"""INSERT INTO public.financial_reports_quarterly ({", ".join(all_cols)}) VALUES %s
                ON CONFLICT (stock_id, year, quarter) DO UPDATE SET
                {", ".join(f"{c} = EXCLUDED.{c}" for c in set_cols)},
                {", ".join(f"{c} = NULL" for c in LEGACY_NULL)}"""
            execute_values(cur, sql, [tuple(r.values()) for r in reports], template=template, page_size=2000)
            updated = cur.rowcount
            fcols = list(features[0])
            execute_values(cur, f"""INSERT INTO public.financial_report_features ({", ".join(fcols)}) VALUES %s
                ON CONFLICT (stock_id, year, quarter) DO UPDATE SET
                {", ".join(f"{c} = EXCLUDED.{c}" for c in fcols if c not in ("stock_id", "year", "quarter"))},
                updated_at = CURRENT_TIMESTAMP""", [tuple(r.values()) for r in features], page_size=500)
            execute_values(cur, """INSERT INTO public.financial_report_versions (
                version_id, filing_id, stock_id, year, quarter, period_end_date, pdf_sha256, payload_sha256,
                published_at, available_at, published_precision, publication_status, publication_source_url,
                publication_evidence, publication_evidence_page, availability_policy, payload)
                VALUES %s ON CONFLICT (version_id) DO NOTHING""", vrows, page_size=200)
            cur.execute("SELECT publication_status, count(*) FROM public.financial_report_versions GROUP BY 1 ORDER BY 1")
            vstat = dict(cur.fetchall())
            cur.execute("SELECT count(*) FROM public.financial_report_features")
            nfeat = cur.fetchone()[0]
            cur.execute("SELECT publication_status, count(*) FROM public.financial_reports_quarterly "
                        "WHERE (stock_id, year, quarter) IN %s GROUP BY 1", (tuple(keys),))
            fstat = dict(cur.fetchall())
        print(json.dumps({"frq_rows_updated": updated, "frq_status": fstat, "features_rows": nfeat,
                          "versions_by_status": vstat, "dry_run": args.dry_run}, indent=2))
        if updated != len(reports):
            raise ValueError(f"Expected {len(reports)} report rows updated, got {updated}")
        conn.rollback() if args.dry_run else conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
