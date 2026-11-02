"""Gemini 3.8 Flash (agy, web allowed) predicts + explains session t for the 47 tickers, split over the agy accounts
(about 5 tickers per call, 2 calls in flight per account).

    python predict_gemini.py 2026-10-22 [--model gemini-3.8-flash-high] [--accounts acc1,acc2,acc4,acc5,acc6]
Default accounts: every ~/.agy_profiles/accN with an agy token file (logged in on this machine);
one with no weekly quota left is skipped by the /usage check.
Speed and deadline: all chunks run in one wave (calls per account raised up to 4 when there are few accounts), a failed
chunk is retried at once on another account, and no call runs past --deadline (default 08:30, before the 09:00 open): whatever is
answered by then is written and sealed, missing tickers are scored as in PROTOCOL.md.
The tickers are split evenly over the accounts (one call per account, in parallel); a chunk whose call fails is
retried once on another account. Prompt: prompts/agent_daily.md (v2 from 22/10 evening: + 20-session OHLCV/excess/foreign table from the team DB and
the label base rates; v1 kept as agent_daily_v1.md).
Writes predictions/<t>/gemini.json (+ gemini_raw.json: every call's answer text, kept as evidence).
agy calls go through GroundTruth/scripts/13_l2_run_fast.py helpers (stream-json, kill at "result", drop the
conversation files) so no call hangs or fills the disk.
"""
import argparse
import concurrent.futures as cf
import importlib.util
import json
import os
import re
import threading
import time

import numpy as np
import pandas as pd

import lib

_s = importlib.util.spec_from_file_location("agy", os.path.join(os.path.dirname(lib.HERE), "GroundTruth", "scripts",
                                                                 "13_l2_run_fast.py"))
agy = importlib.util.module_from_spec(_s)
_s.loader.exec_module(agy)


def base_rates(p, n=60):
    """Label frequencies (%) over the last n sessions whose t+5 outcome is known: the prior the team model learns."""
    dates = np.sort(p.date.unique())
    labs = [lib.labels_for(p, t) for t in dates[-(n + lib.H + 1):-lib.H]]
    c = pd.concat([x for x in labs if x is not None])["label"].value_counts(normalize=True) * 100
    return {k: round(float(c.get(k, 0))) for k in lib.CLASSES}


def history(p, tickers, t, n=20):
    """Last n sessions per ticker from the team DB: OHLC, volume, return, excess vs the 47-ticker median, foreign net."""
    q = p[p.date <= t].copy()
    q["excess"] = (q["return"] - q.groupby("date")["return"].transform("median")) * 100
    out = []
    for tk in tickers:
        h = q[q.ticker == tk].tail(n)
        out += [f"**{tk}**", "| ngày | mở | cao | thấp | đóng | KL (triệu cp) | lợi suất % | chênh trung vị 47 mã % | khối ngoại ròng (tỷ đ) |",
                "|---|---|---|---|---|---|---|---|---|"]
        out += [f"| {r.date:%d/%m} | {r.open:,.0f} | {r.high:,.0f} | {r.low:,.0f} | {r.close:,.0f} | {r.volume / 1e6:.2f} | "
                f"{r['return'] * 100:+.2f} | {r.excess:+.2f} | {r.foreign_net / 1e9:+.1f} |" for _, r in h.iterrows()]
        out.append("")
    return "\n".join(out)


def prompt_for(tickers, s, t, price_date, p=None, base=None):
    rows = ["| mã | giá đóng cửa | nguong_% |", "|---|---|---|"]
    rows += [f"| {tk} | {s.at[tk, 'close']:,.0f} | {s.at[tk, 'band']:.2f} |" for tk in tickers]
    tmpl = open(os.path.join(lib.HERE, "prompts", "agent_daily.md"), encoding="utf-8").read()
    return tmpl.format(session=f"{t:%d/%m/%Y}", price_date=f"{price_date:%d/%m/%Y}", table="\n".join(rows), n=len(tickers),
                       history=history(p, tickers, price_date), base=", ".join(f"{k} {v}%" for k, v in base.items()))


