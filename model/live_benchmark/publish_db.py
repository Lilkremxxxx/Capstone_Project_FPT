"""Publish the live benchmark to the team DB (schema `benchmark` on fin_cap, minipc) for the website.

    python publish_db.py          # run by night.sh after score.py; idempotent
Tables (the website only reads them):
  benchmark.sessions          one row per sealed session: sealed_at, ledger hashes (proof nothing changed later)
  benchmark.predictions       (session, ticker, system): label, p_flat/p_down/p_up, explanation, started_at, file sha256.
                              Insert-only: a sealed prediction is never updated, except a null explanation
                              filled from a backfill-sealed team_h2_raw.json (PROTOCOL §8, 27/10).
  benchmark.outcomes          (session, ticker): realised 5-session return, excess, sigma, v4 label, end date
  benchmark.scores_session    (session, system): n, acc, mcc, f1_macro, auc_updown, logloss, missing
  benchmark.scores_cumulative (system): pooled metrics + MCC CI (bootstrap by session)
  benchmark.scores_paired     (system, baseline): paired Δaccuracy / Δlog-loss with CI (pre-registered primary endpoint)
  benchmark.v_compare         view: gemini vs team side by side per (session, ticker), with the outcome
  benchmark.gemini_backfill   (session, ticker): reference back-fill, Gemini WITHOUT web, for sessions whose live Gemini
                              run failed (10-13/11/2026, PROTOCOL §8). Never scored, not sealed: rebuilt each run from
                              predictions_backfill/<t>/gemini_noweb.json.
Derived tables (outcomes, scores_*) are rebuilt in one transaction each run. Never write to schema `finstar`
(the minipc OHLCV cron drops and rebuilds it).
"""
import glob
import json
import os
import subprocess

import pandas as pd

import lib

LOAD = os.path.join(lib.HERE, "db_load")
SCHEMA_NAME = os.environ.get("BENCH_SCHEMA", "benchmark")  # override only for tests
MINI_DIR = os.environ.get("LB_REMOTE_DIR", "~/FPT_Capstone/live_benchmark") + "/db_load"  # trên máy chủ, shell mở ~
SCHEMA = """
create schema if not exists benchmark;
create table if not exists benchmark.sessions (session date primary key, sealed_at timestamptz, files jsonb);
create table if not exists benchmark.predictions (
  session date, ticker text, system text, label text, p_flat real, p_down real, p_up real, explanation text,
  started_at timestamptz, file_sha256 text, primary key (session, ticker, system));
create table if not exists benchmark.outcomes (
  session date, ticker text, end_date date, fwd_pct real, excess_pct real, sigma_pct real, label text,
  primary key (session, ticker));
create table if not exists benchmark.scores_session (
  session date, system text, n int, missing int, acc real, mcc real, f1_macro real, auc_updown real, logloss real,
  primary key (session, system));
create table if not exists benchmark.scores_cumulative (
  system text primary key, n_sessions int, n int, acc real, mcc real, mcc_lo real, mcc_hi real, f1_macro real,
  auc_updown real, logloss real, updated_at timestamptz default now());
create table if not exists benchmark.scores_paired (
  system text, baseline text, n_sessions int, d_acc real, d_acc_lo real, d_acc_hi real, d_logloss real,
  d_logloss_lo real, d_logloss_hi real, updated_at timestamptz default now(), primary key (system, baseline));
create table if not exists benchmark.gemini_backfill (
  session date, ticker text, label text, p_flat real, p_down real, p_up real, explanation text, cutoff timestamptz,
  run_at timestamptz, note text, primary key (session, ticker));
create or replace view benchmark.v_compare as
  select o.session, o.ticker, o.label as outcome, o.excess_pct,
         g.label as agent_label, g.p_up as agent_p_up, g.p_down as agent_p_down, g.p_flat as agent_p_flat,
         g.explanation as agent_explanation,
         t.label as team_label, t.p_up as team_p_up, t.p_down as team_p_down, t.p_flat as team_p_flat,
         t.explanation as team_explanation
  from (select distinct session, ticker from benchmark.predictions) k
  left join benchmark.outcomes o using (session, ticker)
  left join benchmark.predictions g on g.session = k.session and g.ticker = k.ticker and g.system = 'gemini'
  left join benchmark.predictions t on t.session = k.session and t.ticker = k.ticker and t.system = 'team';
"""


