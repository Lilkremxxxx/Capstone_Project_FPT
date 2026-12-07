"""Gemini 3.8 Flash (agy, web allowed) predicts + explains session t for the 47 tickers, split over the agy accounts
(about 5 tickers per call, 2 calls in flight per account).

    python predict_gemini.py 2026-10-22 [--model gemini-3.8-flash-high] [--accounts acc1,acc2,acc4,acc5,acc6]
Default accounts (16/11/2026, user's choice): the user's own profiles _acc2.._acc5 (~/.agy_profiles/_accN; _acc6 = the user's main Google account, left out from
17/11/2026 so a possible Antigravity ban cannot hit it). acc1/acc7
are shared with the minipc owner's agy hub since 9/11, which loosened their settings (shell, files); the _accN profiles
keep the web-only settings and the hub does not use them. An account whose settings.json does not deny command /
read_file / write_file is skipped (web_only). The /usage check keeps those logged in on this machine (agy >= 1.5 keeps
the login in the profile keyring, not in a token file: the old file test found no account from 10/11/2026) and skips one
with no weekly quota left. No usable account: nothing is called, gemini.json is written empty with the error.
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
import urllib.parse
import urllib.request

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
    labs = []
    for t in dates[-(n + lib.H + 1):-lib.H]:
        labs.append(lib.labels_for(p, t))
    known = []
    for x in labs:
        if x is not None:
            known.append(x)
    known_labels = pd.concat(known)
    label_share = known_labels["label"].value_counts(normalize=True)
    c = label_share * 100
    rates = {}
    for k in lib.CLASSES:
        rates[k] = round(float(c.get(k, 0)))
    return rates


def history(p, tickers, t, n=20):
    """Last n sessions per ticker from the team DB: OHLC, volume, return, excess vs the 47-ticker median, foreign net."""
    q = p[p.date <= t].copy()
    day_median = q.groupby("date")["return"].transform("median")
    q["excess"] = (q["return"] - day_median) * 100
    out = []
    for tk in tickers:
        h = q[q.ticker == tk].tail(n)
        out += [f"**{tk}**", "| ngày | mở | cao | thấp | đóng | KL (triệu cp) | lợi suất % | chênh trung vị 47 mã % | khối ngoại ròng (tỷ đ) |",
                "|---|---|---|---|---|---|---|---|---|"]
        out += [f"| {r.date:%d/%m} | {r.open:,.0f} | {r.high:,.0f} | {r.low:,.0f} | {r.close:,.0f} | {r.volume / 1e6:.2f} | "
                f"{r['return'] * 100:+.2f} | {r.excess:+.2f} | {r.foreign_net / 1e9:+.1f} |" for _, r in h.iterrows()]
        out.append("")
    return "\n".join(out)


def prompt_for(tickers, s, t, price_date, p=None, base=None, cutoff=None):
    """cutoff "HH:MM": end-of-session mode (from session 17/11/2026): prompts/agent_close.md, web sources only before
    HH:MM of day t, like the team model (news to 14:15). Without it: the old prompt (web up to the run, next morning)."""
    rows = ["| mã | giá đóng cửa | nguong_% |", "|---|---|---|"]
    rows += [f"| {tk} | {s.at[tk, 'close']:,.0f} | {s.at[tk, 'band']:.2f} |" for tk in tickers]
    tmpl = open(os.path.join(lib.HERE, "prompts", "agent_close.md" if cutoff else "agent_daily.md"), encoding="utf-8").read()
    return tmpl.format(session=f"{t:%d/%m/%Y}", price_date=f"{price_date:%d/%m/%Y}", table="\n".join(rows), n=len(tickers),
                       history=history(p, tickers, price_date), base=", ".join(f"{k} {v}%" for k, v in base.items()),
                       cutoff=cutoff or "")


SSI_URL = "https://iboard-api.ssi.com.vn/statistics/company/ssmi/stock-info"  # same source the team crawler uses
SSI_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36",
               "Origin": "https://iboard.ssi.com.vn", "Referer": "https://iboard.ssi.com.vn/", "Accept": "application/json"}
SSI_FIELDS = {"open": "open", "high": "high", "low": "low", "close": "close", "volume": "totalMatchVol",
              "fbuy": "foreignBuyValTotal", "fsell": "foreignSellValTotal"}


def ssi_day(sym, day):
    """Daily row of one ticker on `day` from SSI iBoard, or None if SSI has no row for that day yet."""
    q = urllib.parse.urlencode({"symbol": sym, "page": 1, "pageSize": 10, "fromDate": f"{day:%d/%m/%Y}", "toDate": f"{day:%d/%m/%Y}"})
    req = urllib.request.Request(f"{SSI_URL}?{q}", headers=SSI_HEADERS)
    data = json.load(urllib.request.urlopen(req, timeout=20)).get("data") or []
    r = next((x for x in data if x.get("tradingDate") == f"{day:%d/%m/%Y}"), None)
    if r is None:
        return None
    else:
        values = {}
        for k, f in SSI_FIELDS.items():
            values[k] = float(r[f] or 0)
        return values


def live_session_rows(p, day, tickers, wait_s=180):
    """Session `day` read directly from SSI right after the close (from 17/11/2026: Gemini runs at the end of the
    session, before the team crawler loads the DB at ~18:20). Two reads `wait_s` apart must be identical for every
    ticker (numbers final after the 14:45 ATC); otherwise None (caller retries later). Returns DB-shaped rows."""
    def read():
        with cf.ThreadPoolExecutor(8) as ex:
            return dict(zip(tickers, ex.map(lambda t: ssi_day(t, day), tickers)))
    first = read()
    if any(v is None for v in first.values()):
        print("SSI: no row yet for", sorted(t for t, v in first.items() if v is None)[:10])
        return None
    time.sleep(wait_s)
    second = read()
    moved = [t for t in tickers if first[t] != second[t]]
    if moved:
        print("SSI: numbers still changing for", moved[:10])
        return None
    prev = p[p.date < pd.Timestamp(day)].sort_values("date").groupby("ticker").tail(1).set_index("ticker")
    rows = []
    for t, v in second.items():
        pc = prev.loc[t]
        ret = v["close"] / pc.close - 1 if pc.close else 0.0
        rows.append({"ticker": t, "date": pd.Timestamp(day), "open": v["open"], "high": v["high"], "low": v["low"],
                     "close": v["close"], "return": ret, "adj_close_pit": pc.adj_close_pit * (1 + ret),
                     "flag_no_trade": int(v["volume"] == 0), "volume": v["volume"], "foreign_net": v["fbuy"] - v["fsell"]})
    return pd.DataFrame(rows)


def tool_log(raw):
    """What the agent searched and read (agy stream-json tool steps), kept in gemini_raw.json as evidence."""
    out = []
    for ln in raw.splitlines():
        if '"step_type":"tool"' not in ln or '"state":"DONE"' not in ln:
            continue
        try:
            st = json.loads(ln)["step_update"]
        except (ValueError, KeyError):
            continue
        par = (st.get("tool_info") or {}).get("parameters") or {}
        arg = json.dumps(par)[:200]  # used when no query/url parameter is found
        for k, v in par.items():
            if k.lower() in ("query", "url", "urls", "q"):
                arg = str(v)
                break
        out.append(f"{st.get('tool_name', '?')}: {arg[:200]}")
    return out[:60]


def call(acc, prompt, model, timeout):
    raw, timed_out = agy.run_call(["agy-as", acc, "-p", prompt, "--model", model, "--output-format", "stream-json"], timeout)
    agy.drop_conversation(acc, raw)
    tools = tool_log(raw)
    text = agy.response_of(raw)
    m = re.search(r"\[.*\]", text, re.S)
    try:
        preds = json.loads(m.group(0)) if m else []
    except ValueError:
        preds = []
    return {"account": acc, "timed_out": timed_out, "tools": tools, "text": text[-60000:], "preds": preds}


BENCH_PROFILES = ["_acc2", "_acc3", "_acc4", "_acc5"]  # the user's accounts, web-only (see the docstring); _acc6 off from 17/11
WEB_ONLY_DENY = ("command(*)", "read_file(*)", "write_file(*)")


def profiles():
    """The benchmark profiles that exist. Logged in or not is only known from agy /usage: since agy 1.5 (10/11/2026)
    the login lives in the profile keyring and the old token file is gone."""
    return [d for d in BENCH_PROFILES if os.path.isdir(os.path.expanduser(f"~/.agy_profiles/{d}"))]


def web_only(acc):
    """True if the profile's agy settings still deny shell and file tools (Gemini once ran python on this machine)."""
    try:
        settings = json.load(open(os.path.expanduser(f"~/.agy_profiles/{acc}/.gemini/antigravity-cli/settings.json")))
        deny = settings["permissions"]["deny"]
    except (OSError, ValueError, KeyError, TypeError):
        return False
    return all(x in deny for x in WEB_ONLY_DENY)


