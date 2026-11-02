"""Assemble ground truth v7_bang: one train-ready row per sample for the two heads.

    python 15_v7_assemble.py [--gemini ../Data_GroundTruth/data/work/l2_full] [--local data/work/l2_local]

Per sample (79,676, keys/labels/numeric inputs copied from finstar_gt.ground_truth_v6 in the snapshot):
  - text input = fact sheet: the 6 facts chosen by 08_selector (label-free), as sent to the layer-2 writer;
  - layer-1 paragraphs gt_<modality>_vi (rule-based, every sample);
  - explanation_v7 = layer-2 text, taken only if (a) it was written from exactly this request (same facts, scenario
    and honesty flag; request hash) and (b) it passes the C1-C7 checks of 12_l2_audit.py. The first Gemini run (agy)
    first, then the extra writers in data/work/l2_local/out*.jsonl (17_l2_agy_io.py pack for the herdr Gemini
    workers, 16_l2_run_local.py for Ollama). Otherwise has_explanation = False: the explanation head is masked for that
    row (no template fallback, so the targets keep one style).
Output: data/ground_truth_v7_bang.parquet, data/GT_V7_BANG_MANIFEST.json, data/db_specs/finstar_gt_v7_bang.json
"""
import argparse
import glob
import hashlib
import importlib
import json
import os

import numpy as np
import pandas as pd

from common import ROOT, SNAP, WORK, snap, work

audit = importlib.import_module("12_l2_audit")
req_hash = importlib.import_module("16_l2_run_local").req_hash

V6_TEXT = ["text_prompt_prefix", "ground_truth_explanation", "n_tokens_prompt", "n_tokens_explanation",
           "explanation_signals_json", "tech_facts_json", "news_facts_json", "esg_facts_json"]
LAYER1 = ["gt_ohlcv_vi", "gt_market_vi", "gt_news_vi", "gt_bctc_vi", "gt_sector_vi", "gt_esg_vi", "gt_memory_vi"]
CHECKS = ["C1_structure", "C2_header", "C3_numbers", "C4_tickers", "C5_wording", "C6_length", "C7_honesty"]
GEMINI_WRITER = "agy:gemini-3.8-flash-low"


def fact_sheet(r):
    lines = [f"- ({f['goc_nhin']}; {f['chieu']}) {f['du_kien']}" for f in json.loads(r.du_kien_json)]
    return f"Mã {r.ma}, phiên {r.phien}.\n" + "\n".join(lines)


def candidates(gemini_dir, local_dir):
    """All written explanations with the hash of the request they were written from."""
    out = []
    g_req = pd.read_parquet(os.path.join(gemini_dir, "l2_requests.parquet"))
    g_req["req_hash"] = [req_hash(k, n, d) for k, n, d in zip(g_req.kich_ban, g_req.nguoc_kich_ban, g_req.du_kien_json)]
    g = pd.read_parquet(os.path.join(gemini_dir, "l2_outputs.parquet"), columns=["sample_id", "giai_thich"])
    out.append(g.merge(g_req[["sample_id", "req_hash"]], on="sample_id").assign(l2_writer=GEMINI_WRITER, prio=0))
    rows = [json.loads(x) for f in sorted(glob.glob(os.path.join(local_dir, "out*.jsonl")))
            for x in open(f, encoding="utf-8") if x.strip()]
    if rows:
        loc = pd.DataFrame(rows)
        out.append(loc[["sample_id", "giai_thich", "req_hash"]].assign(l2_writer=loc["model"], prio=1))
    return pd.concat(out, ignore_index=True)


