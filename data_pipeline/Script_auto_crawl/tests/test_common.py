import sys
from datetime import date, datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import tickers, upsert_parquet  # noqa: E402


def test_upsert_parquet_new_wins_and_counts(tmp_path):
    p = tmp_path / "x.parquet"
    assert upsert_parquet(p, pd.DataFrame({"t": ["A", "B"], "q": [1, 1], "v": [1, 2]}), ["t", "q"]) == (2, 2)
    assert upsert_parquet(p, pd.DataFrame({"t": ["B", "C"], "q": [1, 1], "v": [9, 3]}), ["t", "q"]) == (3, 1)
    df = pd.read_parquet(p).set_index("t")
    assert df.loc["B", "v"] == 9
    assert upsert_parquet(p, pd.DataFrame(), ["t", "q"]) == (3, 0)


def test_tickers_universe():
    assert len(tickers()) == 48
    assert tickers(["fpt", "XXX"]) == ["FPT"]


def test_news_id_and_future_filter():
    from crawl_news import article_id, clean_links
    df = pd.DataFrame({"url": ["https://a/1", "https://a/1", "https://a/2", "", "https://a/3"],
                       "ticker": ["FPT", "FPT", "FPT", "FPT", "VCB"],
                       "publish_time": ["2026-10-01 10:00:00", "2026-10-01 10:00:00", "2040-12-21 00:00:00",
                                        "2026-10-01 10:00:00", ""]})
    df.loc[len(df)] = ["https://a/old", "FPT", "2008-12-27 09:20:00"]  # tìm kiếm CafeF trả tin cũ -> bỏ (trước 2020)
    df.loc[len(df)] = ["https://a/zero", "FPT", "2025-01-01 09:00:00"]  # id 0 có thật trong canonical v2
    out = clean_links(df, datetime(2026, 10, 19), known={"https://a/3": 24353, "https://a/zero": 0},
                      in_db={"https://a/3"})
    assert list(out["url"]) == ["https://a/1", "https://a/3", "https://a/zero"]
    # khớp news.news_articles: article_id bigint (giữ id cũ nếu url đã có), publish_time timestamptz giờ VN
    assert out["article_id"].dtype == "int64"
    assert list(out["article_id"]) == [article_id("https://a/1"), 24353, 0]
    assert list(out["in_db"]) == [False, True, False]
    assert list(out["in_v2"]) == [False, True, True]
    assert str(out["publish_time"].dt.tz) == "Asia/Ho_Chi_Minh"
    assert 1e5 < article_id("x") < 2**63


def test_bctc_recent_quarters():
    from crawl_bctc import filing_id, recent_quarters
    assert filing_id("ACB", "Q2", 2026) == "ACB_Q2_2026"  # = bctc.train_ready_v5.bctc_filing_id
    assert recent_quarters(date(2026, 10, 19), 2) == [(2026, "Q3"), (2026, "Q2")]
    assert recent_quarters(date(2026, 2, 1), 2) == [(2025, "Q4"), (2025, "Q3")]


def test_bctn_parse_years():
    from crawl_bctn import parse_years
    assert parse_years("2020:2022") == [2020, 2021, 2022]
    assert parse_years("2024,2025") == [2024, 2025]


def test_bctn_toc_rules_relaxed_only_inside_context():
    from crawl_bctn import sv, without_toc_rejection
    before = list(sv.REJECTION_PATTERNS)
    with without_toc_rejection():
        inside = [p.pattern for p in sv.REJECTION_PATTERNS]
        assert not any("quản" in p or "nghị" in p for p in inside)
        assert any("cáo\\s+bạch" in p for p in inside) and any("quý" in p for p in inside)
    assert sv.REJECTION_PATTERNS == before


def test_upsert_parquet_survives_column_type_change(tmp_path):
    p = tmp_path / "x.parquet"
    upsert_parquet(p, pd.DataFrame({"k": [1], "v": [1.5]}), ["k"])
    total, new = upsert_parquet(p, pd.DataFrame({"k": [2], "v": ["chữ"]}), ["k"])
    assert (total, new) == (2, 1)
    assert sorted(pd.read_parquet(p)["v"].astype(str)) == ["1.5", "chữ"]


def test_bctc_cafef_filters_non_filings():
    from crawl_bctc import valid_filings
    df = pd.DataFrame({
        "year": [2026, 2026, 2025, 2025],
        "quarter": ["Q4", "Q2", "Q4", "Q4"],
        "date": ["2026-07-10", "2026-07-30", "2026-06-25", "2026-03-26"],
        "title": ["FPT: Thông báo về việc ký hợp đồng với đơn vị kiểm toán BCTC năm 2026",
                  "FPT: BCTC quý 2/2026",
                  "DGC: Báo cáo thường niên năm 2025 (cập nhật theo BCTC kiểm toán năm 2025)",
                  "DPM: Công bố thông tin BCTC Hợp nhất và Riêng năm 2025 đã kiểm toán"]})
    assert list(valid_filings(df)["title"].str[:3]) == ["FPT", "DPM"]
