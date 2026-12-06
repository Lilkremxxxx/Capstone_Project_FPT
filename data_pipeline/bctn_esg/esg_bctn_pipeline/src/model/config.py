import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Literal

DEFAULT_TOKEN_MAP = Path(__file__).resolve().parents[2] / "data" / "esg_v3_2" / "esg_token_feature_map.json"
TOKENS = ("ESG_E", "ESG_S", "ESG_G", "ESG_META")


@lru_cache(maxsize=8)
def token_map(path: str = str(DEFAULT_TOKEN_MAP)) -> Dict[str, List[str]]:
    """Ordered default feature names per token, from the machine-readable v3.2 map."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {t: list(data["tokens"][t]) for t in TOKENS}


@dataclass
class ESGModelConfig:
    hidden_dim: int = 1536               # Transformer embedding dimension (e.g. Qwen2.5-1.5B)
    mlp_hidden_dim: int = 512           # MLP intermediate hidden dimension for E, S, G
    meta_mlp_hidden_dim: int = 256      # MLP intermediate hidden dimension for Meta
    num_tokens: int = 4                 # [ESG_E], [ESG_S], [ESG_G], [ESG_META]
    # FE-0: raw ESG only by default; disclosure scores ("score"/"both") are EXPERIMENT_ONLY.
    branch_mode: Literal["raw", "score", "both"] = "raw"
    modality_dropout_prob: float = 0.25 # Modality dropout rate during training (20-30%)
    use_gradient_checkpointing: bool = False
    max_context_tokens: int = 2048      # Total token budget
    vram_optimization_level: str = "rtx_16gb" # Optimized for RTX 5060 Ti 16GB
    token_map_path: str = str(DEFAULT_TOKEN_MAP)  # raw dims are derived from this map

    def _dim(self, token: str, score_dims: int) -> int:
        # score branch: E/S/G pillar disclosure score; META: composite, coverage, report_age_days
        if self.branch_mode == "score":
            return score_dims
        raw = len(token_map(self.token_map_path)[token])
        return raw if self.branch_mode == "raw" else raw + (2 if token == "ESG_META" else 1)

    @property
    def in_e_dim(self) -> int:
        return self._dim("ESG_E", 1)

    @property
    def in_s_dim(self) -> int:
        return self._dim("ESG_S", 1)

    @property
    def in_g_dim(self) -> int:
        return self._dim("ESG_G", 1)

    @property
    def in_meta_dim(self) -> int:
        return self._dim("ESG_META", 3)
