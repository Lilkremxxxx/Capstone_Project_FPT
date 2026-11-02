from datetime import date
from typing import Optional, List, Dict, Any
import pandas as pd
from .report_registry import ESGReportRegistry, ReportRecord

class PITAsOfJoinEngine:
    def __init__(self, registry: ESGReportRegistry):
        self.registry = registry

    def get_latest_available_report(self, stock_id: str, prediction_date: date) -> Optional[ReportRecord]:
        reports = self.registry.get_reports_for_stock(stock_id)
        if not reports:
            return None

        # Filter strictly: verified (or ESTIMATED, which only carries a session when loaded with allow_estimated),
        # effective_session is not None, effective_session <= prediction_date
        valid_candidates = [
            r for r in reports
            if (r.publication_verified or r.publication_status == "ESTIMATED_LEGAL_DEADLINE")
            and r.effective_session is not None
            and r.effective_session <= prediction_date
        ]

        if not valid_candidates:
            return None

        # Sort by effective_session DESC, then fiscal_year DESC, then report_version DESC
        valid_candidates.sort(
            key=lambda x: (x.effective_session, x.fiscal_year, x.report_version),
            reverse=True
        )
        return valid_candidates[0]

    def join_sample_esg(
        self,
        stock_id: str,
        prediction_date: date,
        esg_features_dict: Dict[tuple, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Looks up the latest verified ESG report as of prediction_date and retrieves features.
        Returns a dictionary with features plus PIT metadata (report_available, report_age_days, etc.).
        """
        report = self.get_latest_available_report(stock_id, prediction_date)
        if report is None:
            return {
                "stock_id": stock_id,
                "prediction_date": prediction_date,
                "report_id": None,
                "fiscal_year": None,
                "report_version": None,
                "effective_session": None,
                "report_available": False,
                "report_age_days": None,
                "esg_features": None
            }

        age_days = (prediction_date - report.effective_session).days
        feat_key = (stock_id, report.fiscal_year)
        feats = esg_features_dict.get(feat_key, {})

        return {
            "stock_id": stock_id,
            "prediction_date": prediction_date,
            "report_id": report.report_id,
            "fiscal_year": report.fiscal_year,
            "report_version": report.report_version,
            "effective_session": report.effective_session,
            "report_available": True,
            "report_age_days": max(0, age_days),
            "esg_features": feats
        }

    def join_dataframe(
        self,
        samples_df: pd.DataFrame,
        esg_df: pd.DataFrame,
        stock_col: str = "stock_id",
        date_col: str = "date"
    ) -> pd.DataFrame:
        """
        Vectorized/iterative safe As-of join between prediction daily samples and ESG dataframe.
        """
        samples = samples_df.copy()
        if date_col in samples.columns and not isinstance(samples[date_col].iloc[0], (date, pd.Timestamp)):
            samples[date_col] = pd.to_datetime(samples[date_col]).dt.date

        # Build feature dictionary by (stock_id, year)
        # Handle ticker / stock_id column naming
        ticker_col = "stock_id" if "stock_id" in esg_df.columns else "ticker"
        year_col = "fiscal_year" if "fiscal_year" in esg_df.columns else "year"
        
        feature_cols = [c for c in esg_df.columns if c not in [ticker_col, year_col]]
        esg_map = {}
        for _, row in esg_df.iterrows():
            k = (row[ticker_col], int(row[year_col]))
            esg_map[k] = row[feature_cols].to_dict()

        results = []
        for _, row in samples.iterrows():
            stk = row[stock_col]
            pred_dt = row[date_col]
            if isinstance(pred_dt, pd.Timestamp):
                pred_dt = pred_dt.date()
            pit_res = self.join_sample_esg(stk, pred_dt, esg_map)
            
            res_row = dict(row)
            res_row["report_id"] = pit_res["report_id"]
            res_row["esg_fiscal_year"] = pit_res["fiscal_year"]
            res_row["report_available"] = pit_res["report_available"]
            res_row["report_age_days"] = pit_res["report_age_days"]
            res_row["effective_session"] = pit_res["effective_session"]

            feats = pit_res["esg_features"] or {}
            for col in feature_cols:
                res_row[f"esg_{col}"] = feats.get(col, None)
            results.append(res_row)

        return pd.DataFrame(results)
