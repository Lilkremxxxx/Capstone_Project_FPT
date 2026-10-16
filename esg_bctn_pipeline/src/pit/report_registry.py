from dataclasses import dataclass
from datetime import datetime, date, timezone, timedelta
from typing import Optional, List, Dict, Any
import bisect
import psycopg2

tz_vn = timezone(timedelta(hours=7))

@dataclass
class ReportRecord:
    report_id: str
    stock_id: str
    fiscal_year: int
    report_type: str = "ANNUAL_REPORT"
    source_url: Optional[str] = None
    pdf_sha256: Optional[str] = None
    published_at: Optional[datetime] = None
    publication_precision: str = "DAY"
    publication_verified: bool = False
    publication_evidence: Optional[str] = None
    effective_session: Optional[date] = None
    report_version: str = "v1.0"
    extraction_version: str = "v3.0"
    created_at: Optional[datetime] = None
    publication_status: str = "UNVERIFIED"  # VERIFIED | ESTIMATED_LEGAL_DEADLINE | UNVERIFIED


class ESGReportRegistry:
    def __init__(self, conn=None):
        self.conn = conn
        self.records: List[ReportRecord] = []
        self.stock_index: Dict[str, List[ReportRecord]] = {}
        self.trading_calendar: List[date] = []

    def load_trading_calendar_from_db(self, conn=None) -> List[date]:
        c = conn or self.conn
        if not c:
            raise ValueError("Database connection required to load trading calendar.")
        cur = c.cursor()
        cur.execute("SELECT DISTINCT date FROM finstar.ohlcv_daily ORDER BY date;")
        days = [r[0] for r in cur.fetchall()]
        cur.close()
        self.trading_calendar = days
        return self.trading_calendar

    def set_trading_calendar(self, calendar: List[date]):
        self.trading_calendar = sorted(calendar)

    def resolve_effective_session(self, pub_date: date) -> Optional[date]:
        if not self.trading_calendar:
            return None
        # Strict inequality: report available only in session strictly AFTER publication date
        idx = bisect.bisect_right(self.trading_calendar, pub_date)
        if idx < len(self.trading_calendar):
            return self.trading_calendar[idx]
        return None

    def load_from_db(self, conn=None):
        c = conn or self.conn
        if not c:
            raise ValueError("Database connection required to load registry.")
        cur = c.cursor()
        cur.execute("""
            SELECT report_id, stock_id, fiscal_year, report_type, source_url,
                   pdf_sha256, published_at, publication_precision, publication_verified,
                   publication_evidence, effective_session, report_version,
                   extraction_version, created_at
            FROM finstar.esg_report_registry
            ORDER BY stock_id, effective_session ASC NULLS LAST;
        """)
        rows = cur.fetchall()
        cur.close()

        self.records = []
        self.stock_index = {}
        for r in rows:
            rec = ReportRecord(
                report_id=r[0],
                stock_id=r[1],
                fiscal_year=r[2],
                report_type=r[3],
                source_url=r[4],
                pdf_sha256=r[5],
                published_at=r[6],
                publication_precision=r[7],
                publication_verified=bool(r[8]),
                publication_evidence=r[9],
                effective_session=r[10],
                report_version=r[11],
                extraction_version=r[12],
                created_at=r[13]
            )
            self.records.append(rec)
            self.stock_index.setdefault(rec.stock_id, []).append(rec)
        return self.records

    def load_from_parquet(self, path, allow_estimated: bool = False) -> List[ReportRecord]:
        """Canonical PIT source since FE-0 (data/esg_v3_1/report_registry.parquet).
        Strict by default: only VERIFIED reports get an effective_session. With allow_estimated=True,
        ESTIMATED_LEGAL_DEADLINE reports use effective_session_estimated."""
        import pandas as pd
        df = pd.read_parquet(path)

        def _d(v):
            return None if v is None or pd.isna(v) else pd.Timestamp(v).date()

        self.records = []
        self.stock_index = {}
        for r in df.to_dict(orient="records"):
            status = r["publication_status"]
            eff = _d(r["effective_session"])
            if not bool(r["publication_verified"]):
                # unverified reports never carry a strict session; the estimate is opt-in
                eff = _d(r.get("effective_session_estimated")) if allow_estimated else None
                status = "ESTIMATED_LEGAL_DEADLINE" if eff else "UNVERIFIED"
            self.add_record(ReportRecord(
                report_id=r["report_id"],
                stock_id=r["stock_id"],
                fiscal_year=int(r["fiscal_year"]),
                source_url=r.get("source_url"),
                pdf_sha256=r.get("pdf_sha256"),
                published_at=None if pd.isna(r["published_at"]) else r["published_at"],
                publication_precision=r.get("publication_precision") or "UNKNOWN",
                publication_verified=bool(r["publication_verified"]),
                publication_evidence=r.get("publication_evidence"),
                effective_session=eff,
                report_version=r.get("report_version") or "v1.0",
                publication_status=status,
            ))
        return self.records

    def add_record(self, record: ReportRecord):
        self.records.append(record)
        self.stock_index.setdefault(record.stock_id, []).append(record)
        # Keep stock records sorted by effective_session
        self.stock_index[record.stock_id].sort(
            key=lambda x: (x.effective_session or date.max, x.report_version)
        )

    def get_reports_for_stock(self, stock_id: str) -> List[ReportRecord]:
        return self.stock_index.get(stock_id, [])
