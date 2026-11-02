"""Chấm sắc thái tin bằng Jev (openJev Verdict v1.4, heman10x/rlcd-modernbert-151m, zero-shot) trên tóm tắt tiếng Anh
`sum_event_en` của News V2.4 (NHAT_KY_LAPTOP.md §20b). Không train, không gọi API.

python jev_tone.py gold   ->  so với nhãn đối chứng 100 bài (data/news_tone/gold100_ref.csv)
python jev_tone.py all    ->  data/news_tone/jev_tone.parquet (mọi bài)
"""
import sys
import time

import numpy as np
import pandas as pd
import torch
from rlcd import Choice, DecisionEngine, Option

from pathlib import Path

D = Path(__file__).resolve().parent.parent / "data/news_tone"
LEVELS = {"very_positive": 2, "positive": 1, "neutral": 0, "negative": -1, "very_negative": -2}
DESC = {
    "very_positive": "very good news for the company's shareholders, such as strong profit growth beating targets, record earnings, share buybacks, or large purchases by insiders or major shareholders",
    "positive": "moderately good news for the company's shareholders",
    "neutral": "neutral or purely informational news for the company's shareholders, such as meeting schedules, record dates, or routine announcements",
    "negative": "moderately bad news for the company's shareholders",
    "very_negative": "very bad news for the company's shareholders, such as sanctions, criminal investigations, trading warnings or margin cuts, large losses or sharply falling profit, debt or bond defaults, or large sales by insiders or major shareholders",
}


def query(ticker):
    return Choice(id="tone", question=f"How does this news affect the shareholders of {ticker}?",
                  options=[Option(id=k, description=v) for k, v in DESC.items()])


def score(engine, texts, tickers):
    out = []
    for txt, tk in zip(texts, tickers):
        r = engine.evaluate(context=str(txt), queries=[query(tk)])
        res = r.results[0]
        probs = dict(res.probabilities)  # gồm cả __insufficient_evidence__ (Jev tự thêm lựa chọn từ chối)
        p = np.array([probs.get(k, 0.0) for k in LEVELS])
        p_abst = 1 - p.sum()
        out.append({"jev_argmax": list(LEVELS.values())[int(p.argmax())] if p.max() >= p_abst else 0,
                    "jev_ev": float((p / max(p.sum(), 1e-9)) @ np.array(list(LEVELS.values()))),
                    "jev_p_abstain": float(p_abst), "jev_conf": float(res.selected_probability)})
    return pd.DataFrame(out)


def main(mode):
    s = pd.read_csv(D / "summaries_en.csv")
    engine = DecisionEngine(model_name_or_path="heman10x/rlcd-modernbert-151m", device="cuda" if torch.cuda.is_available() else "cpu")
    if mode == "gold":
        g = pd.read_csv(D / "gold100_ref.csv").merge(s[["article_id", "sum_event_en"]], on="article_id")
        t0 = time.time()
        r = pd.concat([g, score(engine, g["sum_event_en"], g["ticker"])], axis=1)
        print(f"{(time.time() - t0) / len(g) * 1000:.0f} ms/bài")
        r.to_csv(D / "gold100_jev.csv", index=False)
        from scipy.stats import spearmanr
        from sklearn.metrics import cohen_kappa_score
        for ref in ("tone_ref_en", "tone_ref"):
            y = r[ref]
            print(ref, f"exact {(r.jev_argmax == y).mean():.2f} | within1 {((r.jev_argmax - y).abs() <= 1).mean():.2f} | "
                  f"kappa_w {cohen_kappa_score(y, r.jev_argmax, weights='quadratic'):.2f} | spearman(ev) {spearmanr(y, r.jev_ev).statistic:.2f} | "
                  f"sign agree {(np.sign(r.jev_argmax) == np.sign(y)).mean():.2f}")
        print(pd.crosstab(r["tone_ref_en"], r["jev_argmax"]))
    else:
        r = pd.concat([s[["article_id", "ticker"]], score(engine, s["sum_event_en"], s["ticker"])], axis=1)
        r.to_parquet(D / "jev_tone.parquet", index=False)
        print(r.describe())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "gold")
