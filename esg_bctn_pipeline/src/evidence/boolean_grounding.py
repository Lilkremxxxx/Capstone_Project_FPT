"""
v3.2 Boolean evidence grounding (replaces legacy keyword flags from finstar_extractor).

State per report and feature:
    TRUE    grounded positive sentence (page + quote retained)
    FALSE   explicit negative sentence ("chưa áp dụng GRI", ...) and no positive
    UNKNOWN nothing found, positive+negative conflict, or no page text available

Text sources (no OCR is run): existing Qwen page transcripts data/<T>/<Y>/qwen_pages/page_NNN.md,
falling back to the PDF text layer (pymupdf) when no transcript exists. Detection is rule-based.
(src/audit/pdf_grounding.PDFGroundingEngine reopens the PDF per page, too slow for whole reports.)
"""
import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[2]
GROUNDING_VERSION = "bool_grounding_v1"
FEATURES = ["has_ghg_inventory", "has_gri_standards", "has_sdgs_alignment", "has_renewable_energy",
            "has_independent_assurance"]

# Sentences describing plans/targets are not evidence that something exists.
PLANNED = re.compile(r"dự kiến|kế hoạch|\bsẽ\b|định hướng|hướng tới|phấn đấu|mục tiêu đến năm|nghiên cứu|chuẩn bị|đang xây dựng"
                     r"|(vào|đến) năm 20[3-9]\d", re.I)
NEGATED = re.compile(r"\b(không|chưa)\b", re.I)  # negated sentences can never be positive evidence
FINANCING = re.compile(r"tài trợ|cho vay|tín dụng|dư nợ|giải ngân", re.I)
# regulation / market / third-party context: describes obligations or others, not the company's own practice
CONTEXT_NOT_OWN = re.compile(r"thủ tướng|chính phủ|nghị định|thông tư|quy định|danh mục|luật|mục tiêu|lộ trình|cơ hội|xu thế|cảnh báo|dịch vụ", re.I)
OWN_PRACTICE_FEATURES = {"has_ghg_inventory", "has_renewable_energy"}

POSITIVE: Dict[str, List[re.Pattern]] = {
    "has_gri_standards": [
        re.compile(r"\bgri standards?\b", re.I),
        re.compile(r"(theo|tuân thủ|tham chiếu|áp dụng|lập theo|dựa trên)[^.\n]{0,60}\bgri\b", re.I),
        re.compile(r"(chỉ mục|bảng tham chiếu|mục lục|đối chiếu)[^.\n]{0,20}\bgri\b", re.I),
        re.compile(r"\bgri\s*[1-4]\d\d(-\d+)?\b", re.I),
    ],
    "has_ghg_inventory": [
        re.compile(r"kiểm kê[^.\n]{0,20}(khí nhà kính|phát thải|khí thải nhà kính|\bknk\b)", re.I),
        re.compile(r"\biso\s*14064\b", re.I),
        re.compile(r"(phát thải|khí nhà kính|\bknk\b)[^.\n]{0,40}phạm vi\s*[123]\b", re.I),
        re.compile(r"\bscope\s*[123]\b[^.\n]{0,40}(tco2|tấn co2|phát thải|emission)", re.I),
        re.compile(r"\bghg (inventory|protocol)\b", re.I),
    ],
    "has_sdgs_alignment": [
        re.compile(r"mục tiêu phát triển bền vững[^.\n]{0,40}(liên hợp quốc|\blhq\b|\bsdgs?\b|\bun\b)", re.I),
        re.compile(r"\bsdgs?\s*(\d{1,2}\b|của liên hợp quốc)", re.I),
        re.compile(r"17 mục tiêu phát triển bền vững|sustainable development goals", re.I),
    ],
    # concrete own installation / generation only; generic "sử dụng năng lượng tái tạo" policy text is not evidence
    "has_renewable_energy": [
        re.compile(r"(lắp đặt|đã đầu tư|vận hành|đưa vào vận hành|tự sản xuất|hệ thống)[^.\n]{0,40}"
                   r"(điện mặt trời|năng lượng mặt trời|điện gió|solar|áp mái)", re.I),
        re.compile(r"(điện|năng lượng) mặt trời áp mái", re.I),
        re.compile(r"(sản lượng|công suất)[^.\n]{0,40}(điện mặt trời|năng lượng tái tạo|điện gió)", re.I),
        re.compile(r"(điện mặt trời|năng lượng tái tạo|điện gió)[^.\n]{0,40}\d[\d.,]*\s*(kwh|mwh|gwh|kwp|mwp|kw|mw)\b", re.I),
    ],
    "has_independent_assurance": [
        re.compile(r"(báo cáo|tuyên bố|ý kiến)\s*(đảm bảo|bảo đảm)\s*(độc lập|của bên thứ ba)", re.I),
        re.compile(r"(đảm bảo|bảo đảm)\s*(độc lập|bởi bên thứ ba)[^.\n]{0,80}"
                   r"(báo cáo phát triển bền vững|báo cáo esg|phi tài chính|phát thải|chỉ số esg)", re.I),
        re.compile(r"independent (limited |reasonable )?assurance|\bisae\s*3000\b|\baa1000\b", re.I),
    ],
}
NEGATIVE: Dict[str, List[re.Pattern]] = {
    "has_gri_standards": [re.compile(r"(chưa|không)\s+(áp dụng|theo|lập theo|tuân thủ)[^.\n]{0,40}\bgri\b", re.I)],
    "has_ghg_inventory": [re.compile(r"chưa\s+(thực hiện |tiến hành )?(kiểm kê|đo lường|tính toán)[^.\n]{0,30}"
                                     r"(khí nhà kính|phát thải|\bknk\b)", re.I)],
    "has_sdgs_alignment": [re.compile(r"chưa\s+(tích hợp|lồng ghép|gắn kết)[^.\n]{0,30}"
                                      r"(\bsdgs?\b|mục tiêu phát triển bền vững)", re.I)],
    "has_renewable_energy": [re.compile(r"chưa\s+(lắp đặt|sử dụng|đầu tư)[^.\n]{0,40}"
                                        r"(năng lượng tái tạo|điện mặt trời)", re.I)],
    "has_independent_assurance": [re.compile(r"(chưa|không)\s+(được\s+)?(kiểm toán|đảm bảo|bảo đảm)\s*(độc lập)?"
                                             r"[^.\n]{0,60}(báo cáo phát triển bền vững|phi tài chính|\besg\b)", re.I)],
}
SENTENCE_SPLIT = re.compile(r"(?<=[.;!?])\s+|\n+")


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def load_report_pages(stock_id: str, fiscal_year: int) -> Tuple[List[Tuple[int, str]], str]:
    """[(page_no, text)], source. Qwen transcripts first; PDF text layer as fallback."""
    d = ROOT / "data" / stock_id / str(fiscal_year)
    qwen = sorted((d / "qwen_pages").glob("page_*.md")) if (d / "qwen_pages").exists() else []
    if qwen:
        return [(int(re.search(r"(\d+)", p.stem).group(1)), _norm(p.read_text(encoding="utf-8", errors="ignore")))
                for p in qwen], "QWEN_PAGE"
    pdf = d / "raw.pdf"
    if pdf.exists():
        import pymupdf
        with pymupdf.open(pdf) as doc:
            pages = [(i + 1, _norm(doc[i].get_text())) for i in range(len(doc))]
        if sum(len(t.strip()) for _, t in pages) > 2000:
            return pages, "PDF_TEXT_LAYER"
    return [], "NO_TEXT"


