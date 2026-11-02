"""
PDF processing utilities using PyMuPDF (fitz) and Pillow.
Handles PDF verification, SHA-256 calculation, page rendering,
vector reference extraction, and numeric cross-checking.

NOTE: PyMuPDF text is strictly reference for validation/QA.
Final transcription is strictly Qwen2.5-VL-7B.
"""

from pathlib import Path
import hashlib
import re
from typing import Tuple, List, Optional, Dict, Any
from PIL import Image
import io

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

# Numeric patterns for financial cross-checking
NUMERIC_RE = re.compile(r"\(?-?\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?%?\)?")


def compute_sha256(file_path: Path) -> str:
    """Computes SHA-256 hash of a file."""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def validate_pdf_file(pdf_path: Path) -> Tuple[bool, int, str, int, Optional[str]]:
    """
    Validates a PDF file.
    Checks %PDF header signature, PyMuPDF loadability, and page count.
    Returns: (is_valid, page_count, sha256_hash, file_size_bytes, error_message)
    """
    if not pdf_path.exists():
        return False, 0, "", 0, "File does not exist"

    file_size = pdf_path.stat().st_size
    if file_size < 1024:
        return False, 0, "", file_size, "File is too small to be a valid PDF (< 1KB)"

    # Check %PDF magic bytes
    with open(pdf_path, "rb") as f:
        header = f.read(1024)
        if b"%PDF" not in header:
            return False, 0, "", file_size, "Missing %PDF magic header"

    sha256_hash = compute_sha256(pdf_path)

    if fitz is None:
        return True, 0, sha256_hash, file_size, "PyMuPDF not yet imported"

    try:
        doc = fitz.open(pdf_path)
        page_count = len(doc)
        doc.close()
        if page_count <= 0:
            return False, 0, sha256_hash, file_size, "PDF contains 0 pages"
        return True, page_count, sha256_hash, file_size, None
    except Exception as e:
        return False, 0, sha256_hash, file_size, f"PyMuPDF open failed: {str(e)}"


def render_pdf_page(
    pdf_path: Path,
    page_num: int,  # 1-indexed
    dpi: int = 250,
    output_path: Optional[Path] = None
) -> Image.Image:
    """
    Renders a 1-indexed PDF page to a PIL RGB image at specified DPI.
    Saves atomically to output_path if provided.
    """
    if fitz is None:
        raise RuntimeError("PyMuPDF is required for page rendering")

    doc = fitz.open(pdf_path)
    if page_num < 1 or page_num > len(doc):
        doc.close()
        raise IndexError(f"Page number {page_num} out of bounds (1..{len(doc)})")

    page = doc[page_num - 1]
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    doc.close()

    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = output_path.with_suffix(".tmp")
        img.save(tmp_path, format="PNG")
        tmp_path.replace(output_path)

    return img


def extract_vector_reference(pdf_path: Path, output_file: Optional[Path] = None) -> str:
    """
    Extracts text from PDF vector layer for reference and QA cross-check.
    Saves to vector_reference.md if output_file is provided.
    """
    if fitz is None:
        raise RuntimeError("PyMuPDF is required for vector extraction")

    doc = fitz.open(pdf_path)
    pages_text = []

    for i, page in enumerate(doc):
        page_num = i + 1
        # Extract sorted text
        txt = page.get_text("text", sort=True)
        header = f"<!-- PAGE:{page_num} -->\n<!-- TYPE:VECTOR_REFERENCE -->\n"
        pages_text.append(header + txt.strip() + "\n")

    doc.close()
    full_reference = "\n".join(pages_text)

    if output_file is not None:
        output_file = Path(output_file)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        tmp_file = output_file.with_suffix(".tmp")
        with open(tmp_file, "w", encoding="utf-8") as f:
            f.write(full_reference)
        tmp_file.replace(output_file)

    return full_reference


