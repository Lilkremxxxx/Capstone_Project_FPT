# -*- coding: utf-8 -*-
"""Unit tests for SHA-256 deduplication and multi-source record linking."""

import pytest
from src.processing.deduplicator import ContentDeduplicator

def test_sha256_computation():
    content = b"%PDF-1.4 test payload"
    sha = ContentDeduplicator.compute_sha256(content)
    assert len(sha) == 64
    assert sha == ContentDeduplicator.compute_sha256(content)

def test_source_record_linking():
    initial_records = [{"source": "vietstock", "url": "https://vietstock.vn/sample.pdf"}]
    
    # Adding a different source for same physical content
    updated = ContentDeduplicator.merge_source_record(
        initial_records, "cafef", "https://cafef.vn/sample.pdf"
    )
    assert len(updated) == 2
    assert updated[1]["source"] == "cafef"

    # Adding exact duplicate URL should not duplicate entry
    updated_again = ContentDeduplicator.merge_source_record(
        updated, "cafef", "https://cafef.vn/sample.pdf"
    )
    assert len(updated_again) == 2
