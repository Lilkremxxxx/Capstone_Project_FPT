"""ground_truth_final = ground truth v6 (labels, numeric inputs) + layer 2 version (v7/v8) + derived columns.

    python 17_build_final.py --validate            # rebuild the v7 final, compare with the DB export (must match)
    GT_WORK=work_news_v2_3 python 17_build_final.py --version v8     # -> data/ground_truth_final_v8.parquet

The original builder (ground_truth_verify/GT_FINAL/build_final.py) is not in this repo; this script reproduces the
table finstar_gt.ground_truth_final (Training_model/data/finstar_train_table.parquet, export_gt_final.py) cell for
cell from v6 + v7 (checked by --validate). Derived columns:
  fact_sheet_vi            "Mã <ticker>, phiên <dd/mm/yyyy>." + one line "- (<góc nhìn>; <chiều>) <dữ kiện>" per
                           layer-2 input item (l2_input_json): the text input of both heads
  n_tokens_fact_sheet      Qwen2.5 tokens of fact_sheet_vi
  n_tokens_explanation     Qwen2.5 tokens of explanation_vi
  extra_word_not_in_facts  explanation_vi uses one of EXTRA_TERMS that fact_sheet_vi does not contain
  head2_mask               audit_ok and not a template and n_tokens_fact_sheet + n_tokens_explanation <= 960
                           (head-2 loss mask: the input + target fit the training sequence)
v6 columns are chosen as in 05_package.package (which also writes manifests/specs, so it is not called here).
"""
import argparse
import json
import os
import re

import numpy as np
import pandas as pd

from common import ROOT, WORK

V6_KEYS = ["sample_id", "ticker", "date", "split", "label_direction", "excess_return_5d", "forward_return_5d",
           "prediction_at"]
MODEL_ARRAYS = ["ohlcv_window", "tabular_feature_vector", "tabular_mask_vector", "macro_tabular"]
V6_JSON = ["news_all_article_ids", "news_selected_article_ids", "news_catalyst_types"]
L2_COLS = ["explanation_vi", "explanation_source", "audit_ok", "audit_failed", "n_words", "nguoc_kich_ban", "kich_ban",
           "l2_input_json", "selected_facts_json", "lenses", "has_counter", "n_selected", "gt_ohlcv_vi", "n_facts_ohlcv",
           "gt_market_vi", "n_facts_market", "gt_news_vi", "n_facts_news", "gt_bctc_vi", "n_facts_bctc", "gt_sector_vi",
           "n_facts_sector", "gt_esg_vi", "n_facts_esg", "gt_memory_vi", "n_facts_memory", "facts_all_json"]
EXTRA_TERMS = ["kỳ vọng", "thoái vốn", "chốt lời", "bắt đáy", "đầu cơ"]
MAX_TOKENS = 960
EXPORT = os.path.join(os.path.dirname(ROOT), "Training_model", "data", "finstar_train_table.parquet")


def v6_columns(g):
    """05_package.package column choice, minus the v6 text target (dropped in the final table)."""
    bctc = [c for c in g.columns if c.startswith("bctc_") and c not in ("bctc_prompt_vi", "bctc_pillar_vi")]
    raw = [c for c in g.columns if c.startswith("raw_")]
    news = ["news_n_articles_5s"] + [c for c in g.columns if c.startswith("media_")]
    esg = [c for c in g.columns if c.startswith("esg_") and c not in ("esg_pillar_vi", "esg_prompt_vi", "esg_facts_json")]
    out = g[V6_KEYS + MODEL_ARRAYS + bctc + raw + news + esg + V6_JSON].copy()
    out["date"] = pd.to_datetime(out["date"]).dt.date
    esg_sessions = []
    for d in pd.to_datetime(out["esg_effective_session"]):
        if pd.notna(d):
            esg_sessions.append(d.date())
        else:
            esg_sessions.append(None)
    out["esg_effective_session"] = esg_sessions
    return out


def grams(text):
    w = re.findall(r"\w+", text.lower())
    return set(w) | {a + " " + b for a, b in zip(w, w[1:])}


