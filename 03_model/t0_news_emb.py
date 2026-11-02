"""B3 bước 1: embedding tin tức theo mẫu cho thử nghiệm CH2 rẻ (embedding chữ -> LightGBM).

Mỗi mẫu: trung bình `news.news_embeddings.emb` (768 chiều) của các bài trong `news_all_article_ids` (cửa sổ 5 phiên, đã qua
kiểm rò rỉ khi dựng GT). PCA 32 chiều fit **chỉ trên train**. Mẫu không có tin: 0 và has_news = 0.
DB fin_cap đọc ở chế độ read-only; thông tin đăng nhập lấy từ BCTC_Crawler/.env (không in ra).

python t0_news_emb.py   ->  runs/t0/news_emb_pca32.parquet
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2
from sklearn.decomposition import PCA

from finstar_train import data

ENV = Path(data.TRAIN_DIR).parent / "BCTC_Crawler" / ".env"
N_PCA = 32


def connect():
    env = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    conn = psycopg2.connect(host=env["PG_HOST"], port=env["PG_PORT"], user=env["PG_USER"], password=env["PG_PASSWORD"],
                            dbname=env.get("PG_DATABASE"))
    conn.set_session(readonly=True)
    return conn


def main():
    df = data.load(["news_all_article_ids"])
    ids = [json.loads(s) if isinstance(s, str) else [] for s in df["news_all_article_ids"]]
    uniq = sorted({int(i) for x in ids for i in x})
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT article_id, emb::text FROM news.news_embeddings WHERE article_id = ANY(%s)", (uniq,))
        emb = {int(a): np.asarray(json.loads(e), dtype=np.float32) for a, e in cur.fetchall()}
    print(f"{len(emb)}/{len(uniq)} bài có embedding", flush=True)
    dim = len(next(iter(emb.values())))
    M = np.zeros((len(df), dim), np.float32)
    has = np.zeros(len(df), np.int8)
    for r, x in enumerate(ids):
        v = [emb[int(i)] for i in x if int(i) in emb]
        if v:
            M[r], has[r] = np.mean(v, 0), 1
    fit = ((df["split"] == "train").to_numpy()) & (has == 1)
    pca = PCA(N_PCA, random_state=0).fit(M[fit])
    Z = np.where(has[:, None] == 1, pca.transform(M), 0.0).astype(np.float32)
    out = pd.DataFrame(Z, columns=[f"nemb_{i}" for i in range(N_PCA)]).assign(sample_id=df["sample_id"].to_numpy(), has_news=has)
    path = os.path.join(data.RUNS, "t0", "news_emb_pca32.parquet")
    out.to_parquet(path, index=False)
    print(f"has_news theo split: {pd.Series(has).groupby(df['split'].to_numpy()).mean().round(3).to_dict()}; "
          f"PCA giải thích {pca.explained_variance_ratio_.sum():.1%} phương sai -> {path}")


if __name__ == "__main__":
    main()