def _sentences(text: str) -> List[str]:
    # transcripts wrap lines mid-sentence: join single newlines, keep blank lines as breaks
    return SENTENCE_SPLIT.split(re.sub(r"(?<!\n)\n(?!\n)", " ", text))


def _first_match(pages, patterns, positive: bool, own_practice: bool) -> Optional[Tuple[int, str]]:
    for page_no, text in pages:
        for sent in _sentences(text):
            if positive and (PLANNED.search(sent) or NEGATED.search(sent)):
                continue
            if own_practice and (FINANCING.search(sent) or CONTEXT_NOT_OWN.search(sent)):
                continue
            for p in patterns:
                m = p.search(sent)
                if m:
                    s = " ".join(sent[max(0, m.start() - 150): m.end() + 150].split())
                    return page_no, s[:320]
    return None


def ground_report(pages: List[Tuple[int, str]]) -> Dict[str, Dict]:
    out = {}
    for f in FEATURES:
        pos = _first_match(pages, POSITIVE[f], positive=True, own_practice=f in OWN_PRACTICE_FEATURES)
        neg = _first_match(pages, NEGATIVE[f], positive=False, own_practice=False)
        if pos and neg:
            out[f] = {"state": "UNKNOWN", "reason": "CONFLICT", "page": pos[0], "quote": pos[1], "neg_page": neg[0], "neg_quote": neg[1]}
        elif pos:
            out[f] = {"state": "TRUE", "reason": "POSITIVE_EVIDENCE", "page": pos[0], "quote": pos[1]}
        elif neg:
            out[f] = {"state": "FALSE", "reason": "EXPLICIT_NEGATIVE", "page": neg[0], "quote": neg[1]}
        else:
            out[f] = {"state": "UNKNOWN", "reason": "NOT_FOUND" if pages else "NO_TEXT", "page": None, "quote": None}
    return out


def ground_all(reports) -> "pd.DataFrame":
    """reports: iterable of (report_id, stock_id, fiscal_year). One row per report x feature."""
    import pandas as pd
    rows = []
    for report_id, stock_id, fy in reports:
        pages, source = load_report_pages(stock_id, int(fy))
        for f, ev in ground_report(pages).items():
            rows.append({"report_id": report_id, "stock_id": stock_id, "fiscal_year": int(fy), "feature_name": f,
                         "state": ev["state"], "reason": ev["reason"], "page": ev["page"], "quote": ev["quote"],
                         "conflict_negative_page": ev.get("neg_page"), "conflict_negative_quote": ev.get("neg_quote"),
                         "evidence_id": None if ev["page"] is None else f"BOOL_{report_id}_{f}_p{ev['page']}",
                         "text_source": source, "n_pages_with_text": len(pages),
                         "validation_status": "RULE_GROUNDED" if ev["state"] in ("TRUE", "FALSE") else None,
                         "grounding_version": GROUNDING_VERSION})
    return pd.DataFrame(rows)
