"""
v3.2 PIT-safe evidence contexts, one per report (RULE-BASED ranking; no embeddings / semantic retrieval).

A daily sample only receives the context of the report the as-of join selected for it, so text can never
come from a report that was not yet available. Sources: normalized evidence units (data/esg_v3) and the
v3.2 grounded Boolean evidence quotes. summary_rationale / key_strengths / key_risks_or_gaps are never used.
(src/retrieval/engine.PITEvidenceRetriever works per sample and has no quality filter.)
"""
import json
import re
from typing import Dict, List

import pandas as pd

RETRIEVAL_METHOD = "RULE_BASED_v1"
MAX_CHUNKS, MIN_CHUNKS, MAX_TOKENS, MAX_CHUNK_TOKENS = 4, 2, 200, 70
BOILERPLATE = re.compile(r"giai đoạn\s*\d{4}|thành lập năm|lịch sử hình thành|ra đời năm|tiền thân là", re.I)
VALID_CHARS = re.compile(r"[\wÀ-ỹ\s.,;:%()\-–/'\"“”]", re.U)
STATEMENT_RANK = {"actual": 2, "historical": 2, "target": 1, "planned": 1, "policy": 1}


def n_tokens(text: str) -> int:
    return len(text.split())  # approximation: whitespace tokens, not the model tokenizer


def quality_reason(quote: str) -> str:
    q = " ".join(str(quote).replace("*", " ").replace("#", " ").split())
    if len(q) < 60:
        return "TOO_SHORT"
    letters = [c for c in q if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.6:
        return "HEADING_ONLY"
    if len(q.split()) < 8:
        return "HEADING_ONLY"
    if sum(bool(VALID_CHARS.match(c)) for c in q) / len(q) < 0.85:
        return "GARBLED_TEXT"
    if BOILERPLATE.search(q):
        return "BOILERPLATE_HISTORY"
    return "OK"


def candidate_chunks(evidence: pd.DataFrame, boolean_evidence: pd.DataFrame) -> pd.DataFrame:
    """Unified, quality-flagged candidate table (also saved as the v3.2 evidence corpus)."""
    ev = pd.DataFrame({
        "report_id": evidence["report_id"], "stock_id": evidence["stock_id"], "fiscal_year": evidence["fiscal_year"],
        "evidence_id": evidence["evidence_id"], "page": evidence["display_page"],
        "pillar": evidence["indicator_id"].str[0], "source": "EVIDENCE_UNIT",
        "statement_type": evidence["statement_type"], "quote": evidence["exact_quote"],
        "validation_status": evidence["validation_status"],
    })
    b = boolean_evidence[boolean_evidence["state"].isin(["TRUE", "FALSE"])]
    bo = pd.DataFrame({
        "report_id": b["report_id"], "stock_id": b["stock_id"], "fiscal_year": b["fiscal_year"],
        "evidence_id": b["evidence_id"], "page": b["page"],
        "pillar": b["feature_name"].map(lambda f: "G" if f == "has_independent_assurance" else "E"),
        "source": "BOOLEAN_GROUNDING", "statement_type": "actual", "quote": b["quote"],
        "validation_status": b["validation_status"],
    })
    out = pd.concat([ev, bo], ignore_index=True)
    out["quality"] = out["quote"].map(quality_reason)
    norm = out["quote"].str.lower().str.replace(r"[^\wÀ-ỹ]+", " ", regex=True).str.strip()
    out.loc[norm.duplicated() & out["quality"].eq("OK"), "quality"] = "DUPLICATE"
    return out


def build_report_context(chunks: pd.DataFrame) -> Dict:
    ok = chunks[chunks["quality"].eq("OK")].copy()
    ok["score"] = ok["source"].eq("BOOLEAN_GROUNDING") * 3 + ok["statement_type"].map(STATEMENT_RANK).fillna(0)
    ok = ok.sort_values(["score", "evidence_id"], ascending=[False, True])
    selected, tokens = [], 0
    # pillar diversity first: best chunk per pillar, then the rest by score
    ordered = pd.concat([ok.drop_duplicates("pillar"), ok]).drop_duplicates("evidence_id")
    for r in ordered.itertuples():
        words = " ".join(str(r.quote).split()).split()[:MAX_CHUNK_TOKENS]
        if len(selected) >= MAX_CHUNKS or (tokens + len(words) > MAX_TOKENS and len(selected) >= MIN_CHUNKS):
            break
        if tokens + len(words) > MAX_TOKENS:
            continue
        cite = f"[ESG|{r.stock_id}|FY{r.fiscal_year}|p.{int(r.page)}|{r.evidence_id}]"
        selected.append({"evidence_id": r.evidence_id, "page": int(r.page), "pillar": r.pillar, "source": r.source,
                         "quote": " ".join(words), "citation": cite})
        tokens += len(words)
    return {"n_chunks": len(selected), "token_count": tokens,
            "context_text": "\n".join(f"{c['citation']} {c['quote']}" for c in selected),
            "chunks_json": json.dumps(selected, ensure_ascii=False), "retrieval_method": RETRIEVAL_METHOD}


def build_contexts(candidates: pd.DataFrame, report_ids: List[str]) -> pd.DataFrame:
    by = dict(tuple(candidates.groupby("report_id")))
    empty = candidates.iloc[0:0]
    return pd.DataFrame([{"report_id": rid, **build_report_context(by.get(rid, empty))} for rid in report_ids])
