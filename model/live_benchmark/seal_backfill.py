"""Niêm phong bổ sung team.json cho phiên ĐÃ niêm phong (chạy bù, PROTOCOL §4). BẢN NHÁP: chép vào ~/lb_runner/live_benchmark/
khi người dùng duyệt.

    python seal_backfill.py 2026-10-22 [team_h2_raw.json]

seal.py không cho niêm phong lại một phiên. File này không đụng các file cũ: thêm một dòng ledger mới cho phiên đó, gồm
nguyên hash cũ (kiểm từng file còn đúng hash) + hash team.json, đánh dấu "backfill". lib.ledger() lấy dòng mới nhất mỗi phiên,
nên score.py / publish_db.py thấy team.json; dòng cũ vẫn nằm trong ledger và git.
"""
import json
import os
import subprocess
import sys
from datetime import datetime

import lib
from seal import CAP, MINI, sha

ADD = sys.argv[2] if len(sys.argv) > 2 else "team.json"  # team_h2_raw.json = lời giải thích head 2 (PROTOCOL §8, 27/10)


def main(day):
    d = os.path.join(lib.HERE, "predictions", day)
    prev = {e["session"]: e for e in lib.ledger()}.get(day)
    assert prev, f"{day} chưa niêm phong: dùng seal.py"
    assert ADD not in prev["files"], f"{day} đã có {ADD}"
    for f, h in prev["files"].items():
        assert sha(os.path.join(d, f)) == h, f"{f} khác hash đã niêm phong"
    assert os.path.exists(os.path.join(d, ADD)), f"thiếu {d}/{ADD}"
    entry = {"session": day, "sealed_at": datetime.now().astimezone().isoformat(timespec="seconds"),
             "files": {**prev["files"], ADD: sha(os.path.join(d, ADD))},
             "backfill": [ADD], "prev_sealed_at": prev["sealed_at"]}
    with open(os.path.join(lib.HERE, "ledger.jsonl"), "a") as fh:
        line = json.dumps(entry) + "\n"
        fh.write(line)
    subprocess.run(["git", "add", f"live_benchmark/predictions/{day}/{ADD}", "live_benchmark/ledger.jsonl"], cwd=CAP, check=True)
    subprocess.run(["git", "commit", "-q", "-m", f"live benchmark: backfill {ADD} for session {day} (PROTOCOL §4)"], cwd=CAP, check=True)
    subprocess.run(["rsync", "-a", d, f"{MINI}/predictions/"], check=True)
    subprocess.run(["rsync", "-a", os.path.join(lib.HERE, "ledger.jsonl"), f"{MINI}/"], check=True)
    print(f"backfill {day}: {ADD} {entry['files'][ADD][:12]}…, {entry['sealed_at']}")


if __name__ == "__main__":
    main(sys.argv[1])
