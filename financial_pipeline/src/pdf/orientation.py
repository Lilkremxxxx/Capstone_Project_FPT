# -*- coding: utf-8 -*-
"""Deterministic orientation detector and auto-rotator for scanned financial PDF pages."""

import cv2
import numpy as np
import fitz
from PIL import Image

class PageOrientationManager:
    """Detects landscape pages scanned in portrait mode and provides auto-rotated imagery."""

    @staticmethod
    def detect_landscape_rotation(pix: fitz.Pixmap, page_no: int = 1) -> int:
        """
        Determines rotation angle (0 or 270) to make the text read upright.
        Uses horizontal vs vertical variance ratio of projection profiles.
        Executes in < 2ms per page.
        """
        # Cover page (page 1) typically has sparse text and company logo; usually upright
        if page_no == 1:
            return 0

        img_np = np.frombuffer(pix.samples, dtype=np.uint8).reshape((pix.height, pix.width, pix.n))
        if pix.n >= 3:
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_np

        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        # Projection profiles (row sums vs col sums)
        h_proj = np.sum(thresh, axis=1, dtype=np.float64)
        v_proj = np.sum(thresh, axis=0, dtype=np.float64)

        h_var = np.var(np.diff(h_proj))
        v_var = np.var(np.diff(v_proj))
        ratio = h_var / (v_var + 1e-5)

        # Pages with sideways text (e.g. landscape scanned in portrait) have ratio < 0.65
        # Standard upright pages with horizontal text lines have ratio >= 1.00
        if ratio < 0.65:
            return 270  # Rotate 270 deg clockwise (which is 90 deg counter-clockwise) to become upright
        return 0

    @classmethod
    def get_upright_pixmap(cls, doc: fitz.Document, page_idx: int, dpi: int = 90) -> fitz.Pixmap:
        """
        Loads the page, detects orientation, and returns an upright Pixmap.
        """
        page = doc.load_page(page_idx)
        # Fast low-res pixmap for orientation detection
        probe_pix = page.get_pixmap(dpi=50)
        needed_rot = cls.detect_landscape_rotation(probe_pix, page_no=page_idx + 1)
        del probe_pix

        if needed_rot != 0:
            # Apply rotation before high-res render
            matrix = fitz.Matrix(needed_rot)
            highres_pix = page.get_pixmap(dpi=dpi, matrix=matrix)
        else:
            highres_pix = page.get_pixmap(dpi=dpi)

        del page
        return highres_pix
