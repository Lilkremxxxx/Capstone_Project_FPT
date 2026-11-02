"""Gemini 3.8 Flash (agy, web allowed) predicts + explains session t for the 47 tickers, split over the agy accounts
(about 5 tickers per call, 2 calls in flight per account).

    python predict_gemini.py 2026-10-22 [--model gemini-3.8-flash-high] [--accounts acc1,acc2,acc4,acc5,acc6]
The tickers are split evenly over the accounts (one call per account, in parallel); a chunk whose call fails is
retried once on another account. Prompt: prompts/agent_daily.md (same as for any agent).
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
import time

import numpy as np
import pandas as pd

import lib

_s = importlib.util.spec_from_file_location("agy", os.path.join(os.path.dirname(lib.HERE), "GroundTruth", "scripts",
                                                                 "13_l2_run_fast.py"))
agy = importlib.util.module_from_spec(_s)
_s.loader.exec_module(agy)


def prompt_for(tickers, s, t, price_date):
    rows = ["| mã | giá đóng cửa | nguong_% |", "|---|---|---|"]
    rows += [f"| {tk} | {s.at[tk, 'close']:,.0f} | {s.at[tk, 'band']:.2f} |" for tk in tickers]
    tmpl = open(os.path.join(lib.HERE, "prompts", "agent_daily.md"), encoding="utf-8").read()
    return tmpl.format(session=f"{t:%d/%m/%Y}", price_date=f"{price_date:%d/%m/%Y}", table="\n".join(rows), n=len(tickers))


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--model", default="gemini-3.8-flash-high")
    ap.add_argument("--accounts", default="acc1,acc2,acc3,acc4,acc5,acc6")
    ap.add_argument("--timeout", type=int, default=1500)
    ap.add_argument("--test", type=int, default=0, help="only the first N tickers, one account, to predictions_test/")
    ap.add_argument("--chunk", type=int, default=5, help="tickers per call (smaller = deeper research per ticker)")
    ap.add_argument("--per-account", type=int, default=2, help="calls in flight per account")
    a = ap.parse_args()
    t = pd.Timestamp(a.session)
    p = lib.prices()
    s = lib.state_at(p, p.date.max())
    uni = [tk for tk in lib.UNIVERSE if tk in s.index][:a.test or None]
    accs = a.accounts.split(",")[:1] if a.test else a.accounts.split(",")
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
    t0, res = time.time(), {}
    started_at = pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").isoformat(timespec="seconds")  # news cutoff for the team back-fill
    with cf.ThreadPoolExecutor(min(len(chunks), len(accs) * a.per_account)) as ex:
        fut = {ex.submit(call, acc, prompt_for(ch, s, t, p.date.max()), a.model, a.timeout): (acc, tuple(ch))
               for acc, ch in zip(slots, chunks)}
        for f in cf.as_completed(fut):
            res[fut[f][1]] = f.result()
    for i, (ch, r) in enumerate(list(res.items())):  # one retry on another account for a chunk without answers
        got = {x.get("ticker") for x in r["preds"]}
        if not set(ch) <= got:
            alt = accs[(accs.index(r["account"]) + 1) % len(accs)]
            r2 = call(alt, prompt_for(list(ch), s, t, p.date.max()), a.model, a.timeout)
            r2["retry_of"] = r["account"]
            res[ch] = r2 if len(r2["preds"]) > len(r["preds"]) else r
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
               "model": a.model, "wall_s": wall}, open(os.path.join(out, "gemini_raw.json"), "w"), ensure_ascii=False, indent=1)
    json.dump({"system": f"gemini ({a.model}, agy, web)", "session": f"{t:%Y-%m-%d}", "predictions": good,
               "n_expected": len(uni), "wall_s": wall, "started_at": started_at}, open(os.path.join(out, "gemini.json"), "w"), ensure_ascii=False, indent=1)
    print(f"gemini: {len(good)}/{len(uni)} valid predictions in {wall} s;",
          pd.Series([g["label"] for g in good]).value_counts().to_dict() if good else "NONE (see gemini_raw.json)")


if __name__ == "__main__":
    main()
