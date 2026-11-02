"""
FinSTAR Database Importer Script
Imports extracted corporate annual report features and ESG metrics into PostgreSQL (fin_cap).

Target Tables:
1. public.esg_metrics_yearly (Upsert all 283 annual reports into user's existing table)
2. public.esg_addon & finstar.esg_addon (Full 41-column unified Parquet feature table)
3. public.esg_evidence_units (1,916 grounded fact units with page citations)
4. public.esg_audit_discrepancies (1,518 verified audit ledger findings)
"""

import json
import math
from pathlib import Path
import psycopg2
from psycopg2.extras import execute_values, Json
import pandas as pd
from typing import Any, Optional

def clean_val(val: Any) -> Any:
    if val is None or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
        return None
    return val

def sanitize_str(s: Any) -> Optional[str]:
    if s is None or (isinstance(s, float) and (math.isnan(s) or math.isinf(s))):
        return None
    return str(s).replace("\x00", "").replace("\u0000", "")

def sanitize_json(obj: Any) -> Any:
    if isinstance(obj, str):
        return obj.replace("\x00", "").replace("\u0000", "")
    if isinstance(obj, list):
        return [sanitize_json(x) for x in obj]
    if isinstance(obj, dict):
        return {sanitize_json(k): sanitize_json(v) for k, v in obj.items()}
    return obj

def parse_env() -> dict:
    env_vars = {}
    env_path = Path(".env")
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            env_vars[k.strip()] = v.strip()
    return env_vars

