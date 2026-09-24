# -*- coding: utf-8 -*-
"""Deduplication module utilizing SHA-256 content hashing and source link merging."""

import hashlib
from typing import Dict, Any, List

class ContentDeduplicator:
    """Computes SHA-256 digests and links multiple external sources to single physical files."""

    @staticmethod
    def compute_sha256(content: bytes) -> str:
        """Computes unambiguous SHA-256 hexadecimal string from binary payload."""
        return hashlib.sha256(content).hexdigest()

    @staticmethod
    def merge_source_record(existing_records: List[Dict[str, Any]], new_source: str, new_url: str) -> List[Dict[str, Any]]:
        """Appends a new source URL record if not already recorded."""
        for rec in existing_records:
            if rec.get("source") == new_source and rec.get("url") == new_url:
                return existing_records

        updated = list(existing_records)
        updated.append({
            "source": new_source,
            "url": new_url
        })
        return updated
