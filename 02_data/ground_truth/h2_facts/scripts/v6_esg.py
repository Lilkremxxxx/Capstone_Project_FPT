"""Pillar 4 (Corporate Governance & ESG) builder for ground truth v6.

Point-in-time as-of join of the latest verified annual ESG report for each sample.
Generates:
  - Model feature columns prefixed with 'esg_'
  - esg_pillar_vi: Ground truth explanation pillar text (Vietnamese)
  - esg_prompt_vi: Model input prompt text (Vietnamese)
  - esg_facts_json: Provenance facts JSON
Output: data/work/esg_by_sample.parquet
"""
import os
import re
import numpy as np
import pandas as pd

from common import WORK, fmt_num, snap, to_json, work

RAW_METRIC_SPECS = [
    ("board_size", "board_size_status", "HĐQT {val} thành viên", "thành viên", 0, 1),
    ("independent_board_ratio", "independent_board_ratio_status", "tỷ lệ thành viên HĐQT độc lập {val}%", "%", 1, 100),
    ("female_board_ratio", "female_board_ratio_status", "tỷ lệ nữ trong HĐQT {val}%", "%", 1, 100),
    ("board_attendance_rate", "board_attendance_rate_status", "tỷ lệ tham dự họp HĐQT {val}%", "%", 1, 100),
    ("board_meetings", "board_meetings_status", "{val} cuộc họp HĐQT", "cuộc họp", 0, 1),
    ("total_employee_count", "total_employee_count_status", "{val} lao động", "lao động", 0, 1),
    ("female_workforce_ratio", "female_workforce_ratio_status", "tỷ lệ lao động nữ {val}%", "%", 1, 100),
]

PRACTICE_SPECS = [
    ("has_gri_standards", "state_has_gri_standards", "áp dụng chuẩn GRI"),
    ("has_sdgs_alignment", "state_has_sdgs_alignment", "gắn với mục tiêu SDGs"),
    ("has_ghg_inventory", "state_has_ghg_inventory", "có kiểm kê khí nhà kính"),
    ("has_renewable_energy", "state_has_renewable_energy", "có sử dụng năng lượng tái tạo"),
    ("has_independent_assurance", "state_has_independent_assurance", "có đảm bảo độc lập"),
]


def precompute_report_texts(reg_ver, raw, be, feat):
    """Precompute pillar text, prompt text, and facts JSON for every verified report."""
    raw_indexed = raw.set_index("report_id")
    feat_indexed = feat.set_index("report_id")
    be_grouped = be.groupby("report_id")

    report_meta = {}

    for _, r in reg_ver.iterrows():
        rep_id = r["report_id"]
        ticker = r["stock_id"]
        fy = int(r["fiscal_year"])
        eff_date_str = pd.to_datetime(r["effective_session"]).strftime("%d/%m/%Y")

        facts_text = []
        facts_json = []

        if rep_id in raw_indexed.index:
            r_raw = raw_indexed.loc[rep_id]
            for col, st_col, template, unit, decimals, scale in RAW_METRIC_SPECS:
                if r_raw[st_col] == "OBSERVED":
                    raw_val = r_raw[col]
                    scaled_val = raw_val * scale
                    fmt_str = fmt_num(scaled_val, decimals)
                    facts_text.append(template.format(val=fmt_str))
                    val_out = round(float(scaled_val), decimals) if decimals > 0 else int(round(scaled_val))
                    facts_json.append({
                        "subject_entity": ticker,
                        "metric": col,
                        "value": val_out,
                        "unit": unit,
                        "period": f"FY{fy}",
                        "source_span": f"esg:{rep_id}:{col}",
                    })

        practices_text = []
        pages = []
        if rep_id in be_grouped.groups and rep_id in feat_indexed.index:
            sub_be = be_grouped.get_group(rep_id).set_index("feature_name")
            sub_feat = feat_indexed.loc[rep_id]
            for fname, fcol, text_label in PRACTICE_SPECS:
                if fname in sub_be.index:
                    be_row = sub_be.loc[fname]
                    if be_row["state"] == "TRUE" and sub_feat[fcol] == 1:
                        practices_text.append(text_label)
                        pg = int(be_row["page"])
                        pages.append(pg)
                        facts_json.append({
                            "subject_entity": ticker,
                            "metric": fname,
                            "value": True,
                            "unit": "boolean",
                            "period": f"FY{fy}",
                            "source_span": f"esg:{rep_id}:p{pg}",
                        })

        lines = ["4. QUẢN TRỊ DOANH NGHIỆP & ESG:"]
        if facts_text:
            lines.append(f"- Báo cáo thường niên năm {fy} (hiệu lực từ phiên {eff_date_str}): {'; '.join(facts_text)}. [SRC: BCTN_{fy}]")
        if practices_text:
            sorted_pages = ", ".join(str(p) for p in sorted(set(pages)))
            lines.append(f"- Thông lệ công bố: {', '.join(practices_text)}. [SRC: BCTN_{fy}, Tr.{sorted_pages}]")
        if len(lines) == 1:
            lines.append(f"- Báo cáo thường niên năm {fy} (hiệu lực từ phiên {eff_date_str}): chưa có thông tin công bố chi tiết. [SRC: BCTN_{fy}]")

        pillar_vi = "\n".join(lines)

        head = f"ESG (BCTN {fy}, hiệu lực từ phiên {eff_date_str})"
        if facts_text and practices_text:
            prompt_vi = f"{head}: {'; '.join(facts_text)}; {', '.join(practices_text)}."
        elif facts_text:
            prompt_vi = f"{head}: {'; '.join(facts_text)}."
        elif practices_text:
            prompt_vi = f"{head}: {', '.join(practices_text)}."
        else:
            prompt_vi = f"{head}: chưa có thông tin công bố chi tiết."

        report_meta[rep_id] = {
            "esg_pillar_vi": pillar_vi,
            "esg_prompt_vi": prompt_vi,
            "esg_facts_json": to_json(facts_json),
        }

    return report_meta


