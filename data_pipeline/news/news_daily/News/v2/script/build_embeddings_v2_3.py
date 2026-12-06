#!/usr/bin/env python3
"""
Tạo embedding bge-m3 cho toàn bộ canonical news V2.2 (V2.3, Phase 6).
Lý do đổi BKAI -> bge-m3: process/phase_6_embedding_upgrade_and_reclustering/PHASE_6_REPORT.md.

Công thức giữ đúng như lúc đánh giá (eval/embed_cluster_2026-10-21/scripts/e2.py), để ngưỡng
gom cụm 0.787 còn đúng nghĩa:
- văn bản: "title. sum_event_vi" (như build_embeddings_v2_2.py), không tách từ
- BAAI/bge-m3 (revision 5617a9f6), fp16, max 512 token, CLS pooling, chuẩn hoá L2
- lô 64 bài sắp theo độ dài chuỗi; lưu giá trị float16 (đổi sang float32 khi ghi, không mất mát)

Đầu vào:  data_v2_2/full_canonical_news_v2_2.parquet
Đầu ra:   data_v2_3/embeddings_bgem3_v2_3.npz (keys: article_id, emb [N, 1024] float32)
Kiểm:     nếu có X_bgem3.npy của lần đánh giá (USB), so cosine từng dòng.
"""

import logging
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from transformers import AutoModel, AutoTokenizer

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)

BASE_DIR = Path(__file__).resolve().parent.parent
CANONICAL_PATH = BASE_DIR / "data_v2_2" / "full_canonical_news_v2_2.parquet"
OUTPUT_NPZ_PATH = BASE_DIR / "data_v2_3" / "embeddings_bgem3_v2_3.npz"
BENCH_DIR = Path(os.environ.get("FINSTAR_EMBED_BENCH", Path.home() / "finstar_runs" / "embed_bench_2026-10-21"))
BENCH_EMB_PATH = BENCH_DIR / "X_bgem3.npy"

MODEL_ID = "BAAI/bge-m3"
MODEL_REVISION = "5617a9f61b028005a4858fdac845db406aefb181"
LOCAL_MODEL_DIRS = [
    Path(os.environ.get("FINSTAR_BGE_M3_DIR", Path.home() / "models" / "bge-m3")),
]
MAX_LEN = 512
BATCH_SIZE = 64
EMB_DIM = 1024


def get_model_identifier() -> str:
    for c in LOCAL_MODEL_DIRS:
        if (c / "pytorch_model.bin").exists() or (c / "model.safetensors").exists():
            logging.info(f"Using local model dir: {c}")
            return str(c)
    from huggingface_hub import snapshot_download
    return snapshot_download(MODEL_ID, revision=MODEL_REVISION)


def embedding_texts(df: pd.DataFrame) -> list:
    """Như build_embeddings_v2_2.py:60-68."""
    texts = []
    for _, r in df.iterrows():
        title = str(r.get("title", "") or "")
        ev_vi = str(r.get("sum_event_vi", "") or "")
        if ev_vi and ev_vi.lower() not in ("none", "nan", "<na>"):
            texts.append(f"{title}. {ev_vi}")
        else:
            texts.append(title)
    return texts


def load_model(device: str, model_ident: str = None):
    """(tokenizer, model): fp16 trên GPU, fp32 trên CPU."""
    model_ident = model_ident or get_model_identifier()
    tok = AutoTokenizer.from_pretrained(model_ident)
    dtype = torch.float16 if device.startswith("cuda") else torch.float32
    return tok, AutoModel.from_pretrained(model_ident, dtype=dtype).to(device).eval()


def encode(texts: list, device: str, model_ident: str = None, batch_size: int = BATCH_SIZE, model=None) -> np.ndarray:
    """bge-m3 CLS + L2, lô sắp theo độ dài. Trả float32 (giá trị float16).
    model = (tokenizer, model) đã nạp sẵn (News/daily giữ model giữa các lần gọi); None -> nạp mới."""
    tok, mod = model or load_model(device, model_ident)
    out = np.zeros((len(texts), EMB_DIM), np.float16)
    order = np.argsort([len(t) for t in texts])
    with torch.no_grad():
        for s in range(0, len(texts), batch_size):
            ix = order[s : s + batch_size]
            inp = tok([texts[i] for i in ix], padding=True, truncation=True, max_length=MAX_LEN,
                      return_tensors="pt").to(device)
            h = mod(**inp).last_hidden_state.float()
            out[ix] = F.normalize(h[:, 0], dim=1).cpu().numpy()
    return out.astype(np.float32)


def main():
    logging.info(f"Reading canonical dataset from: {CANONICAL_PATH}")
    df = pd.read_parquet(CANONICAL_PATH, columns=["article_id", "title", "sum_event_vi"])
    n_total = len(df)
    logging.info(f"Loaded {n_total:,} rows.")

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    logging.info(f"Computation device: {device}")
    t0 = time.time()
    embs = encode(embedding_texts(df), device)
    logging.info(f"Embedded {n_total:,} articles in {time.time() - t0:.0f}s")
    article_ids = df["article_id"].to_numpy(dtype=np.int64)

    OUTPUT_NPZ_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUTPUT_NPZ_PATH, article_id=article_ids, emb=embs)
    logging.info(f"Saved {OUTPUT_NPZ_PATH} (article_id: {article_ids.shape}, emb: {embs.shape})")

    logging.info("=== VALIDATION CHECKS ===")
    assert len(article_ids) == 39397 and len(np.unique(article_ids)) == 39397, "article_id count/unique"
    assert not np.isnan(embs).any(), "NaN in embeddings"
    norms = np.linalg.norm(embs, axis=1)
    assert np.abs(norms - 1.0).max() < 1e-2, f"norm range {norms.min()}..{norms.max()}"
    logging.info("Check 1 PASSED: 39,397 unique rows, no NaN, L2-normalised.")

    if BENCH_EMB_PATH.exists():
        ref = np.load(BENCH_EMB_PATH).astype(np.float32)
        cos = np.sum(embs * ref, axis=1) / (np.linalg.norm(embs, axis=1) * np.linalg.norm(ref, axis=1))
        logging.info(f"Check 2: cosine vs evaluation embeddings: min={cos.min():.6f} mean={cos.mean():.6f}; "
                     f"bit-identical rows {np.mean(np.all(embs == ref, axis=1)):.4f}")
    else:
        logging.warning(f"Evaluation embeddings not found ({BENCH_EMB_PATH}); skip check 2.")


if __name__ == "__main__":
    main()
