#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Root entrypoint for running the Production Financial Pipeline on any machine."""

import os
import sys

# Ensure financial_pipeline is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PIPELINE_DIR = os.path.join(BASE_DIR, "financial_pipeline")
if PIPELINE_DIR not in sys.path:
    sys.path.insert(0, PIPELINE_DIR)

from financial_pipeline.main import main

if __name__ == "__main__":
    main()