def build_esg_dataset():
    sk = work("skeleton")
    reg = snap("esg_report_registry_v32")
    feat = snap("esg_features_report_level_v32")
    raw = snap("esg_canonical_raw_v32")
    be = snap("esg_boolean_evidence_v32")
    strict = snap("esg_daily_asof_strict_v32")

    feature_cols = [c for c in feat.columns if any(c.startswith(p) for p in ["state_", "mask_", "norm_", "log_", "delta_"])]

    # Verified reports only
    rf = reg.merge(feat, on=["report_id", "stock_id", "fiscal_year"], how="inner")
    rf_ver = rf[rf["publication_verified"] == True].copy()
    rf_ver["eff_dt"] = pd.to_datetime(rf_ver["effective_session"])
    rf_ver = rf_ver.sort_values(["eff_dt", "report_id"])

    # Precompute texts for all verified reports
    report_meta = precompute_report_texts(rf_ver, raw, be, feat)

    # Skeleton ordering preserved
    sk_work = sk[["sample_id", "ticker", "date"]].copy()
    sk_work["date_dt"] = pd.to_datetime(sk_work["date"])
    sk_work["orig_order"] = np.arange(len(sk_work))
    sk_sorted = sk_work.sort_values("date_dt")

    keep_cols = ["stock_id", "eff_dt", "report_id", "fiscal_year", "effective_session"] + feature_cols
    merged = pd.merge_asof(
        sk_sorted,
        rf_ver[keep_cols],
        left_by="ticker",
        right_by="stock_id",
        left_on="date_dt",
        right_on="eff_dt",
        direction="backward",
        allow_exact_matches=True,
    )
    merged = merged.sort_values("orig_order").reset_index(drop=True)

    # Compute availability & age
    merged["report_available"] = merged["report_id"].notna().astype(np.int64)
    has_rep = merged["report_available"] == 1
    no_rep = ~has_rep

    merged["report_age_days"] = np.nan
    merged.loc[has_rep, "report_age_days"] = (merged.loc[has_rep, "date_dt"] - merged.loc[has_rep, "eff_dt"]).dt.days.astype(np.float64)

    merged["report_age_years"] = np.nan
    merged.loc[has_rep, "report_age_years"] = merged.loc[has_rep, "report_age_days"] / 365.25

    # Fill NA features for unobserved samples matching strict
    mask_cols = [c for c in feature_cols if c.startswith("mask_")]
    state_cols = [c for c in feature_cols if c.startswith("state_")]

    for c in mask_cols:
        merged.loc[no_rep, c] = 1
        merged[c] = merged[c].astype(np.int64)
    for c in state_cols:
        merged.loc[no_rep, c] = -1
        merged[c] = merged[c].astype(np.int64)

    # Validate against strict daily table on overlap
    merged["date_str"] = merged["date_dt"].dt.strftime("%Y-%m-%d")
    strict_work = strict.copy()
    strict_work["date_str"] = pd.to_datetime(strict_work["prediction_date"]).dt.strftime("%Y-%m-%d")

    cmp = merged.merge(strict_work, left_on=["ticker", "date_str"], right_on=["stock_id", "date_str"], suffixes=("_m", "_s"))
    assert len(cmp) >= 75296, f"Expected >= 75296 overlap rows (h2_facts: live rows add overlap), got {len(cmp)}"

    assert ((cmp["report_id_m"] == cmp["report_id_s"]) | (cmp["report_id_m"].isna() & cmp["report_id_s"].isna())).all()
    assert ((cmp["fiscal_year_m"] == cmp["fiscal_year_s"]) | (cmp["fiscal_year_m"].isna() & cmp["fiscal_year_s"].isna())).all()
    assert ((cmp["effective_session_m"] == cmp["effective_session_s"]) | (cmp["effective_session_m"].isna() & cmp["effective_session_s"].isna())).all()

    check_cols = ["report_available", "report_age_days", "report_age_years"] + feature_cols
    for c in check_cols:
        m_val = cmp[f"{c}_m"]
        s_val = cmp[f"{c}_s"] if f"{c}_s" in cmp.columns else cmp[c]
        if np.issubdtype(m_val.dtype, np.floating):
            diff = np.abs(m_val - s_val)
            assert (m_val.isna() == s_val.isna()).all(), f"NaN mismatch in {c}"
            max_diff = diff.dropna().max() if len(diff.dropna()) > 0 else 0.0
            assert max_diff < 1e-9, f"Max diff >= 1e-9 in {c}: {max_diff}"
        else:
            assert (m_val == s_val).all(), f"Int mismatch in {c}"

    # Map precomputed texts
    na_pillar = "4. QUẢN TRỊ DOANH NGHIỆP & ESG:\n- Chưa có báo cáo thường niên được xác minh ngày công bố tại thời điểm dự báo."
    na_prompt = "ESG: chưa có báo cáo thường niên đã xác minh."
    na_facts_json = "[]"

    pillars = []
    prompts = []
    facts_jsons = []

    for rep_id in merged["report_id"]:
        if pd.isna(rep_id) or rep_id not in report_meta:
            pillars.append(na_pillar)
            prompts.append(na_prompt)
            facts_jsons.append(na_facts_json)
        else:
            meta = report_meta[rep_id]
            pillars.append(meta["esg_pillar_vi"])
            prompts.append(meta["esg_prompt_vi"])
            facts_jsons.append(meta["esg_facts_json"])

    merged["esg_pillar_vi"] = pillars
    merged["esg_prompt_vi"] = prompts
    merged["esg_facts_json"] = facts_jsons

    # Build final output dataframe
    out = pd.DataFrame()
    out["sample_id"] = merged["sample_id"]
    out["esg_report_id"] = merged["report_id"]
    out["esg_fiscal_year"] = merged["fiscal_year"]
    out["esg_effective_session"] = merged["effective_session"]
    out["esg_report_available"] = merged["report_available"]
    out["esg_report_age_days"] = merged["report_age_days"]
    out["esg_report_age_years"] = merged["report_age_years"]

    for c in feature_cols:
        out[f"esg_{c}"] = merged[c]

    out["esg_facts_json"] = merged["esg_facts_json"]
    out["esg_pillar_vi"] = merged["esg_pillar_vi"]
    out["esg_prompt_vi"] = merged["esg_prompt_vi"]

    assert len(out) == len(sk), f"Output count mismatch: {len(out)} vs {len(sk)}"
    assert out["sample_id"].is_unique

    os.makedirs(WORK, exist_ok=True)
    out_path = os.path.join(WORK, "esg_by_sample.parquet")
    out.to_parquet(out_path, index=False)
    print(f"Saved {len(out)} rows to {out_path}")
    print(f"Available reports: {out['esg_report_available'].sum()} / {len(out)}")


def main():
    build_esg_dataset()


if __name__ == "__main__":
    main()
