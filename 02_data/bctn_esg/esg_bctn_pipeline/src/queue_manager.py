"""
GPU FALLBACK PRIORITY QUEUE MANAGER
Maintains QWEN_FALLBACK_QUEUE for pages requiring Qwen Vision:
- VECTOR_SUSPECT
- VECTOR_BAD
- MANUAL_REVIEW requiring Qwen repair

Priority levels (as required by specification):
P0: Existing MANUAL_REVIEW pages needed to close a report (e.g. FPT-2020, FPT-2021, FPT-2023)
P1: Qwen pages from reports that are very close to REPORT_PASS (>= 80% passed or < 20 remaining pages)
P2: Qwen pages from current active report
P3: Remaining VECTOR_SUSPECT / BAD pages

Thread-safe and persisted atomically to data/qwen_fallback_queue.json.
Supports bounded lookahead (max 500 queued tasks).
"""

import json
import time
import threading
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
from pydantic import BaseModel, Field

from src.config import get_base_dir


class FallbackQueueItem(BaseModel):
    ticker: str
    year: int
    page_number: int
    page_type: str = "TEXT"
    reason_for_qwen: str = "VECTOR_SUSPECT"
    priority: int = 3  # 0 = P0 (Manual repair), 1 = P1 (Near complete), 2 = P2 (Active), 3 = P3 (Remaining)
    total_pages_in_report: int = 100
    remaining_qwen_pages: int = 10
    enqueued_at: float = Field(default_factory=time.time)
    status: str = "QUEUED"  # QUEUED, PROCESSING, PASSED, MANUAL_REVIEW


class QwenFallbackQueue:
    def __init__(self, queue_file: Optional[Path] = None, max_size: int = 500):
        if queue_file is None:
            queue_file = get_base_dir() / "data" / "qwen_fallback_queue.json"
        self.queue_file = Path(queue_file)
        self.max_size = max_size
        self.lock = threading.Lock()
        self._items: List[FallbackQueueItem] = []
        self._load_queue()

    def _load_queue(self):
        with self.lock:
            if self.queue_file.exists():
                try:
                    with open(self.queue_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    self._items = [FallbackQueueItem(**d) for d in data if d.get("status") in ("QUEUED", "PROCESSING")]
                except Exception:
                    self._items = []
            else:
                self._items = []

    def _save_queue_unlocked(self):
        self.queue_file.parent.mkdir(parents=True, exist_ok=True)
        tmp_file = self.queue_file.with_suffix(".tmp")
        data = [it.model_dump() for it in self._items]
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        tmp_file.replace(self.queue_file)

    def enqueue(self, item: FallbackQueueItem) -> bool:
        """Enqueues an item idempotently if not already queued or processing."""
        with self.lock:
            # Check deduplication by (ticker, year, page_number)
            for existing in self._items:
                if (existing.ticker == item.ticker and 
                    existing.year == item.year and 
                    existing.page_number == item.page_number and
                    existing.status in ("QUEUED", "PROCESSING")):
                    return False
            self._items.append(item)
            self._save_queue_unlocked()
            return True

    def enqueue_batch(self, items: List[FallbackQueueItem]) -> int:
        """Enqueues a batch of items idempotently."""
        added = 0
        with self.lock:
            existing_keys = {
                (it.ticker, it.year, it.page_number)
                for it in self._items
                if it.status in ("QUEUED", "PROCESSING")
            }
            for it in items:
                key = (it.ticker, it.year, it.page_number)
                if key not in existing_keys:
                    self._items.append(it)
                    existing_keys.add(key)
                    added += 1
            if added > 0:
                self._save_queue_unlocked()
        return added

    def pop_highest_priority(self) -> Optional[FallbackQueueItem]:
        """
        Pops the highest priority item from the queue:
        Sort order:
          1. Priority ascending (0 = P0 highest)
          2. remaining_qwen_pages ascending (reports with fewest pages to finish first!)
          3. enqueued_at ascending (FIFO within same tier)
        """
        with self.lock:
            queued_items = [it for it in self._items if it.status == "QUEUED"]
            if not queued_items:
                return None
            
            queued_items.sort(key=lambda it: (it.priority, it.remaining_qwen_pages, it.enqueued_at))
            best_item = queued_items[0]
            self._items.remove(best_item)
            best_item.status = "PROCESSING"
            self._save_queue_unlocked()
            return best_item

    def mark_completed(self, ticker: str, year: int, page_number: int, final_status: str = "PASSED"):
        """Removes or updates item upon completion."""
        with self.lock:
            self._items = [
                it for it in self._items 
                if not (it.ticker == ticker and it.year == year and it.page_number == page_number)
            ]
            self._save_queue_unlocked()

    def size(self) -> int:
        with self.lock:
            return sum(1 for it in self._items if it.status == "QUEUED")

    def is_full(self) -> bool:
        return self.size() >= self.max_size

    def is_empty(self) -> bool:
        return self.size() == 0

    def get_queue_summary(self) -> Dict[str, Any]:
        with self.lock:
            queued = [it for it in self._items if it.status == "QUEUED"]
            by_priority = {}
            for it in queued:
                by_priority[f"P{it.priority}"] = by_priority.get(f"P{it.priority}", 0) + 1
            reports_in_queue = len({(it.ticker, it.year) for it in queued})
            return {
                "total_queued": len(queued),
                "unique_reports": reports_in_queue,
                "by_priority": by_priority
            }
