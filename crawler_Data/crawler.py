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

DEFAULT_VN30_TICKERS = [
    "HPG", "FPT", "VNM", "VHM", "MWG", "SSI", "VCB", "MBB", "TCB", "ACB",
    "STB", "MSN", "VPB", "REE", "VIC", "DGC", "PDR", "HDB", "KDH", "GVR",
    "GAS", "SAB", "VJC", "VRE", "BID", "CTG", "PLX", "POW", "SHB", "TPB"
]

VNSI_TOP20 = [
    "HPG", "FPT", "VNM", "VHM", "MWG", "SSI", "VCB", "MBB", "TCB", "ACB",
    "STB", "MSN", "VPB", "REE", "VIC", "DGC", "PDR", "HDB", "KDH", "GVR"
]

def load_categories():
    cat_file = os.path.join(CRAWLER_DIR, "categories.txt")
    sector_map = {}
    if os.path.exists(cat_file):
        with open(cat_file, "r", encoding="utf-8-sig") as f:
            for line in f:
                if ":" in line:
                    s, raw = line.split(":", 1)
                    sector_map[s.strip()] = [t.strip().upper() for t in raw.split(",") if t.strip()]
    return sector_map

SECTOR_MAP = load_categories()

def get_ticker_sector(ticker):
    for s, t_list in SECTOR_MAP.items():
        if ticker in t_list:
            return s
    return "Khác"

def load_stock_universe():
    stock_file = os.path.join(CRAWLER_DIR, "stock_list.txt")
    if os.path.exists(stock_file):
        with open(stock_file, "r", encoding="utf-8-sig") as f:
            raw = f.read().strip()
            return list(dict.fromkeys([t.strip().upper() for t in raw.split(",") if t.strip()]))
    return DEFAULT_VN30_TICKERS
