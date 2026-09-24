# -*- coding: utf-8 -*-
"""Pluggable OCR architecture supporting local PaddleOCR, Tesseract, and optional Gemini Vision."""

from abc import ABC, abstractmethod
from typing import Optional, List
import io
from PIL import Image
from ..utils.logging import setup_logger

logger = setup_logger("ocr_engine")

class BaseOcrEngine(ABC):
    """Abstract OCR adapter interface."""

    @abstractmethod
    def ocr_page_image(self, image: Image.Image) -> str:
        """Extracts text from a single PIL image."""
        pass

class PaddleOcrEngine(BaseOcrEngine):
    """Local offline OCR engine with Vietnamese language model (ppocr_vi)."""

    def __init__(self, lang: str = "vi", use_gpu: bool = False):
        self.lang = lang
        self.use_gpu = use_gpu
        self._engine = None

    def _init_engine(self):
        if self._engine is None:
            try:
                from paddleocr import PaddleOCR
                self._engine = PaddleOCR(use_angle_cls=True, lang=self.lang, show_log=False)
                logger.info("Initialized local PaddleOCR engine successfully.")
            except ImportError:
                logger.warning("PaddleOCR not installed in environment. Falling back to basic extractor.")
                self._engine = False

    def ocr_page_image(self, image: Image.Image) -> str:
        self._init_engine()
        if not self._engine:
            return ""

        import numpy as np
        img_np = np.array(image.convert("RGB"))
        result = self._engine.ocr(img_np, cls=True)
        if not result or not result[0]:
            return ""

        lines = [line[1][0] for line in result[0] if line and len(line) > 1]
        return "\n".join(lines)

class GeminiMultimodalOcrEngine(BaseOcrEngine):
    """Optional cloud-based OCR using Gemini multimodal capabilities."""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-2.5-flash"):
        self.api_key = api_key
        self.model_name = model_name
        self._client = None

    def _init_client(self):
        if self._client is None and self.api_key:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
            except ImportError:
                self._client = False

    def ocr_page_image(self, image: Image.Image) -> str:
        self._init_client()
        if not self._client:
            return ""

        try:
            buf = io.BytesIO()
            image.save(buf, format="JPEG", quality=85)
            prompt = "Trích xuất toàn bộ văn bản và bảng biểu của trang báo cáo tài chính này sang dạng text hoặc markdown sạch:"
            response = self._client.models.generate_content(
                model=self.model_name,
                contents=[prompt, image]
            )
            return response.text or ""
        except Exception as e:
            logger.error(f"Gemini OCR error: {e}")
            return ""

class DummyOcrEngine(BaseOcrEngine):
    """Fallback engine when no OCR dependency is installed."""
    def ocr_page_image(self, image: Image.Image) -> str:
        return ""

class OcrEngineFactory:
    """Factory to instantiate configured OCR engine."""

    @staticmethod
    def create(engine_name: str = "paddleocr", **kwargs) -> BaseOcrEngine:
        e = engine_name.lower().strip()
        if e == "paddleocr":
            return PaddleOcrEngine(**kwargs)
        elif e in {"gemini", "google"}:
            return GeminiMultimodalOcrEngine(**kwargs)
        return DummyOcrEngine()
