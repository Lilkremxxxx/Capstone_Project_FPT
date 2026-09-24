# -*- coding: utf-8 -*-
"""Structured logging configuration for financial pipeline."""

import logging
import sys

def setup_logger(name: str = "financial_pipeline", level: int = logging.INFO) -> logging.Logger:
    """Configures a standardized console logger with timestamp and level."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(level)
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger
