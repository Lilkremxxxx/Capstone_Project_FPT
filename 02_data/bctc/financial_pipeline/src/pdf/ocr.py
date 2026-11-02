# -*- coding: utf-8 -*-
"""Pluggable OCR architecture supporting local PaddleOCR, Tesseract, and Gemini Vision with multi-level fallback."""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
import io
import os
import time
import threading
from PIL import Image
from dotenv import load_dotenv

from ..utils.logging import setup_logger

logger = setup_logger("ocr_engine")

# Auto-load .env file if available
load_dotenv()

class BaseOcrEngine(ABC):
    """Abstract OCR adapter interface."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the OCR engine."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Checks if dependencies and configuration for this engine are present."""
        pass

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
        self._checked = False

    @property
    def name(self) -> str:
        return "paddleocr"

    def is_available(self) -> bool:
        if not self._checked:
            try:
                import paddleocr
                self._checked = True
                return True
            except ImportError:
                self._checked = True
                return False
        return self._engine is not False

    def _init_engine(self):
        if self._engine is None:
            try:
                from paddleocr import PaddleOCR
                self._engine = PaddleOCR(use_angle_cls=True, lang=self.lang, show_log=False)
                logger.info("Initialized local PaddleOCR engine successfully.")
            except Exception as e:
                logger.warning(f"PaddleOCR initialization failed: {e}")
                self._engine = False

    def ocr_page_image(self, image: Image.Image) -> str:
        if not self.is_available():
            return ""

        self._init_engine()
        if not self._engine:
            return ""

        try:
            import numpy as np
            img_np = np.array(image.convert("RGB"))
            result = self._engine.ocr(img_np, cls=True)
            if not result or not result[0]:
                return ""

            lines = [line[1][0] for line in result[0] if line and len(line) > 1]
            return "\n".join(lines)
        except Exception as e:
            logger.error(f"PaddleOCR extraction failed on page: {e}")
            return ""


class EasyOcrEngine(BaseOcrEngine):
    """Local GPU-accelerated OCR using EasyOCR on PyTorch + CUDA."""

    _reader_lock = threading.Lock()
    _reader_instance = None

    def __init__(self, languages: Optional[List[str]] = None, use_gpu: Optional[bool] = None):
        self.languages = languages or ["vi", "en"]
        if use_gpu is None:
            try:
                import torch
                self.use_gpu = torch.cuda.is_available()
            except ImportError:
                self.use_gpu = False
        else:
            self.use_gpu = use_gpu

    @property
    def name(self) -> str:
        device_str = "GPU (CUDA)" if self.use_gpu else "CPU"
        return f"EasyOCR-{device_str}"

    def is_available(self) -> bool:
        try:
            import easyocr
            return True
        except ImportError:
            return False

    def _get_reader(self):
        if EasyOcrEngine._reader_instance is None:
            with EasyOcrEngine._reader_lock:
                if EasyOcrEngine._reader_instance is None:
                    import easyocr
                    logger.info(f"Initializing EasyOCR on {self.name} with languages {self.languages}...")
                    EasyOcrEngine._reader_instance = easyocr.Reader(self.languages, gpu=self.use_gpu, verbose=False)
        return EasyOcrEngine._reader_instance

    def ocr_page_image(self, image: Image.Image) -> str:
        if not self.is_available():
            return ""
        try:
            reader = self._get_reader()
            import numpy as np
            img_np = np.array(image.convert("RGB"))
            ocr_batch = int(os.environ.get("OCR_BATCH_SIZE", "32"))
            with EasyOcrEngine._reader_lock:
                results = reader.readtext(img_np, batch_size=ocr_batch, workers=0)
            if not results:
                return ""
            lines = [r[1] for r in results if r and len(r) > 1 and str(r[1]).strip()]
            return "\n".join(lines)
        except Exception as e:
            logger.error(f"EasyOCR extraction error: {e}")
            return ""


class TesseractOcrEngine(BaseOcrEngine):
    """Local Tesseract OCR engine fallback."""

    def __init__(self, lang: str = "vie+eng"):
        self.lang = lang

    @property
    def name(self) -> str:
        return "tesseract"

    def is_available(self) -> bool:
        try:
            import pytesseract
            import shutil
            return shutil.which("tesseract") is not None
        except ImportError:
            return False

    def ocr_page_image(self, image: Image.Image) -> str:
        if not self.is_available():
            return ""
        try:
            import pytesseract
            return pytesseract.image_to_string(image, lang=self.lang).strip()
        except Exception as e:
            logger.error(f"Tesseract OCR error: {e}")
            return ""


