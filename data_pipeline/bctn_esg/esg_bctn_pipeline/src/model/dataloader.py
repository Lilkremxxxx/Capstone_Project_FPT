import torch
from torch.utils.data import Dataset
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from .esg_adapter import NumericESGAdapter
from .config import ESGModelConfig

@dataclass
class MultimodalBatch:
    stock_ids: List[str]
    prediction_dates: List[str]
    ohlcv_seq: torch.Tensor       # [B, T_seq, D_ohlcv]
    macro_vector: torch.Tensor    # [B, D_macro]
    bctc_vector: torch.Tensor     # [B, D_bctc]
    esg_e: torch.Tensor           # [B, in_e_dim]
    esg_s: torch.Tensor           # [B, in_s_dim]
    esg_g: torch.Tensor           # [B, in_g_dim]
    esg_meta: torch.Tensor        # [B, in_meta_dim]
    esg_available: torch.Tensor   # [B]
    text_contexts: List[str]      # Retrieved citation snippets
    targets: torch.Tensor         # [B, 1]

    def to(self, device: torch.device):
        return MultimodalBatch(
            stock_ids=self.stock_ids,
            prediction_dates=self.prediction_dates,
            ohlcv_seq=self.ohlcv_seq.to(device),
            macro_vector=self.macro_vector.to(device),
            bctc_vector=self.bctc_vector.to(device),
            esg_e=self.esg_e.to(device),
            esg_s=self.esg_s.to(device),
            esg_g=self.esg_g.to(device),
            esg_meta=self.esg_meta.to(device),
            esg_available=self.esg_available.to(device),
            text_contexts=self.text_contexts,
            targets=self.targets.to(device)
        )


class FinSTARMultimodalDataset(Dataset):
    """
    Multimodal Dataset for FinSTAR: combines OHLCV time-series, Macroeconomics,
    Financial statements (BCTC), ESG Numeric tokens, and retrieved textual context.
    """
    def __init__(self, samples: List[Dict[str, Any]]):
        self.samples = samples

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        return self.samples[idx]


def collate_finstar_multimodal(batch_samples: List[Dict[str, Any]]) -> MultimodalBatch:
    """
    Collates a list of multimodal sample dicts into a strongly-typed MultimodalBatch.
    """
    stock_ids = [s["stock_id"] for s in batch_samples]
    prediction_dates = [str(s["prediction_date"]) for s in batch_samples]
    text_contexts = [s.get("text_context", "") for s in batch_samples]

    ohlcv_seq = torch.stack([s["ohlcv_seq"] for s in batch_samples], dim=0)
    macro_vector = torch.stack([s["macro_vector"] for s in batch_samples], dim=0)
    bctc_vector = torch.stack([s["bctc_vector"] for s in batch_samples], dim=0)

    esg_e = torch.stack([s["esg_e"] for s in batch_samples], dim=0)
    esg_s = torch.stack([s["esg_s"] for s in batch_samples], dim=0)
    esg_g = torch.stack([s["esg_g"] for s in batch_samples], dim=0)
    esg_meta = torch.stack([s["esg_meta"] for s in batch_samples], dim=0)
    esg_available_values = []
    for s in batch_samples:
        if s.get("esg_available", False):
            esg_available_values.append(1.0)
        else:
            esg_available_values.append(0.0)
    esg_available = torch.tensor(esg_available_values, dtype=torch.float32)

    targets = torch.stack([s["target"] for s in batch_samples], dim=0)

    return MultimodalBatch(
        stock_ids=stock_ids,
        prediction_dates=prediction_dates,
        ohlcv_seq=ohlcv_seq,
        macro_vector=macro_vector,
        bctc_vector=bctc_vector,
        esg_e=esg_e,
        esg_s=esg_s,
        esg_g=esg_g,
        esg_meta=esg_meta,
        esg_available=esg_available,
        text_contexts=text_contexts,
        targets=targets
    )


class FinSTARMultimodalBackbone(torch.nn.Module):
    """
    End-to-End Multimodal Sequence Concatenation and Dual-Output Architecture:
    [OHLCV Patches | MACRO Token | BCTC Token | ESG 4-Tokens] -> Transformer -> Heads.
    """

    def __init__(
        self,
        config: Optional[ESGModelConfig] = None,
        d_ohlcv: int = 6,
        d_macro: int = 12,
        d_bctc: int = 24,
        num_transformer_layers: int = 2
    ):
        super().__init__()
        self.config = config or ESGModelConfig()
        hidden_dim = self.config.hidden_dim

        # 1. Input Modality Projectors
        self.ohlcv_proj = torch.nn.Linear(d_ohlcv, hidden_dim)
        self.macro_proj = torch.nn.Linear(d_macro, hidden_dim)
        self.bctc_proj = torch.nn.Linear(d_bctc, hidden_dim)

        # 2. ESG Adapter (4 tokens: E, S, G, Meta)
        self.esg_adapter = NumericESGAdapter(self.config)

        # 3. Transformer Encoder Backbone
        encoder_layer = torch.nn.TransformerEncoderLayer(
            d_model=hidden_dim,
            nhead=8,
            dim_feedforward=hidden_dim * 2,
            dropout=0.1,
            activation="gelu",
            batch_first=True
        )
        self.transformer = torch.nn.TransformerEncoder(encoder_layer, num_layers=num_transformer_layers)

        # 4. Dual Heads
        # Head 1: Prediction Head (P(UP) 5-day horizon binary logit)
        self.prediction_head = torch.nn.Sequential(
            torch.nn.Linear(hidden_dim, 256),
            torch.nn.SiLU(),
            torch.nn.Linear(256, 1)
        )

        # Head 2: Explanation Projection Head (conditioning vector for text decoder)
        self.explanation_proj = torch.nn.Linear(hidden_dim, hidden_dim)

    def forward(self, batch: MultimodalBatch) -> Dict[str, torch.Tensor]:
        # 1. Project Modalities
        # OHLCV: [B, T_seq, D]
        ohlcv_tokens = self.ohlcv_proj(batch.ohlcv_seq)

        # Macro & BCTC: [B, 1, D]
        macro_token = self.macro_proj(batch.macro_vector).unsqueeze(1)
        bctc_token = self.bctc_proj(batch.bctc_vector).unsqueeze(1)

        # ESG Tokens: [B, 4, D]
        esg_tokens = self.esg_adapter(
            e_features=batch.esg_e,
            s_features=batch.esg_s,
            g_features=batch.esg_g,
            meta_features=batch.esg_meta,
            report_available=batch.esg_available
        )

        # 2. Multimodal Causal Concatenation:
        # Sequence layout: [OHLCV (T) | MACRO (1) | BCTC (1) | ESG (4)] -> Total length: T + 6
        multimodal_seq = torch.cat([ohlcv_tokens, macro_token, bctc_token, esg_tokens], dim=1)

        # 3. Transformer Backbone Forward
        encoded_seq = self.transformer(multimodal_seq)

        # 4. Dual-Head Predictions
        # Head 1 uses the pooled / last representation
        decision_rep = encoded_seq[:, -1, :] # Last token representation
        logits = self.prediction_head(decision_rep)
        probabilities = torch.sigmoid(logits)

        # Head 2 explanation conditioning representation
        explanation_features = self.explanation_proj(decision_rep)

        return {
            "logits": logits,
            "probabilities": probabilities,
            "multimodal_sequence": multimodal_seq,
            "explanation_features": explanation_features,
            "esg_tokens": esg_tokens
        }
