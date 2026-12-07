"""Reference back-fill (NEVER scored, never in the ledger): Gemini WITHOUT web for sessions whose live Gemini run failed
(10-13/11/2026: empty agy account list). Decided 16/11/2026 by the user, option A. Logged in PROTOCOL.md §8.

    python backfill_gemini_noweb.py 2026-11-10 2026-11-11 [--accounts acc1,acc7]

Why no web: run days after the session, the web already holds the outcome (prices, "stock X rose this week"), and
a web agent can read it without citing it. Here everything Gemini sees is put in the prompt by this script, so it can
be checked line by line:
  * prices / volume / foreign flows: the team DB cut at session t (base rates and the FLAT band from data <= t);
  * news: news.news_articles_live, published before the cut-off (09:00 of the next session; hour-precision times
    count as the end of that hour, 00:00-00:09 as the end of that day), last 14 days, useful, not DOM-contaminated, not flagged intraday look-ahead;
  * the whole prompt is scanned again: a date after t (tables) or after the cut-off (news) stops the run;
  * the call runs in an empty folder and is told to use no tool. agy's stream lists every tool step: an answer
    whose call used ANY tool (web, file, command) is rejected and retried once on the other account, then left out.
  * a news item with a date between the cut-off and today is dropped (dates after today are scheduled events);
  * explanations that mention a date after the cut-off are listed in the audit for a manual read (with no tool and
    an audited prompt they can only be speculation or a scheduled event from the news).
Output: predictions_backfill/<t>/gemini_noweb.json (+ gemini_noweb_raw.json: every call, its tool steps, its prompt
audit). The model's own training knowledge ends before 11/2026, so it cannot hold these outcomes.
"""
import argparse
import concurrent.futures as cf
import io
import json
import os
import re
import subprocess
import threading
import time

import pandas as pd

import lib
import predict_gemini as pg

agy = pg.agy
NOW = pd.Timestamp.now().normalize()  # dates after today in a text are scheduled events, not something seen early
OUT = os.path.join(lib.HERE, "predictions_backfill")


def cutoff_of(t):
    """09:00 (Asia/Ho_Chi_Minh) of the next business day: the live deadline for session t."""
    next_day = (pd.Timestamp(t) + pd.offsets.BDay(1)).normalize()
    return next_day + pd.Timedelta(hours=9)


