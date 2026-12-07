"""
Phase 5b: BCTC MD&A text feature candidates (filing level).
Only `mda_text` is used: `full_summary_content` is an LLM table that repeats (and sometimes invents) the numbers.
Lexicon/form features need no fitting. Embedding PCA is fitted on filings available by the train end only.
Output: BCTC_Done/finstar/05b_bctc_text_filing.parquet (one row per filing_id).
Usage: python 05b_bctc_text_features.py [--no-embed]
"""

import argparse
import importlib.util
import os
import re
import sys
import unicodedata

import numpy as np
import pandas as pd
import yaml

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
sys.path.insert(0, os.path.join(BASE_DIR, "financial_pipeline", "src", "processing"))
from text_normalizer import TextNormalizer  # noqa: E402

_spec = importlib.util.spec_from_file_location("bctc_numeric", os.path.join(BASE_DIR, "scripts", "finstar", "05a_bctc_numeric_features.py"))
numeric = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(numeric)

LEXICON = os.path.join(BASE_DIR, "scripts", "finstar", "config", "bctc_tone_lexicon.yaml")
NUMERIC_OUT = os.path.join(BASE_DIR, "BCTC_Done", "finstar", "05a_bctc_numeric_filing.parquet")
OUTPUT = os.path.join(BASE_DIR, "BCTC_Done", "finstar", "05b_bctc_text_filing.parquet")
EMBED_MODEL = "bkai-foundation-models/vietnamese-bi-encoder"
TRAIN_END = pd.Timestamp("2024-12-31 23:59:59", tz="UTC")
N_PCS = 8

FEATURES = ["has_mda", "mda_len_log", "number_density", "mda_boilerplate", "mda_profit_dir",
            "tone_net", "uncertainty_ratio", "text_num_mismatch"]
EMBED_FEATURES = [f"mda_pc{i}" for i in range(1, N_PCS + 1)] + ["mda_sim_yoy", "mda_sim_qoq"]


def clean_text(text):
    """NFC + OCR repair (house TextNormalizer), then drop markdown, HTML and URLs. Keeps diacritics, case, numbers."""
    if not isinstance(text, str):
        return ""
    t = TextNormalizer.clean_text(text)
    t = re.sub(r"<[^>]+>|https?://\S+|www\.\S+", " ", t)
    t = re.sub(r"[*#_`|]+", " ", t)
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", t).strip())


def _phrase_regex(phrases):
    alts = sorted({p.lower() for p in phrases}, key=len, reverse=True)
    return re.compile(r"(?<!\w)(" + "|".join(map(re.escape, alts)) + r")(?!\w)", re.IGNORECASE)


class Lexicon:
    def __init__(self, path=LEXICON):
        with open(path, encoding="utf-8") as fh:
            lex = yaml.safe_load(fh)
        self.label = {}
        for cat in ("positive", "negative", "uncertainty"):
            for p in lex[cat]:
                self.label.setdefault(p.lower(), cat)
        self.tone = _phrase_regex(self.label)
        self.boiler = _phrase_regex(lex["boilerplate"])
        self.profit = _phrase_regex(lex["profit_terms"])
        self.direction = _phrase_regex(["tăng", "giảm", "sụt giảm", "suy giảm", "lỗ", "thua lỗ"])

    def features(self, text):
        words = len(text.split())
        if words == 0:
            return dict(has_mda=0.0, mda_len_log=0.0, number_density=np.nan, mda_boilerplate=np.nan,
                        mda_profit_dir=np.nan, tone_net=np.nan, uncertainty_ratio=np.nan)
        counts = {"positive": 0, "negative": 0, "uncertainty": 0}
        for hit in self.tone.finditer(text):
            counts[self.label[hit.group(1).lower()]] += 1
        profit_dir = 0.0
        for sentence in re.split(r"[.;\n]\s", text):
            if self.profit.search(sentence):
                d = self.direction.search(sentence)
                if d:
                    profit_dir = 1.0 if d.group(1).lower() == "tăng" else -1.0
                    break
        pos, neg = counts["positive"], counts["negative"]
        return dict(
            has_mda=float(len(text) > 30),
            mda_len_log=float(np.log1p(len(text))),
            number_density=len(re.findall(r"\d[\d.,]*", text)) / words,
            mda_boilerplate=float(bool(self.boiler.search(text))),
            mda_profit_dir=profit_dir,
            tone_net=(pos - neg) / (pos + neg + 1),
            uncertainty_ratio=counts["uncertainty"] / words,
        )