def call(acc, prompt, model, timeout):
    raw, timed_out = agy.run_call(["agy-as", acc, "-p", prompt, "--model", model, "--output-format", "stream-json"], timeout)
    agy.drop_conversation(acc, raw)
    text = agy.response_of(raw)
    m = re.search(r"\[.*\]", text, re.S)
    try:
        preds = json.loads(m.group(0)) if m else []
    except ValueError:
        preds = []
    return {"account": acc, "timed_out": timed_out, "text": text[-60000:], "preds": preds}


def logged_in(acc):
    g = os.path.expanduser(f"~/.agy_profiles/{acc}")
    # a keyring is no proof: gnome-keyring creates an empty one on first use (laptop keyring logins do not work here)
    return os.path.exists(f"{g}/.gemini/antigravity-cli/antigravity-oauth-token")


def next_deadline(hhmm):
    """Next occurrence of hh:mm local time (today if still ahead, else tomorrow)."""
    now = pd.Timestamp.now()
    d = now.normalize() + pd.Timedelta(hours=int(hhmm[:2]), minutes=int(hhmm[3:]))
    return d if d > now else d + pd.Timedelta(days=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--model", default="gemini-3.8-flash-high")
    profiles = sorted((d for d in os.listdir(os.path.expanduser("~/.agy_profiles")) if re.fullmatch(r"acc\d+", d) and logged_in(d)),
                      key=lambda d: int(d[3:]))
    ap.add_argument("--accounts", default=",".join(profiles))
    ap.add_argument("--timeout", type=int, default=1500)
    ap.add_argument("--test", type=int, default=0, help="only the first N tickers, one account, to predictions_test/")
    ap.add_argument("--chunk", type=int, default=5, help="tickers per call (smaller = deeper research per ticker)")
    ap.add_argument("--per-account", type=int, default=2, help="calls in flight per account (raised up to 4 so all chunks run in one wave)")
    ap.add_argument("--deadline", default="08:30", help="HH:MM local: no call runs past it (09:00 open)")
    a = ap.parse_args()
    t = pd.Timestamp(a.session)
    p = lib.prices(400)  # 400 calendar days: sigma warm-up + 60 sessions of base rates
    s = lib.state_at(p, p.date.max())
    base = base_rates(p)
    print("base rates:", base)
    uni = [tk for tk in lib.UNIVERSE if tk in s.index][:a.test or None]
    accs = a.accounts.split(",")[:1] if a.test else a.accounts.split(",")
    us = {}
    if not a.test:  # skip accounts whose weekly quota is used up (e.g. acc3 until its reset)
        with cf.ThreadPoolExecutor(len(accs)) as ex:
            us = dict(zip(accs, ex.map(agy.usage, accs)))
        accs = [x for x in accs if us[x] and us[x][0] > 0] or accs
        print("accounts:", {x: us[x][0] if us[x] else None for x in us}, "->", accs)
    n_chunks = max(len(accs), -(-len(uni) // a.chunk))
    chunks = [list(c) for c in np.array_split(uni, n_chunks) if len(c)]
    slots = [accs[i % len(accs)] for i in range(len(chunks))]  # round-robin, per-account concurrency below
    out = os.path.join(lib.HERE, "predictions_test" if a.test else "predictions", f"{t:%Y-%m-%d}")
    os.makedirs(out, exist_ok=True)
    deadline = next_deadline(a.deadline)
    per_acc = max(a.per_account, min(4, -(-len(chunks) // len(accs))))
    print(f"{len(chunks)} chunks on {len(accs)} accounts x {per_acc} in flight; deadline {deadline:%Y-%m-%d %H:%M}")

    def budget():  # seconds a new call may run: the per-call timeout, cut at the deadline
        return min(a.timeout, int((deadline - pd.Timestamp.now()).total_seconds()))

    sem = {x: threading.Semaphore(per_acc) for x in accs}  # calls in flight per account

    def run(acc, ch):
        with sem[acc]:
            return run_now(acc, ch)

    def run_now(acc, ch):
        b = budget()
        if b < 120:
            return {"account": acc, "timed_out": True, "text": "skipped: deadline", "preds": []}
        return call(acc, prompt_for(list(ch), s, t, p.date.max(), p, base), a.model, b)

    t0, res = time.time(), {}
    started_at = pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").isoformat(timespec="seconds")  # news cutoff for the team back-fill
    # a chunk without full answers is retried once AT ONCE (not after the whole wave) on another account: never one that
    # failed outright, accounts that already answered first, then free slots, then most weekly quota; the per-account
    # semaphore queues the rest
    rank = sorted(accs, key=lambda x: -((us.get(x) or (0,))[0] or 0))
    answered, failed, load, n_retry = set(), set(), {x: 0 for x in accs}, 0
    with cf.ThreadPoolExecutor(2 * len(chunks)) as ex:
        def submit(acc, ch, retry):
            load[acc] += 1
            return ex.submit(run, acc, ch), (ch, retry, acc)
        fut = dict(submit(acc, tuple(ch), False) for acc, ch in zip(slots, chunks))
        while fut:
            done, _ = cf.wait(fut, return_when=cf.FIRST_COMPLETED)
            for f in done:
                ch, retry, acc = fut.pop(f)
                load[acc] -= 1
                r = f.result()
                if r["preds"]:
                    answered.add(acc)
                elif not r["timed_out"]:  # answered nothing at once: out of quota or broken
                    failed.add(acc)
                if retry:
                    r["retry_of"] = res[ch]["account"]
                    res[ch] = r if len(r["preds"]) > len(res[ch]["preds"]) else res[ch]
                    continue
                res[ch] = r
                if not set(ch) <= {x.get("ticker") for x in r["preds"]}:
                    other = [x for x in rank if x != acc] or rank
                    alt = min(other, key=lambda x: (x in failed, x not in answered, load[x] >= per_acc, rank.index(x)))
                    n_retry += 1
                    k, v = submit(alt, ch, True)
                    fut[k] = v
    print(f"retried {n_retry} chunks")
    good = []
    for r in res.values():
        for x in r["preds"]:
            if x.get("ticker") in uni and x.get("label") in lib.CLASSES and x["ticker"] not in {g["ticker"] for g in good}:
                ps = [float(x.get(k, 0) or 0) for k in ("p_flat", "p_down", "p_up")]
                tot = sum(ps) or 1.0
                good.append({"ticker": x["ticker"], "label": x["label"], "p_flat": ps[0] / tot, "p_down": ps[1] / tot,
                             "p_up": ps[2] / tot, "explanation": x.get("explanation")})
    wall = round(time.time() - t0)
    json.dump({"calls": [{"tickers": list(k), **{kk: v for kk, v in r.items() if kk != "preds"}} for k, r in res.items()],
               "model": a.model, "wall_s": wall, "deadline": f"{deadline:%Y-%m-%d %H:%M}",
               "accounts": accs, "per_account": per_acc}, open(os.path.join(out, "gemini_raw.json"), "w"), ensure_ascii=False, indent=1)
    json.dump({"system": f"gemini ({a.model}, agy, web)", "session": f"{t:%Y-%m-%d}", "predictions": good,
               "n_expected": len(uni), "wall_s": wall, "started_at": started_at}, open(os.path.join(out, "gemini.json"), "w"), ensure_ascii=False, indent=1)
    print(f"gemini: {len(good)}/{len(uni)} valid predictions in {wall} s;",
          pd.Series([g["label"] for g in good]).value_counts().to_dict() if good else "NONE (see gemini_raw.json)")


if __name__ == "__main__":
    main()
