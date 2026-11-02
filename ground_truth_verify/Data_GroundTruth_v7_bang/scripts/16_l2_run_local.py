"""Layer-2 writer on the local GPU (Ollama), for samples that have no accepted Gemini explanation.

Same rules as the agy runner (worker_prompts/l2_writer.md, unchanged except the output line), one sample per call,
JSON-schema constrained output, several calls in flight. Resumable: samples already in <out>.jsonl are skipped.
    python 16_l2_run_local.py --ids ids.txt --out data/work/l2_local/out.jsonl [--model qwen3.5:9b] [--workers 4]
Output: one JSON line per sample {sample_id, giai_thich, model, seconds, eval_tokens}; failures are logged and retried
once, then left out (the assemble step treats them as "no explanation").
"""
import argparse
import hashlib
import json
import os
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

from common import ROOT, WORK

RULES = open(os.path.join(ROOT, "worker_prompts", "l2_writer.md"), encoding="utf-8").read()
RULES = RULES[:RULES.index("Output: write ONLY")] + (
    'Output: ONLY one JSON object {"sample_id": "...", "giai_thich": "..."} for the single sample below. '
    "Valid JSON (escape quotes; separate the five parts with \\n).")
SCHEMA = {"type": "object", "properties": {"sample_id": {"type": "string"}, "giai_thich": {"type": "string"}},
          "required": ["sample_id", "giai_thich"]}


def req_hash(kich_ban, nguoc_kich_ban, du_kien_json):
    """Identity of a request: an explanation is valid only for the exact facts and scenario it was written from."""
    return hashlib.md5(f"{kich_ban}|{bool(nguoc_kich_ban)}|{du_kien_json}".encode("utf-8")).hexdigest()


def request_item(row):
    return {"sample_id": row.sample_id, "ma": row.ma, "phien": row.phien, "kich_ban": row.kich_ban,
            "nguoc_kich_ban": bool(row.nguoc_kich_ban), "du_kien": json.loads(row.du_kien_json),
            "_req_hash": req_hash(row.kich_ban, row.nguoc_kich_ban, row.du_kien_json)}


def call(host, model, item, ctx, timeout):
    shown = {k: v for k, v in item.items() if not k.startswith("_")}
    body = {"model": model, "stream": False, "think": False, "format": SCHEMA,
            "options": {"temperature": 0.3, "num_ctx": ctx, "num_predict": 1200},
            "messages": [{"role": "user", "content": f"{RULES}\n\nINPUT JSON:\n{json.dumps([shown], ensure_ascii=False, indent=1)}"}]}
    req = urllib.request.Request(f"{host}/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    res = json.loads(urllib.request.urlopen(req, timeout=timeout).read())
    obj = json.loads(res["message"]["content"])
    if obj.get("sample_id") != item["sample_id"] or not obj.get("giai_thich", "").strip():
        raise ValueError("bad object")
    return {"sample_id": item["sample_id"], "giai_thich": obj["giai_thich"].strip(), "model": f"ollama:{model}",
            "req_hash": item["_req_hash"], "seconds": round(time.time() - t, 1), "eval_tokens": res.get("eval_count")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True, help="text file, one sample_id per line")
    ap.add_argument("--req", default=os.path.join(WORK, "l2_full", "l2_requests.parquet"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="qwen3.5:9b")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--ctx", type=int, default=4096)
    ap.add_argument("--timeout", type=int, default=300)
    a = ap.parse_args()
    ids = [x.strip() for x in open(a.ids, encoding="utf-8") if x.strip()]
    done = set()
    if os.path.exists(a.out):
        done = {json.loads(x)["sample_id"] for x in open(a.out, encoding="utf-8") if x.strip()}
    rq = pd.read_parquet(a.req).set_index("sample_id", drop=False).loc[[i for i in ids if i not in done]]
    items = [request_item(r) for r in rq.itertuples()]
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    lock, t0, n_ok, n_fail = threading.Lock(), time.time(), 0, 0
    print(f"{len(items)} to write ({len(done)} already done), model {a.model}, workers {a.workers}", flush=True)

    def one(item):
        for _ in (1, 2):
            try:
                return call(a.host, a.model, item, a.ctx, a.timeout)
            except Exception as e:  # noqa: BLE001  retry once, then give up on this sample
                err = repr(e)[:160]
        return {"sample_id": item["sample_id"], "error": err}

    with open(a.out, "a", encoding="utf-8") as f, ThreadPoolExecutor(a.workers) as ex:
        for fut in as_completed([ex.submit(one, it) for it in items]):
            r = fut.result()
            with lock:
                if "error" in r:
                    n_fail += 1
                    print("FAIL", r["sample_id"], r["error"], flush=True)
                    continue
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                f.flush()
                n_ok += 1
                if n_ok % 50 == 0:
                    el = time.time() - t0
                    print(f"{n_ok}/{len(items)} ok, {n_fail} fail, {el / n_ok:.2f}s/sample, "
                          f"ETA {(len(items) - n_ok) * el / n_ok / 3600:.1f}h", flush=True)
    print(f"finished: {n_ok} ok, {n_fail} fail in {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
