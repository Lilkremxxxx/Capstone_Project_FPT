# -*- coding: utf-8 -*-
"""Abstract base class for financial disclosure sources."""

from abc import ABC, abstractmethod
from typing import List
from ..models.document import DocumentQuery, DocumentCandidate
from ..network.http_client import ResilientHttpClient

class BaseFinancialSource(ABC):
    """Abstract interface implemented by all document search and retrieval adapters."""

    def __init__(self, name: str, priority: int, enabled: bool = True, http_client: ResilientHttpClient = None):
        self.name = name
        self.priority = priority
        self.enabled = enabled
        self.http_client = http_client or ResilientHttpClient()

    @abstractmethod
    def search_candidates(self, query: DocumentQuery) -> List[DocumentCandidate]:
        """
        Discovers potential downloadable document candidates for target ticker, year, and quarter.
        Must return list sorted by confidence.
        """
        pass
