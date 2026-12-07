"""Read-only integrity check of the sealed live benchmark (model/live_benchmark).

    python tools/verify_ledger.py            # report; exit 1 on a hard failure
    python tools/verify_ledger.py --strict   # also fail on late (back-filled) or incomplete prediction files

What it checks, for every session in force (latest ledger line per session; a session whose latest line is a void is out):
  hashes     every file listed in the ledger exists and has the listed sha256; files in the session folder that are not in
             the ledger are reported
  lineage    back-fill lines (seal_backfill.py) keep the earlier hashes unchanged and point to an earlier sealing time;
             voided runs are moved to predictions_void/<moved_to>
  timing     each file's FIRST sealing time against the protocol deadline (09:00 of the next weekday after the session,
             PROTOCOL.md "Thời gian"); later back-fills are listed as LATE (documented exceptions, not silent changes)
  schema     every system file: session field = folder, unique tickers, ticker set = universe.json (47), labels in
             {UP, DOWN, FLAT}, finite non-negative probabilities p_flat/p_down/p_up summing to 1 (+-0.02)

What it cannot show: the ledger is held by the same team that wrote the predictions, so a match only shows that a file is
unchanged since the ledger line was written. Evidence of WHEN a file first existed needs records outside this repository
(the runner's git history and the copy on the data server written at sealing time), which are not distributed here.
"""
import argparse
import hashlib
import json
import math
import os
import sys
from datetime import datetime, timedelta, timezone

LB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "model", "live_benchmark")
SYSTEM_FILES = ("team.json", "gemini.json", "naive_flat.json", "naive_momentum.json")
LABELS = {"UP", "DOWN", "FLAT"}
VN = timezone(timedelta(hours=7))


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def deadline(session):
    """09:00 (UTC+7) of the next weekday after the session date."""
    d = datetime.strptime(session, "%Y-%m-%d") + timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d.replace(hour=9, tzinfo=VN)


def check_schema(doc, session, universe):
    """Problems in one system file, as (severity, message); severity 'fail' or 'warn'."""
    out = []
    if doc.get("session") != session:
        out.append(("fail", f"session field {doc.get('session')!r} != folder {session}"))
    preds = doc.get("predictions")
    if not isinstance(preds, list):
        return out + [("fail", "no predictions list")]
    tickers = [p.get("ticker") for p in preds]
    dup = sorted({t for t in tickers if tickers.count(t) > 1})
    if dup:
        out.append(("fail", f"duplicate tickers {dup}"))
    extra = sorted(set(tickers) - set(universe))
    if extra:
        out.append(("fail", f"tickers outside the universe {extra}"))
    missing = sorted(set(universe) - set(tickers))
    if missing:
        out.append(("warn", f"{len(missing)}/{len(universe)} tickers missing"))
    for p in preds:
        if p.get("label") not in LABELS:
            out.append(("fail", f"{p.get('ticker')}: label {p.get('label')!r}"))
            break
        try:
            pr = [float(p[k]) for k in ("p_flat", "p_down", "p_up")]
        except (KeyError, TypeError, ValueError):
            out.append(("fail", f"{p.get('ticker')}: missing or non-numeric p_flat/p_down/p_up"))
            break
        if not all(math.isfinite(x) and x >= 0 for x in pr) or abs(sum(pr) - 1) > 0.02:
            out.append(("fail", f"{p.get('ticker')}: probabilities {pr}"))
            break
    return out


