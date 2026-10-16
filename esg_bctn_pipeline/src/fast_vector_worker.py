"""
FAST INDEPENDENT CPU VECTOR WORKER & DISK MANIFEST MANAGER
Processes all remaining VECTOR_GOOD pages across the entire universe without blocking on GPU queue capacity.

Features:
1. 4 CPU Workers pulling reports and pages concurrently.
2. For VECTOR_GOOD pages:
   - Extract text with PyMuPDF
   - Verify with VectorQualityGate (strict standards preserved)
   - Write page_{p:03d}.md and page_{p:03d}.json
   - Update page_state.json atomically
   - Immediate continuation (no rendering, no Qwen call, no GPU queue wait)
3. For VECTOR_SUSPECT / VECTOR_BAD pages:
   - Persist to data/qwen_pending_manifest.json on disk (NOT memory-bound)
   - Continuously replenishes data/qwen_fallback_queue.json when active queue drops below threshold
4. Completely non-blocking on GPU; runs alongside active GPU consumer.
"""

import os
import sys
import time
import json
import logging
import queue
import threading
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple
from concurrent.futures import ThreadPoolExecutor

project_root = Path("C:/Users/MSI/Desktop/BCTN")
sys.path.insert(0, str(project_root))

import pymupdf
from src.config import get_base_dir
from src.vector_gate import VectorQualityGate, ExtractionMethod
from src.schemas import PageMetadata

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [fast_vector] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(get_base_dir() / "data" / "fast_vector.log", mode="a", encoding="utf-8")
    ]
)
logger = logging.getLogger("fast_vector")