class GeminiMultimodalOcrEngine(BaseOcrEngine):
    """Cloud-based Vision OCR using Gemini multimodal models with key rotation."""

    def __init__(
        self,
        api_keys: Optional[List[str]] = None,
        model_name: Optional[str] = None,
        prompt: Optional[str] = None
    ):
        keys: List[str] = []
        if api_keys:
            keys.extend(api_keys)
        
        env_keys = os.environ.get("GEMINI_API_KEYS", "")
        if env_keys:
            keys.extend([k.strip() for k in env_keys.split(",") if k.strip()])
            
        single_key = os.environ.get("GEMINI_API_KEY", "")
        if single_key and single_key not in keys:
            keys.append(single_key.strip())

        self.api_keys = keys
        self._current_key_idx = 0
        self.model_name = model_name or os.environ.get("GEMINI_OCR_MODEL", "gemini-3.6-flash")
        self.prompt = prompt or (
            "Bạn là chuyên gia số hóa báo cáo tài chính Việt Nam. "
            "Hãy trích xuất toàn bộ văn bản và bảng biểu trong hình ảnh trang báo cáo tài chính này. "
            "Yêu cầu:\n"
            "1. Giữ nguyên định dạng bảng biểu dưới dạng Markdown table.\n"
            "2. Giữ nguyên mọi chữ số, đơn vị tiền tệ (triệu đồng, tỷ đồng, VND), mã số chỉ tiêu, ngày tháng.\n"
            "3. Không tự ý tóm tắt, không thêm lời bình."
        )
        self._clients: Dict[str, Any] = {}

    @property
    def name(self) -> str:
        return "gemini_vision"

    def is_available(self) -> bool:
        """Check if google-genai is installed and at least one API key is present."""
        if not self.api_keys:
            return False
        try:
            import google.genai
            return True
        except ImportError:
            return False

    def _get_client(self, api_key: str):
        if api_key not in self._clients:
            from google import genai
            self._clients[api_key] = genai.Client(api_key=api_key)
        return self._clients[api_key]

    def ocr_page_image(self, image: Image.Image) -> str:
        if not self.is_available():
            logger.debug("Gemini OCR skipped: No API key or google-genai not installed.")
            return ""

        from google.genai import types

        buf = io.BytesIO()
        image.save(buf, format="JPEG", quality=85)
        img_bytes = buf.getvalue()

        attempts = 0
        max_attempts = len(self.api_keys) * 2

        while attempts < max_attempts:
            active_key = self.api_keys[self._current_key_idx]
            try:
                client = self._get_client(active_key)
                part = types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg")
                
                logger.info(f"Dispatching page image to Gemini Vision OCR ({self.model_name})...")
                start_t = time.time()
                response = client.models.generate_content(
                    model=self.model_name,
                    contents=[self.prompt, part]
                )
                dur = time.time() - start_t
                text = (response.text or "").strip()
                logger.info(f"Gemini OCR completed in {dur:.2f}s ({len(text)} chars extracted).")
                return text

            except Exception as e:
                err_str = str(e).lower()
                logger.warning(f"Gemini OCR error with key index {self._current_key_idx}: {e}")
                
                if "429" in err_str or "resource_exhausted" in err_str or "quota" in err_str:
                    logger.warning("Gemini API quota/rate limit encountered. Rotating to next key if available...")
                    self._current_key_idx = (self._current_key_idx + 1) % len(self.api_keys)
                    attempts += 1
                    # If we circled through all keys, break immediately to allow fallback engines (EasyOCR GPU) to process
                    if attempts >= len(self.api_keys):
                        logger.warning("All Gemini keys exhausted or rate-limited. Falling back to local/GPU engine...")
                        break
                    time.sleep(0.5)
                else:
                    break

        return ""


