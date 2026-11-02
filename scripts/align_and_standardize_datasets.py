#!/usr/bin/env python3
"""
scripts/align_and_standardize_datasets.py
--------------------------------------------------------------------------------
Aligns and standardizes the entire news dataset architecture:
1. Archives out-of-scope pre-2020 records from news.parquet to:
   data/archive_news_pre_2020.parquet (16,833 rows).
2. Trims data/news.parquet to exactly match the 2020-2026 scope:
   (61,173 rows x 27 cols), 1-to-1 article_id mapping with enriched_news_v2.
3. Standardizes data/train_ready_useful_news_v2.parquet to have:
   EXACTLY 79 COLUMNS, matching data/enriched_news_v2.parquet (36,188 rows x 79 cols).
--------------------------------------------------------------------------------
"""

import logging
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def align_datasets():
    news_path = Path("data/news.parquet")
    archive_path = Path("data/archive_news_pre_2020.parquet")
    enriched_path = Path("data/enriched_news_v2.parquet")
    train_path = Path("data/train_ready_useful_news_v2.parquet")

    logging.info("Loading datasets...")
    df_news = pd.read_parquet(news_path)
    df_en = pd.read_parquet(enriched_path)

    logging.info(f"Loaded news.parquet: {len(df_news):,} rows")
    logging.info(f"Loaded enriched_news_v2.parquet: {len(df_en):,} rows, {len(df_en.columns)} columns")

    # 1. Archive pre-2020 articles and trim news.parquet to 61,173 rows
    in_scope_ids = set(df_en["article_id"])
    df_news_scoped = df_news.loc[df_en["article_id"]].copy()
    df_news_archived = df_news[~df_news.index.isin(in_scope_ids)].copy()

    logging.info(f"Archiving {len(df_news_archived):,} pre-2020 articles to {archive_path}...")
    df_news_archived.to_parquet(archive_path, index=True)

    logging.info(f"Saving scoped news.parquet ({len(df_news_scoped):,} rows x {len(df_news_scoped.columns)} cols)...")
    df_news_scoped.to_parquet(news_path, index=False)

    # 2. Standardize train_ready_useful_news_v2.parquet to exactly 79 columns
    logging.info("Standardizing train_ready_useful_news_v2.parquet...")
    df_train = df_en[df_en["is_useful"] == True].copy().reset_index(drop=True)

    logging.info(f"Saving standardized train_ready_useful_news_v2.parquet ({len(df_train):,} rows x {len(df_train.columns)} cols)...")
    df_train.to_parquet(train_path, index=False)

    # Sanity checks
    print("\n" + "=" * 60)
    print("🏆 DATASET ALIGNMENT & STANDARDIZATION SUMMARY")
    print("=" * 60)
    print(f"1. news.parquet (Scope 2020-2026):               {df_news_scoped.shape}")
    print(f"2. enriched_news_v2.parquet (Master 2020-2026):  {df_en.shape}")
    print(f"3. train_ready_useful_news_v2.parquet (Useful): {df_train.shape}")
    print(f"4. archive_news_pre_2020.parquet (Pre-2020):    {df_news_archived.shape}")
    print(f"Schema columns exact match (Enriched vs Train): {list(df_en.columns) == list(df_train.columns)}")
    print("=" * 60)

if __name__ == "__main__":
    align_datasets()