def extract_page_vector_text(pdf_path: Path, page_num: int) -> str:
    """Extracts vector text for a single 1-indexed page."""
    if fitz is None:
        return ""
    doc = fitz.open(pdf_path)
    if page_num < 1 or page_num > len(doc):
        doc.close()
        return ""
    page = doc[page_num - 1]
    txt = page.get_text("text", sort=True)
    doc.close()
    return txt.strip()


def extract_numeric_tokens(text: str) -> List[str]:
    """Extracts numeric strings, percentages, and financial quantities."""
    raw_nums = NUMERIC_RE.findall(text)
    clean_nums = []
    for n in raw_nums:
        stripped = n.strip("() %")
        # Ensure it has digits and is at least 1 character
        if any(c.isdigit() for c in stripped):
            clean_nums.append(n)
    return clean_nums


def cross_check_numerics(vector_text: str, qwen_text: str) -> Dict[str, Any]:
    """
    Compares numeric tokens between vector reference and Qwen OCR.
    Only applicable if vector layer has sufficient numbers (> 5).
    Returns metrics and flags NUMERIC_MISMATCH if significant discrepancy exists.
    """
    vec_nums = set(extract_numeric_tokens(vector_text))
    qwen_nums = set(extract_numeric_tokens(qwen_text))

    if len(vec_nums) < 5:
        # Scanned page or minimal vector text: cannot reliably use vector for cross-check
        return {
            "applicable": False,
            "vector_count": len(vec_nums),
            "qwen_count": len(qwen_nums),
            "missing_count": 0,
            "mismatch_ratio": 0.0,
            "status": "PASSED"
        }

    # Numerics in vector text that Qwen missed
    missing_in_qwen = vec_nums - qwen_nums
    mismatch_ratio = len(missing_in_qwen) / len(vec_nums)

    # Threshold: if more than 20% of vector numbers are missing in Qwen transcription
    status = "NUMERIC_MISMATCH" if mismatch_ratio > 0.20 else "PASSED"

    return {
        "applicable": True,
        "vector_count": len(vec_nums),
        "qwen_count": len(qwen_nums),
        "missing_count": len(missing_in_qwen),
        "missing_samples": list(missing_in_qwen)[:10],
        "mismatch_ratio": round(mismatch_ratio, 4),
        "status": status
    }


def create_page_tiles(
    image: Image.Image,
    tile_mode: str = "vertical_split",
    overlap_ratio: float = 0.15
) -> List[Tuple[Image.Image, Tuple[int, int, int, int]]]:
    """
    Splits page image into tiles with overlap for TILE mode OCR.
    Supported modes:
      - 'vertical_split': Top and Bottom halves (with overlap)
      - 'quadrant': 4 quadrants (2x2) with overlap
    Returns list of (tile_image, (left, top, right, bottom))
    """
    w, h = image.size
    tiles = []

    if tile_mode == "vertical_split":
        overlap_px = int(h * overlap_ratio)
        mid = h // 2
        # Top half
        top_box = (0, 0, w, min(h, mid + overlap_px))
        tiles.append((image.crop(top_box), top_box))
        # Bottom half
        bottom_box = (0, max(0, mid - overlap_px), w, h)
        tiles.append((image.crop(bottom_box), bottom_box))

    elif tile_mode == "quadrant":
        overlap_x = int(w * overlap_ratio)
        overlap_y = int(h * overlap_ratio)
        mid_x, mid_y = w // 2, h // 2

        boxes = [
            (0, 0, min(w, mid_x + overlap_x), min(h, mid_y + overlap_y)),  # Top-left
            (max(0, mid_x - overlap_x), 0, w, min(h, mid_y + overlap_y)),  # Top-right
            (0, max(0, mid_y - overlap_y), min(w, mid_x + overlap_x), h),  # Bottom-left
            (max(0, mid_x - overlap_x), max(0, mid_y - overlap_y), w, h),  # Bottom-right
        ]
        for box in boxes:
            tiles.append((image.crop(box), box))
    else:
        # Default fallback
        tiles.append((image, (0, 0, w, h)))

    return tiles
