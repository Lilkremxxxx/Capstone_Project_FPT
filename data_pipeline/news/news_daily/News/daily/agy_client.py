"""Minimal client for the Antigravity CLI (`agy`) in print mode, the way GroundTruth/scripts/13_l2_run_fast.py calls it.

Gotchas handled (see memory note agy-worker-orchestration):
  * agy often prints its answer and then never exits: we read `--output-format stream-json` line by line, stop at
    the {"event":"result"...} line and kill the whole process group (agy spawns children);
  * every killed call leaves a ~32 MB <conversation_id>.db-wal: the call's .db* files are deleted right after;
  * calls run in an empty temporary cwd (the model sometimes writes helper scripts into its working dir);
  * never `--mode plan` (3.5x the quota and sometimes a plan instead of the answer);
  * quota: "RESOURCE_EXHAUSTED"/"quota reached" -> wait "Resets in ..." (parsed by the News V2 runner's
    parse_reset_seconds); waits longer than 12 h (weekly limit) retire the account; accounts rotate.

A command prefix is e.g. ["agy-as", "acc4"] (isolated profile ~/.agy_profiles/acc4) or ["agy"] (the user's own login).
"""
import atexit
import json
import logging
import os
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger("stage_a.agy")
WEEKLY_WAIT = 12 * 3600


class QuotaExhausted(RuntimeError):
    """Every account is out of quota for longer than the caller is willing to wait."""


@dataclass
class CallResult:
    ok: bool
    text: str = ""
    account: str = ""
    seconds: float = 0.0
    error: str = ""
    raw: str = ""


def resolve_prefix(prefix):
    """Absolute path for the program (a timer/autostart environment may not have ~/.local/bin on PATH)."""
    prog = prefix[0]
    if os.sep not in prog:
        prog = shutil.which(prog) or str(Path.home() / ".local" / "bin" / prog)
    return [prog] + list(prefix[1:])


def account_name(prefix):
    return prefix[1] if Path(prefix[0]).name == "agy-as" and len(prefix) > 1 else "agy"


def conversation_dir(prefix):
    if Path(prefix[0]).name == "agy-as" and len(prefix) > 1:
        return Path.home() / ".agy_profiles" / prefix[1] / ".gemini" / "antigravity-cli" / "conversations"
    return Path.home() / ".gemini" / "antigravity-cli" / "conversations"


def is_result_line(line):
    return line.lstrip().startswith('{"event":"result"')


def run_call(cmd, timeout, cwd):
    """Run cmd in its own process group; return (output, timed_out). Stops at the stream-json result event."""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True,
                         start_new_session=True, cwd=cwd)
    lines, done = [], threading.Event()

    def reader():
        for ln in p.stdout:
            lines.append(ln)
            if is_result_line(ln):
                break
        done.set()

    threading.Thread(target=reader, daemon=True).start()
    finished = done.wait(timeout)
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    p.wait()
    return "".join(lines), not finished


def conversation_id(raw):
    m = re.search(r'"conversation_id"\s*:\s*"([0-9a-f-]{36})"', raw[:5000])
    return m.group(1) if m else None


def drop_conversation(conv_dir, raw):
    cid = conversation_id(raw)
    if not cid:
        return 0
    n = 0
    for suffix in ("", "-wal", "-shm", "-journal"):
        f = Path(conv_dir) / f"{cid}.db{suffix}"
        if f.exists():
            f.unlink()
            n += 1
    return n


def result_event(raw):
    """The parsed {"event":"result"} object, or None."""
    for ln in raw.splitlines():
        if is_result_line(ln):
            try:
                return json.loads(ln)
            except ValueError:
                return None
    return None


def response_of(raw):
    """Answer text of a stream-json run, or None when there is no usable result event."""
    ev = result_event(raw)
    if not ev:
        return None
    r = ev.get("result")
    if isinstance(r, dict):
        if r.get("status") not in (None, "SUCCESS"):
            return None
        return r.get("response") or None
    if isinstance(r, str):
        return r
    return None