def main(gemini_dir, local_dir):
    v6 = snap("ground_truth_v6").drop(columns=V6_TEXT)
    req = pd.read_parquet(os.path.join(WORK, "l2_full", "l2_requests.parquet"))
    req["req_hash"] = [req_hash(k, n, d) for k, n, d in zip(req.kich_ban, req.nguoc_kich_ban, req.du_kien_json)]
    l1 = work("gt_layer1")[["sample_id"] + LAYER1]
    sel = work("gt_selected")[["sample_id", "selected_facts_json", "lenses", "has_counter"]]
    sk = work("skeleton")[["sample_id", "ticker", "label_direction"]].set_index("sample_id")
    tickers = sorted(sk["ticker"].unique())

    cand = candidates(gemini_dir, local_dir).merge(req[["sample_id", "req_hash"]], on="sample_id",
                                                  suffixes=("", "_now"))
    gem_hash = cand[cand.prio == 0].set_index("sample_id")["req_hash"]
    cand = cand[cand.req_hash == cand.req_hash_now].sort_values(["sample_id", "prio"])
    q = req.set_index("sample_id")
    picked = {}
    for r in cand.itertuples():  # first candidate (by priority) that passes every check wins
        if r.sample_id in picked and picked[r.sample_id]["ok"]:
            continue
        rq = q.loc[r.sample_id]
        facts = " ".join(f["du_kien"] for f in json.loads(rq.du_kien_json))
        res = audit.audit_one(r.giai_thich, facts, int(sk.at[r.sample_id, "label_direction"]), rq.ma, rq.phien,
                              tickers, rq.kich_ban)
        audit.audit_honesty(res, r.giai_thich, bool(rq.nguoc_kich_ban))
        if r.sample_id not in picked or res["ok"]:
            picked[r.sample_id] = {**res, "explanation_v7": r.giai_thich, "l2_writer": r.l2_writer}
    exp = pd.DataFrame.from_dict(picked, orient="index").rename_axis("sample_id").reset_index()
    exp = exp[["sample_id", "explanation_v7", "l2_writer", "ok"] + CHECKS].rename(columns={"ok": "l2_audit_ok"})

    req["fact_sheet_vi"] = [fact_sheet(r) for r in req.itertuples()]
    req["facts_changed"] = req["sample_id"].map(gem_hash).ne(req["req_hash"]) & req["sample_id"].isin(gem_hash.index)
    df = (v6.merge(req[["sample_id", "kich_ban", "nguoc_kich_ban", "fact_sheet_vi", "facts_changed"]], on="sample_id",
                   validate="one_to_one")
            .merge(sel, on="sample_id", validate="one_to_one")
            .merge(l1, on="sample_id", validate="one_to_one")
            .merge(exp, on="sample_id", how="left", validate="one_to_one"))
    df["has_explanation"] = df["l2_audit_ok"].fillna(False).astype(bool)
    df.loc[~df["has_explanation"], ["explanation_v7", "l2_writer"]] = None  # masked rows carry no target text
    df["sources_json"] = df["selected_facts_json"].map(
        lambda s: json.dumps([f["source_span"] for f in json.loads(s)], ensure_ascii=False))
    assert len(df) == len(v6) == 79676 and df["sample_id"].is_unique

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B")
    n_tok = lambda xs: [len(t) for t in tok(list(xs), add_special_tokens=False)["input_ids"]]
    df["n_tokens_fact_sheet"] = n_tok(df["fact_sheet_vi"])
    df["n_tokens_explanation"] = 0
    has = df["has_explanation"]
    df.loc[has, "n_tokens_explanation"] = n_tok(df.loc[has, "explanation_v7"])

    path = os.path.join(ROOT, "data", "ground_truth_v7_bang.parquet")
    df.to_parquet(path, index=False)
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    snap_manifest = os.path.join(SNAP, "SNAPSHOT_MANIFEST.json")
    pct = lambda s: {p: int(np.percentile(s, p)) for p in (50, 95, 99)}
    total = df["n_tokens_fact_sheet"] + df["n_tokens_explanation"]
    manifest = {
        "dataset": "FinSTAR ground truth v7_bang", "rows": len(df), "cols": len(df.columns), "sha256": sha,
        "snapshot": os.path.basename(SNAP),
        "snapshot_manifest_sha256": hashlib.sha256(open(snap_manifest, "rb").read()).hexdigest(),
        "has_explanation_by_split": df.groupby("split")["has_explanation"].agg(["sum", "mean"]).round(4).to_dict("index"),
        "writer_counts": df["l2_writer"].value_counts().to_dict(),
        "facts_changed_vs_gemini_requests": int(df["facts_changed"].sum()),
        "audit_pass_rate_of_explained": {c: round(float(df.loc[has, c].mean()), 4) for c in CHECKS},
        "nguoc_kich_ban_rate_of_explained": round(float(df.loc[has, "nguoc_kich_ban"].mean()), 4),
        "tokens": {"fact_sheet": pct(df["n_tokens_fact_sheet"]), "explanation": pct(df.loc[has, "n_tokens_explanation"]),
                   "fact_sheet_plus_explanation": pct(total[has])},
    }
    json.dump(manifest, open(os.path.join(ROOT, "data", "GT_V7_BANG_MANIFEST.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    spec = {"schema": "finstar_gt",
            "schema_comment": "Ground truth / train-ready datasets built from module schemas. Owner: GroundTruth pipeline. Not touched by the finstar daily cron.",
            "tables": [{"table": "ground_truth_v7_bang", "source": path,
                        "comment": f"FinSTAR ground truth v7_bang ({len(df)} rows): v6 keys/labels/numeric + fact sheet "
                                   f"(6 selected facts) + layer-1 paragraphs + layer-2 explanation (has_explanation masks "
                                   f"the explanation head). label_direction: -1 FLAT, 0 DOWN, 1 UP. Docs: "
                                   f"Data_GroundTruth_v7_bang/README_V7_BANG.md | source sha256={sha}",
                        "types": {"ohlcv_window": "double precision[]", "macro_tabular": "double precision[]",
                                  "tabular_feature_vector": "real[]", "tabular_mask_vector": "real[]",
                                  "news_all_article_ids": "jsonb", "news_selected_article_ids": "jsonb",
                                  "news_catalyst_types": "jsonb", "selected_facts_json": "jsonb", "sources_json": "jsonb",
                                  "label_direction": "smallint"},
                        "primary_key": ["sample_id"],
                        "indexes": [["split"], ["ticker", "date"], ["has_explanation"]]}]}
    json.dump(spec, open(os.path.join(ROOT, "data", "db_specs", "finstar_gt_v7_bang.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps({k: manifest[k] for k in ("rows", "cols", "has_explanation_by_split", "writer_counts",
                                               "facts_changed_vs_gemini_requests", "tokens")}, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--gemini", default=os.path.join(ROOT, "..", "Data_GroundTruth", "data", "work", "l2_full"))
    ap.add_argument("--local", default=os.path.join(WORK, "l2_local"))
    a = ap.parse_args()
    main(a.gemini, a.local)
