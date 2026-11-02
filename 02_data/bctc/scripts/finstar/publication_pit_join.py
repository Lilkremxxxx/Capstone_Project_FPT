"""Join verified BCTC versions; preserve the frozen news snapshot and exclude unverified ESG."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "BCTC_Crawler/scripts"))
from enrich_publication_dataset import backup_file, load_publication_inputs
from point_in_time import ALL_PIT_STATUSES, VERIFIED_STATUSES, revalidate_archived_versions, pit_join, prediction_times

BCTC_MAP = {
    "year": "year_x", "quarter": "quarter", "period_end_date": "report_date",
    "revenue_ty_vnd": "revenue", "npat_ty_vnd": "net_profit",
    "total_assets_ty_vnd": "total_assets", "liabilities_ty_vnd": "total_liabilities",
    "equity_ty_vnd": "equity", "cfo_ty_vnd": "operating_cash_flow",
    "roa_q_pct": "roa", "roe_q_pct": "roe", "mda_text": "mda_text",
    "filing_id": "bctc_filing_id", "version_id": "bctc_version_id",
    "published_at": "bctc_published_at", "available_at": "bctc_available_at",
    "published_precision": "bctc_published_precision", "publication_status": "bctc_publication_status",
    "pdf_sha256": "bctc_pdf_sha256", "payload_sha256": "bctc_payload_sha256",
}
MISSING_FINANCIAL = ["gross_profit", "operating_profit", "eps", "pe", "pb"]
ESG_COLUMNS = ["year_y", "e_score", "s_score", "g_score", "total_esg_score",
               "co2_emissions_scope12", "renewable_energy_pct", "female_workforce_pct",
               "board_independence_pct", "is_big4_audited", "vnsi_inclusion", "csi100_inclusion"]
NEWS_COLUMNS = ["news_7d_summary_text", "news_7d_catalysts", "news_7d_count", "news_max_deal_value",
                "news_max_shares_volume", "news_yoy_growth_pct", "news_dividend_pct"]


def build_features(skeleton, financials, allowed_statuses=VERIFIED_STATUSES):
    observations = skeleton.copy()
    observations["date"] = pd.to_datetime(observations.date)
    observations["prediction_at"] = prediction_times(observations.date)
    joined = pit_join(observations, financials, allowed_statuses)
    result = joined[list(skeleton.columns) + ["prediction_at"]].copy()
    for source, dest in BCTC_MAP.items():
        result[dest] = joined[source]
    result["quarter"] = result.quarter.astype("string").str.replace("Q", "", regex=False).astype(float)
    result["bctc_disclosure_date"] = pd.to_datetime(result.bctc_available_at, utc=True).dt.tz_convert(
        "Asia/Ho_Chi_Minh").dt.tz_localize(None).dt.normalize()
    for col in MISSING_FINANCIAL + ESG_COLUMNS:
        result[col] = np.nan
    result["esg_disclosure_date"] = pd.NaT
    result["esg_published_at"] = pd.Series(pd.NaT, index=result.index, dtype="datetime64[ns, UTC]")
    result["esg_available_at"] = pd.Series(pd.NaT, index=result.index, dtype="datetime64[ns, UTC]")
    result["esg_publication_status"] = "UNVERIFIED"
    result["esg_version_id"] = None
    return result


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-provider", action="store_true",
                        help="also join PROVIDER_CONSENSUS BCTC versions (default: verified only)")
    allowed = ALL_PIT_STATUSES if parser.parse_args(argv).include_provider else VERIFIED_STATUSES
    data = ROOT / "BCTC_Crawler/BCTC_Done/finstar"
    output = data / "02_multimodal_features.parquet"
    audit = ROOT / "BCTC_Crawler/BCTC_Process/08_Point_in_Time_Audit_2026_10_14"
    if not output.exists():
        raise FileNotFoundError("The frozen news feature snapshot is required; recover it before rebuilding.")
    frozen_news = pd.read_parquet(output, columns=["sample_id"] + NEWS_COLUMNS)
    if frozen_news.sample_id.duplicated().any():
        raise ValueError("News snapshot has duplicate observation IDs.")
    skeleton = pd.read_parquet(data / "01_labels_skeleton.parquet")
    financials = pd.read_parquet(ROOT / "BCTC_Crawler/BCTC_Done/bctc_multimodal_versions.parquet")
    manifest, sessions = load_publication_inputs(ROOT / "BCTC_Crawler")
    financials = revalidate_archived_versions(financials, manifest, sessions, allowed)
    result = build_features(skeleton, financials, allowed)
    result = result.merge(frozen_news, on="sample_id", how="left", validate="one_to_one")
    if result.news_7d_count.isna().any():
        raise ValueError("News snapshot does not cover every skeleton observation.")
    has_bctc = result.bctc_version_id.notna()
    assert (result.loc[has_bctc, "bctc_available_at"] <= result.loc[has_bctc, "prediction_at"]).all()
    assert result.loc[has_bctc, "bctc_publication_status"].isin(allowed).all()
    assert result.total_esg_score.isna().all()
    backup_file(output, audit / "backups")
    result.to_parquet(output, index=False)
    stats = {"rows": len(result), "eligible_report_versions": int(financials.pit_eligible.sum()),
             "allowed_bctc_statuses": sorted(allowed),
             "observations_with_bctc": int(has_bctc.sum()), "bctc_coverage_pct": round(has_bctc.mean()*100, 2),
             "observations_by_bctc_status": result.loc[has_bctc, "bctc_publication_status"].value_counts().to_dict(),
             "observations_with_verified_esg": 0, "future_bctc_availability_violations": 0,
             "esg_policy": "Unverified annual snapshots excluded; measurement year is not publication year.",
             "news_policy": "Preserved frozen news snapshot; not newly certified by this BCTC/ESG repair."}
    (ROOT / "BCTC_Crawler/BCTC_Process/11_Feature_Engineering_FinSTAR/reports/phase2_publication_pit_summary.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    report = ROOT / "BCTC_Crawler/BCTC_Process/11_Feature_Engineering_FinSTAR/reports/phase2_multimodal_join_report.md"
    backup_file(report, audit / "backups")
    report.write_text(
        "# Kiểm tra ghép BCTC và ESG theo ngày công bố\n\n"
        + "BCTC chỉ dùng phiên bản có bằng chứng công bố và hash khớp snapshot. Ngày-only dùng phiên kế tiếp trong lịch giá thật.\n"
        + "Tầng PROVIDER_CONSENSUS (ngày Vietcap/CafeF bảo thủ) chỉ được ghép khi chạy với --include-provider; "
        + "cột bctc_publication_status tách hai tầng.\n\n"
        + json.dumps(stats, ensure_ascii=False, indent=2)
        + "\n\nChưa đủ ngày công bố cho toàn bộ báo cáo. Không chứng nhận toàn bộ pipeline hoặc news là không leakage.\n",
        encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