class FastVectorWorker:
    def __init__(self, num_workers: int = 4):
        self.base_dir = get_base_dir()
        self.data_dir = self.base_dir / "data"
        self.num_workers = num_workers
        self.vector_gate = VectorQualityGate()

        self.queue_file = self.data_dir / "qwen_fallback_queue.json"
        self.manifest_file = self.data_dir / "qwen_pending_manifest.json"

        # Locks
        self.manifest_lock = threading.Lock()
        self.queue_lock = threading.Lock()
        self.report_locks: Dict[str, threading.Lock] = {}
        self.master_lock = threading.Lock()

        # Telemetry
        self.stats_lock = threading.Lock()
        self.vector_pages_completed = 0
        self.start_time = time.time()
        self.last_report_time = time.time()
        self.last_completed_count = 0
        self.is_running = True

        self._init_disk_manifest()

    def get_report_lock(self, ticker: str, year: int) -> threading.Lock:
        key = f"{ticker}_{year}"
        with self.master_lock:
            if key not in self.report_locks:
                self.report_locks[key] = threading.Lock()
            return self.report_locks[key]

    def _init_disk_manifest(self):
        """Initializes empty pending manifest if not present."""
        if not self.manifest_file.exists():
            with open(self.manifest_file, "w", encoding="utf-8") as f:
                json.dump([], f)

    def load_active_queue_keys(self) -> Set[Tuple[str, int, int]]:
        """Loads (ticker, year, page) keys already in active queue."""
        with self.queue_lock:
            if not self.queue_file.exists():
                return set()
            try:
                with open(self.queue_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return {(d["ticker"], d["year"], d["page_number"]) for d in data}
            except Exception:
                return set()

    def load_pending_manifest_keys(self) -> Set[Tuple[str, int, int]]:
        """Loads (ticker, year, page) keys in pending manifest."""
        with self.manifest_lock:
            if not self.manifest_file.exists():
                return set()
            try:
                with open(self.manifest_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return {(d["ticker"], d["year"], d["page_number"]) for d in data}
            except Exception:
                return set()

    def add_to_pending_manifest(self, items: List[Dict[str, Any]]):
        """Appends items to disk-backed pending manifest idempotently."""
        if not items:
            return
        with self.manifest_lock:
            existing = []
            if self.manifest_file.exists():
                try:
                    with open(self.manifest_file, "r", encoding="utf-8") as f:
                        existing = json.load(f)
                except Exception:
                    existing = []
            existing_keys = {(d["ticker"], d["year"], d["page_number"]) for d in existing}
            added = 0
            for it in items:
                k = (it["ticker"], it["year"], it["page_number"])
                if k not in existing_keys:
                    existing.append(it)
                    existing_keys.add(k)
                    added += 1
            if added > 0:
                tmp = self.manifest_file.with_suffix(".tmp")
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(existing, f, indent=2, ensure_ascii=False)
                tmp.replace(self.manifest_file)
                logger.info(f"[MANIFEST] Added {added} fallback pages to disk manifest (Total on disk: {len(existing)})")

    def replenish_active_queue(self):
        """Periodically moves tasks from disk manifest to active queue when queue < 400."""
        while self.is_running:
            time.sleep(10.0)
            try:
                # Check active queue size
                active_data = []
                with self.queue_lock:
                    if self.queue_file.exists():
                        try:
                            with open(self.queue_file, "r", encoding="utf-8") as f:
                                active_data = json.load(f)
                        except Exception:
                            active_data = []
                
                queued_count = sum(1 for it in active_data if it.get("status") == "QUEUED")
                if queued_count < 400:
                    needed = 500 - queued_count
                    with self.manifest_lock:
                        if not self.manifest_file.exists():
                            continue
                        try:
                            with open(self.manifest_file, "r", encoding="utf-8") as f:
                                manifest_data = json.load(f)
                        except Exception:
                            manifest_data = []

                        if not manifest_data:
                            continue

                        # Take up to `needed` tasks
                        to_transfer = manifest_data[:needed]
                        remaining_manifest = manifest_data[needed:]

                        # Append to active queue
                        active_keys = {(d["ticker"], d["year"], d["page_number"]) for d in active_data}
                        transferred = 0
                        for it in to_transfer:
                            k = (it["ticker"], it["year"], it["page_number"])
                            if k not in active_keys:
                                active_data.append(it)
                                active_keys.add(k)
                                transferred += 1

                        # Save active queue
                        tmp_q = self.queue_file.with_suffix(".tmp")
                        with open(tmp_q, "w", encoding="utf-8") as f:
                            json.dump(active_data, f, indent=2, ensure_ascii=False)
                        tmp_q.replace(self.queue_file)

                        # Save updated manifest
                        tmp_m = self.manifest_file.with_suffix(".tmp")
                        with open(tmp_m, "w", encoding="utf-8") as f:
                            json.dump(remaining_manifest, f, indent=2, ensure_ascii=False)
                        tmp_m.replace(self.manifest_file)

                        logger.info(f"[REPLENISHER] Transferred {transferred} tasks to active queue. Remaining on disk: {len(remaining_manifest)}")
            except Exception as e:
                logger.error(f"[REPLENISHER] Error replenishing queue: {e}")

    def update_page_state(self, report_dir: Path, page_num: int, page_data: Dict[str, Any]):
        """Safely updates page_state.json with retry on file lock."""
        state_file = report_dir / "page_state.json"
        for attempt in range(5):
            try:
                current = {}
                if state_file.exists():
                    try:
                        with open(state_file, "r", encoding="utf-8") as f:
                            current = json.load(f)
                    except Exception:
                        current = {}
                current[str(page_num)] = page_data
                tmp = state_file.with_suffix(f".tmp_{os.getpid()}_{threading.get_ident()}")
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(current, f, indent=2, ensure_ascii=False)
                tmp.replace(state_file)
                return
            except (PermissionError, OSError):
                time.sleep(0.05)
            except Exception as e:
                logger.error(f"Error updating {state_file}: {e}")
                return

    def process_report_vector_pages(self, report_item: Dict[str, Any]):
        """Processes all VECTOR_GOOD pages in a report."""
        ticker = report_item["ticker"]
        year = report_item["year"]
        pdf_path = report_item["pdf_path"]
        report_dir = self.data_dir / ticker / str(year)

        if not pdf_path.exists():
            return

        # Check existing state
        state_file = report_dir / "page_state.json"
        existing_states = {}
        if state_file.exists():
            try:
                with open(state_file, "r", encoding="utf-8") as f:
                    existing_states = json.load(f)
            except Exception:
                existing_states = {}

        try:
            doc = pymupdf.open(str(pdf_path))
            total_pages = len(doc)
        except Exception as e:
            logger.error(f"Error opening {pdf_path}: {e}")
            return

        fallback_items = []
        qwen_dir = report_dir / "qwen_pages"
        qwen_dir.mkdir(parents=True, exist_ok=True)
        report_lock = self.get_report_lock(ticker, year)

        for p in range(1, total_pages + 1):
            if not self.is_running:
                break

            p_str = str(p)
            if existing_states.get(p_str, {}).get("status") == "PASSED":
                continue

            dec = self.vector_gate.evaluate_page(doc, p)

            if dec.vector_status == "VECTOR_GOOD":
                # FAST PATH: Write vector output directly
                md_path = qwen_dir / f"page_{p:03d}.md"
                json_path = qwen_dir / f"page_{p:03d}.json"

                meta = PageMetadata(
                    page=p,
                    model="VECTOR",
                    quantization="N/A",
                    mode="VECTOR",
                    dpi=0,
                    attempt=0,
                    processing_seconds=0.01,
                    status="PASSED",
                    tokens_generated=0,
                    page_type=dec.page_type,
                    extraction_method=ExtractionMethod.VECTOR.value,
                    vector_quality_score=dec.vector_quality_score,
                    valid_word_ratio=dec.valid_word_ratio,
                    numeric_integrity=dec.numeric_integrity,
                    reading_order_risk=dec.reading_order_risk,
                    quality_gate="PASSED"
                )

                with open(md_path, "w", encoding="utf-8") as f:
                    f.write(dec.clean_text)
                with open(json_path, "w", encoding="utf-8") as f:
                    f.write(meta.model_dump_json(indent=2))

                with report_lock:
                    self.update_page_state(report_dir, p, {
                        "status": "PASSED",
                        "attempt": 0,
                        "mode": "VECTOR",
                        "seconds": 0.01,
                        "page_type": dec.page_type,
                        "extraction_method": ExtractionMethod.VECTOR.value,
                        "vector_quality_score": dec.vector_quality_score,
                        "valid_word_ratio": dec.valid_word_ratio,
                        "numeric_integrity": dec.numeric_integrity,
                        "reading_order_risk": dec.reading_order_risk
                    })

                with self.stats_lock:
                    self.vector_pages_completed += 1

            else:
                # Add to fallback batch for disk manifest
                fallback_items.append({
                    "ticker": ticker,
                    "year": year,
                    "page_number": p,
                    "page_type": dec.page_type,
                    "reason_for_qwen": dec.vector_status,
                    "priority": 3,
                    "total_pages_in_report": total_pages,
                    "remaining_qwen_pages": 10,
                    "enqueued_at": time.time(),
                    "status": "QUEUED"
                })

        doc.close()

        # Save fallback items to disk manifest
        if fallback_items:
            self.add_to_pending_manifest(fallback_items)

    def run_telemetry_loop(self):
        """Logs real-time vector throughput every 15 seconds."""
        while self.is_running:
            time.sleep(15.0)
            now = time.time()
            dt = now - self.last_report_time
            self.last_report_time = now

            with self.stats_lock:
                done = self.vector_pages_completed
                speed = (done - self.last_completed_count) / dt if dt > 0 else 0.0
                self.last_completed_count = done

            logger.info(f"[CPU VECTOR SPEED] Completed: {done} pages | Speed: {speed:.1f} pages/sec")

    def run(self):
        # 1. Start queue replenisher thread
        replenish_thread = threading.Thread(target=self.replenish_active_queue, daemon=True)
        replenish_thread.start()

        # 2. Start telemetry thread
        telemetry_thread = threading.Thread(target=self.run_telemetry_loop, daemon=True)
        telemetry_thread.start()

        # 3. Load reports
        profile_file = self.data_dir / "report_vector_profile.json"
        reports = []
        if profile_file.exists():
            with open(profile_file, "r", encoding="utf-8") as f:
                profiles = json.load(f)
            # Prioritize VECTOR_DOMINANT, then MIXED, then VISION_DOMINANT
            def sort_key(r):
                cls = r.get("classification", "MIXED")
                return 0 if cls == "VECTOR_DOMINANT" else (1 if cls == "MIXED" else 2)
            profiles.sort(key=sort_key)
            for r in profiles:
                pdf_p = self.data_dir / r["ticker"] / str(r["year"]) / "raw.pdf"
                if pdf_p.exists():
                    reports.append({
                        "ticker": r["ticker"],
                        "year": r["year"],
                        "pdf_path": pdf_p
                    })

        logger.info(f"Starting Fast Vector Processing on {len(reports)} reports with {self.num_workers} CPU workers...")

        with ThreadPoolExecutor(max_workers=self.num_workers) as executor:
            executor.map(self.process_report_vector_pages, reports)

        logger.info("Fast Vector Processing completed for all reports!")


if __name__ == "__main__":
    worker = FastVectorWorker(num_workers=4)
    worker.run()