def next_deadline(hhmm):
    """Next occurrence of hh:mm local time (today if still ahead, else tomorrow)."""
    now = pd.Timestamp.now()
    midnight = now.normalize()
    d = midnight + pd.Timedelta(hours=int(hhmm[:2]), minutes=int(hhmm[3:]))
    return d if d > now else d + pd.Timedelta(days=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--model", default="gemini-3.8-flash-high")
    ap.add_argument("--accounts", default=",".join(profiles()))
    ap.add_argument("--timeout", type=int, default=1500)
    ap.add_argument("--test", type=int, default=0, help="only the first N tickers, one account, to predictions_test/")
    ap.add_argument("--chunk", type=int, default=5, help="tickers per call (smaller = deeper research per ticker)")
    ap.add_argument("--per-account", type=int, default=2, help="calls in flight per account (raised up to 4 so all chunks run in one wave)")
    ap.add_argument("--deadline", default="08:30", help="HH:MM local: no call runs past it (09:00 open)")
    ap.add_argument("--live-close", action="store_true",
                    help="session t row read directly from SSI (two identical reads 3 min apart), not from the DB; "
                         "exit code 3 if SSI is not final yet (run_evening.sh retries)")
    ap.add_argument("--cutoff", default=None, help="HH:MM: end-of-session mode, web sources only before HH:MM of day t; "
                                                 "allowed only on day t itself (PROTOCOL §8, 16/11/2026)")
    a = ap.parse_args()
    t = pd.Timestamp(a.session)
    if a.cutoff and not a.test and pd.Timestamp.now().normalize() != t.normalize():
        raise SystemExit(f"--cutoff run must happen on the day of session {t:%d/%m} (end of session), not later")
    p = lib.prices(400)  # 400 calendar days: sigma warm-up + 60 sessions of base rates
    live_rows = None
    if a.live_close:
        p = p[p.date < t]
        live_rows = live_session_rows(p, t.date(), [tk for tk in lib.UNIVERSE if tk in set(p.ticker)])
        if live_rows is None:
            raise SystemExit(3)
        p = pd.concat([p, live_rows], ignore_index=True).sort_values(["ticker", "date"]).reset_index(drop=True)
        print(f"session {t:%d/%m} from SSI: {len(live_rows)} tickers")
    assert p.date.max() == t, f"price data ends {p.date.max():%d/%m}, not at session {t:%d/%m}"
    s = lib.state_at(p, p.date.max())
    base = base_rates(p)
    print("base rates:", base)
    uni = [tk for tk in lib.UNIVERSE if tk in s.index][:a.test or None]
    accs = [x for x in a.accounts.split(",") if x]
    loose = [x for x in accs if not web_only(x)]
    if loose:
        print("SKIPPED, settings allow shell/file tools (not web-only):", loose)
    accs = [x for x in accs if x not in loose]
    accs = accs[:1] if a.test else accs
    us = {}
    if not a.test and accs:  # drop accounts not logged in (no /usage), skip those whose weekly quota is used up
        with cf.ThreadPoolExecutor(len(accs)) as ex:
            us = dict(zip(accs, ex.map(agy.usage, accs)))
        ok = [x for x in accs if us[x]]
        accs = [x for x in ok if us[x][0] > 0] or ok
        quota_left = {}
        for x in us:
            if us[x]:
                quota_left[x] = us[x][0]
            else:
                quota_left[x] = None
        print("accounts:", quota_left, "->", accs)
    out = os.path.join(lib.HERE, "predictions_test" if a.test else "predictions", f"{t:%Y-%m-%d}")
    os.makedirs(out, exist_ok=True)
    started_at = pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").isoformat(timespec="seconds")
    if not accs:  # 10-13/11/2026: agy-as was called with an empty account name 47 times; say it plainly instead
        err = f"NO USABLE AGY ACCOUNT among {a.accounts!r} (not web-only: {loose}; /usage unreadable on the rest)"
        json.dump({"calls": [], "error": err, "usage": {x: v for x, v in us.items()}, "model": a.model, "accounts": []},
                  open(os.path.join(out, "gemini_raw.json"), "w"), ensure_ascii=False, indent=1)
        json.dump({"system": f"gemini ({a.model}, agy, web)", "session": f"{t:%Y-%m-%d}", "predictions": [], "error": err,
                   "n_expected": len(uni), "wall_s": 0, "started_at": started_at},
                  open(os.path.join(out, "gemini.json"), "w"), ensure_ascii=False, indent=1)
        print("gemini: 0 -", err)
        return
    n_chunks = max(len(accs), -(-len(uni) // a.chunk))
    chunks = []
    for c in np.array_split(uni, n_chunks):
        if len(c):
            chunks.append(list(c))
    slots = []  # round-robin, per-account concurrency below
    for i in range(len(chunks)):
        slots.append(accs[i % len(accs)])
    deadline = next_deadline(a.deadline)
    chunks_per_acc = -(-len(chunks) // len(accs))  # ceiling division
    per_acc = max(a.per_account, min(4, chunks_per_acc))
    print(f"{len(chunks)} chunks on {len(accs)} accounts x {per_acc} in flight; deadline {deadline:%Y-%m-%d %H:%M}")

    def budget():  # seconds a new call may run: the per-call timeout, cut at the deadline
        time_left = deadline - pd.Timestamp.now()
        return min(a.timeout, int(time_left.total_seconds()))

    sem = {}  # calls in flight per account
    for x in accs:
        sem[x] = threading.Semaphore(per_acc)

    def run(acc, ch):
        with sem[acc]:
            return run_now(acc, ch)

    def run_now(acc, ch):
        b = budget()
        if b < 120:
            return {"account": acc, "timed_out": True, "text": "skipped: deadline", "preds": []}
        return call(acc, prompt_for(list(ch), s, t, p.date.max(), p, base, a.cutoff), a.model, b)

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
        fut = {}
        for acc, ch in zip(slots, chunks):
            k, v = submit(acc, tuple(ch), False)
            fut[k] = v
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
                ps = []
                for k in ("p_flat", "p_down", "p_up"):
                    ps.append(float(x.get(k, 0) or 0))
                tot = sum(ps) or 1.0
                good.append({"ticker": x["ticker"], "label": x["label"], "p_flat": ps[0] / tot, "p_down": ps[1] / tot,
                             "p_up": ps[2] / tot, "explanation": x.get("explanation")})
    wall = round(time.time() - t0)
    calls = []  # every call's answer, without the parsed predictions
    for k, r in res.items():
        call_info = {"tickers": list(k)}
        for kk, v in r.items():
            if kk != "preds":
                call_info[kk] = v
        calls.append(call_info)
    if live_rows is not None:
        price_source = "ssi_live"
    else:
        price_source = "team_db"
    raw_out = {"calls": calls, "model": a.model, "wall_s": wall, "deadline": f"{deadline:%Y-%m-%d %H:%M}",
               "accounts": accs, "per_account": per_acc, "price_source_session_t": price_source}
    if live_rows is not None:
        live_rows_out = live_rows.assign(date=live_rows.date.dt.strftime("%Y-%m-%d"))
        raw_out["live_rows"] = live_rows_out.to_dict("records")
    json.dump(raw_out, open(os.path.join(out, "gemini_raw.json"), "w"), ensure_ascii=False, indent=1)
    json.dump({"system": f"gemini ({a.model}, agy, web" + (f", nguồn trước {a.cutoff} ngày t)" if a.cutoff else ")"),
               "session": f"{t:%Y-%m-%d}", "predictions": good, "n_expected": len(uni), "wall_s": wall,
               "started_at": started_at, **({"news_cutoff": f"{t:%Y-%m-%d} {a.cutoff}"} if a.cutoff else {})}, open(os.path.join(out, "gemini.json"), "w"), ensure_ascii=False, indent=1)
    if good:
        labels = []
        for g in good:
            labels.append(g["label"])
        label_counts = pd.Series(labels).value_counts().to_dict()
    else:
        label_counts = "NONE (see gemini_raw.json)"
    print(f"gemini: {len(good)}/{len(uni)} valid predictions in {wall} s;", label_counts)


if __name__ == "__main__":
    main()
