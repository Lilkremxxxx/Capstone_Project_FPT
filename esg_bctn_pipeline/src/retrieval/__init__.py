"""
FinSTAR ESG v3 Evidence Retrieval and Citation Verification Package.
Provides Point-in-Time filtered evidence snippet retrieval, context token budgeting,
standardized citation formatting, and post-generation hallucination verification.
"""

from .citation import CitationSerializer, ParsedCitation
from .engine import PITEvidenceRetriever, RetrievalResult
from .verifier import ExplanationVerifier, VerificationReport

__all__ = [
    "CitationSerializer",
    "ParsedCitation",
    "PITEvidenceRetriever",
    "RetrievalResult",
    "ExplanationVerifier",
    "VerificationReport"
]
