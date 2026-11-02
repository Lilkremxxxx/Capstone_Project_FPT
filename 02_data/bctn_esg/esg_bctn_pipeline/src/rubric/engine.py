from dataclasses import dataclass
from typing import Dict, List, Any, Optional, Tuple
from .definitions import RUBRIC_INDICATORS, IndicatorDefinition
from .applicability import SectorApplicabilityMatrix

@dataclass
class IndicatorScoreRecord:
    indicator_id: str
    pillar: str
    score: Optional[int]              # 0, 1, 2, 3, or None if unknown
    evidence_status: str              # reported, not_disclosed, unknown, not_applicable
    statement_type: str
    score_reason: str
    evidence_ids: List[str]

@dataclass
class ScoreResult:
    stock_id: str
    fiscal_year: int
    report_id: str
    rubric_version: str
    e_disclosure_score: Optional[float]
    s_disclosure_score: Optional[float]
    g_disclosure_score: Optional[float]
    composite_disclosure_score: Optional[float]
    e_coverage_ratio: float
    s_coverage_ratio: float
    g_coverage_ratio: float
    total_coverage_ratio: float
    indicator_scores: Dict[str, Dict[str, Any]]
    scoring_engine_version: str = "v3.0"


class ESGDisclosureScoringEngine:
    """
    Deterministic scoring engine implementing FinSTAR ESG Disclosure Rubric v1.
    Strictly eliminates floor scores, Big 4 ceilings, and arbitrary heuristics.
    """

    VERSION = "v3.0"
    RUBRIC_VERSION = "rubric_v1.0"
    COVERAGE_THRESHOLD = 0.80  # 80% coverage rule for publication readiness

    def __init__(self):
        self.indicators = RUBRIC_INDICATORS
        self.applicability = SectorApplicabilityMatrix()

    def evaluate_indicator(
        self,
        indicator_id: str,
        evidences: List[Dict[str, Any]],
        is_applicable: bool
    ) -> IndicatorScoreRecord:
        defn = self.indicators[indicator_id]
        pillar = defn.pillar

        if not is_applicable:
            return IndicatorScoreRecord(
                indicator_id=indicator_id,
                pillar=pillar,
                score=None,
                evidence_status="not_applicable",
                statement_type="none",
                score_reason="Chỉ số không áp dụng cho nhóm ngành theo ma trận trọng yếu.",
                evidence_ids=[]
            )

        if not evidences:
            return IndicatorScoreRecord(
                indicator_id=indicator_id,
                pillar=pillar,
                score=0,
                evidence_status="not_disclosed",
                statement_type="none",
                score_reason="Không tìm thấy thông tin công bố sau khi rà soát toàn bộ tài liệu.",
                evidence_ids=[]
            )

        # Collect evidence properties
        ev_ids = [str(e.get("evidence_id")) for e in evidences]
        has_explicit_negation = any(e.get("evidence_status") == "explicitly_not_implemented" for e in evidences)
        has_numeric = any(e.get("value") is not None for e in evidences)
        stmt_types = [e.get("statement_type", "unknown") for e in evidences]

        # Case 1: Explicitly disclosed as not implemented (transparent negative disclosure)
        if has_explicit_negation and not has_numeric:
            return IndicatorScoreRecord(
                indicator_id=indicator_id,
                pillar=pillar,
                score=1,
                evidence_status="reported",
                statement_type="actual",
                score_reason="Công bố giải trình minh bạch về việc chưa triển khai chỉ tiêu.",
                evidence_ids=ev_ids
            )

        # Case 2: Deep disclosure with quantitative data and multi-year / verifiable standard context
        if has_numeric and ("historical" in stmt_types or len(evidences) >= 2 or any(len(str(e.get("exact_quote", ""))) > 150 for e in evidences)):
            return IndicatorScoreRecord(
                indicator_id=indicator_id,
                pillar=pillar,
                score=3,
                evidence_status="reported",
                statement_type="actual",
                score_reason="Công bố chuyên sâu: có số liệu định lượng chi tiết kèm ngữ cảnh so sánh hoặc phân tích.",
                evidence_ids=ev_ids
            )

        # Case 3: Specific quantitative disclosure for current year
        if has_numeric:
            return IndicatorScoreRecord(
                indicator_id=indicator_id,
                pillar=pillar,
                score=2,
                evidence_status="reported",
                statement_type="actual",
                score_reason="Công bố cụ thể có số liệu định lượng cho năm tài chính.",
                evidence_ids=ev_ids
            )

        # Case 4: Target with concrete commitments
        if "target" in stmt_types or "planned" in stmt_types:
            return IndicatorScoreRecord(
                indicator_id=indicator_id,
                pillar=pillar,
                score=2 if any(any(c.isdigit() for c in str(e.get("exact_quote", ""))) for e in evidences) else 1,
                evidence_status="reported",
                statement_type="target",
                score_reason="Công bố mục tiêu định hướng phát triển bền vững.",
                evidence_ids=ev_ids
            )

        # Case 5: Basic qualitative policy disclosure
        return IndicatorScoreRecord(
            indicator_id=indicator_id,
            pillar=pillar,
            score=1,
            evidence_status="reported",
            statement_type="policy" if "policy" in stmt_types else "actual",
            score_reason="Công bố cơ bản hoặc chính sách định tính chung.",
            evidence_ids=ev_ids
        )

    def compute_report_score(
        self,
        stock_id: str,
        fiscal_year: int,
        report_id: str,
        sector: str,
        evidence_list: List[Dict[str, Any]]
    ) -> ScoreResult:
        # Group evidence by indicator_id
        ev_by_ind: Dict[str, List[Dict[str, Any]]] = {}
        for ev in evidence_list:
            ind = ev.get("indicator_id")
            if ind:
                ev_by_ind.setdefault(ind, []).append(ev)

        applicable_inds = self.applicability.get_applicable_indicators(sector, fiscal_year)

        ind_records: Dict[str, IndicatorScoreRecord] = {}
        for ind_id in self.indicators.keys():
            is_app = ind_id in applicable_inds
            evs = ev_by_ind.get(ind_id, [])
            rec = self.evaluate_indicator(ind_id, evs, is_applicable=is_app)
            ind_records[ind_id] = rec

        # Compute Pillar scores and coverage ratios
        pillar_indicators = {"E": [], "S": [], "G": []}
        for ind_id, rec in ind_records.items():
            pillar_indicators[rec.pillar].append(rec)

        pillar_scores: Dict[str, Optional[float]] = {}
        pillar_coverage: Dict[str, float] = {}

        for p in ["E", "S", "G"]:
            app_recs = [r for r in pillar_indicators[p] if r.evidence_status != "not_applicable"]
            if not app_recs:
                pillar_scores[p] = None
                pillar_coverage[p] = 1.0
                continue

            valid_recs = [r for r in app_recs if r.score is not None]
            cov = len(valid_recs) / len(app_recs)
            pillar_coverage[p] = round(cov, 4)

            # 80% coverage quality threshold rule
            if cov < self.COVERAGE_THRESHOLD:
                pillar_scores[p] = None
            else:
                total_pts = sum(r.score for r in valid_recs)
                max_pts = 3 * len(valid_recs)
                p_score = round(100.0 * total_pts / max_pts, 2) if max_pts > 0 else 0.0
                pillar_scores[p] = p_score

        # Total coverage
        all_app = [r for r in ind_records.values() if r.evidence_status != "not_applicable"]
        all_valid = [r for r in all_app if r.score is not None]
        total_cov = round(len(all_valid) / len(all_app), 4) if all_app else 1.0

        # Composite Disclosure Score = (E + S + G) / 3 if all 3 pillars meet coverage
        if all(pillar_scores[p] is not None for p in ["E", "S", "G"]):
            composite = round((pillar_scores["E"] + pillar_scores["S"] + pillar_scores["G"]) / 3.0, 2)
        else:
            composite = None

        ind_scores_export = {
            ind_id: {
                "score": r.score,
                "pillar": r.pillar,
                "evidence_status": r.evidence_status,
                "statement_type": r.statement_type,
                "reason": r.score_reason,
                "evidence_ids": r.evidence_ids
            }
            for ind_id, r in ind_records.items()
        }

        return ScoreResult(
            stock_id=stock_id,
            fiscal_year=fiscal_year,
            report_id=report_id,
            rubric_version=self.RUBRIC_VERSION,
            e_disclosure_score=pillar_scores["E"],
            s_disclosure_score=pillar_scores["S"],
            g_disclosure_score=pillar_scores["G"],
            composite_disclosure_score=composite,
            e_coverage_ratio=pillar_coverage["E"],
            s_coverage_ratio=pillar_coverage["S"],
            g_coverage_ratio=pillar_coverage["G"],
            total_coverage_ratio=total_cov,
            indicator_scores=ind_scores_export,
            scoring_engine_version=self.VERSION
        )
