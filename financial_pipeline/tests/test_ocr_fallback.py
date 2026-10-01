# -*- coding: utf-8 -*-
import pytest
from PIL import Image
from unittest.mock import MagicMock, patch
from src.pdf.ocr import (
    BaseOcrEngine,
    PaddleOcrEngine,
    GeminiMultimodalOcrEngine,
    TesseractOcrEngine,
    DummyOcrEngine,
    ChainedFallbackOcrEngine,
    OcrEngineFactory
)

class MockFailingEngine(BaseOcrEngine):
    @property
    def name(self) -> str:
        return "mock_failing"

    def is_available(self) -> bool:
        return True

    def ocr_page_image(self, image: Image.Image) -> str:
        raise RuntimeError("Local OCR crash")

class MockEmptyEngine(BaseOcrEngine):
    @property
    def name(self) -> str:
        return "mock_empty"

    def is_available(self) -> bool:
        return True

    def ocr_page_image(self, image: Image.Image) -> str:
        return ""

class MockSuccessEngine(BaseOcrEngine):
    @property
    def name(self) -> str:
        return "mock_success"

    def is_available(self) -> bool:
        return True

    def ocr_page_image(self, image: Image.Image) -> str:
        return "DOANH THU THUAN: 15,000 TY DONG"

def test_chained_fallback_skips_unavailable_and_failing():
    img = Image.new("RGB", (50, 50), color="white")
    
    # Engine 1: Fails
    e1 = MockFailingEngine()
    # Engine 2: Empty
    e2 = MockEmptyEngine()
    # Engine 3: Succeeds
    e3 = MockSuccessEngine()
    
    chain = ChainedFallbackOcrEngine([e1, e2, e3])
    assert chain.is_available() is True
    
    text = chain.ocr_page_image(img)
    assert "DOANH THU THUAN" in text

def test_ocr_factory_creates_chained_engine():
    engine = OcrEngineFactory.create("fallback_chain")
    assert isinstance(engine, ChainedFallbackOcrEngine)
    assert len(engine.engines) in {3, 4, 5}

def test_gemini_ocr_key_rotation():
    img = Image.new("RGB", (50, 50), color="white")
    engine = GeminiMultimodalOcrEngine(api_keys=["key1", "key2"])
    
    # Mock client generate_content
    mock_client1 = MagicMock()
    mock_client1.models.generate_content.side_effect = Exception("429 ResourceExhausted: Quota exceeded")
    
    mock_client2 = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "| Chỉ tiêu | Q1/2026 |\n| Doanh thu | 15000 |"
    mock_client2.models.generate_content.return_value = mock_response
    mock_types = MagicMock()
    mock_genai = MagicMock()
    mock_genai.types = mock_types

    with patch.dict("sys.modules", {"google": MagicMock(), "google.genai": mock_genai, "google.genai.types": mock_types}), \
         patch.object(engine, "is_available", return_value=True), \
         patch.object(engine, "_get_client", side_effect=[mock_client1, mock_client2]):
        result = engine.ocr_page_image(img)
        assert "| Doanh thu | 15000 |" in result
