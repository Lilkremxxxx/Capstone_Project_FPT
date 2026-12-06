"""
FinSTAR ESG v3 Multimodal Model and ESG Adapter Package.
Integrates structured ESG numeric features into the FinSTAR Transformer backbone
as a 4-token sequence representation [ESG_E, ESG_S, ESG_G, ESG_META].
"""

from .config import ESGModelConfig
from .esg_adapter import NumericESGAdapter
from .dataloader import (
    MultimodalBatch,
    FinSTARMultimodalDataset,
    FinSTARMultimodalBackbone,
    collate_finstar_multimodal
)

__all__ = [
    "ESGModelConfig",
    "NumericESGAdapter",
    "MultimodalBatch",
    "FinSTARMultimodalDataset",
    "FinSTARMultimodalBackbone",
    "collate_finstar_multimodal"
]