def verify(lb=LB):
    """Returns (sessions in force, list of (severity, session, message))."""
    lines = []
    for x in open(os.path.join(lb, "ledger.jsonl"), encoding="utf-8"):
        if x.strip():
            lines.append(json.loads(x))
    universe_doc = json.load(open(os.path.join(lb, "universe.json"), encoding="utf-8"))
    universe = universe_doc["tickers"]
    issues, by_session = [], {}
    for e in lines:
        by_session.setdefault(e["session"], []).append(e)
    in_force = {}
    for s, es in by_session.items():
        if es[-1].get("void"):
            continue
        in_force[s] = es
    for s, es in by_session.items():
        for e in es:
            if e.get("void") and not os.path.isdir(os.path.join(lb, "predictions_void", os.path.basename(e.get("moved_to", "")))):
                issues.append(("fail", s, f"voided run not found at {e.get('moved_to')}"))
    for s, es in sorted(in_force.items()):
        last = es[-1]
        folder = os.path.join(lb, "predictions", s)
        # entries sealed after the last void of this session (all entries if it was never voided)
        last_void = None
        for x in reversed(es):
            if x.get("void"):
                last_void = x
                break
        if last_void is not None:
            live = es[es.index(last_void) + 1:]
        else:
            live = es
        first_seen = {}
        for e in live:
            for f, h in e.get("files", {}).items():
                first_seen.setdefault((f, h), e["sealed_at"])
        for prev, cur in zip(live, live[1:]):
            changed = {f for f, h in prev.get("files", {}).items() if cur["files"].get(f) != h}
            if changed:
                issues.append(("fail", s, f"line sealed {cur['sealed_at']} changes earlier hashes of {sorted(changed)}"))
            if cur.get("prev_sealed_at") not in (None, prev["sealed_at"]):
                issues.append(("fail", s, f"back-fill points to {cur['prev_sealed_at']}, previous line is {prev['sealed_at']}"))
        for f, h in last["files"].items():
            p = os.path.join(folder, f)
            if not os.path.isfile(p):
                issues.append(("fail", s, f"{f} listed in the ledger but missing"))
                continue
            if sha256(p) != h:
                issues.append(("fail", s, f"{f} sha256 differs from the ledger"))
            t = datetime.fromisoformat(first_seen[(f, h)])
            if t > deadline(s):
                issues.append(("late", s, f"{f} first sealed {first_seen[(f, h)]}, after the {deadline(s):%d/%m %H:%M} deadline"))
            if f in SYSTEM_FILES:
                doc = json.load(open(p, encoding="utf-8"))
                issues += [(sev, s, f"{f}: {m}") for sev, m in check_schema(doc, s, universe)]
        if os.path.isdir(folder):
            files_on_disk = set(os.listdir(folder))
            unsealed = sorted(files_on_disk - set(last["files"]))
        else:
            unsealed = []
        if unsealed:
            issues.append(("warn", s, f"files not in the ledger: {unsealed}"))
        if "team.json" not in last["files"]:
            issues.append(("warn", s, "no team.json sealed"))
    folders_on_disk = set(os.listdir(os.path.join(lb, "predictions")))
    stray = sorted(folders_on_disk - set(in_force))
    for s in stray:
        issues.append(("fail", s, "prediction folder without a ledger line in force"))
    return in_force, issues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--strict", action="store_true", help="also fail on late or incomplete files")
    ap.add_argument("--lb", default=LB, help="live benchmark folder")
    a = ap.parse_args()
    sessions, issues = verify(a.lb)
    n_files = 0
    for es in sessions.values():
        n_files += len(es[-1]["files"])
    print(f"{len(sessions)} sessions in force ({min(sessions)} .. {max(sessions)}), {n_files} sealed files")
    for sev in ("fail", "late", "warn"):
        rows = [(s, m) for v, s, m in issues if v == sev]
        print(f"\n{sev.upper()}: {len(rows)}")
        for s, m in rows:
            print(f"  {s}  {m}")
    bad = [v for v, _, _ in issues if v == "fail" or (a.strict and v in ("late", "warn"))]
    print("\nRESULT:", "FAILED" if bad else "OK (hashes and schema)" + ("" if a.strict else "; late/incomplete files listed above"))
    print("Note: a match shows the files are unchanged since the ledger line was written; it does not prove when they first existed.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
