#!/usr/bin/env python3
"""
Capstone Project FPT - Vietnam Equities Multi-Source Data Crawler
"""
import os, sys, time, csv, json, sqlite3, argparse, subprocess
from datetime import datetime, timedelta

CRAWLER_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CRAWLER_DIR)

try:
    import pandas as pd
    import numpy as np
except ImportError:
    pass

try:
    from vnstock import Quote, Financial, Company, Stock
    VNSTOCK_AVAILABLE = True
except ImportError:
    VNSTOCK_AVAILABLE = False