class QwenVlOcrEngine(BaseOcrEngine):
    """Local offline Vision OCR using Qwen2.5-VL / Qwen3-VL via Ollama."""

    def __init__(
        self,
        host: Optional[str] = None,
        model: Optional[str] = None,
        prompt: Optional[str] = None,
        timeout: int = 120
    ):
        raw_host = host or os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        if not raw_host.startswith("http://") and not raw_host.startswith("https://"):
            raw_host = f"http://{raw_host}"
        raw_host = raw_host.replace("0.0.0.0", "127.0.0.1")
        self.host = raw_host
        self.model = model or os.environ.get("QWEN_VL_MODEL", "qwen2.5vl:7b")
        self.prompt = prompt or "Trích xuất nguyên văn toàn bộ nội dung và bảng biểu trong hình ảnh này thành văn bản Markdown table."
        self.timeout = timeout
        self._available = None

    @property
    def name(self) -> str:
        return f"QwenVL({self.model})"

    def is_available(self) -> bool:
        if self._available is None:
            try:
                import requests
                r = requests.get(f"{self.host.rstrip('/')}/api/tags", timeout=3)
                if r.status_code == 200:
                    models = [m.get("name") for m in r.json().get("models", [])]
                    self._available = any(self.model in m for m in models)
                else:
                    self._available = False
            except Exception:
                self._available = False
        return bool(self._available)

    def ocr_page_image(self, image: Image.Image) -> str:
        if not self.is_available():
            return ""
        try:
            import base64
            import requests
            buf = io.BytesIO()
            image.save(buf, format="JPEG", quality=85)
            img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

            payload = {
                "model": self.model,
                "prompt": self.prompt,
                "images": [img_b64],
                "stream": False,
                "options": {
                    "num_predict": 1500,
                    "temperature": 0.1
                }
            }
            endpoint = f"{self.host.rstrip('/')}/api/generate"
            r = requests.post(endpoint, json=payload, timeout=self.timeout)
            if r.status_code == 200:
                res_json = r.json()
                text = res_json.get("response", "").strip()
                if not text and res_json.get("thinking"):
                    th = res_json.get("thinking")
                    table_lines = [l for l in th.split("\n") if "|" in l or "BÁO CÁO" in l.upper()]
                    text = "\n".join(table_lines) if table_lines else th
                return text
        except Exception as e:
            logger.error(f"Qwen-VL OCR error on page: {e}")
        return ""


class DummyOcrEngine(BaseOcrEngine):
    """Fallback engine when no OCR dependency or key is available."""

    @property
    def name(self) -> str:
        return "dummy"

    def is_available(self) -> bool:
        return True

    def ocr_page_image(self, image: Image.Image) -> str:
        return ""


class ChainedFallbackOcrEngine(BaseOcrEngine):
    """Executes a chain of OCR engines in order of priority until valid text is extracted."""

    def __init__(self, engines: List[BaseOcrEngine]):
        self.engines = engines

    @property
    def name(self) -> str:
        engine_names = " -> ".join([e.name for e in self.engines])
        return f"ChainedFallback({engine_names})"

    def is_available(self) -> bool:
        return any(e.is_available() for e in self.engines)

    def ocr_page_image(self, image: Image.Image) -> str:
        for engine in self.engines:
            if not engine.is_available():
                logger.debug(f"OCR engine [{engine.name}] is not available. Trying next in chain...")
                continue

            try:
                logger.info(f"Attempting OCR using engine: [{engine.name}]")
                extracted = engine.ocr_page_image(image).strip()
                if extracted:
                    logger.info(f"Successfully extracted {len(extracted)} chars using [{engine.name}].")
                    return extracted
                else:
                    logger.warning(f"Engine [{engine.name}] returned empty text. Falling back...")
            except Exception as e:
                logger.warning(f"Engine [{engine.name}] encountered error: {e}. Falling back...")

        logger.warning("All OCR engines in fallback chain were exhausted. Returning empty text.")
        return ""


class OcrEngineFactory:
    """Factory to instantiate individual or chained OCR engines."""

    @staticmethod
    def create(engine_name: str = "fallback_chain", **kwargs) -> BaseOcrEngine:
        e = engine_name.lower().strip()
        if e in {"fallback_chain", "chain", "auto"}:
            engines = []
            qwen_engine = QwenVlOcrEngine(**kwargs.get("qwen_args", {}))
            if qwen_engine.is_available():
                engines.append(qwen_engine)
            easyocr_engine = EasyOcrEngine(**kwargs.get("easyocr_args", {}))
            if easyocr_engine.is_available():
                engines.append(easyocr_engine)
            if os.environ.get("USE_GEMINI", "false").lower() == "true":
                engines.append(GeminiMultimodalOcrEngine(**kwargs.get("gemini_args", {})))
            engines.extend([
                PaddleOcrEngine(**kwargs.get("paddle_args", {})),
                TesseractOcrEngine(),
                DummyOcrEngine()
            ])
            return ChainedFallbackOcrEngine(engines)
        elif e in {"qwen_vl", "qwenvl", "qwen2.5vl", "qwen", "vlm"}:
            return QwenVlOcrEngine(**kwargs)
        elif e in {"easyocr", "gpu"}:
            return EasyOcrEngine(**kwargs)
        elif e == "paddleocr":
            return PaddleOcrEngine(**kwargs)
        elif e in {"gemini", "google", "gemini_vision"}:
            return GeminiMultimodalOcrEngine(**kwargs)
        elif e == "tesseract":
            return TesseractOcrEngine(**kwargs)
        return DummyOcrEngine()
