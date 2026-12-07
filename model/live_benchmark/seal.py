"""Seal the predictions of session t: sha256 of every file + time, appended to ledger.jsonl, git commit, copy to the minipc.

    python seal.py 2026-10-22
A sealed day cannot be changed silently: the ledger line (with its hashes) is in git history and on the minipc
(~/FPT_Capstone/live_benchmark/) before the outcome (t+5) exists.
"""
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime

import lib

CAP = os.path.dirname(lib.HERE)
MINI = os.environ.get("LB_REMOTE_DIR", "~/FPT_Capstone/live_benchmark")  # trên máy chủ (ssh minipc), shell mở ~


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main(day):
    d = os.path.join(lib.HERE, "predictions", day)
    files = sorted(f for f in os.listdir(d) if f.endswith(".json"))
    assert files, f"no predictions in {d}"
    led = os.path.join(lib.HERE, "ledger.jsonl")
    assert day not in {e["session"] for e in lib.ledger()}, f"{day} already sealed: never re-seal a day"
    sealed_at = datetime.now().astimezone().isoformat(timespec="seconds")
    file_hashes = {}
    for f in files:
        file_hashes[f] = sha(os.path.join(d, f))
    entry = {"session": day, "sealed_at": sealed_at, "files": file_hashes}
    line = json.dumps(entry) + "\n"
    open(led, "a").write(line)
    subprocess.run(["git", "add", "live_benchmark/predictions/" + day, "live_benchmark/ledger.jsonl"], cwd=CAP, check=True)
    subprocess.run(["git", "commit", "-q", "-m", f"live benchmark: seal predictions of session {day}"], cwd=CAP, check=True)
    subprocess.run(["ssh", "minipc", f"mkdir -p {MINI}/predictions"], check=True)
    subprocess.run(["rsync", "-a", d, f"minipc:{MINI}/predictions/"], check=True)
    subprocess.run(["rsync", "-a", led, f"minipc:{MINI}/"], check=True)
    remote = subprocess.run(["ssh", "minipc", f"cd {MINI}/predictions/{day} && sha256sum *.json"], capture_output=True,
                            text=True, check=True).stdout
    rs = {}
    for ln in remote.strip().splitlines():
        file_sha, name = ln.split()  # sha256sum prints "<sha>  <file>"
        rs[name] = file_sha
    assert rs == entry["files"], "minipc copy differs"
    print(f"sealed {day}: {len(files)} files, git + minipc ok, {entry['sealed_at']}")


if __name__ == "__main__":
    main(sys.argv[1])
