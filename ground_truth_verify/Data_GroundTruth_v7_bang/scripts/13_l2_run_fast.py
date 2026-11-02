"""Fast layer-2 runner, modelled on the News shard runner (News/v2/.../run_shard_agy.py) that processed the News
corpus in one night: a fast model, JSON read from stdout, several calls in flight per account, and a HARD timeout
per call so a stalled call is killed and retried instead of blocking a slot for minutes.

    python 13_l2_run_fast.py --accounts acc1,acc2,acc4,acc5,acc6 --req data/work/l2_full/requests \
        --out data/work/l2_full/out [--per-account 3] [--timeout 150] [--model gemini-3.8-flash-low]

Differences from the News runner, on purpose:
  * every call goes through `agy-ask accN` (agy-as: isolated HOME + D-Bus + keyring). Calling bare `agy` with only
    HOME changed once sent all "accounts" to acc2;
  * a timeout kills the whole process group (agy spawns children; killing only the parent leaves them running);
  * quota is handled per account: five-hour exhaustion -> that account sleeps until its reset; weekly floor
    (`--min-weekly`, read from `/usage`) -> the account is retired, its batch goes back to the queue.
Resumable: a batch whose output file exists is skipped. Log: <out>/runs.tsv.
"""
import argparse
import json
import os
import queue
import re
import signal
import subprocess
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STDOUT_RULE = ('Output: reply with ONLY a JSON array (no markdown fences, no other text) with one object per input '
               'sample, in the same order: {"sample_id": "...", "giai_thich": "..."}. Valid JSON (escape quotes and newlines).')


def build_prompt(batch_text):
    rules = open(os.path.join(ROOT, "worker_prompts", "l2_writer.md"), encoding="utf-8").read()
    rules = "\n".join(STDOUT_RULE if ln.startswith("Output: write ONLY the file") else ln for ln in rules.splitlines())
    return f"{rules}\n\nINPUT JSON:\n{batch_text}"


def run_call(cmd, timeout):
    """Run cmd in its own process group; on timeout kill the whole group. Returns (output, timed_out)."""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    try:
        out, _ = p.communicate(timeout=timeout)
        return out or "", False
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        return "", True


