"""Reader for token_features_v1 / v2 (soft-token inputs of FinSTAR T1+). See ARCHITECTURE_PROPOSAL.md §6.

    store = TokenFeatures("data/token_features_v3")
    batch = collate_tokens([store[sid] for sid in sample_ids])   # dict of padded tensors

Join with finstar_train_table_v3.parquet (or v2) by sample_id (never by row order). Tensors only, no model code.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

GROUPS = ["tech", "trade", "esg", "media", "bctc", "macro", "cal"]
FACT_COLS = ["fact_metric", "fact_modality", "fact_lens", "fact_dir", "fact_value", "fact_value_mask", "fact_sal"]


class TokenFeatures:
    def __init__(self, root):
        root = Path(root)
        tf = pd.read_parquet(root / "token_features.parquet")
        self.spec = json.loads((root / "token_spec.json").read_text())
        self.index = {s: i for i, s in enumerate(tf["sample_id"])}
        self.fixed = {}
        for g in GROUPS:
            self.fixed[g] = torch.from_numpy(np.stack(tf[g]))
        for g in GROUPS:
            self.fixed[f"{g}_mask"] = torch.from_numpy(np.stack(tf[f"{g}_mask"]))
        self.ids = torch.from_numpy(tf[["ticker_id", "sector_id", "cal_dow", "cal_month"]].to_numpy(np.int64))
        self.lists = {}
        for c in ["news_idx", "news_age"] + FACT_COLS:
            self.lists[c] = tf[c].to_numpy()
        nz = np.load(root / "news_items.npz")
        self.news = {"emb": torch.from_numpy(nz["emb"].astype(np.float32)), "cat": torch.from_numpy(nz["cat"].astype(np.int64)),
                     "dir": torch.from_numpy(nz["dir"].astype(np.int64)), "num": torch.from_numpy(nz["num"]),
                     "num_mask": torch.from_numpy(nz["num_mask"])}

    def dims(self):
        """Input width of each fixed group (value and mask have the same width)."""
        return {g: self.fixed[g].shape[1] for g in GROUPS}

    def __len__(self):
        return len(self.index)

    def __getitem__(self, sample_id):
        i = self.index[sample_id]
        item = {k: v[i] for k, v in self.fixed.items()}
        item["ids"] = self.ids[i]
        ix = torch.from_numpy(self.lists["news_idx"][i].astype(np.int64))
        item.update({f"news_{k}": v[ix] for k, v in self.news.items()})
        item["news_age"] = torch.from_numpy(self.lists["news_age"][i].astype(np.int64))
        fact_tensors = {}
        for c in FACT_COLS:
            if c in ("fact_value", "fact_sal"):
                fact_dtype = np.float32
            else:
                fact_dtype = np.int64
            fact_tensors[c] = torch.from_numpy(self.lists[c][i].astype(fact_dtype))
        item.update(fact_tensors)
        return item


def _pad(seqs, n):
    """List of [len_i, ...] tensors -> ([B, n, ...] zero-padded, [B, n] bool, True = real item)."""
    item_shape = tuple(seqs[0].shape[1:])
    out = torch.zeros((len(seqs), n) + item_shape, dtype=seqs[0].dtype)
    real = torch.zeros(len(seqs), n, dtype=torch.bool)
    for b, s in enumerate(seqs):
        k = min(len(s), n)
        out[b, :k], real[b, :k] = s[:k], True
    return out, real


def collate_tokens(items, max_news=16, max_facts=64):
    """News are newest first, so truncation keeps the most recent articles; facts keep layer-1 order."""
    batch = {}
    for k in items[0]:
        if not k.startswith(("news_", "fact_")):
            batch[k] = torch.stack([it[k] for it in items])
    for k in [k for k in items[0] if k.startswith("news_")]:
        batch[k], batch["news_real"] = _pad([it[k] for it in items], max_news)
    for k in FACT_COLS:
        batch[k], batch["fact_real"] = _pad([it[k] for it in items], max_facts)
    return batch