def parse_reset_seconds(text):
    """'Resets in 3h16m42s' -> seconds, via the News V2 runner's own parser (default 1800 s)."""
    import legacy
    return legacy.v2_phase2()[2].parse_reset_seconds(text)


def quota_wait(raw):
    """Seconds to wait if the call hit the quota, else None. Only the non-answer part is inspected (an answer may
    quote article text)."""
    ok = response_of(raw) is not None
    text = "\n".join(ln for ln in raw.splitlines() if not (ok and is_result_line(ln)))
    if "RESOURCE_EXHAUSTED" in text or re.search(r"quota[^\n]{0,40}reached", text, re.I) or "code 429" in text:
        return parse_reset_seconds(text) + 30
    return None


class AgyClient:
    def __init__(self, prefixes, model="gemini-3.8-flash-low", timeout=240, max_quota_wait=3600, extra_args=()):
        self.prefixes = [resolve_prefix(p) for p in prefixes]
        self.model, self.timeout, self.max_quota_wait = model, timeout, max_quota_wait
        self.extra_args = list(extra_args)
        assert "plan" not in self.extra_args, "never use --mode plan"
        self.sleep_until = {}
        self.retired = set()
        self._next = 0
        self._lock = threading.Lock()
        self.cwd = tempfile.mkdtemp(prefix="stage_a_agy_")
        atexit.register(shutil.rmtree, self.cwd, True)
        self.calls = 0
        self.raw_dir = os.environ.get("STAGE_A_RAW_DIR")  # debug: keep each call's raw stream-json output

    def _pick(self):
        with self._lock:  # several worker threads share one client
            return self._pick_unlocked()

    def _pick_unlocked(self):
        n = len(self.prefixes)
        while True:
            live = [i for i in range(n) if i not in self.retired]
            if not live:
                raise QuotaExhausted("all accounts retired (weekly quota)")
            now = time.time()
            for k in range(n):
                i = (self._next + k) % n
                if i in live and self.sleep_until.get(i, 0) <= now:
                    self._next = (i + 1) % n
                    return i
            wait = min(self.sleep_until.get(i, 0) for i in live) - now
            if wait > self.max_quota_wait:
                raise QuotaExhausted(f"every account out of quota for {wait / 60:.0f} more min")
            log.warning("all accounts out of quota: sleeping %.0f min", wait / 60)
            time.sleep(max(1.0, wait))

    def call(self, prompt):
        """One prompt -> CallResult. Quota hits move to another account (or wait); timeouts/errors are returned."""
        while True:
            i = self._pick()
            prefix = self.prefixes[i]
            acc = account_name(prefix)
            cmd = prefix + ["-p", prompt, "--model", self.model, "--output-format", "stream-json"] + self.extra_args
            t0 = time.time()
            raw, timed_out = run_call(cmd, self.timeout, self.cwd)
            self.calls += 1
            drop_conversation(conversation_dir(prefix), raw)
            if self.raw_dir:
                Path(self.raw_dir).mkdir(parents=True, exist_ok=True)
                (Path(self.raw_dir) / f"call_{int(t0 * 1000)}_{acc}.jsonl").write_text(raw, encoding="utf-8")
            sec = round(time.time() - t0, 1)
            if timed_out:
                return CallResult(False, account=acc, seconds=sec, error=f"timeout {self.timeout}s", raw=raw)
            wait = quota_wait(raw)
            if wait is not None:
                if wait > WEEKLY_WAIT:
                    self.retired.add(i)
                    log.warning("%s: weekly quota reached, account retired", acc)
                else:
                    self.sleep_until[i] = time.time() + wait
                    log.warning("%s: quota reached, resting %.0f min", acc, wait / 60)
                continue
            text = response_of(raw)
            if not text:
                return CallResult(False, account=acc, seconds=sec, error="no result event: " + raw[-300:], raw=raw)
            return CallResult(True, text=text, account=acc, seconds=sec, raw=raw)
