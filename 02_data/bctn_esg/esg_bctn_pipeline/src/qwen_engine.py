"""
Qwen2.5-VL-7B Engine.
The ONLY AI Vision/OCR model permitted in this pipeline.

Implements:
  - Singleton model loader (load once, process all pages)
  - 4-bit quantization appropriate for 16GB VRAM (AWQ or BitsAndBytes)
  - SDPA attention fallback for Windows compatibility
  - Visual token control (min_pixels, max_pixels) for NORMAL, HIGH_RES, TILE modes
  - Deterministic transcription (do_sample=False)
  - CUDA OOM recovery and GPU memory monitoring
  - Tile merging and overlap deduplication
"""

from pathlib import Path
import logging
import gc
import time
import re
from typing import Optional, List, Dict, Any, Tuple
from PIL import Image

import torch

logger = logging.getLogger("bctn.qwen_engine")
gpu_logger = logging.getLogger("bctn.gpu")

STRICT_TRANSCRIPTION_PROMPT = """You are a strict document transcription engine.

This image is one page of a Vietnamese corporate annual report.

Transcribe ONLY information visibly present in the image.

STRICT RULES:

1. Do not summarize.
2. Do not explain the page.
3. Do not add commentary.
4. Do not infer missing words.
5. Do not complete sentences using context.
6. Do not rewrite sentences.
7. Do not correct financial values from your own knowledge.
8. Preserve Vietnamese diacritics exactly.
9. Preserve English words exactly.
10. Preserve company names exactly.
11. Preserve stock ticker symbols exactly.
12. Preserve abbreviations exactly.
13. Preserve headings.
14. Preserve paragraphs.
15. Preserve bullet points.
16. Preserve dates.
17. Preserve percentages.
18. Preserve currencies.
19. Preserve minus signs.
20. Preserve parentheses.
21. Preserve decimal separators.
22. Preserve thousand separators.
23. Preserve accounting units.
24. Preserve footnotes when readable.
25. Convert tables to Markdown when structure is visually reliable.
26. Never invent missing table cells.
27. If text cannot be read reliably, use [ILLEGIBLE].
28. Do not output Markdown code fences.
29. Do not output your reasoning.
30. Return transcription only."""