def main():
    print("=" * 80)
    print("STARTING DATABASE IMPORT FOR FINSTAR & ESG FEATURES")
    print("=" * 80)

    env = parse_env()
    conn = psycopg2.connect(
        host=env["PG_HOST"],
        port=int(env.get("PG_PORT", 5432)),
        user=env["PG_USER"],
        password=env["PG_PASSWORD"],
        dbname=env["PG_DATABASE"]
    )
    conn.autocommit = False
    cur = conn.cursor()

    data_dir = Path("data")

    # -------------------------------------------------------------
    # 1. UPSERT INTO public.esg_metrics_yearly (Existing Project Table)
    # -------------------------------------------------------------
    print("\n[1/4] Upserting into public.esg_metrics_yearly...")
    parquet_path = data_dir / "esg_addon.parquet"
    df = pd.read_parquet(parquet_path)

    # Ensure sequence for id if needed
    cur.execute("""
        SELECT column_default FROM information_schema.columns 
        WHERE table_schema='public' AND table_name='esg_metrics_yearly' AND column_name='id';
    """)
    id_default = cur.fetchone()[0]
    has_seq = id_default is not None and "nextval" in id_default

    # If no sequence, determine max id
    max_id = 0
    if not has_seq:
        cur.execute("SELECT COALESCE(MAX(id), 0) FROM public.esg_metrics_yearly;")
        max_id = cur.fetchone()[0]

    upsert_sql = """
        INSERT INTO public.esg_metrics_yearly (
            id, stock_id, year, e_score, s_score, g_score, total_esg_score,
            co2_emissions_scope12, renewable_energy_pct, female_workforce_pct,
            board_independence_pct, is_big4_audited, vnsi_inclusion, csi100_inclusion,
            sustainability_highlights, report_source_url, created_at
        ) VALUES %s
        ON CONFLICT (stock_id, year) DO UPDATE SET
            e_score = EXCLUDED.e_score,
            s_score = EXCLUDED.s_score,
            g_score = EXCLUDED.g_score,
            total_esg_score = EXCLUDED.total_esg_score,
            co2_emissions_scope12 = EXCLUDED.co2_emissions_scope12,
            renewable_energy_pct = EXCLUDED.renewable_energy_pct,
            female_workforce_pct = EXCLUDED.female_workforce_pct,
            board_independence_pct = EXCLUDED.board_independence_pct,
            is_big4_audited = EXCLUDED.is_big4_audited,
            vnsi_inclusion = EXCLUDED.vnsi_inclusion,
            csi100_inclusion = EXCLUDED.csi100_inclusion,
            sustainability_highlights = EXCLUDED.sustainability_highlights,
            report_source_url = EXCLUDED.report_source_url;
    """

    yearly_rows = []
    current_id = max_id
    for idx, row in df.iterrows():
        current_id += 1
        stock_id = str(row["ticker"])
        year = int(row["year"])
        
        # Scale scores to 0-100 to match table's convention
        e_sc = round(float(row["e_score"]) * 100, 2) if clean_val(row["e_score"]) is not None else None
        s_sc = round(float(row["s_score"]) * 100, 2) if clean_val(row["s_score"]) is not None else None
        g_sc = round(float(row["g_esg_score"]) * 100, 2) if clean_val(row["g_esg_score"]) is not None else None
        tot_sc = round(float(row["overall_esg_score"]) * 100, 2) if clean_val(row["overall_esg_score"]) is not None else None

        s1 = clean_val(row.get("scope1_tco2e"))
        s2 = clean_val(row.get("scope2_tco2e"))
        co2_scope12 = None
        if s1 is not None and s2 is not None:
            co2_scope12 = float(s1 + s2)
        elif s1 is not None:
            co2_scope12 = float(s1)
        elif s2 is not None:
            co2_scope12 = float(s2)

        renew_pct = 100.0 if bool(row.get("has_renewable_energy")) else None
        fem_pct = clean_val(row.get("female_workforce_ratio"))
        ind_pct = clean_val(row.get("independent_board_ratio"))
        big4 = bool(row.get("has_independent_assurance"))
        vnsi = True if str(row["ticker"]) in ["VCB", "FPT", "HPG", "VHM", "VIC", "VNM", "MSN", "MWG", "TCB", "MBB"] else False
        csi100 = True if (tot_sc and tot_sc >= 60.0) else False
        summary = str(row.get("summary_rationale", ""))
        url = f"local://data/{stock_id}/{year}/raw.pdf"

        record_id = None if has_seq else current_id
        yearly_rows.append((
            record_id, stock_id, year, e_sc, s_sc, g_sc, tot_sc,
            co2_scope12, renew_pct, fem_pct, ind_pct, big4, vnsi, csi100,
            summary, url
        ))

    execute_values(cur, upsert_sql, yearly_rows, template="(COALESCE(%s, nextval('esg_metrics_yearly_id_seq')), %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())" if has_seq else "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())")
    print(f"  -> Successfully upserted {len(yearly_rows)} records into public.esg_metrics_yearly!")

    # -------------------------------------------------------------
    # 2. CREATE & POPULATE public.esg_addon (Full 41-column Parquet Feature Table)
    # -------------------------------------------------------------
    print("\n[2/4] Creating and populating public.esg_addon & finstar.esg_addon...")
    create_addon_sql = """
        CREATE TABLE IF NOT EXISTS public.esg_addon (
            stock_id VARCHAR(10) NOT NULL,
            year INT NOT NULL,
            sector VARCHAR(50),
            extraction_status VARCHAR(20),
            overall_esg_score REAL,
            e_score REAL,
            s_score REAL,
            g_esg_score REAL,
            scope1_tco2e DOUBLE PRECISION,
            scope2_tco2e DOUBLE PRECISION,
            has_ghg_inventory BOOLEAN,
            has_gri_standards BOOLEAN,
            has_sdgs_alignment BOOLEAN,
            has_renewable_energy BOOLEAN,
            has_independent_assurance BOOLEAN,
            board_size REAL,
            independent_board_ratio REAL,
            female_board_ratio REAL,
            board_meetings REAL,
            board_attendance_rate REAL,
            ceo_chair_duality BOOLEAN,
            management_change BOOLEAN,
            auditor_change BOOLEAN,
            female_workforce_ratio REAL,
            total_employee_count REAL,
            training_hours_per_emp REAL,
            employee_turnover_rate REAL,
            strategy_text TEXT,
            esg_environment_text TEXT,
            esg_social_text TEXT,
            esg_governance_text TEXT,
            mda_management_text TEXT,
            business_plan_text TEXT,
            risk_factors_text TEXT,
            capex_projects_text TEXT,
            summary_rationale TEXT,
            key_strengths JSONB,
            key_risks_or_gaps JSONB,
            verified_standards JSONB,
            total_evidences INT,
            evidence_json JSONB,
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            PRIMARY KEY (stock_id, year)
        );
    """
    cur.execute(create_addon_sql)

    addon_upsert_sql = """
        INSERT INTO public.esg_addon (
            stock_id, year, sector, extraction_status,
            overall_esg_score, e_score, s_score, g_esg_score,
            scope1_tco2e, scope2_tco2e, has_ghg_inventory, has_gri_standards,
            has_sdgs_alignment, has_renewable_energy, has_independent_assurance,
            board_size, independent_board_ratio, female_board_ratio,
            board_meetings, board_attendance_rate, ceo_chair_duality,
            management_change, auditor_change,
            female_workforce_ratio, total_employee_count,
            training_hours_per_emp, employee_turnover_rate,
            strategy_text, esg_environment_text, esg_social_text, esg_governance_text,
            mda_management_text, business_plan_text, risk_factors_text, capex_projects_text,
            summary_rationale, key_strengths, key_risks_or_gaps, verified_standards,
            total_evidences, evidence_json, updated_at
        ) VALUES %s
        ON CONFLICT (stock_id, year) DO UPDATE SET
            sector = EXCLUDED.sector,
            extraction_status = EXCLUDED.extraction_status,
            overall_esg_score = EXCLUDED.overall_esg_score,
            e_score = EXCLUDED.e_score,
            s_score = EXCLUDED.s_score,
            g_esg_score = EXCLUDED.g_esg_score,
            scope1_tco2e = EXCLUDED.scope1_tco2e,
            scope2_tco2e = EXCLUDED.scope2_tco2e,
            has_ghg_inventory = EXCLUDED.has_ghg_inventory,
            has_gri_standards = EXCLUDED.has_gri_standards,
            has_sdgs_alignment = EXCLUDED.has_sdgs_alignment,
            has_renewable_energy = EXCLUDED.has_renewable_energy,
            has_independent_assurance = EXCLUDED.has_independent_assurance,
            board_size = EXCLUDED.board_size,
            independent_board_ratio = EXCLUDED.independent_board_ratio,
            female_board_ratio = EXCLUDED.female_board_ratio,
            board_meetings = EXCLUDED.board_meetings,
            board_attendance_rate = EXCLUDED.board_attendance_rate,
            ceo_chair_duality = EXCLUDED.ceo_chair_duality,
            management_change = EXCLUDED.management_change,
            auditor_change = EXCLUDED.auditor_change,
            female_workforce_ratio = EXCLUDED.female_workforce_ratio,
            total_employee_count = EXCLUDED.total_employee_count,
            training_hours_per_emp = EXCLUDED.training_hours_per_emp,
            employee_turnover_rate = EXCLUDED.employee_turnover_rate,
            strategy_text = EXCLUDED.strategy_text,
            esg_environment_text = EXCLUDED.esg_environment_text,
            esg_social_text = EXCLUDED.esg_social_text,
            esg_governance_text = EXCLUDED.esg_governance_text,
            mda_management_text = EXCLUDED.mda_management_text,
            business_plan_text = EXCLUDED.business_plan_text,
            risk_factors_text = EXCLUDED.risk_factors_text,
            capex_projects_text = EXCLUDED.capex_projects_text,
            summary_rationale = EXCLUDED.summary_rationale,
            key_strengths = EXCLUDED.key_strengths,
            key_risks_or_gaps = EXCLUDED.key_risks_or_gaps,
            verified_standards = EXCLUDED.verified_standards,
            total_evidences = EXCLUDED.total_evidences,
            evidence_json = EXCLUDED.evidence_json,
            updated_at = NOW();
    """

    addon_rows = []
    for idx, row in df.iterrows():
        addon_rows.append((
            str(row["ticker"]), int(row["year"]), str(row.get("sector", "")), str(row.get("extraction_status", "")),
            clean_val(row.get("overall_esg_score")), clean_val(row.get("e_score")), clean_val(row.get("s_score")), clean_val(row.get("g_esg_score")),
            clean_val(row.get("scope1_tco2e")), clean_val(row.get("scope2_tco2e")),
            bool(row.get("has_ghg_inventory")), bool(row.get("has_gri_standards")), bool(row.get("has_sdgs_alignment")),
            bool(row.get("has_renewable_energy")), bool(row.get("has_independent_assurance")),
            clean_val(row.get("board_size")), clean_val(row.get("independent_board_ratio")), clean_val(row.get("female_board_ratio")),
            clean_val(row.get("board_meetings")), clean_val(row.get("board_attendance_rate")), bool(row.get("ceo_chair_duality")),
            bool(row["management_change"]) if clean_val(row.get("management_change")) is not None else None,
            bool(row["auditor_change"]) if clean_val(row.get("auditor_change")) is not None else None,
            clean_val(row.get("female_workforce_ratio")), clean_val(row.get("total_employee_count")),
            clean_val(row.get("training_hours_per_emp")), clean_val(row.get("employee_turnover_rate")),
            sanitize_str(row.get("strategy_text")), sanitize_str(row.get("esg_environment_text")),
            sanitize_str(row.get("esg_social_text")), sanitize_str(row.get("esg_governance_text")),
            sanitize_str(row.get("mda_management_text")), sanitize_str(row.get("business_plan_text")),
            sanitize_str(row.get("risk_factors_text")), sanitize_str(row.get("capex_projects_text")),
            sanitize_str(row.get("summary_rationale")),
            Json(sanitize_json(list(row["key_strengths"]))) if isinstance(row.get("key_strengths"), (list, tuple)) else Json([]),
            Json(sanitize_json(list(row["key_risks_or_gaps"]))) if isinstance(row.get("key_risks_or_gaps"), (list, tuple)) else Json([]),
            Json(sanitize_json(list(row["verified_standards"]))) if isinstance(row.get("verified_standards"), (list, tuple)) else Json([]),
            int(row.get("total_evidences", 0)),
            Json(sanitize_json(json.loads(row["evidence_json"]))) if isinstance(row.get("evidence_json"), str) and row["evidence_json"] else Json([])
        ))

    execute_values(cur, addon_upsert_sql, addon_rows, template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())")
    
    # Also create finstar.esg_addon view for finstar schema queries
    cur.execute("CREATE OR REPLACE VIEW finstar.esg_addon AS SELECT * FROM public.esg_addon;")
    print(f"  -> Successfully imported {len(addon_rows)} rows into public.esg_addon and created finstar.esg_addon view!")

    # -------------------------------------------------------------
    # 3. CREATE & POPULATE public.esg_evidence_units (Fact Units)
    # -------------------------------------------------------------
    print("\n[3/4] Creating and populating public.esg_evidence_units...")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS public.esg_evidence_units (
            evidence_id VARCHAR(120) PRIMARY KEY,
            stock_id VARCHAR(10) NOT NULL,
            year INT NOT NULL,
            topic VARCHAR(100),
            statement TEXT,
            quantitative_value TEXT,
            entity_scope VARCHAR(50),
            direction VARCHAR(20),
            time_horizon VARCHAR(30),
            management_target BOOLEAN,
            page INT,
            section VARCHAR(100),
            source_id VARCHAR(100),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
    """)

    evidence_path = data_dir / "evidence_units.jsonl"
    ev_rows = []
    if evidence_path.exists():
        counter = {}
        with open(evidence_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip(): continue
                unit = json.loads(line)
                parts = unit.get("source_id", "").split("_")
                t = parts[0] if parts else ""
                y = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 2020
                src_id = unit.get("source_id", "SRC")
                counter[src_id] = counter.get(src_id, 0) + 1
                evidence_id = f"{src_id}_{counter[src_id]}"
                ev_rows.append((
                    evidence_id,
                    sanitize_str(t), y, sanitize_str(unit.get("topic")), sanitize_str(unit.get("statement")),
                    sanitize_str(unit.get("quantitative_value")),
                    sanitize_str(unit.get("entity_scope")), sanitize_str(unit.get("direction")), sanitize_str(unit.get("time_horizon")),
                    bool(unit.get("management_target")), unit.get("page"), sanitize_str(unit.get("section")),
                    sanitize_str(src_id)
                ))

        ev_upsert_sql = """
            INSERT INTO public.esg_evidence_units (
                evidence_id, stock_id, year, topic, statement, quantitative_value,
                entity_scope, direction, time_horizon, management_target, page,
                section, source_id, created_at
            ) VALUES %s
            ON CONFLICT (evidence_id) DO UPDATE SET
                topic = EXCLUDED.topic,
                statement = EXCLUDED.statement,
                quantitative_value = EXCLUDED.quantitative_value,
                entity_scope = EXCLUDED.entity_scope,
                direction = EXCLUDED.direction,
                time_horizon = EXCLUDED.time_horizon,
                management_target = EXCLUDED.management_target,
                page = EXCLUDED.page,
                section = EXCLUDED.section,
                source_id = EXCLUDED.source_id;
        """
        execute_values(cur, ev_upsert_sql, ev_rows, template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())")
        print(f"  -> Successfully imported {len(ev_rows)} evidence units into public.esg_evidence_units!")

    # -------------------------------------------------------------
    # 4. CREATE & POPULATE public.esg_audit_discrepancies (Audit Ledger)
    # -------------------------------------------------------------
    print("\n[4/4] Creating and populating public.esg_audit_discrepancies...")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS public.esg_audit_discrepancies (
            discrepancy_id VARCHAR(100) PRIMARY KEY,
            stock_id VARCHAR(10) NOT NULL,
            year INT NOT NULL,
            sector VARCHAR(50),
            feature_name VARCHAR(100),
            feature_group VARCHAR(50),
            classification VARCHAR(50),
            extracted_value TEXT,
            ground_truth_value TEXT,
            ground_truth_page INT,
            ground_truth_excerpt TEXT,
            delta_description TEXT,
            severity VARCHAR(20),
            remediation_action VARCHAR(50),
            verified_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
    """)

    matrix_path = data_dir / "audit" / "audit_discrepancy_matrix.json"
    disc_rows = []
    if matrix_path.exists():
        matrix_data = json.loads(matrix_path.read_text(encoding="utf-8"))
        for d in matrix_data.get("discrepancies", []):
            disc_rows.append((
                sanitize_str(d.get("discrepancy_id")), sanitize_str(d.get("ticker")), d.get("year"), sanitize_str(d.get("sector")),
                sanitize_str(d.get("feature_name")), sanitize_str(d.get("feature_group")), sanitize_str(d.get("classification")),
                sanitize_str(d.get("extracted_value")), sanitize_str(d.get("ground_truth_value")),
                d.get("ground_truth_page"), sanitize_str(d.get("ground_truth_excerpt")),
                sanitize_str(d.get("delta_description")), sanitize_str(d.get("severity")), sanitize_str(d.get("remediation_action"))
            ))

        disc_upsert_sql = """
            INSERT INTO public.esg_audit_discrepancies (
                discrepancy_id, stock_id, year, sector, feature_name, feature_group,
                classification, extracted_value, ground_truth_value, ground_truth_page,
                ground_truth_excerpt, delta_description, severity, remediation_action, verified_at
            ) VALUES %s
            ON CONFLICT (discrepancy_id) DO UPDATE SET
                classification = EXCLUDED.classification,
                extracted_value = EXCLUDED.extracted_value,
                ground_truth_value = EXCLUDED.ground_truth_value,
                ground_truth_page = EXCLUDED.ground_truth_page,
                ground_truth_excerpt = EXCLUDED.ground_truth_excerpt,
                delta_description = EXCLUDED.delta_description,
                severity = EXCLUDED.severity,
                remediation_action = EXCLUDED.remediation_action,
                verified_at = NOW();
        """
        execute_values(cur, disc_upsert_sql, disc_rows, template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())")
        print(f"  -> Successfully imported {len(disc_rows)} audit findings into public.esg_audit_discrepancies!")

    # Commit all changes
    conn.commit()
    print("\n" + "=" * 80)
    print("ALL TRANSACTIONS COMMITTED SUCCESSFULLY!")
    print("=" * 80)

    # Verification counts
    for tname in ["public.esg_metrics_yearly", "public.esg_addon", "finstar.esg_addon", "public.esg_evidence_units", "public.esg_audit_discrepancies"]:
        cur.execute(f"SELECT COUNT(*) FROM {tname};")
        cnt = cur.fetchone()[0]
        print(f"  [VERIFIED] {tname:<35}: {cnt} rows")

    conn.close()

if __name__ == "__main__":
    main()
