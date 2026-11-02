# -*- coding: utf-8 -*-
"""Structured logging configuration for financial pipeline."""

import logging
import sys

def setup_logger(name: str = "financial_pipeline", level: int = logging.INFO) -> logging.Logger:
    """Configures a standardized console logger with timestamp and level."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    logger.setLevel(level)
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    try:
        import os
        log_dir = os.path.join("data", "reports")
        os.makedirs(log_dir, exist_ok=True)
        file_handler = logging.FileHandler(os.path.join(log_dir, "pipeline.log"), encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception:
        pass

    return logger
