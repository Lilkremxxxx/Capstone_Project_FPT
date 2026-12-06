"""
Configuration loader and settings manager for BCTN pipeline.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml
import json

BASE_DIR = Path(__file__).resolve().parent.parent


def get_base_dir() -> Path:
    return BASE_DIR


def load_pipeline_config(config_path: Optional[Path] = None) -> Dict[str, Any]:
    if config_path is None:
        config_path = BASE_DIR / "config" / "pipeline.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_company_aliases(aliases_path: Optional[Path] = None) -> Dict[str, Any]:
    if aliases_path is None:
        aliases_path = BASE_DIR / "config" / "company_aliases.json"
    with open(aliases_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_domain_lexicon(lexicon_path: Optional[Path] = None) -> List[str]:
    if lexicon_path is None:
        lexicon_path = BASE_DIR / "config" / "domain_lexicon.txt"
    words: List[str] = []
    with open(lexicon_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                words.append(line)
    return words


class PipelineConfig:
    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        self.raw = config_dict or load_pipeline_config()
        self.project_root = Path(self.raw.get("project_root", str(BASE_DIR)))
        self.universe_file = Path(self.raw.get("universe_file", str(BASE_DIR / "Universe.json")))
        self.years: List[int] = self.raw.get("years", [2020, 2021, 2022, 2023, 2024, 2025, 2026])

        # Model settings
        model_cfg = self.raw.get("model", {})
        self.model_family: str = model_cfg.get("family", "Qwen2.5-VL-7B")
        self.preferred_checkpoint: str = model_cfg.get("preferred_checkpoint", "Qwen/Qwen2.5-VL-7B-Instruct-AWQ")
        self.fallback_checkpoint: str = model_cfg.get("fallback_checkpoint", "Qwen/Qwen2.5-VL-7B-Instruct")
        self.device: str = model_cfg.get("device", "cuda")
        self.quantization: str = model_cfg.get("quantization", "4bit")
        self.max_new_tokens: int = model_cfg.get("max_new_tokens", 4096)
        self.do_sample: bool = model_cfg.get("do_sample", False)
        self.temperature: float = model_cfg.get("temperature", 0.0)

        # Rendering
        render_cfg = self.raw.get("render", {})
        self.normal_dpi: int = render_cfg.get("normal_dpi", 250)
        self.retry_dpi: int = render_cfg.get("retry_dpi", 300)

        # Profiles
        profiles = self.raw.get("profiles", {})
        self.profiles = profiles

        # Quality
        quality_cfg = self.raw.get("quality", {})
        self.valid_ratio_min: float = quality_cfg.get("valid_ratio_min", 0.95)
        self.long_token_ratio_max: float = quality_cfg.get("long_token_ratio_max", 0.01)
        self.max_mojibake_ratio: float = quality_cfg.get("max_mojibake_ratio", 0.005)

        # Retry
        retry_cfg = self.raw.get("retry", {})
        self.max_attempts: int = retry_cfg.get("max_attempts", 4)

        # GPU
        gpu_cfg = self.raw.get("gpu", {})
        self.initial_batch_size: int = gpu_cfg.get("initial_batch_size", 1)
        self.max_batch_size: int = gpu_cfg.get("max_batch_size", 2)

        # Crawler
        crawler_cfg = self.raw.get("crawler", {})
        self.user_agent: str = crawler_cfg.get("user_agent", "Mozilla/5.0")
        self.timeout_seconds: int = crawler_cfg.get("timeout_seconds", 45)
        self.max_retries: int = crawler_cfg.get("max_retries", 3)
        self.download_chunk_size: int = crawler_cfg.get("download_chunk_size", 65536)

        # Company aliases & Lexicon
        self.company_aliases = load_company_aliases()
        self.domain_lexicon = load_domain_lexicon()
