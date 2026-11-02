"""Daily news update on this laptop: stage A (crawl, clean, Phase-1 filter, LLM) -> stage B (post-LLM steps, News V2.3 rules,
history = News V2.4) -> push to news.*_live -> backfill label_cluster_* of rows older than 72 h. See DESIGN.md.

    python run_daily.py                 # full run (started by the systemd user timer at login and every few hours)
    python run_daily.py --no-db         # everything except the DB push (local state/ only)

DB credentials: environment PG_HOST/PG_PORT/PG_USER/PG_PASSWORD/PG_DATABASE, or the file state/pg.env (chmod 600,
not in git). Without them the run stays local and the next run with credentials pushes the backlog.
One run at a time (flock on state/run_daily.lock; a second run exits at once).
"""
import argparse
import logging
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import portable_lock  # noqa: E402
import stage_a  # noqa: E402
import stage_b  # noqa: E402

ACCOUNTS = [f"agy-as acc{i}" for i in range(1, 7)]  # all six isolated agy accounts (acc1-acc6), --per-account calls in flight each
PG_KEYS = ("PG_HOST", "PG_PORT", "PG_USER", "PG_PASSWORD", "PG_DATABASE")


def load_pg_env(path):
    if path.exists():
        for line in path.read_text().splitlines():
            k, _, v = line.strip().partition("=")
            if k in PG_KEYS and v:
                os.environ.setdefault(k, v.strip().strip('"'))
    return all(os.environ.get(k) for k in PG_KEYS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-db", action="store_true")
    ap.add_argument("--max-llm-calls", type=int, default=400, help="per run; the rest waits for the next run")
    ap.add_argument("--per-account", type=int, default=3, help="LLM calls in flight per agy account")
    ap.add_argument("--device", default="auto", help="stage B models: auto = cuda if >= 2 GB free, else cpu")
    ap.add_argument("--skip-stage-a", action="store_true", help="PC1: stage A already ran on the minipc, see README")
    a = ap.parse_args()

    stage_a.STATE_DIR.mkdir(parents=True, exist_ok=True)
    lock = open(stage_a.STATE_DIR / "run_daily.lock", "a")
    try:
        portable_lock.lock(lock, block=False)
    except BlockingIOError:
        print("another run_daily is running")
        return
    log_file = stage_a.setup_logging(stage_a.STATE_DIR)
    log = logging.getLogger("run_daily")
    push = not a.no_db and load_pg_env(stage_a.STATE_DIR / "pg.env")
    log.info("run_daily start (log %s), DB push: %s", log_file, push)

    if not a.skip_stage_a:
        ready = stage_a.run_stage_a(max_llm_calls=a.max_llm_calls, agy_cmds=ACCOUNTS, workers=len(ACCOUNTS) * a.per_account)
        log.info("stage A done: %d rows ready for stage B", len(ready))

    dirty = stage_a.STATE_DIR / "db_dirty"  # set when rows were processed without a DB push
    if push and dirty.exists() and stage_b.LIVE_ARTICLES.exists():
        stage_b.main(["push-db"])  # backlog of earlier offline runs; upserts are idempotent
        dirty.unlink()
    stage_b.main(["run", "--device", a.device] + (["--push-db"] if push else []))
    if not push:
        dirty.touch()
    stage_b.main(["backfill-labels"] + (["--push-db"] if push else []))
    log.info("run_daily done")


if __name__ == "__main__":
    main()
