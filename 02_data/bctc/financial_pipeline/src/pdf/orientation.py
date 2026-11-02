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
        Determines rotation angle (0 or 90) to make the text read upright.
        Uses horizontal vs vertical variance ratio of projection profiles.
        Executes in < 2ms per page.
        """
        # Cover page (page 1) typically has sparse text and company logo; usually upright
        if page_no == 1:
            return 0

        # If page is already landscape (width > height), no rotation needed
        if pix.width > pix.height:
            return 0

        img_np = np.frombuffer(pix.samples, dtype=np.uint8).reshape((pix.height, pix.width, pix.n))
        if pix.n >= 3:
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_np

        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        # Remove table border lines before projection to avoid grid-line interference
        vk = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 25))
        hk = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 1))
        vlines = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, vk)
        hlines = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, hk)
        text_only = cv2.subtract(cv2.subtract(thresh, vlines), hlines)

        # Projection profiles of text-only component
        h_proj = np.sum(text_only, axis=1, dtype=np.float64)
        v_proj = np.sum(text_only, axis=0, dtype=np.float64)

        h_var = np.var(np.diff(h_proj))
        v_var = np.var(np.diff(v_proj))
        ratio = h_var / (v_var + 1e-5)

        # If sparse text or low variance, keep upright
        if np.sum(text_only > 0) < 50 or (h_var < 1.0 and v_var < 1.0):
            return 0

        # True landscape scanned in portrait mode has text-only ratio < 0.40
        # Standard upright pages have ratio >= 0.80
        if ratio < 0.40:
            return 90  # Rotate 90 deg clockwise to make landscape text upright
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
            orig_rot = page.rotation
            page.set_rotation((orig_rot + needed_rot) % 360)
            highres_pix = page.get_pixmap(dpi=dpi)
            page.set_rotation(orig_rot)
        else:
            highres_pix = page.get_pixmap(dpi=dpi)

        del page
        return highres_pix
