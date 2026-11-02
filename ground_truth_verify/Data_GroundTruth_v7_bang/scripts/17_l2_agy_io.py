"""Batch I/O for layer-2 explanations written by Gemini workers in herdr panes (orchestrated by Claude).

    python 17_l2_agy_io.py make  --round r1 [--ids ids.txt] [--batch 10] [--workers worker1,worker2]
    python 17_l2_agy_io.py audit --round r1
    python 17_l2_agy_io.py pack  --round r1 [--model agy:gemini-3.8-flash-low]

make  : request batches for the samples without an accepted explanation (default: has_explanation = False in
        data/ground_truth_v7_bang.parquet), ordered val -> test -> embargo -> train, dealt round-robin into one shard
        list per worker. Layout: data/work/l2_agy/<round>/{requests/, out/, shard_<worker>.txt, meta.parquet}.
        A worker reads requests/<batch>.json and writes out/<batch>.json: [{"sample_id", "giai_thich"}, ...] in order.
audit : C1-C7 of 12_l2_audit.py on every out file; malformed files go to bad_batches.txt, failed or missing samples to
        failed_ids.txt (input of the next round), per-sample result to audited.parquet. Also flags repeated
        "Luận điểm chính" sentences (template writing) and files written outside out/ since `make`.
pack  : every parsed output of the round -> data/work/l2_local/out_agy_<round>.jsonl with the request hash, so
        15_v7_assemble.py accepts only explanations that pass C1-C7 for exactly today's request.
"""
import argparse
import importlib
import json
import os
import re

import pandas as pd

from common import ROOT, WORK

audit_mod = importlib.import_module("12_l2_audit")
req_hash = importlib.import_module("16_l2_run_local").req_hash
AGY = os.path.join(WORK, "l2_agy")
PRIO = {"val": 0, "test": 1, "embargo_1": 2, "embargo_2": 2, "train": 3}


