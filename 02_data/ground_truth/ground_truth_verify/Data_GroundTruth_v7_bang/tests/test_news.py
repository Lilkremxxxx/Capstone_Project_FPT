"""Pytest test suite for v6 news module."""
import json
import os
import sys
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from common import TZ, snap, work


@pytest.fixture(scope="module")
def news_df():
    return work("news_by_sample")


@pytest.fixture(scope="module")
def skeleton_df():
    return work("skeleton")


@pytest.fixture(scope="module")
def news_input_df():
    return snap("news_articles_input")


def test_one_row_per_sample(news_df, skeleton_df):
    """Exactly one row per skeleton sample_id."""
    assert len(news_df) == len(skeleton_df) == 79676
    assert news_df["sample_id"].is_unique
    assert (news_df["sample_id"] == skeleton_df["sample_id"]).all()


def test_zero_cutoff_violations(news_df, skeleton_df, news_input_df):
    """0 cutoff violations: publish_time (local) <= date 14:15 local."""
    news_local_pub = dict(
        zip(
            news_input_df["article_id"].astype(int),
            pd.to_datetime(news_input_df["publish_time"]).dt.tz_convert(TZ),
        )
    )

    violations = 0
    # Sample check across all samples with articles
    has_news = news_df[news_df["news_n_articles_5s"] > 0]
    sample_dates = dict(zip(skeleton_df["sample_id"], pd.to_datetime(skeleton_df["date"])))

    for _, row in has_news.iterrows():
        sid = row["sample_id"]
        d = sample_dates[sid]
        cutoff = d.tz_localize(TZ) + pd.Timedelta(hours=14, minutes=15)
        all_ids = json.loads(row["news_all_article_ids"])
        for aid in all_ids:
            if news_local_pub[aid] > cutoff:
                violations += 1

    assert violations == 0, f"Found {violations} cutoff violations"


def test_selected_ids_subset_and_max_three(news_df):
    """Selected ids subset of all ids and len <= 3."""
    for _, row in news_df.iterrows():
        all_ids = set(json.loads(row["news_all_article_ids"]))
        sel_ids = json.loads(row["news_selected_article_ids"])
        assert len(sel_ids) <= 3
        assert set(sel_ids).issubset(all_ids)


def test_every_selected_id_in_pillar(news_df):
    """Every selected id appears as [SRC: News_{id}] in the pillar."""
    for _, row in news_df[news_df["news_n_articles_5s"] > 0].iterrows():
        sel_ids = json.loads(row["news_selected_article_ids"])
        pillar = row["news_pillar_vi"]
        for aid in sel_ids:
            assert f"[SRC: News_{aid}]" in pillar


def test_n_matches_len_all_ids(news_df):
    """N matches len(all ids)."""
    for _, row in news_df.iterrows():
        all_ids = json.loads(row["news_all_article_ids"])
        assert row["news_n_articles_5s"] == len(all_ids)


def test_vic_2025_03_12_no_lookahead(news_df):
    """VIC 2025-03-12 pillar does not contain 'Vinpearl nộp hồ sơ'."""
    vic_rows = news_df[news_df["sample_id"].str.startswith("VIC_20250312")]
    assert len(vic_rows) == 1
    vic = vic_rows.iloc[0]
    assert "Vinpearl nộp hồ sơ" not in vic["news_pillar_vi"]


def test_no_nan_in_media_columns(news_df):
    """No NaN in media_* columns."""
    media_cols = [c for c in news_df.columns if c.startswith("media_")]
    assert len(media_cols) >= 16
    assert news_df[media_cols].isna().sum().sum() == 0


def test_earnings_article_figure_net_profit_vnd_adj(news_df, news_input_df):
    """An earnings article with mask_net_profit_adj==1 yields a figure with metric 'net_profit_vnd_adj'."""
    target_arts = set(
        news_input_df[
            (news_input_df["catalyst_type_fixed"] == "earnings_release")
            & (news_input_df["mask_net_profit_adj"] == 1)
        ]["article_id"]
    )

    found = 0
    for _, row in news_df[news_df["news_n_articles_5s"] > 0].iterrows():
        sel_ids = json.loads(row["news_selected_article_ids"])
        matching = set(sel_ids) & target_arts
        if matching:
            facts = json.loads(row["news_facts_json"])
            for f in facts:
                if f["article_id"] in matching:
                    metrics = [fig["metric"] for fig in f["figures"]]
                    assert "net_profit_vnd_adj" in metrics
                    found += 1
            if found >= 20:
                break

    assert found >= 20, f"Only found {found} verified earnings articles"