def usage(acc):
    """Gemini quota left from `agy -p /usage`: (weekly %, five-hour %, five-hour reset epoch) or None."""
    out, _ = run_call(["agy-as", acc, "-p", "/usage", "--output-format", "text"], 120)
    weekly = five = reset = None
    for ln in out.splitlines():
        parts = ln.split("\t")
        if len(parts) >= 4 and parts[0] == "Gemini Models":
            pct = float(parts[2].rstrip("%"))
            if parts[1].startswith("Weekly"):
                weekly = pct
            elif parts[1].startswith("Five Hour"):
                five = pct
                reset = time.mktime(time.strptime(parts[3], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
    return (weekly, five, reset) if weekly is not None else None


def reset_seconds(msg):
    """'Resets in 4h12m30s' -> seconds (as in the News runner)."""
    m = re.search(r"Resets in (?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", msg)
    return (int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else 1800


def parse(out, ids):
    s, e = out.find("["), out.rfind("]")
    items = json.loads(out[s:e + 1])
    if [it.get("sample_id") for it in items] != ids or any(not it.get("giai_thich") for it in items):
        raise ValueError("sample_id mismatch or empty explanation")
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--accounts", required=True)
    ap.add_argument("--req", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="gemini-3.8-flash-low")
    ap.add_argument("--mode", default="", help="agy mode; empty = default mode, no plan step (cheapest)")
    ap.add_argument("--per-account", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=240, help="hard limit per call; a stalled call is killed")
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--min-weekly", type=float, default=30.0, help="retire an account below this weekly %% left")
    ap.add_argument("--check-every", type=int, default=50, help="read /usage after every N batches of an account")
    ap.add_argument("--limit", type=int, default=0, help="process at most N batches (0 = all)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = [f for f in sorted(os.listdir(a.req)) if f.endswith(".json") and not os.path.exists(os.path.join(a.out, f))]
    files = files[:a.limit] if a.limit else files
    todo = queue.Queue()
    for f in files:
        todo.put((f, 0, None))  # (batch file, first index, end index): split on timeout, as the News dynamic batching
    n_total, t_start = len(files), time.time()
    n_samples = sum(len(json.load(open(os.path.join(a.req, f), encoding="utf-8"))) for f in files)
    lock = threading.Lock()
    dead, sleep_until, per_acc, stats = set(), {}, {}, {"ok": 0, "fail": 0, "timeout": 0, "samples": 0}
    log = open(os.path.join(a.out, "runs.tsv"), "a", encoding="utf-8")

    def write_log(*cols):
        with lock:
            log.write("\t".join(str(c) for c in cols) + "\n")
            log.flush()

    def check_usage(acc):
        u = usage(acc)
        if not u:
            return
        write_log("-", acc, "-", "-", f"USAGE weekly={u[0]}% five_hour={u[1]}%")
        if u[0] < a.min_weekly:
            with lock:
                dead.add(acc)
            print(f"!! {acc} retired: weekly quota left {u[0]}% < {a.min_weekly}%", flush=True)

    def worker(acc):
        while acc not in dead:
            wait = sleep_until.get(acc, 0) - time.time()
            if wait > 0:
                time.sleep(min(wait, 300))
                continue
            try:
                item = todo.get_nowait()
            except queue.Empty:
                return
            f, lo, hi = item
            full = json.load(open(os.path.join(a.req, f), encoding="utf-8"))
            batch = full[lo:hi]
            part = f if (lo, hi) == (0, None) else f.replace(".json", f".part{lo:02d}.json")
            if os.path.exists(os.path.join(a.out, part)):
                continue
            ids = [b["sample_id"] for b in batch]
            prompt = build_prompt(json.dumps(batch, ensure_ascii=False, indent=1))
            ok = False
            for attempt in range(1, a.retries + 1):
                t0 = time.time()
                # agy-as directly, NO plan mode (as the News runner): agy-ask always adds --mode plan, and plan mode
                # makes the agent draft a plan first (Claude/GPT wrote a plan instead of the answer and burned 13%
                # of weekly quota on 2 batches); plain -p answers directly
                cmd = ["agy-as", acc, "-p", prompt, "--model", a.model, "--output-format", "text"]
                out, timed_out = run_call(cmd + (["--mode", a.mode] if a.mode else []), a.timeout)
                sec = round(time.time() - t0)
                if timed_out:
                    stats["timeout"] += 1
                    write_log(part, acc, attempt, sec, "TIMEOUT")
                    if len(batch) > 2:  # split instead of retrying the same heavy call
                        mid = (len(batch) + 1) // 2
                        todo.put((f, lo, lo + mid))
                        todo.put((f, lo + mid, lo + len(batch)))
                        write_log(part, acc, attempt, sec, f"SPLIT {len(batch)}->{mid}+{len(batch) - mid}")
                        ok = None
                        break
                    continue
                if "RESOURCE_EXHAUSTED" in out or ("quota" in out.lower() and "reached" in out.lower()):
                    wait_s = reset_seconds(out) + 60
                    write_log(part, acc, attempt, sec, f"QUOTA wait={wait_s}s")
                    if wait_s > 12 * 3600:  # weekly limit: give up on this account
                        with lock:
                            dead.add(acc)
                        print(f"!! {acc} weekly quota reached, retired", flush=True)
                    else:
                        sleep_until[acc] = time.time() + wait_s
                        print(f".. {acc} five-hour quota: sleeping {wait_s // 60} min", flush=True)
                    break
                try:
                    items = parse(out, ids)
                except Exception as e:  # noqa: BLE001
                    write_log(part, acc, attempt, sec, f"FAIL {type(e).__name__}")
                    continue
                json.dump(items, open(os.path.join(a.out, part), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                write_log(part, acc, attempt, sec, "OK")
                ok = True
                with lock:
                    stats["ok"] += 1
                    stats["samples"] += len(batch)
                    per_acc[acc] = per_acc.get(acc, 0) + 1
                    n_acc, done = per_acc[acc], stats["samples"]
                rate = done / max(1e-9, time.time() - t_start)  # samples per second
                print(f"[{done}/{n_samples} samples] {part} {acc} {sec}s | {rate * 3600:.0f} samples/h | "
                      f"ETA {(n_samples - done) / max(rate, 1e-9) / 3600:.1f}h", flush=True)
                if n_acc % a.check_every == 0:
                    check_usage(acc)
                break
            if ok is None:
                continue  # split into smaller parts, already queued
            if not ok:
                todo.put(item)  # back to the queue (quota sleep, retired account or repeated failures)
                if acc not in dead and sleep_until.get(acc, 0) <= time.time():
                    stats["fail"] += 1
                    if stats["fail"] > 50 * len(a.accounts.split(",")):
                        print("!! too many failures, stopping", flush=True)
                        return

    accounts = a.accounts.split(",")
    for acc in accounts:
        check_usage(acc)
    threads = [threading.Thread(target=worker, args=(acc,)) for acc in accounts if acc not in dead
               for _ in range(a.per_account)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"finished {stats['ok']}/{n_total} batches in {(time.time() - t_start) / 3600:.2f}h; "
          f"timeouts {stats['timeout']}; retired: {sorted(dead) or 'none'}; per account: {per_acc}", flush=True)


if __name__ == "__main__":
    main()
