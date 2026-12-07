"""Embed câu dữ kiện (phrase_vi) không phải tin tức bằng bge-m3 (BAAI/bge-m3, sentence-transformers, GPU). Chỉ train + val.

Ollama bge-m3 bị sập ngay lô đầu (21/10), nên dùng bản HF.

python exp_text_v2/embed_facts.py  ->  exp_text_v2/phrase_emb.npz (phrases, emb [n, 1024] đã chuẩn hoá L2)
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from finstar_train import data  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phrase_emb.npz")
MODEL, BS = "BAAI/bge-m3", 128
NEWS = "news"  # tin tức đang được nhóm xử lý lại: không dùng


def facts(splits=("train", "val")):
    """Mọi dữ kiện trong fact sheet (selected_facts_json), 1 dòng / dữ kiện."""
    df = data.load(["selected_facts_json"], splits=splits)
    rows = []
    for sid, s in zip(df["sample_id"], df["selected_facts_json"]):
        for f in json.loads(s):
            rows.append((sid, f.get("modality"), f.get("metric"), f.get("direction"), f.get("salience"), f.get("value"),
                         f.get("phrase_vi")))
    return pd.DataFrame(rows, columns=["sample_id", "mod", "metric", "dir", "sal", "value", "phrase"])


def embed(texts, _m={}):
    if not _m:
        from sentence_transformers import SentenceTransformer
        _m["m"] = SentenceTransformer(MODEL, device="cuda")
    return _m["m"].encode(list(texts), batch_size=BS, normalize_embeddings=True, convert_to_numpy=True).astype(np.float32)


def main():
    F = facts()
    ph = sorted(F.loc[F["mod"] != NEWS, "phrase"].dropna().unique())
    print(f"{len(ph)} câu khác nhau (bỏ tin)", flush=True)
    t0 = time.time()
    E = embed(ph)
    assert E.shape == (len(ph), 1024) and np.isfinite(E).all()
    np.savez(OUT, phrases=np.asarray(ph, dtype=object), emb=E)
    print(f"DONE {E.shape} {time.time() - t0:.0f}s -> {OUT}", flush=True)


if __name__ == "__main__":
    main()