class QwenVLEngine:
    _instance: Optional["QwenVLEngine"] = None

    def __init__(
        self,
        checkpoint: str = "Qwen/Qwen2.5-VL-7B-Instruct-AWQ",
        device: str = "cuda",
        quantization: str = "4bit",
        log_file: Optional[Path] = None
    ):
        self.checkpoint = checkpoint
        self.device = device
        self.quantization = quantization
        self.log_file = log_file or (Path("logs") / "qwen_gpu.log")
        self.model = None
        self.processor = None
        self.attention_backend = "sdpa"
        self._is_loaded = False

    @classmethod
    def get_instance(
        cls,
        checkpoint: str = "Qwen/Qwen2.5-VL-7B-Instruct-AWQ",
        device: str = "cuda",
        quantization: str = "4bit"
    ) -> "QwenVLEngine":
        if cls._instance is None:
            cls._instance = cls(checkpoint, device, quantization)
        return cls._instance

    def log_gpu_memory(self, stage: str = ""):
        """Logs current, reserved, and peak VRAM."""
        if not torch.cuda.is_available():
            return
        alloc = torch.cuda.memory_allocated() / (1024 ** 2)
        reserved = torch.cuda.memory_reserved() / (1024 ** 2)
        peak = torch.cuda.max_memory_allocated() / (1024 ** 2)
        log_msg = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}][GPU_MEM][{stage}] Alloc: {alloc:.1f}MB, Reserved: {reserved:.1f}MB, Peak: {peak:.1f}MB"
        logger.info(log_msg)
        try:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(log_msg + "\n")
        except Exception:
            pass

    def load_model(self):
        """Loads Qwen2.5-VL-7B model onto GPU once."""
        if self._is_loaded:
            return

        logger.info(f"Initializing Qwen2.5-VL-7B model from {self.checkpoint}...")
        self.log_gpu_memory("BEFORE_LOAD")

        from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

        # Set default checkpoint for 4-bit quantization on Windows
        if self.quantization == "4bit" and "-AWQ" in self.checkpoint:
            # AutoAWQ lacks Windows binaries on PyPI; use verified BitsAndBytes 4-bit NF4
            self.checkpoint = "Qwen/Qwen2.5-VL-7B-Instruct"

        # Configure processor with visual token bounds
        self.processor = AutoProcessor.from_pretrained(
            self.checkpoint,
            min_pixels=256 * 28 * 28,
            max_pixels=1280 * 28 * 28
        )

        load_kwargs: Dict[str, Any] = {
            "device_map": "cuda:0",
        }

        if self.quantization == "4bit":
            from transformers import BitsAndBytesConfig
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
                bnb_4bit_use_double_quant=True
            )
            load_kwargs["quantization_config"] = bnb_config
        else:
            load_kwargs["torch_dtype"] = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16

        # Try FlashAttention2, fallback to SDPA
        try:
            import flash_attn
            load_kwargs["attn_implementation"] = "flash_attention_2"
            self.attention_backend = "flash_attention_2"
        except ImportError:
            load_kwargs["attn_implementation"] = "sdpa"
            self.attention_backend = "sdpa"

        logger.info(f"Selected attention backend: {self.attention_backend}")
        logger.info(f"Loading {self.checkpoint} onto CUDA (quantization: {self.quantization})...")

        self.model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
            self.checkpoint,
            **load_kwargs
        )

        self._is_loaded = True
        self.log_gpu_memory("AFTER_LOAD")
        logger.info("Qwen2.5-VL-7B successfully loaded and ready for transcription.")

    def transcribe_page_image(
        self,
        image: Image.Image,
        mode: str = "NORMAL",
        max_new_tokens: int = 4096
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Transcribes a single PIL page image using Qwen2.5-VL-7B.
        Modes:
          - 'NORMAL': Standard resolution (max_pixels ~ 1024x1024)
          - 'HIGH_RES': Higher visual token budget for dense tables (max_pixels ~ 1448x1448)
        Returns: (transcribed_markdown, metadata_dict)
        """
        if not self._is_loaded:
            self.load_model()

        start_time = time.time()

        # Set pixel budgets based on profile
        if mode == "HIGH_RES":
            min_pixels = 512 * 28 * 28
            max_pixels = 1448 * 28 * 28
        else:
            min_pixels = 256 * 28 * 28
            max_pixels = 1024 * 28 * 28

        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "image": image,
                        "min_pixels": min_pixels,
                        "max_pixels": max_pixels,
                    },
                    {"type": "text", "text": STRICT_TRANSCRIPTION_PROMPT},
                ],
            }
        ]

        from qwen_vl_utils import process_vision_info
        text_prompt = self.processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        image_inputs, video_inputs = process_vision_info(messages)

        inputs = self.processor(
            text=[text_prompt],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        )
        inputs = inputs.to(self.device)

        try:
            with torch.inference_mode():
                generated_ids = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    do_sample=False,
                    pad_token_id=self.processor.tokenizer.pad_token_id or self.processor.tokenizer.eos_token_id
                )

            # Strip input prompt tokens
            generated_ids_trimmed = [
                out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
            ]
            output_text = self.processor.batch_decode(
                generated_ids_trimmed,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=False
            )[0]

            duration = time.time() - start_time
            num_tokens = len(generated_ids_trimmed[0])
            is_truncated = num_tokens >= max_new_tokens

            # Strip any accidental ```markdown wrapper
            clean_text = self._strip_markdown_fence(output_text)

            meta = {
                "mode": mode,
                "duration_seconds": round(duration, 3),
                "tokens_generated": num_tokens,
                "is_truncated": is_truncated,
                "attention_backend": self.attention_backend,
            }

            if is_truncated:
                clean_text += "\n[TRUNCATED]"

            return clean_text.strip(), meta

        except torch.cuda.OutOfMemoryError:
            logger.error("CUDA Out of Memory during Qwen generation! Emptying cache...")
            gc.collect()
            torch.cuda.empty_cache()
            self.log_gpu_memory("AFTER_OOM")
            raise

    def transcribe_tiled_page(
        self,
        image: Image.Image,
        tile_mode: str = "vertical_split",
        overlap_ratio: float = 0.15
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Transcribes dense/landscape page by slicing into overlapping tiles,
        transcribing each tile with Qwen, and deduplicating at overlapping boundaries.
        """
        from src.pdf_utils import create_page_tiles
        tiles = create_page_tiles(image, tile_mode=tile_mode, overlap_ratio=overlap_ratio)

        tile_texts = []
        total_tokens = 0
        start_time = time.time()

        for idx, (tile_img, box) in enumerate(tiles):
            logger.info(f"Processing Qwen tile {idx+1}/{len(tiles)} (box: {box})...")
            text, meta = self.transcribe_page_image(tile_img, mode="TILE", max_new_tokens=3072)
            tile_texts.append(text)
            total_tokens += meta.get("tokens_generated", 0)

        # Merge tiles and remove redundant lines at overlap
        merged_text = self._merge_tile_texts(tile_texts)
        duration = time.time() - start_time

        meta = {
            "mode": "TILE",
            "tiles_count": len(tiles),
            "duration_seconds": round(duration, 3),
            "tokens_generated": total_tokens,
            "is_truncated": False,
            "attention_backend": self.attention_backend,
        }
        return merged_text, meta

    def _strip_markdown_fence(self, text: str) -> str:
        """Removes code fences like ```markdown ... ``` if Qwen wraps output."""
        text = text.strip()
        if text.startswith("```markdown"):
            text = text[len("```markdown"):].strip()
        elif text.startswith("```"):
            text = text[3:].strip()
        if text.endswith("```"):
            text = text[:-3].strip()
        return text

    def _merge_tile_texts(self, tile_texts: List[str]) -> str:
        """Merges texts from sequential tiles with line-level overlap deduplication."""
        if not tile_texts:
            return ""
        if len(tile_texts) == 1:
            return tile_texts[0]

        result_lines = tile_texts[0].split("\n")

        for next_text in tile_texts[1:]:
            next_lines = next_text.split("\n")
            # Find overlap between end of result_lines and beginning of next_lines
            overlap_found = 0
            check_depth = min(15, len(result_lines), len(next_lines))
            for k in range(check_depth, 2, -1):
                tail = [l.strip() for l in result_lines[-k:] if l.strip()]
                head = [l.strip() for l in next_lines[:k] if l.strip()]
                if tail and head and tail == head:
                    overlap_found = k
                    break

            if overlap_found > 0:
                result_lines.extend(next_lines[overlap_found:])
            else:
                result_lines.append("\n---")
                result_lines.extend(next_lines)

        return "\n".join(result_lines).strip()