def make(round_dir, ids, batch, workers, requests, labels):
    os.makedirs(round_dir)  # a round is never overwritten
    os.makedirs(os.path.join(round_dir, "requests"))
    os.makedirs(os.path.join(round_dir, "out"))
    rq = requests[requests["sample_id"].isin(ids)].merge(labels[["sample_id", "split"]], on="sample_id")
    rq = rq.sample(frac=1, random_state=0)
    rq = rq.assign(_p=rq["split"].map(PRIO)).sort_values("_p", kind="stable").drop(columns="_p").reset_index(drop=True)
    meta, shards = [], {w: [] for w in workers}
    for b, i in enumerate(range(0, len(rq), batch)):
        name, worker = f"batch_{b:04d}.json", workers[b % len(workers)]
        chunk = rq.iloc[i:i + batch]
        items = [{"sample_id": r.sample_id, "ma": r.ma, "phien": r.phien, "kich_ban": r.kich_ban,
                  "nguoc_kich_ban": bool(r.nguoc_kich_ban), "du_kien": json.loads(r.du_kien_json)} for r in chunk.itertuples()]
        json.dump(items, open(os.path.join(round_dir, "requests", name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        shards[worker].append(name)
        meta += [{"sample_id": r.sample_id, "split": r.split, "batch": name, "worker": worker,
                  "req_hash": req_hash(r.kich_ban, r.nguoc_kich_ban, r.du_kien_json)} for r in chunk.itertuples()]
    for w, names in shards.items():
        open(os.path.join(round_dir, f"shard_{w}.txt"), "w", encoding="utf-8").write("\n".join(names) + "\n")
    pd.DataFrame(meta).to_parquet(os.path.join(round_dir, "meta.parquet"), index=False)
    return {w: len(n) for w, n in shards.items()}, len(rq)


def read_outputs(round_dir, meta):
    """Parsed items of every out file, plus the batches whose file is not a valid answer to its request."""
    ids_of = meta.groupby("batch")["sample_id"].apply(list).to_dict()
    items, bad = [], []
    for f in sorted(os.listdir(os.path.join(round_dir, "out"))):
        if f not in ids_of:
            bad.append(f)
            continue
        try:
            got = json.load(open(os.path.join(round_dir, "out", f), encoding="utf-8"))
            if [g.get("sample_id") for g in got] != ids_of[f] or any(not str(g.get("giai_thich", "")).strip() for g in got):
                raise ValueError("sample_id order or empty text")
        except Exception:  # noqa: BLE001  malformed answer: the whole batch goes back to the queue
            bad.append(f)
            continue
        items += [{"sample_id": g["sample_id"], "giai_thich": g["giai_thich"].strip(), "batch": f} for g in got]
    return pd.DataFrame(items, columns=["sample_id", "giai_thich", "batch"]), bad


def audit(round_dir, requests, labels):
    meta = pd.read_parquet(os.path.join(round_dir, "meta.parquet"))
    out, bad = read_outputs(round_dir, meta)
    q, lab = requests.set_index("sample_id"), labels.set_index("sample_id")
    tickers = sorted(labels["ticker"].unique())
    rows = []
    for r in out.itertuples():
        rq = q.loc[r.sample_id]
        facts = " ".join(f["du_kien"] for f in json.loads(rq.du_kien_json))
        res = audit_mod.audit_one(r.giai_thich, facts, int(lab.at[r.sample_id, "label_direction"]), rq.ma, rq.phien,
                                  tickers, rq.kich_ban)
        audit_mod.audit_honesty(res, r.giai_thich, bool(rq.nguoc_kich_ban))
        thesis = re.sub(r"\d+(?:[.,/]\d+)*", "#", r.giai_thich.split("Luận điểm chính:")[-1].split("\n")[0]).strip()
        rows.append({"sample_id": r.sample_id, "batch": r.batch, **res, "thesis": thesis})
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.merge(meta[["sample_id", "worker", "split"]], on="sample_id")
        df["thesis_repeated"] = df.duplicated("thesis", keep=False) & df["thesis"].str.len().gt(0)
        df.drop(columns="thesis").to_parquet(os.path.join(round_dir, "audited.parquet"), index=False)
    done = set(out["batch"])
    ok = set(df.loc[df["ok"], "sample_id"]) if not df.empty else set()
    failed = meta[meta["batch"].isin(done | set(bad)) & ~meta["sample_id"].isin(ok)]["sample_id"]
    open(os.path.join(round_dir, "failed_ids.txt"), "w").write("\n".join(failed) + ("\n" if len(failed) else ""))
    open(os.path.join(round_dir, "bad_batches.txt"), "w").write("\n".join(bad) + ("\n" if bad else ""))
    # files a worker may have written outside its out/ folder since `make` (scratch scripts, drafts)
    t0 = os.path.getmtime(os.path.join(round_dir, "meta.parquet"))
    own = {os.path.abspath(os.path.join(round_dir, "out")), os.path.abspath(os.path.join(WORK, "l2_local"))}
    stray = [os.path.relpath(os.path.join(d, f), ROOT) for d, _, fs in os.walk(ROOT)
             if "__pycache__" not in d and not any(os.path.abspath(d).startswith(s) for s in own) for f in fs
             if os.path.getmtime(os.path.join(d, f)) > t0
             and f not in ("audited.parquet", "failed_ids.txt", "bad_batches.txt", "TASK_BOARD.md")]
    by_worker = {}
    for w, g in meta.groupby("worker"):
        a = df[df["worker"] == w] if not df.empty else df
        by_worker[w] = {"batches_done": int(g[g["batch"].isin(done)]["batch"].nunique()),
                        "batches_total": int(g["batch"].nunique()), "samples_written": len(a),
                        "pass_rate": round(float(a["ok"].mean()), 4) if len(a) else None,
                        "thesis_repeated": int(a["thesis_repeated"].sum()) if len(a) else 0}
    checks = [c for c in df.columns if c.startswith("C")] if not df.empty else []
    return {"samples_total": len(meta), "samples_written": len(df), "passed": len(ok), "failed_or_missing": len(failed),
            "bad_batches": bad, "by_worker": by_worker,
            "check_pass_rate": {c: round(float(df[c].mean()), 4) for c in checks}, "stray_files": stray[:50]}


def pack(round_dir, model, out_path):
    meta = pd.read_parquet(os.path.join(round_dir, "meta.parquet"))
    out, _ = read_outputs(round_dir, meta)
    out = out.merge(meta[["sample_id", "req_hash"]], on="sample_id")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for r in out.itertuples():
            f.write(json.dumps({"sample_id": r.sample_id, "giai_thich": r.giai_thich, "model": model,
                                "req_hash": r.req_hash}, ensure_ascii=False) + "\n")
    return len(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["make", "audit", "pack"])
    ap.add_argument("--round", required=True)
    ap.add_argument("--ids", help="one sample_id per line (make); default: rows without an accepted explanation")
    ap.add_argument("--batch", type=int, default=10)
    ap.add_argument("--workers", default="worker1,worker2")
    ap.add_argument("--model", default="agy:gemini-3.8-flash-low")
    a = ap.parse_args()
    round_dir = os.path.join(AGY, a.round)
    requests = pd.read_parquet(os.path.join(WORK, "l2_full", "l2_requests.parquet"))
    labels = pd.read_parquet(os.path.join(ROOT, "data", "ground_truth_v7_bang.parquet"),
                             columns=["sample_id", "ticker", "split", "label_direction", "has_explanation"])
    if a.cmd == "make":
        ids = ([x.strip() for x in open(a.ids, encoding="utf-8") if x.strip()] if a.ids
               else labels.loc[~labels["has_explanation"], "sample_id"].tolist())
        shards, n = make(round_dir, ids, a.batch, a.workers.split(","), requests, labels)
        print(json.dumps({"round": a.round, "samples": n, "batches_per_worker": shards}))
    elif a.cmd == "audit":
        print(json.dumps(audit(round_dir, requests, labels), ensure_ascii=False, indent=1))
    else:
        n = pack(round_dir, a.model, os.path.join(WORK, "l2_local", f"out_agy_{a.round}.jsonl"))
        print(f"packed {n} explanations -> data/work/l2_local/out_agy_{a.round}.jsonl")


if __name__ == "__main__":
    main()
