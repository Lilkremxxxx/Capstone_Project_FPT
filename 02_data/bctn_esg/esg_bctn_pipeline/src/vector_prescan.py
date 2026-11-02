"""
GLOBAL FAST PRESCAN & VECTOR COVERAGE PROFILER
Performs lightweight PyMuPDF prescan of all local Annual Report PDFs.
- Pure CPU, 0 GPU memory, 0 full image rendering.
- Page-level evaluation with VectorQualityGate.
- Classifies reports into VECTOR_DOMINANT (>=80%), MIXED (20%-80%), VISION_DOMINANT (<20%).
- Generates data/report_vector_profile.json, data/report_vector_profile.csv,
  and data/global_vector_prescan.json.
"""

import os
import sys
import json
import csv
import time
import unicodedata
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
from concurrent.futures import ProcessPoolExecutor, as_completed

project_root = Path("C:/Users/MSI/Desktop/BCTN")
sys.path.insert(0, str(project_root))

import pymupdf
from src.vector_gate import VectorQualityGate, PageType, VectorQualityStatus
from src.text_normalizer import normalize_text, MOJIBAKE_PATTERNS
from src.config import get_base_dir


def prescan_single_report(task_args: Tuple[str, int, str]) -> Dict[str, Any]:
    """
    Worker function to prescan all pages of a single report PDF using pure CPU PyMuPDF.
    Reuses existing page_state.json when available.
    """
    ticker, year, pdf_path_str = task_args
    pdf_path = Path(pdf_path_str)
    report_dir = pdf_path.parent
    
    if not pdf_path.exists():
        return {
            "ticker": ticker,
            "year": year,
            "status": "MISSING_PDF",
            "total_pages": 0,
            "vector_good_pages": 0,
            "vector_suspect_pages": 0,
            "vector_bad_pages": 0,
            "vector_acceptance_ratio": 0.0,
            "classification": "VISION_DOMINANT",
            "pages": []
        }

    # Load existing page_state if present
    page_state_file = report_dir / "page_state.json"
    existing_page_states = {}
    if page_state_file.exists():
        try:
            with open(page_state_file, "r", encoding="utf-8") as f:
                existing_page_states = json.load(f)
        except Exception:
            existing_page_states = {}

    gate = VectorQualityGate()
    doc = pymupdf.open(str(pdf_path))
    total_pages = len(doc)
    
    pages_data = []
    vector_good = 0
    vector_suspect = 0
    vector_bad = 0

    for p in range(1, total_pages + 1):
        p_str = str(p)
        st = existing_page_states.get(p_str)

        # Fast path if already evaluated as VECTOR in page_state
        if st and (st.get("extraction_method") == "VECTOR" or st.get("mode") == "VECTOR"):
            vector_good += 1
            pages_data.append({
                "ticker": ticker,
                "year": year,
                "page_number": p,
                "page_count": total_pages,
                "vector_chars": st.get("vector_chars", 1000),
                "printable_ratio": 1.0,
                "replacement_char_ratio": 0.0,
                "control_char_ratio": 0.0,
                "valid_word_ratio": st.get("valid_word_ratio", 1.0),
                "numeric_integrity": st.get("numeric_integrity", 1.0),
                "reading_order_risk": st.get("reading_order_risk", "LOW"),
                "page_type": st.get("page_type", "TEXT"),
                "vector_gate_result": "VECTOR_GOOD",
                "cached": True
            })
            continue

        # Evaluate page with VectorQualityGate
        dec = gate.evaluate_page(doc, p)
        page_obj = doc[p - 1]
        raw_text = page_obj.get_text()
        norm_text = normalize_text(raw_text)
        tot_chars = len(norm_text)
        
        printable_ratio = (sum(1 for c in norm_text if c.isprintable() or c in "\n\t") / tot_chars) if tot_chars > 0 else 0.0
        replacement_char_ratio = (norm_text.count("\ufffd") / tot_chars) if tot_chars > 0 else 0.0
        control_chars = sum(1 for c in norm_text if unicodedata.category(c) in ["Cc", "Cf"] and c not in "\n\t")
        control_char_ratio = (control_chars / tot_chars) if tot_chars > 0 else 0.0

        if dec.vector_status == "VECTOR_GOOD":
            vector_good += 1
        elif dec.vector_status == "VECTOR_SUSPECT":
            vector_suspect += 1
        else:
            vector_bad += 1

        pages_data.append({
            "ticker": ticker,
            "year": year,
            "page_number": p,
            "page_count": total_pages,
            "vector_chars": tot_chars,
            "printable_ratio": round(printable_ratio, 4),
            "replacement_char_ratio": round(replacement_char_ratio, 4),
            "control_char_ratio": round(control_char_ratio, 4),
            "valid_word_ratio": round(dec.valid_word_ratio, 4),
            "numeric_integrity": round(dec.numeric_integrity, 4),
            "reading_order_risk": dec.reading_order_risk,
            "page_type": dec.page_type,
            "vector_gate_result": dec.vector_status,
            "cached": False
        })

    doc.close()

    acceptance_ratio = (vector_good / total_pages) if total_pages > 0 else 0.0
    if acceptance_ratio >= 0.80:
        classification = "VECTOR_DOMINANT"
    elif acceptance_ratio >= 0.20:
        classification = "MIXED"
    else:
        classification = "VISION_DOMINANT"

    return {
        "ticker": ticker,
        "year": year,
        "status": "VALID",
        "total_pages": total_pages,
        "vector_good_pages": vector_good,
        "vector_suspect_pages": vector_suspect,
        "vector_bad_pages": vector_bad,
        "vector_acceptance_ratio": round(acceptance_ratio, 4),
        "classification": classification,
        "pages": pages_data
    }


