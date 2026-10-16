import torch
import torch.nn as nn
from typing import Dict, Any, Optional, Tuple, Union
from .config import ESGModelConfig

class NumericESGAdapter(nn.Module):
    """
    FinSTAR ESG v3 Numeric Adapter.
    Projects structured numerical ESG features, missingness masks, and disclosure rubric scores
    into a 4-token sequence representation [ESG_E, ESG_S, ESG_G, ESG_META] aligned with the
    hidden embedding dimension of the Transformer backbone (D=1536).

    Includes:
      - 4 dedicated MLP projection heads with SiLU activations and LayerNorm.
      - Learned missing modality token embeddings for unverified or unavailable reports.
      - Stochastic Modality Dropout (20-30%) during training to prevent over-reliance.
      - Support for experimental branches: 'raw', 'score', and 'both'.
    """

    def __init__(self, config: Optional[ESGModelConfig] = None):
        super().__init__()
        self.config = config or ESGModelConfig()

        # 1. MLP Projections for E, S, G pillars and Meta
        self.proj_e = nn.Sequential(
            nn.Linear(self.config.in_e_dim, self.config.mlp_hidden_dim),
            nn.SiLU(),
            nn.LayerNorm(self.config.mlp_hidden_dim),
            nn.Linear(self.config.mlp_hidden_dim, self.config.hidden_dim),
            nn.LayerNorm(self.config.hidden_dim)
        )

        self.proj_s = nn.Sequential(
            nn.Linear(self.config.in_s_dim, self.config.mlp_hidden_dim),
            nn.SiLU(),
            nn.LayerNorm(self.config.mlp_hidden_dim),
            nn.Linear(self.config.mlp_hidden_dim, self.config.hidden_dim),
            nn.LayerNorm(self.config.hidden_dim)
        )

        self.proj_g = nn.Sequential(
            nn.Linear(self.config.in_g_dim, self.config.mlp_hidden_dim),
            nn.SiLU(),
            nn.LayerNorm(self.config.mlp_hidden_dim),
            nn.Linear(self.config.mlp_hidden_dim, self.config.hidden_dim),
            nn.LayerNorm(self.config.hidden_dim)
        )

        self.proj_meta = nn.Sequential(
            nn.Linear(self.config.in_meta_dim, self.config.meta_mlp_hidden_dim),
            nn.SiLU(),
            nn.LayerNorm(self.config.meta_mlp_hidden_dim),
            nn.Linear(self.config.meta_mlp_hidden_dim, self.config.hidden_dim),
            nn.LayerNorm(self.config.hidden_dim)
        )

        # 2. Learned Missing Modality Embeddings (Shape: [1, 1, hidden_dim])
        self.missing_e_token = nn.Parameter(torch.randn(1, 1, self.config.hidden_dim) * 0.02)
        self.missing_s_token = nn.Parameter(torch.randn(1, 1, self.config.hidden_dim) * 0.02)
        self.missing_g_token = nn.Parameter(torch.randn(1, 1, self.config.hidden_dim) * 0.02)
        self.missing_meta_token = nn.Parameter(torch.randn(1, 1, self.config.hidden_dim) * 0.02)

    def get_missing_tokens(self, batch_size: int, device: torch.device, dtype: torch.dtype) -> torch.Tensor:
        """
        Returns the 4-token missing modality representation expanded to batch_size: [B, 4, D]
        """
        missing_seq = torch.cat([
            self.missing_e_token,
            self.missing_s_token,
            self.missing_g_token,
            self.missing_meta_token
        ], dim=1).to(device=device, dtype=dtype) # [1, 4, D]
        return missing_seq.expand(batch_size, -1, -1)

    def forward(
        self,
        e_features: torch.Tensor,
        s_features: torch.Tensor,
        g_features: torch.Tensor,
        meta_features: torch.Tensor,
        report_available: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Args:
            e_features: [B, in_e_dim]
            s_features: [B, in_s_dim]
            g_features: [B, in_g_dim]
            meta_features: [B, in_meta_dim]
            report_available: [B] (1 if report is available, 0 if missing)
        Returns:
            adapted_tokens: [B, 4, hidden_dim]
        """
        batch_size = e_features.shape[0]
        device = e_features.device
        dtype = e_features.dtype

        # 1. Project through MLPs -> [B, 1, D]
        tok_e = self.proj_e(e_features).unsqueeze(1)
        tok_s = self.proj_s(s_features).unsqueeze(1)
        tok_g = self.proj_g(g_features).unsqueeze(1)
        tok_meta = self.proj_meta(meta_features).unsqueeze(1)

        # Concatenate 4 tokens -> [B, 4, D]
        adapted_tokens = torch.cat([tok_e, tok_s, tok_g, tok_meta], dim=1)

        # 2. Missing Modality Handling
        missing_tokens = self.get_missing_tokens(batch_size, device, dtype)

        if report_available is not None:
            # Ensure shape [B, 1, 1] for broadcasting
            is_avail = report_available.view(batch_size, 1, 1).to(dtype=torch.bool)
            adapted_tokens = torch.where(is_avail, adapted_tokens, missing_tokens)

        # 3. Modality Dropout during Training
        if self.training and self.config.modality_dropout_prob > 0.0:
            dropout_mask = torch.rand(batch_size, 1, 1, device=device) < self.config.modality_dropout_prob
            adapted_tokens = torch.where(dropout_mask, missing_tokens, adapted_tokens)

        return adapted_tokens
