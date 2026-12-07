"""Claude (Claude Code CLI, headless, web search allowed) predicts + explains session t for the 47 tickers.

    python predict_claude.py 2026-10-22 [--model claude-opus-5-5]
Writes predictions/<t>/claude.json (+ claude_raw.json: the CLI's JSON result, kept as evidence).
Tools: WebSearch and WebFetch only (no shell, no file access); the prompt is prompts/agent_daily.md.
"""
import argparse
import json
import os
import re
import subprocess
import time

import pandas as pd

import lib


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--timeout", type=int, default=5400)
    ap.add_argument("--test", type=int, default=0, help="only the first N tickers, written to predictions_test/ (not sealed)")
    a = ap.parse_args()
    t = pd.Timestamp(a.session)
    p = lib.prices()
    s = lib.state_at(p, p.date.max())
    rows = ["| mã | giá đóng cửa | nguong_% |", "|---|---|---|"]
    uni = [tk for tk in lib.UNIVERSE if tk in s.index][:a.test or None]
    rows += [f"| {tk} | {s.at[tk, 'close']:,.0f} | {s.at[tk, 'band']:.2f} |" for tk in uni]
    tmpl = open(os.path.join(lib.HERE, "prompts", "claude_daily.md"), encoding="utf-8").read()
    price_date = p.date.max()
    n_tickers = len(rows) - 2  # minus the two header rows
    prompt = tmpl.format(session=f"{t:%d/%m/%Y}", price_date=f"{price_date:%d/%m/%Y}", table="\n".join(rows),
                         n=n_tickers)
    out = os.path.join(lib.HERE, "predictions_test" if a.test else "predictions", f"{t:%Y-%m-%d}")
    os.makedirs(out, exist_ok=True)
    cwd = os.path.join(lib.HERE, "work_empty")
    os.makedirs(cwd, exist_ok=True)
    t0 = time.time()
    r = subprocess.run(["claude", "-p", prompt, "--model", a.model, "--output-format", "json",
                        "--allowedTools", "WebSearch", "WebFetch",
                        "--disallowedTools", "Bash", "Edit", "Write", "Read", "Glob", "Grep", "NotebookEdit", "Agent"],
                       cwd=cwd, capture_output=True, text=True, timeout=a.timeout)
    raw = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {"stdout": r.stdout, "stderr": r.stderr[-3000:]}
    wall_s = round(time.time() - t0)
    raw.update(model=a.model, wall_s=wall_s, prompt=prompt)
    json.dump(raw, open(os.path.join(out, "claude_raw.json"), "w"), ensure_ascii=False, indent=1)
    text = raw.get("result", "")
    m = re.search(r"\[.*\]", text, re.S)
    preds = json.loads(m.group(0)) if m else []
    good = []
    for x in preds:
        if x.get("ticker") in lib.UNIVERSE and x.get("label") in lib.CLASSES:
            ps = []
            for k in ("p_flat", "p_down", "p_up"):
                ps.append(float(x.get(k, 0) or 0))
            tot = sum(ps) or 1.0
            good.append({"ticker": x["ticker"], "label": x["label"], "p_flat": ps[0] / tot, "p_down": ps[1] / tot,
                         "p_up": ps[2] / tot, "explanation": x.get("explanation")})
    json.dump({"system": f"claude ({a.model}, web)", "session": f"{t:%Y-%m-%d}", "predictions": good,
               "n_expected": len(uni), "wall_s": raw["wall_s"], "cost_usd": raw.get("total_cost_usd")},
              open(os.path.join(out, "claude.json"), "w"), ensure_ascii=False, indent=1)
    if good:
        labels = []
        for g in good:
            labels.append(g["label"])
        label_counts = pd.Series(labels).value_counts().to_dict()
    else:
        label_counts = "NONE (see claude_raw.json)"
    print(f"claude: {len(good)}/{len(uni)} valid predictions in {raw['wall_s']} s;", label_counts)


if __name__ == "__main__":
    main()