def run_global_prescan(max_workers: int = 4) -> Dict[str, Any]:
    """
    Discovers all staged PDFs in data/ and runs parallel prescan across max_workers.
    Saves report_vector_profile.json, report_vector_profile.csv, and global_vector_prescan.json.
    """
    base_dir = get_base_dir()
    data_dir = base_dir / "data"

    # 1. Discover all staged PDFs
    tasks = []
    for pdf_path in data_dir.glob("*/*/raw.pdf"):
        ticker = pdf_path.parent.parent.name.upper()
        try:
            year = int(pdf_path.parent.name)
            tasks.append((ticker, year, str(pdf_path)))
        except ValueError:
            continue

    tasks.sort(key=lambda t: (t[0], t[1]))
    print(f"Discovered {len(tasks)} local Annual Report PDFs for Global Fast Prescan.")
    print(f"Launching ProcessPoolExecutor with {max_workers} conservative CPU workers...")

    t0 = time.time()
    reports_profile = []
    all_pages = []

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        future_to_task = {executor.submit(prescan_single_report, t): t for t in tasks}
        completed_count = 0
        total_tasks = len(tasks)
        
        for future in as_completed(future_to_task):
            completed_count += 1
            res = future.result()
            reports_profile.append({
                "ticker": res["ticker"],
                "year": res["year"],
                "status": res["status"],
                "total_pages": res["total_pages"],
                "vector_good_pages": res["vector_good_pages"],
                "vector_suspect_pages": res["vector_suspect_pages"],
                "vector_bad_pages": res["vector_bad_pages"],
                "vector_acceptance_ratio": res["vector_acceptance_ratio"],
                "classification": res["classification"]
            })
            all_pages.extend(res["pages"])
            
            if completed_count % 25 == 0 or completed_count == total_tasks:
                elapsed = time.time() - t0
                speed = len(all_pages) / elapsed if elapsed > 0 else 0
                print(f"Prescan Progress: [{completed_count:3d}/{total_tasks:3d}] reports | {len(all_pages):5d} pages scanned | Speed: {speed:.1f} pages/sec")

    elapsed_total = time.time() - t0

    # Sort reports profile by ticker and year
    reports_profile.sort(key=lambda r: (r["ticker"], r["year"]))

    # Save report_vector_profile.json
    profile_json = data_dir / "report_vector_profile.json"
    with open(profile_json, "w", encoding="utf-8") as f:
        json.dump(reports_profile, f, indent=2, ensure_ascii=False)
    print(f"Saved: {profile_json}")

    # Save report_vector_profile.csv
    profile_csv = data_dir / "report_vector_profile.csv"
    with open(profile_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "ticker", "year", "status", "total_pages",
            "vector_good_pages", "vector_suspect_pages", "vector_bad_pages",
            "vector_acceptance_ratio", "classification"
        ])
        writer.writeheader()
        for r in reports_profile:
            writer.writerow(r)
    print(f"Saved: {profile_csv}")

    # Save global_vector_prescan.json
    prescan_json = data_dir / "global_vector_prescan.json"
    with open(prescan_json, "w", encoding="utf-8") as f:
        json.dump(all_pages, f, indent=2, ensure_ascii=False)
    print(f"Saved: {prescan_json}")

    # Compute Aggregates for Global Profile Report
    total_reports = len(reports_profile)
    total_pages = sum(r["total_pages"] for r in reports_profile)
    total_good = sum(r["vector_good_pages"] for r in reports_profile)
    total_suspect = sum(r["vector_suspect_pages"] for r in reports_profile)
    total_bad = sum(r["vector_bad_pages"] for r in reports_profile)
    global_acc_rate = (total_good / total_pages) if total_pages > 0 else 0.0

    vector_dominant = [r for r in reports_profile if r["classification"] == "VECTOR_DOMINANT"]
    mixed = [r for r in reports_profile if r["classification"] == "MIXED"]
    vision_dominant = [r for r in reports_profile if r["classification"] == "VISION_DOMINANT"]

    # Top 20 reports with highest Vector acceptance
    sorted_by_acc = sorted(reports_profile, key=lambda r: (r["vector_acceptance_ratio"], r["total_pages"]), reverse=True)
    top_20 = sorted_by_acc[:20]

    return {
        "total_reports": total_reports,
        "total_pages": total_pages,
        "total_good": total_good,
        "total_suspect": total_suspect,
        "total_bad": total_bad,
        "global_acc_rate": global_acc_rate,
        "vector_dominant_count": len(vector_dominant),
        "mixed_count": len(mixed),
        "vision_dominant_count": len(vision_dominant),
        "top_20": top_20,
        "elapsed_seconds": elapsed_total,
        "pages_per_sec": total_pages / elapsed_total if elapsed_total > 0 else 0
    }

if __name__ == "__main__":
    summary = run_global_prescan(max_workers=4)
    print("\n=== GLOBAL VECTOR PROFILE SUMMARY ===")
    print(f"Reports scanned: {summary['total_reports']}")
    print(f"Pages scanned: {summary['total_pages']}")
    print(f"VECTOR_GOOD: {summary['total_good']} ({summary['total_good']/summary['total_pages']:.2%})")
    print(f"VECTOR_SUSPECT: {summary['total_suspect']} ({summary['total_suspect']/summary['total_pages']:.2%})")
    print(f"VECTOR_BAD: {summary['total_bad']} ({summary['total_bad']/summary['total_pages']:.2%})")
    print(f"Global Vector acceptance rate: {summary['global_acc_rate']:.2%}")
    print(f"Estimated Qwen pages: {summary['total_suspect'] + summary['total_bad']}")
    print(f"VECTOR_DOMINANT reports: {summary['vector_dominant_count']}")
    print(f"MIXED reports: {summary['mixed_count']}")
    print(f"VISION_DOMINANT reports: {summary['vision_dominant_count']}")
    print(f"Prescan Speed: {summary['pages_per_sec']:.1f} pages/sec (Elapsed: {summary['elapsed_seconds']:.1f}s)")
