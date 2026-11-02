# -*- coding: utf-8 -*-
"""Helper utilities for quarter normalization and text manipulation."""

import re

def normalize_quarter(q_input: str | int) -> str:
    """
    Normalizes arbitrary quarter representations (1, '1', 'Q1', 'q1', 'QUY 1', 'Quý 1') into canonical 'Q1'..'Q4'.
    Raises ValueError on invalid formats.
    """
    if q_input is None:
        raise ValueError("Quarter input cannot be None.")
    
    s = str(q_input).strip().upper()
    s = s.replace("QUÝ", "").replace("QUY", "").replace("QUARTER", "").replace("Q", "").strip()
    
    if s in {"1", "I"}:
        return "Q1"
    elif s in {"2", "II"}:
        return "Q2"
    elif s in {"3", "III"}:
        return "Q3"
    elif s in {"4", "IV"}:
        return "Q4"
    else:
        raise ValueError(f"Invalid quarter format: '{q_input}'. Must be 1, 2, 3, or 4.")

def clean_vietnamese_text(text: str) -> str:
    """Normalizes spaces and removes null bytes from extracted strings."""
    if not text:
        return ""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
