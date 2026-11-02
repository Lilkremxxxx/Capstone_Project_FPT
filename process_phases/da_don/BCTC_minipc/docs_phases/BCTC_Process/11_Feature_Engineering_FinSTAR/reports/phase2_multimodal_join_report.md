# Kiểm tra ghép BCTC và ESG theo ngày công bố

BCTC chỉ dùng phiên bản có bằng chứng công bố và hash khớp snapshot. Ngày-only dùng phiên kế tiếp trong lịch giá thật.
Tầng PROVIDER_CONSENSUS (ngày Vietcap/CafeF bảo thủ) chỉ được ghép khi chạy với --include-provider; cột bctc_publication_status tách hai tầng.

{
  "rows": 79676,
  "eligible_report_versions": 1121,
  "allowed_bctc_statuses": [
    "PROVIDER_CONSENSUS",
    "VERIFIED_OFFICIAL_PDF",
    "VERIFIED_PDF_DISCLOSURE"
  ],
  "observations_with_bctc": 75448,
  "bctc_coverage_pct": 94.69,
  "observations_by_bctc_status": {
    "PROVIDER_CONSENSUS": 71662,
    "VERIFIED_PDF_DISCLOSURE": 2435,
    "VERIFIED_OFFICIAL_PDF": 1351
  },
  "observations_with_verified_esg": 0,
  "future_bctc_availability_violations": 0,
  "esg_policy": "Unverified annual snapshots excluded; measurement year is not publication year.",
  "news_policy": "Preserved frozen news snapshot; not newly certified by this BCTC/ESG repair."
}

Chưa đủ ngày công bố cho toàn bộ báo cáo. Không chứng nhận toàn bộ pipeline hoặc news là không leakage.
