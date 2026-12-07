"""Shared paths, edge/node schema, name normalisation and the 48-ticker alias table."""
import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

GB = Path(__file__).resolve().parents[1]           # graph_build/
ROOT = GB.parents[3]                                # AI Capstone/
RAW, OUT = GB / "raw", GB / "out"
FULL_TEXT = RAW / "full_text"
FILINGS = ROOT / "FinSTAR_dataset/sources/bctc_filings.parquet"
OHLCV = ROOT / "Training_model/sources/Data_OHLC/ohlcv_daily.csv"
MACRO = ROOT / "Training_model/sources/Data_OHLC/macro_series.csv"
NEWS = ROOT / "news_daily_pc1/News/v2/data_v2_4/full_canonical_news_v2_4.parquet"
UNIVERSE = ROOT / "Stock_universe.json"

EDGE_COLS = ["src", "dst", "rel_type", "source", "evidence", "valid_from", "valid_to", "value", "confidence", "pit_safe"]
NODE_COLS = ["id", "name", "type", "ticker", "in_universe", "aliases"]

_uni = json.loads(UNIVERSE.read_text(encoding="utf-8"))
TICKERS = list(_uni["symbols_list"])
SECTORS = {k: (v["name"], v["symbols"]) for k, v in _uni["categories"].items()}

LEGAL = [r"cong ty co phan", r"cong ty cp", r"ctcp", r"cong ty tnhh mot thanh vien", r"cong ty tnhh mtv",
         r"cong ty tnhh", r"tnhh mot thanh vien", r"tnhh mtv", r"tnhh", r"cong ty", r"joint stock company",
         r"\bjsc\b", r"co\.?,? ltd\.?", r"\bltd\b", r"\bcorporation\b", r"\bcorp\b"]


def strip_accents(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def core_name(raw):
    """Legal-form-free, accent-free, lowercase key used for entity resolution (exact match only)."""
    s = unicodedata.normalize("NFC", str(raw)).strip()
    s = re.sub(r"\(.*?\)|“.*?”|\".*?\"", " ", s)            # drop quoted abbreviations like ("MML")
    s = strip_accents(s).lower()
    s = s.replace("thuong mai co phan", "tmcp").replace("co phan", "cp").replace("trach nhiem huu han", "tnhh")
    s = re.sub(r"cong ty cp|cong ty co phan", " ", s)
    for p in LEGAL:
        s = re.sub(p, " ", s)
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(r"\b(cp|va cac cong ty con)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# Core names (after core_name) that resolve to an in-universe ticker. Exact match only, so
# "van hanh vincom retail" or "vincom retail landmark 81" never collapse onto VRE.
TICKER_ALIASES = {
    "ACB": ["ngan hang tmcp a chau"], "BID": ["ngan hang tmcp dau tu va phat trien viet nam"],
    "BVH": ["tap doan bao viet"], "CII": ["dau tu ha tang ky thuat thanh pho ho chi minh", "dau tu ha tang ky thuat tp ho chi minh"],
    "CTG": ["ngan hang tmcp cong thuong viet nam"], "DCM": ["phan bon dau khi ca mau"],
    "DGC": ["tap doan hoa chat duc giang"], "DPM": ["tong phan bon va hoa chat dau khi"],
    "DXG": ["tap doan dat xanh"], "FPT": ["fpt"], "FRT": ["dich vu ban le ky thuat so fpt", "ban le ky thuat so fpt"],
    "GAS": ["tong khi viet nam", "tong khi viet nam ctcp"], "GMD": ["gemadept"],
    "HAG": ["hoang anh gia lai"], "HAH": ["van tai va xep do hai an"],
    "HDB": ["ngan hang tmcp phat trien thanh pho ho chi minh"], "HPG": ["tap doan hoa phat"],
    "HSG": ["tap doan hoa sen"], "ITA": ["dau tu va cong nghiep tan tao"],
    "KBC": ["tong phat trien do thi kinh bac"], "KDH": ["dau tu va kinh doanh nha khang dien"],
    "LPB": ["ngan hang tmcp loc phat viet nam", "ngan hang tmcp buu dien lien viet"],
    "MBB": ["ngan hang tmcp quan doi"], "MSN": ["tap doan masan"], "MWG": ["dau tu the gioi di dong"],
    "NKG": ["thep nam kim"], "NVL": ["tap doan dau tu dia oc no va"], "PDR": ["phat trien bat dong san phat dat"],
    "PLX": ["tap doan xang dau viet nam"], "PNJ": ["vang bac da quy phu nhuan"],
    "POW": ["tong dien luc dau khi viet nam"], "PVD": ["tong khoan va dich vu khoan dau khi"],
    "SAB": ["tong bia ruou nuoc giai khat sai gon"], "SBT": ["thanh thanh cong bien hoa"],
    "SHB": ["ngan hang tmcp sai gon ha noi"], "SSI": ["chung khoan ssi"], "STB": ["ngan hang tmcp sai gon thuong tin"],
    "TCB": ["ngan hang tmcp ky thuong viet nam"], "VCB": ["ngan hang tmcp ngoai thuong viet nam"],
    "VCI": ["chung khoan vietcap", "chung khoan ban viet"], "VIB": ["ngan hang tmcp quoc te viet nam"],
    "VJC": ["hang khong vietjet"], "VND": ["chung khoan vndirect"], "VNM": ["sua viet nam"],
    "VPB": ["ngan hang tmcp viet nam thinh vuong"], "VHM": ["vinhomes"], "VIC": ["tap doan vingroup", "vingroup"],
    "VRE": ["vincom retail"],
}
CORE2TICKER = {a: t for t, al in TICKER_ALIASES.items() for a in al}


def entity_id(raw_name):
    """Ticker if the core name is a known alias of a universe company, else 'co:<core>'."""
    c = core_name(raw_name)
    if "vinspeed" in c:          # 'Công ty CP Đầu tư và Phát triển Đường sắt Cao tốc VinSpeed' is also printed as 'VinSpeed'
        return "co:vinspeed"
    return CORE2TICKER.get(c) or ("co:" + c.replace(" ", "_") if c else None)


def edges_frame(rows):
    df = pd.DataFrame(rows, columns=EDGE_COLS)
    for c in ("valid_from", "valid_to"):
        df[c] = pd.to_datetime(df[c])
    return df
