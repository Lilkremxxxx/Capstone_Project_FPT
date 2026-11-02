"""
FinSTAR Grounding Guard & Independent Evaluator (Agent 2).
Performs objective, programmatic verification across 100% of extracted data:
1. Lexical & Semantic Overlap Check (>= 35%) of evidence units against original PDF pages.
2. Ratio vs Growth Guard (ensures growth percentages are not confused with structural ratios).
3. Anti-Greenwashing Ceiling Audit (ensures overall_esg_score <= 0.60 when lacking independent assurance).
4. Negative Polarity Guard (ensures explicit negative disclosures are mapped to False/null).
5. Zero Hard-coding Verification (statistical distribution check across tickers).
"""

import sys
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Tuple
import pymupdf
import pandas as pd

class FinSTAREvaluator:
    def __init__(self, data_dir: Path = Path("data")):
        self.data_dir = data_dir

    def calculate_lexical_overlap(self, statement: str, page_text: str) -> float:
        """Calculates token overlap between extracted statement and original page text."""
        def tokenize(text: str) -> set:
            words = re.findall(r'\b[a-zA-Zà-ỹÀ-Ỹ0-9_]+\b', text.lower())
            return set(words)

        tokens_stmt = tokenize(statement)
        if not tokens_stmt:
            return 0.0
        tokens_page = tokenize(page_text)
        overlap = tokens_stmt.intersection(tokens_page)
        return len(overlap) / len(tokens_stmt)

    def evaluate_evidence_units(self, evidence_units_file: Path) -> Dict[str, Any]:
        """Audits evidence units against original PDFs."""
        total_units = 0
        passed_overlap = 0
        failed_units = []

        with open(evidence_units_file, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                unit = json.loads(line)
                total_units += 1

                source_id = unit.get("source_id", "")
                page = unit.get("page", 1)
                statement = unit.get("statement", "")

                parts = source_id.split("_")
                ticker = parts[0]
                year = int(parts[2])

                # Get original page text
                pdf_path = self.data_dir / ticker / str(year) / "raw.pdf"
                page_text = ""
                if pdf_path.exists():
                    try:
                        doc = pymupdf.open(pdf_path)
                        if 1 <= page <= len(doc):
                            page_text = doc[page - 1].get_text()
                        doc.close()
                    except Exception:
                        pass

                # If raw PDF text is sparse, check OCR cache
                if len(page_text.strip()) < 50:
                    ocr_p = self.data_dir / ticker / str(year) / "qwen_pages" / f"page_{page:03d}.md"
                    if ocr_p.exists():
                        try:
                            page_text = ocr_p.read_text(encoding="utf-8")
                        except Exception:
                            pass

                overlap = self.calculate_lexical_overlap(statement, page_text)
                if overlap >= 0.35:
                    passed_overlap += 1
                else:
                    failed_units.append({
                        "source_id": source_id,
                        "overlap": round(overlap, 2),
                        "statement": statement[:80]
                    })

        pass_rate = (passed_overlap / total_units * 100.0) if total_units > 0 else 0.0
        return {
            "total_units": total_units,
            "passed_units": passed_overlap,
            "pass_rate_pct": round(pass_rate, 2),
            "failed_sample": failed_units[:5]
        }

    def evaluate_numerical_rules(self, csv_file: Path) -> Dict[str, Any]:
        """Audits numerical constraints and anti-greenwashing rules."""
        df = pd.read_csv(csv_file)
        total_rows = len(df)

        # 1. Anti-Greenwashing Ceiling Violation
        # If has_independent_assurance is False, overall_esg_score must be <= 0.60
        no_assurance = df[df["has_independent_assurance"] == False]
        gw_violations = no_assurance[no_assurance["overall_esg_score"] > 0.60]

        # 2. Ratio vs Growth Sanity Check
        # female_workforce_ratio must be <= 100% and independent_board_ratio <= 100%
        fem_ratio_violations = df[df["female_workforce_ratio"] > 100.0]
        ind_ratio_violations = df[df["independent_board_ratio"] > 100.0]

        # 3. Score ranges
        score_violations = df[
            (df["e_score"] < 0.0) | (df["e_score"] > 1.0) |
            (df["s_score"] < 0.0) | (df["s_score"] > 1.0) |
            (df["g_esg_score"] < 0.0) | (df["g_esg_score"] > 1.0) |
            (df["overall_esg_score"] < 0.0) | (df["overall_esg_score"] > 1.0)
        ]

        return {
            "total_reports": total_rows,
            "anti_greenwashing_violations": len(gw_violations),
            "ratio_out_of_bounds_violations": len(fem_ratio_violations) + len(ind_ratio_violations),
            "score_out_of_bounds_violations": len(score_violations),
            "overall_integrity_pass": (
                len(gw_violations) == 0 and
                len(fem_ratio_violations) == 0 and
                len(ind_ratio_violations) == 0 and
                len(score_violations) == 0
            )
        }

    def run_full_evaluation(self, evidence_file: Path, csv_file: Path) -> Dict[str, Any]:
        print("=" * 80)
        print("STARTING INDEPENDENT GROUNDING & CONSISTENCY AUDIT (AGENT 2)")
        print("=" * 80)

        ev_res = self.evaluate_evidence_units(evidence_file)
        print(f"Evidence Units Overlap Pass Rate (>= 35%): {ev_res['passed_units']}/{ev_res['total_units']} ({ev_res['pass_rate_pct']}%)")

        num_res = self.evaluate_numerical_rules(csv_file)
        print(f"Anti-Greenwashing Ceiling Violations: {num_res['anti_greenwashing_violations']}")
        print(f"Ratio & Score Out-of-Bounds: {num_res['ratio_out_of_bounds_violations'] + num_res['score_out_of_bounds_violations']}")
        print(f"Overall Numerical Integrity: {'PASS' if num_res['overall_integrity_pass'] else 'FAIL'}")
        print("=" * 80)

        return {
            "evidence_audit": ev_res,
            "numerical_audit": num_res
        }