def text_features(filings, npat_yoy, lexicon=None):
    """filings: filing_id + mda_text. npat_yoy aligned to filings (NaN if unknown)."""
    lexicon = lexicon or Lexicon()
    clean = filings.mda_text.map(clean_text)
    f = pd.DataFrame([lexicon.features(t) for t in clean], index=filings.index)
    yoy = np.asarray(npat_yoy, dtype=float)
    known = (f.mda_profit_dir != 0) & f.mda_profit_dir.notna() & ~np.isnan(yoy) & (yoy != 0)
    # MD&A says profit went one way while the reported numbers went the other.
    f["text_num_mismatch"] = np.where(known, (np.sign(yoy) != f.mda_profit_dir).astype(float), np.nan)
    return clean, f[FEATURES]


def embed(texts, batch_size=32):
    """BKAI bi-encoder (PhoBERT based): word-segmented input, mean pooling, L2-normalised (as in phase 8 NLI eval)."""
    import torch
    import torch.nn.functional as F
    from transformers import AutoModel, AutoTokenizer
    from underthesea import word_tokenize

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(EMBED_MODEL)
    model = AutoModel.from_pretrained(EMBED_MODEL).to(device).eval()
    segmented = []
    for t in texts:
        if t:
            segmented.append(word_tokenize(t, format="text"))
        else:
            segmented.append("")
    out = []
    for i in range(0, len(segmented), batch_size):
        batch = tokenizer(segmented[i:i + batch_size], padding=True, truncation=True, max_length=256,
                          return_tensors="pt").to(device)
        with torch.no_grad():
            hidden = model(**batch).last_hidden_state
        mask = batch["attention_mask"].unsqueeze(-1).float()
        out.append(F.normalize((hidden * mask).sum(1) / mask.sum(1).clamp(min=1e-9), p=2, dim=1).cpu().numpy())
    return np.vstack(out)


def embedding_features(meta, emb, has_text):
    """meta: ticker, year, quarter, available_at (sorted like emb). PCA fitted on train-period filings only."""
    from sklearn.decomposition import PCA

    fit_rows = has_text & (meta.available_at <= TRAIN_END).to_numpy()
    pca = PCA(n_components=N_PCS, random_state=0).fit(emb[fit_rows])
    pcs = np.where(has_text[:, None], pca.transform(emb), np.nan)
    f = pd.DataFrame(pcs, columns=EMBED_FEATURES[:N_PCS], index=meta.index)

    # Cosine similarity to the same ticker's earlier MD&A ("lazy prices"): low = management changed the story.
    df = meta.copy()
    df["q"] = df.quarter.astype(str).str.extract(r"(\d)")[0].astype(int)
    df["pidx"] = df.year.astype(int) * 4 + df.q - 1
    e = np.where(has_text[:, None], emb, np.nan)
    for n, name in [(4, "mda_sim_yoy"), (1, "mda_sim_qoq")]:
        prev = np.column_stack([numeric.lag(df, e[:, j], n) for j in range(e.shape[1])])
        f[name] = np.einsum("ij,ij->i", e, prev)  # rows are unit-norm, NaN where either text is missing
    return f, pca.explained_variance_ratio_


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    args = argparse.ArgumentParser()
    args.add_argument("--no-embed", action="store_true", help="skip the BKAI embedding features")
    no_embed = args.parse_args(argv).no_embed

    raw = pd.read_parquet(numeric.DATASET, columns=["filing_id", "ticker", "year", "quarter", "mda_text"])
    versions = pd.read_parquet(numeric.VERSIONS, columns=["filing_id", "available_at"])
    num = pd.read_parquet(NUMERIC_OUT, columns=["filing_id", "npat_yoy"])
    df = (raw.merge(versions, on="filing_id", how="left", validate="one_to_one")
             .merge(num, on="filing_id", how="left", validate="one_to_one"))
    df["available_at"] = pd.to_datetime(df.available_at, utc=True)

    clean, feats = text_features(df, df.npat_yoy)
    out = pd.concat([df[["filing_id", "ticker", "year", "quarter"]], feats], axis=1)
    out["mda_clean"] = clean  # used for the Qwen prompt in phase 6
    if not no_embed:
        emb = embed(clean.tolist())
        ef, var = embedding_features(df, emb, feats.has_mda.eq(1).to_numpy())
        out = pd.concat([out, ef], axis=1)
        print("PCA explained variance:", np.round(var, 3).tolist(), "total", round(float(var.sum()), 3))
    out.to_parquet(OUTPUT, index=False)
    cols = [c for c in FEATURES + EMBED_FEATURES if c in out]
    print(f"Wrote {OUTPUT}: {out.shape}")
    print(out[cols].describe().T.round(3).to_string())
    print("NFC ok:", all(unicodedata.is_normalized("NFC", t) for t in clean),
          "| \\x00/HTML/URL left:", int(clean.str.contains(r"\x00|<[^>]+>|https?://").sum()))


if __name__ == "__main__":
    main()
