"""
QUEUE REPLENISHER DAEMON
Continuously monitors data/qwen_fallback_queue.json.
When active queued tasks drop below 400, replenishes the queue
from data/qwen_pending_manifest.json up to the 500-task bound.
Ensures GPU consumer is fed continuously without memory explosion.
"""

import sys
import time
import json
import logging
from pathlib import Path

project_root = Path("C:/Users/MSI/Desktop/BCTN")
sys.path.insert(0, str(project_root))

from src.config import get_base_dir

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [replenisher] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(get_base_dir() / "data" / "replenisher.log", mode="a", encoding="utf-8")
    ]
)
logger = logging.getLogger("replenisher")


def run_replenisher():
    data_dir = get_base_dir() / "data"
    queue_file = data_dir / "qwen_fallback_queue.json"
    manifest_file = data_dir / "qwen_pending_manifest.json"

    logger.info("Starting Queue Replenisher Daemon...")

    while True:
        try:
            time.sleep(10.0)

            if not queue_file.exists() or not manifest_file.exists():
                continue

            # 1. Read active queue
            try:
                with open(queue_file, "r", encoding="utf-8") as f:
                    queue_data = json.load(f)
            except Exception:
                continue

            queued_count = sum(1 for it in queue_data if it.get("status") == "QUEUED")

            if queued_count < 400:
                needed = 500 - queued_count

                # 2. Read pending manifest
                try:
                    with open(manifest_file, "r", encoding="utf-8") as f:
                        manifest_data = json.load(f)
                except Exception:
                    continue

                if not manifest_data:
                    continue

                to_transfer = manifest_data[:needed]
                remaining_manifest = manifest_data[needed:]

                # 3. Append to active queue idempotently
                existing_keys = {(it["ticker"], it["year"], it["page_number"]) for it in queue_data if it.get("status") == "QUEUED"}
                transferred = 0
                for it in to_transfer:
                    key = (it["ticker"], it["year"], it["page_number"])
                    if key not in existing_keys:
                        queue_data.append(it)
                        existing_keys.add(key)
                        transferred += 1

                # 4. Save updated active queue atomically
                tmp_q = queue_file.with_suffix(".tmp")
                with open(tmp_q, "w", encoding="utf-8") as f:
                    json.dump(queue_data, f, indent=2, ensure_ascii=False)
                tmp_q.replace(queue_file)

                # 5. Save updated manifest atomically
                tmp_m = manifest_file.with_suffix(".tmp")
                with open(tmp_m, "w", encoding="utf-8") as f:
                    json.dump(remaining_manifest, f, indent=2, ensure_ascii=False)
                tmp_m.replace(manifest_file)

                logger.info(f"Replenished {transferred} tasks to active queue (Active queued: {queued_count + transferred} | Remaining on disk: {len(remaining_manifest)})")

        except Exception as e:
            logger.error(f"Error in replenisher loop: {e}")
            time.sleep(5.0)


if __name__ == "__main__":
    run_replenisher()