DATE_RES = [  # (regex, builder) -> Timestamp of a date written in the text
    (re.compile(r"\b(\d{1,2})/(\d{1,2})/(20\d\d)\b"), lambda m, y: (int(m[3]), int(m[2]), int(m[1]))),
    (re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b"), lambda m, y: (int(m[1]), int(m[2]), int(m[3]))),
    (re.compile(r"\bngày (\d{1,2}) tháng (\d{1,2})(?: năm (20\d\d))?", re.I), lambda m, y: (int(m[3] or y), int(m[2]), int(m[1]))),
    (re.compile(r"(?<![\d/.,])(\d{1,2})/(\d{1,2})(?![\d/])"), lambda m, y: (y, int(m[2]), int(m[1]))),
]


def dates_in(text, year):
    out = []
    for rx, mk in DATE_RES:
        for m in rx.finditer(text):
            try:
                yy, mm, dd = mk(m, year)
                out.append(pd.Timestamp(yy, mm, dd))
            except ValueError:  # 12/20 etc.: not a date
                pass
    return out


def news(t, cut):
    """Per ticker, the latest useful items published before the cut-off (dict ticker -> list of lines)."""
    lo = pd.Timestamp(t) - pd.Timedelta(days=14)
    q = ("copy (select ticker, publish_time at time zone 'Asia/Ho_Chi_Minh' pt, publish_time_precision prec, source, title, "
         "coalesce(text_summary_vi, sum_event_vi, '') summ from news.news_articles_live "
         f"where publish_time >= '{lo:%Y-%m-%d}'::date and publish_time < '{cut:%Y-%m-%d %H:%M}+07' "
         "and is_useful and not coalesce(is_dom_contaminated, false) and not coalesce(is_suspected_intraday_lookahead, false) "
         "order by ticker, publish_time desc) to stdout with csv header")
    cmd = ("cd ~/FPT_Capstone && set -a && . ./.env && set +a && "
           f"docker exec -e PGPASSWORD=\"$PG_PASSWORD\" postgres psql -U \"$PG_USER\" -d fin_cap -c \"{q}\"")
    raw = subprocess.run(["ssh", "minipc", cmd], capture_output=True, text=True, timeout=300, check=True).stdout
    d = pd.read_csv(io.StringIO(raw), parse_dates=["pt"])
    extra_hour = pd.to_timedelta((d.prec == "hour").astype(int), unit="h")
    d["end"] = d.pt + extra_hour  # hour precision: could be up to :59
    # 00:00-00:09 is common on cafef and may be a date-only stamp: count it as the end of that day (conservative)
    time_of_day = d.pt - d.pt.dt.normalize()
    early = time_of_day < pd.Timedelta(minutes=10)
    early_day = d.loc[early, "pt"].dt.normalize()
    d.loc[early, "end"] = early_day + pd.Timedelta(days=1)
    d = d[d.end <= cut]
    out, dropped = {}, []
    for tk, g in d.groupby("ticker"):
        lines = []
        for _, r in g.iterrows():
            text = f"{r.title}. {r.summ}"
            late = [x for x in dates_in(text, cut.year) if cut.normalize() < x <= NOW]
            if late:
                dropped.append({"ticker": tk, "title": r.title, "late_dates": [f"{x:%d/%m/%Y}" for x in late]})
                continue
            lines.append(f"- {r.pt:%d/%m/%Y %H:%M} | {r.source} | {r.title} | {str(r.summ)[:500]}")
            if len(lines) == 8:
                break
        out[tk] = lines
    return out, dropped, len(d)


def build_prompt(tickers, s, t, p, base, cut, nw):
    tmpl = open(os.path.join(lib.HERE, "prompts", "agent_backfill_noweb.md"), encoding="utf-8").read()
    rows = ["| mã | giá đóng cửa | nguong_% |", "|---|---|---|"]
    rows += [f"| {tk} | {s.at[tk, 'close']:,.0f} | {s.at[tk, 'band']:.2f} |" for tk in tickers]
    blocks = []
    for tk in tickers:
        news_lines = "\n".join(nw.get(tk) or []) or "- (không có tin trong dữ liệu)"
        blocks.append(f"**{tk}**\n" + news_lines)
    nblock = "\n\n".join(blocks)
    tables = pg.history(p, tickers, t)
    prompt = tmpl.format(session=f"{t:%d/%m/%Y}", price_date=f"{t:%d/%m/%Y}", cutoff=f"{cut:%H:%M %d/%m/%Y}", table="\n".join(rows), n=len(tickers),
                         history=tables, news=nblock, base=", ".join(f"{k} {v}%" for k, v in base.items()))
    # audit: tables may not go past t; nothing may name a day between the cut-off and today (later = scheduled event)
    bad_tab = [x for x in dates_in(tables, t.year) if x > t]
    bad_all = [x for x in dates_in(prompt, cut.year) if cut.normalize() < x <= NOW]
    assert not bad_tab and not bad_all, f"future date in prompt for {t:%d/%m}: {bad_tab or bad_all}"
    return prompt


def tool_steps(raw):
    """Every tool step agy reports in its stream (search_web, read_url, run_command, view_file, ...)."""
    out = set()
    for ln in raw.splitlines():
        if '"step_type":"tool"' in ln or '"tool_name"' in ln:
            try:
                st = json.loads(ln)["step_update"]
                out.add(f"{st.get('tool_name', '?')}#{st.get('step_index')}")
            except (ValueError, KeyError):
                out.add("unparsed tool step")
    return sorted(out)


def call(acc, prompt, model, timeout):
    raw, timed_out = agy.run_call(["agy-as", acc, "-p", prompt, "--model", model, "--output-format", "stream-json"], timeout)
    agy.drop_conversation(acc, raw)
    tools = tool_steps(raw)
    text = agy.response_of(raw)
    m = re.search(r"\[.*\]", text, re.S)
    try:
        preds = json.loads(m.group(0)) if m else []
    except ValueError:
        preds = []
    return {"account": acc, "timed_out": timed_out, "tools": tools, "text": text[-60000:], "preds": [] if tools else preds,
            "rejected": "used tools: " + ", ".join(tools) if tools else None}


def run_session(t, a, accs):
    t = pd.Timestamp(t)
    cut = cutoff_of(t)
    p_all = lib.prices(420)
    assert t in set(p_all.date), f"{t:%d/%m} is not a session in the DB"
    p = p_all[p_all.date <= t].copy()  # nothing after t reaches the prompt or the base rates
    s, base = lib.state_at(p, t), pg.base_rates(p)
    uni = [tk for tk in lib.UNIVERSE if tk in s.index]
    nw, dropped, n_news = news(t, cut)
    chunks = [uni[i:i + a.chunk] for i in range(0, len(uni), a.chunk)]
    prompts = {}
    for ch in chunks:
        prompts[tuple(ch)] = build_prompt(ch, s, t, p, base, cut, nw)
    print(f"== {t:%d/%m}: cut-off {cut:%d/%m %H:%M}, {n_news} news before cut-off ({len(dropped)} dropped for a later date),"
          f" {len(chunks)} chunks, prompt audit OK", flush=True)
    sem = {}
    for x in accs:
        sem[x] = threading.Semaphore(a.per_account)

    def run(acc, ch):
        with sem[acc]:
            return call(acc, prompts[ch], a.model, a.timeout)

    res = {}
    with cf.ThreadPoolExecutor(2 * len(chunks)) as ex:
        fut = {}
        for i, ch in enumerate(chunks):
            future = ex.submit(run, accs[i % len(accs)], tuple(ch))
            fut[future] = (tuple(ch), False)
        while fut:
            done, _ = cf.wait(fut, return_when=cf.FIRST_COMPLETED)
            for f in done:
                ch, retry = fut.pop(f)
                r = f.result()
                print(f"  {r['account']} {ch[0]}..: {len(r['preds'])}/{len(ch)}"
                      f"{' REJECTED ' + r['rejected'] if r['rejected'] else ''}{' timeout' if r['timed_out'] else ''}", flush=True)
                if retry:
                    r["retry_of"] = res[ch]["account"]
                    res[ch] = r if len(r["preds"]) > len(res[ch]["preds"]) else {**res[ch], "retry": r}
                    continue
                res[ch] = r
                if not set(ch) <= {x.get("ticker") for x in r["preds"]}:
                    alt = [x for x in accs if x != r["account"]] or accs
                    fut[ex.submit(run, alt[0], ch)] = (ch, True)
    good, late_cites = [], []
    for ch, r in res.items():
        for x in r["preds"]:
            if x.get("ticker") not in ch or x.get("label") not in lib.CLASSES or x["ticker"] in {g["ticker"] for g in good}:
                continue
            late = [d for d in dates_in(x.get("explanation") or "", cut.year) if d.normalize() > cut.normalize()]
            if late:  # listed for a manual read, not dropped (see the docstring)
                late_cites.append({"ticker": x["ticker"], "dates": [f"{d:%d/%m/%Y}" for d in late]})
            ps = []
            for k in ("p_flat", "p_down", "p_up"):
                ps.append(float(x.get(k, 0) or 0))
            tot = sum(ps) or 1.0
            good.append({"ticker": x["ticker"], "label": x["label"], "p_flat": ps[0] / tot, "p_down": ps[1] / tot,
                         "p_up": ps[2] / tot, "explanation": x.get("explanation")})
    d = os.path.join(OUT, f"{t:%Y-%m-%d}")
    os.makedirs(d, exist_ok=True)
    meta = {"session": f"{t:%Y-%m-%d}", "cutoff": f"{cut:%Y-%m-%d %H:%M}", "model": a.model, "web": False,
            "reference_only": "chạy bù 16/11/2026 sau sự cố tài khoản agy; KHÔNG chấm, không vào ledger (PROTOCOL §8)",
            "price_max_date": f"{p.date.max():%Y-%m-%d}", "n_news_before_cutoff": n_news, "news_dropped_late_date": dropped,
            "explanations_late_date_to_review": late_cites, "run_at": pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").isoformat(timespec="seconds")}
    calls = []  # every call's answer, without the parsed predictions, with the sha256 of its prompt
    for k, r in res.items():
        prompt_bytes = prompts[k].encode()
        call_info = {"tickers": list(k), "prompt_sha": __import__("hashlib").sha256(prompt_bytes).hexdigest()}
        for kk, v in r.items():
            if kk != "preds":
                call_info[kk] = v
        calls.append(call_info)
    json.dump({**meta, "calls": calls},
              open(os.path.join(d, "gemini_noweb_raw.json"), "w"), ensure_ascii=False, indent=1)
    json.dump({"system": f"gemini ({a.model}, agy, KHÔNG web, chạy bù)", **meta, "predictions": good, "n_expected": len(uni)},
              open(os.path.join(d, "gemini_noweb.json"), "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(d, "prompts.md"), "w", encoding="utf-8") as f:  # exactly what Gemini saw, for the audit
        f.write("\n\n---\n\n".join(prompts.values()))
    n_rej = sum(1 for r in res.values() if r.get("rejected") or (r.get("retry") or {}).get("rejected"))
    print(f"== {t:%d/%m}: {len(good)}/{len(uni)} kept; calls rejected for tool use: {n_rej}; "
          f"explanations mentioning a date after the cut-off (read by hand): {len(late_cites)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sessions", nargs="+")
    ap.add_argument("--model", default="gemini-3.8-flash-high")
    ap.add_argument("--accounts", default=",".join(pg.profiles()))
    ap.add_argument("--chunk", type=int, default=5)
    ap.add_argument("--per-account", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()
    accs = [x for x in a.accounts.split(",") if x and agy.usage(x)]
    assert accs, "no logged-in agy account"
    led = {e["session"] for e in lib.ledger()}
    for t in a.sessions:
        assert t in led, f"{t} is not sealed: back-fill only sessions whose live run is over"
        run_session(t, a, accs)
        time.sleep(5)


if __name__ == "__main__":
    main()