def fact_sheet(r):
    items = json.loads(r.l2_input_json) if isinstance(r.l2_input_json, str) else r.l2_input_json
    return f"Mã {r.ticker}, phiên {pd.Timestamp(r.date):%d/%m/%Y}.\n" + "\n".join(
        f"- ({it['goc_nhin']}; {it['chieu']}) {it['du_kien']}" for it in items)


def build(v6_path, l2_path):
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B")
    g = v6_columns(pd.read_parquet(v6_path))
    l2 = pd.read_parquet(l2_path, columns=["sample_id"] + L2_COLS)
    df = g.merge(l2, on="sample_id", how="inner", validate="one_to_one")
    assert len(df) == len(g) == len(l2)
    df["fact_sheet_vi"] = [fact_sheet(r) for r in df.itertuples()]
    df["n_tokens_fact_sheet"] = [len(x) for x in tok(df["fact_sheet_vi"].tolist())["input_ids"]]
    df["n_tokens_explanation"] = [len(x) for x in tok(df["explanation_vi"].tolist())["input_ids"]]
    df["extra_word_not_in_facts"] = [any(t in grams(e) and t not in grams(f) for t in EXTRA_TERMS)
                                     for e, f in zip(df["explanation_vi"], df["fact_sheet_vi"])]
    df["head2_mask"] = (df["audit_ok"].astype(bool) & (df["explanation_source"] != "template")
                        & (df["n_tokens_fact_sheet"] + df["n_tokens_explanation"] <= MAX_TOKENS))
    return df


def _obj(v):
    """Storage-neutral value: JSON text and arrays -> python lists, NaN/None -> None."""
    if isinstance(v, np.ndarray):
        if v.dtype == object:
            obj_list = []
            for x in v.tolist():
                obj_list.append(_obj(x))
            v = obj_list
        else:
            v = v.tolist()
    if isinstance(v, str) and v[:1] in "[{":
        try:
            v = json.loads(v)
        except ValueError:
            pass
    if isinstance(v, float) and np.isnan(v):
        return None
    if isinstance(v, list):
        return [_obj(x) for x in v]
    return v


def same(a, b):
    """Value equality across storage differences of the DB export (arrays as lists, dates, JSON text)."""
    if len(a) != len(b):
        return False
    if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
        return bool(np.isclose(a.astype(float), b.astype(float), equal_nan=True).all())
    for x, y in zip(a, b):
        x, y = _obj(x), _obj(y)
        if isinstance(x, list) or isinstance(y, list):
            try:
                if not np.allclose(np.asarray(x, dtype=float), np.asarray(y, dtype=float), equal_nan=True):
                    return False
                continue
            except (TypeError, ValueError):
                pass
        # value equality (jsonb stores -0.0 as 0, key order differs); text form only as fallback
        if x != y and json.dumps(x, ensure_ascii=False, sort_keys=True, default=str) != json.dumps(y, ensure_ascii=False, sort_keys=True, default=str):
            return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--version", default="v8")
    a = ap.parse_args()
    if a.validate:
        df = build(os.path.join(ROOT, "data", "work", "ground_truth_v6.parquet"),
                   os.path.join(ROOT, "data", "ground_truth_v7.parquet"))
        ref = pd.read_parquet(EXPORT)
        assert list(df.columns) == list(ref.columns), ([c for c in df.columns if c not in ref.columns],
                                                       [c for c in ref.columns if c not in df.columns])
        ref = ref.set_index("sample_id").loc[df["sample_id"]].reset_index()
        bad = [c for c in df.columns if not same(df[c].reset_index(drop=True), ref[c].reset_index(drop=True))]
        print("columns differing from the DB export:", bad or "none", f"({len(df.columns)} columns, {len(df)} rows)")
        assert not bad
        return
    out = build(os.path.join(WORK, "ground_truth_v6.parquet"), os.path.join(ROOT, "data", f"ground_truth_{a.version}.parquet"))
    path = os.path.join(ROOT, "data", f"ground_truth_final_{a.version}.parquet")
    out.to_parquet(path, index=False, row_group_size=5000)
    print(out.shape, "->", path, "| head2_mask", int(out.head2_mask.sum()), "| extra_word", int(out.extra_word_not_in_facts.sum()))


if __name__ == "__main__":
    main()