def frames():
    led = lib.ledger()
    sess_rows = []
    for e in led:
        sess_rows.append({"session": e["session"], "sealed_at": e["sealed_at"], "files": json.dumps(e["files"])})
    sess = pd.DataFrame(sess_rows, columns=["session", "sealed_at", "files"])
    rows = []
    for e in led:
        for f, sha in e["files"].items():
            if f.endswith("_raw.json"):
                continue
            js = json.load(open(os.path.join(lib.HERE, "predictions", e["session"], f)))
            for x in js["predictions"]:
                rows.append({"session": e["session"], "ticker": x["ticker"], "system": f[:-5], "label": x["label"],
                             "p_flat": x["p_flat"], "p_down": x["p_down"], "p_up": x["p_up"],
                             "explanation": x.get("explanation"), "started_at": js.get("started_at"), "file_sha256": sha})
    for e in led:  # lời giải thích head 2 niêm phong bổ sung riêng cho phiên team.json đã niêm phong (PROTOCOL §8, 27/10)
        if "team_h2_raw.json" in e["files"]:
            js = json.load(open(os.path.join(lib.HERE, "predictions", e["session"], "team_h2_raw.json")))
            ex = {x["ticker"]: x["explanation"] for x in js["predictions"]}
            for r in rows:
                if r["session"] == e["session"] and r["system"] == "team":
                    r["explanation"] = ex[r["ticker"]]
    pred = pd.DataFrame(rows, columns=["session", "ticker", "system", "label", "p_flat", "p_down", "p_up", "explanation",
                                       "started_at", "file_sha256"])
    sc = os.path.join(lib.HERE, "scores")
    rd = lambda n, cols: pd.read_csv(os.path.join(sc, n)) if os.path.exists(os.path.join(sc, n)) else pd.DataFrame(columns=cols)
    out = rd("outcomes.csv", ["ticker", "fwd", "excess", "sigma", "label", "end_date", "session"])
    out = out.rename(columns={"fwd": "fwd_pct", "excess": "excess_pct", "sigma": "sigma_pct"})[
        ["session", "ticker", "end_date", "fwd_pct", "excess_pct", "sigma_pct", "label"]]
    per = rd("per_session.csv", ["session", "system", "missing", "n", "acc", "mcc", "f1_macro", "auc_updown", "logloss"])[
        ["session", "system", "n", "missing", "acc", "mcc", "f1_macro", "auc_updown", "logloss"]]
    cum = rd("cumulative.csv", ["system", "n_sessions", "n", "acc", "mcc", "mcc_lo", "mcc_hi", "f1_macro", "auc_updown", "logloss"])[
        ["system", "n_sessions", "n", "acc", "mcc", "mcc_lo", "mcc_hi", "f1_macro", "auc_updown", "logloss"]]
    par = rd("paired.csv", ["system", "baseline", "n_sessions", "d_acc", "d_acc_lo", "d_acc_hi", "d_logloss", "d_logloss_lo",
                            "d_logloss_hi"])
    bf = []
    for f in sorted(glob.glob(os.path.join(lib.HERE, "predictions_backfill", "*", "gemini_noweb.json"))):
        js = json.load(open(f))
        for x in js["predictions"]:
            bf.append({"session": js["session"], "ticker": x["ticker"], "label": x["label"], "p_flat": x["p_flat"],
                       "p_down": x["p_down"], "p_up": x["p_up"], "explanation": x.get("explanation"),
                       "cutoff": js["cutoff"] + "+07", "run_at": js["run_at"], "note": js["reference_only"]})
    bf = pd.DataFrame(bf, columns=["session", "ticker", "label", "p_flat", "p_down", "p_up", "explanation", "cutoff", "run_at",
                                   "note"])
    return {"sessions": sess, "predictions": pred, "outcomes": out, "scores_session": per, "scores_cumulative": cum,
            "scores_paired": par, "gemini_backfill": bf}


def main():
    os.makedirs(LOAD, exist_ok=True)
    F = frames()
    for name, df in F.items():
        df.to_csv(os.path.join(LOAD, f"{name}.csv"), index=False)
    cols = {n: ",".join(df.columns) for n, df in F.items()}
    sql = [SCHEMA, "begin;"]
    for n in F:
        sql.append(f"create temp table s_{n} (like benchmark.{n} including defaults) on commit drop;")
        sql.append(f"\\copy s_{n} ({cols[n]}) from '/tmp/bench_load/{n}.csv' csv header")
    sql += ["insert into benchmark.sessions select * from s_sessions on conflict (session) do nothing;",
            "insert into benchmark.predictions select * from s_predictions on conflict do nothing;",
            # chỉ điền explanation đang trống (team_h2_raw.json niêm phong bổ sung, PROTOCOL §8 27/10); không ghi đè
            "update benchmark.predictions p set explanation = s.explanation from s_predictions s where p.session = s.session "
            "and p.ticker = s.ticker and p.system = s.system and p.explanation is null and s.explanation is not null;"]
    for n in ("outcomes", "scores_session", "scores_cumulative", "scores_paired", "gemini_backfill"):
        sql += [f"delete from benchmark.{n};", f"insert into benchmark.{n} select * from s_{n};"]
    sql += ["commit;", "select 'predictions', count(*) from benchmark.predictions union all "
            "select 'sessions', count(*) from benchmark.sessions union all select 'outcomes', count(*) from benchmark.outcomes;"]
    sql_text = "\n".join(sql)
    sql_text = sql_text.replace("benchmark.", SCHEMA_NAME + ".")
    sql_text = sql_text.replace("create schema if not exists benchmark;", f"create schema if not exists {SCHEMA_NAME};")
    open(os.path.join(LOAD, "load.sql"), "w").write(sql_text + "\n")
    subprocess.run(["ssh", "minipc", f"mkdir -p {MINI_DIR}"], check=True)
    subprocess.run(["rsync", "-a", "--delete", LOAD + "/", f"minipc:{MINI_DIR}/"], check=True)
    cmd = (f"cd ~/FPT_Capstone && set -a && . ./.env && set +a && docker exec postgres rm -rf /tmp/bench_load && "
           f"docker cp {MINI_DIR} postgres:/tmp/bench_load && "
           "docker exec -e PGPASSWORD=\"$PG_PASSWORD\" postgres psql -v ON_ERROR_STOP=1 -At -U \"$PG_USER\" -d fin_cap "
           "-f /tmp/bench_load/load.sql")
    r = subprocess.run(["ssh", "minipc", cmd], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("DB load failed:\n" + r.stderr[-2000:])
    print("benchmark schema updated:", " ".join(r.stdout.split()))


if __name__ == "__main__":
    main()
