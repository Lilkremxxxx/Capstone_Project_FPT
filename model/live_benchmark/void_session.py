"""Void a sealed session BEFORE its outcome exists (only on the user's decision, logged in PROTOCOL.md §8).

    python void_session.py 2026-10-22 --reason "prompt v2 trước khi phiên kế tiếp mở cửa"
The sealed files move to predictions_void/<day>_v<k>/ (hashes unchanged: still checkable against the original ledger
line, which stays in ledger.jsonl and git), a void line is appended to ledger.jsonl, the copy on ~/FPT_Capstone moves the
same way, and the DB rows move to benchmark.predictions_void. The session can then be predicted and sealed again by
run_day.sh. Refused if the outcome (t+5) is known, or after 09:00 of the next session.
"""
import argparse
import json
import os
import subprocess
from datetime import datetime

import pandas as pd

import lib

CAP = os.path.dirname(lib.HERE)
MINI = os.environ.get("LB_REMOTE_DIR", "~/FPT_Capstone/live_benchmark")  # trên máy chủ (ssh minipc), shell mở ~


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--reason", required=True)
    a = ap.parse_args()
    day = a.session
    assert day in {e["session"] for e in lib.ledger()}, f"{day} is not sealed"
    t = pd.Timestamp(day)
    assert lib.labels_for(lib.prices(60), t) is None, "outcome already known: a sealed session can no longer be voided"
    next_day = (t + pd.offsets.BDay(1)).normalize()
    cutoff = next_day + pd.Timedelta(hours=9)
    assert pd.Timestamp.now() < cutoff, f"after {cutoff}: too late to replace {day}"
    if os.path.isdir(os.path.join(lib.HERE, "predictions_void")):
        n_voided = 0
        for x in os.listdir(os.path.join(lib.HERE, "predictions_void")):
            if x.startswith(day + "_v"):
                n_voided += 1
        k = 1 + n_voided
    else:
        k = 1
    dst = f"predictions_void/{day}_v{k}"
    os.makedirs(os.path.join(lib.HERE, "predictions_void"), exist_ok=True)
    subprocess.run(["git", "mv", f"live_benchmark/predictions/{day}", f"live_benchmark/{dst}"], cwd=CAP, check=True)
    entry = {"session": day, "void": True, "voided_at": datetime.now().astimezone().isoformat(timespec="seconds"),
             "reason": a.reason, "moved_to": dst}
    line = json.dumps(entry, ensure_ascii=False) + "\n"
    open(os.path.join(lib.HERE, "ledger.jsonl"), "a").write(line)
    subprocess.run(["git", "add", "live_benchmark/ledger.jsonl", f"live_benchmark/{dst}"], cwd=CAP, check=True)
    subprocess.run(["git", "commit", "-q", "-m", f"live benchmark: void sealed run of {day} ({a.reason})"], cwd=CAP, check=True)
    subprocess.run(["ssh", "minipc", f"mkdir -p {MINI}/predictions_void && mv {MINI}/predictions/{day} {MINI}/{dst}"], check=True)
    subprocess.run(["rsync", "-a", os.path.join(lib.HERE, "ledger.jsonl"), f"minipc:{MINI}/"], check=True)
    sql = (f"begin; create table if not exists benchmark.predictions_void as select *, ''::text void_tag "
           f"from benchmark.predictions where false; "
           f"insert into benchmark.predictions_void select *, 'v{k}' from benchmark.predictions where session = '{day}'; "
           f"delete from benchmark.predictions where session = '{day}'; delete from benchmark.sessions where session = '{day}'; commit;")
    cmd = ("cd ~/FPT_Capstone && set -a && . ./.env && set +a && docker exec -e PGPASSWORD=\"$PG_PASSWORD\" postgres "
           f"psql -v ON_ERROR_STOP=1 -At -U \"$PG_USER\" -d fin_cap -c \"{sql}\"")
    r = subprocess.run(["ssh", "minipc", cmd], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("DB void failed:\n" + r.stderr[-2000:])
    print(f"voided {day}: files -> {dst}, ledger void line, DB rows -> benchmark.predictions_void ({' '.join(r.stdout.split())})")


if __name__ == "__main__":
    main()
