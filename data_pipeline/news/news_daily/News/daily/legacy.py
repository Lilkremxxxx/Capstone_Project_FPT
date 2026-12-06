"""Imports of the original V1/V2 code that stage A reuses unchanged (no copies, except vendor/).

Paths: NEWS_V1_DIR / NEWS_V2_DIR env vars (defaults: ../v1 and ../v2 next to this folder).
Some originals cannot be imported as they are, so this module adds small shims instead of editing them:
  * V2 phase-2 files import `v2.prompt_spec` / `v2.phase_2_llm_extraction_and_guardrails.*` (an old folder layout):
    those names are registered in sys.modules and point at the real modules in v2/process/phase_2_*;
  * worker_runner imports python-dotenv only to read a .env it never uses: a no-op stub is used if dotenv is missing;
  * adjudicate_financials_v2_2 installs SIGTERM/SIGINT handlers at import (they only set a flag, so SIGTERM would no
    longer stop us): the previous handlers are restored right after the import.
"""
import os
import signal
import sys
import types
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1_DIR = HERE.parent / "v1"  # bố cục PC1: News/v1/News_process
if not V1_DIR.exists():  # bố cục thư mục nộp: data_pipeline/news/News_process
    V1_DIR = HERE.parents[2]
V1_DIR = Path(os.environ.get("NEWS_V1_DIR", V1_DIR))
V2_DIR = Path(os.environ.get("NEWS_V2_DIR", HERE.parent / "v2"))
PHASE2_DIR = V2_DIR / "process" / "phase_2_llm_extraction_and_guardrails"


def add_path(path):
    p = str(path)
    if p not in sys.path:
        sys.path.insert(0, p)


@lru_cache(None)
def v1_crawlers():
    """(crawl_news_links, crawl_tnck_news) modules of V1 phase 1 (link crawl)."""
    add_path(V1_DIR / "News_process" / "phase_1_link_crawling")
    import crawl_news_links
    import crawl_tnck_news
    return crawl_news_links, crawl_tnck_news


@lru_cache(None)
def v1_cleaners():
    """V1 phase-2 content cleaners: (populate_news_content, fetch_vietstock_remaining_content,
    populate_tnck_content, fetch_tnck_remaining_body)."""
    add_path(V1_DIR / "News_process" / "phase_2_html_extraction")
    import fetch_tnck_remaining_body
    import fetch_vietstock_remaining_content
    import populate_news_content
    import populate_tnck_content
    return populate_news_content, fetch_vietstock_remaining_content, populate_tnck_content, fetch_tnck_remaining_body


def _stub(name, **attrs):
    m = sys.modules.get(name) or types.ModuleType(name)
    if not hasattr(m, "__path__"):
        m.__path__ = []
    for k, v in attrs.items():
        setattr(m, k, v)
    sys.modules[name] = m
    return m


@lru_cache(None)
def v2_phase2():
    """(prompt_spec, worker_runner, run_shard_agy) from v2/process/phase_2_llm_extraction_and_guardrails."""
    add_path(PHASE2_DIR)
    import prompt_spec
    try:
        import dotenv  # noqa: F401
    except ImportError:
        sys.modules["dotenv"] = types.SimpleNamespace(load_dotenv=lambda *a, **k: False)
    pkg = "v2.phase_2_llm_extraction_and_guardrails"
    _stub("v2", prompt_spec=prompt_spec)
    sys.modules["v2.prompt_spec"] = prompt_spec
    _stub(pkg, prompt_spec=prompt_spec)
    sys.modules[pkg + ".prompt_spec"] = prompt_spec
    import worker_runner
    sys.modules[pkg + ".worker_runner"] = worker_runner
    import run_shard_agy
    assert run_shard_agy.format_batch_prompt is prompt_spec.format_batch_prompt
    return prompt_spec, worker_runner, run_shard_agy


@lru_cache(None)
def v2_phase1():
    """process/phase_1_deterministic_prefiltering/filter_stubs_and_dates (is_pure_stub)."""
    add_path(V2_DIR / "process" / "phase_1_deterministic_prefiltering")
    import filter_stubs_and_dates
    return filter_stubs_and_dates


@lru_cache(None)
def v2_adjudication():
    """script/adjudicate_financials_v2_2 (build_adjudication_prompt, extract_adjudication_json, FIELDS)."""
    add_path(V2_DIR / "script")
    old = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
    try:
        import adjudicate_financials_v2_2 as adj
    finally:
        for s, h in old.items():
            signal.signal(s, h)
    return adj
