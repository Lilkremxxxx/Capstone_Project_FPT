"""The 48-ticker universe and its 10 sectors, from FPT_Capstone/Stock_universe.json."""

from __future__ import annotations

import json
from pathlib import Path

_PATH = Path(__file__).resolve().parents[5] / "Stock_universe.json"
_doc = json.loads(_PATH.read_text(encoding="utf-8"))

SYMBOLS: list[str] = list(_doc["symbols_list"])
SECTORS: dict[str, str] = {
    key: cat["name"].split(" (")[0] for key, cat in _doc["categories"].items()
}  # drop the long aside
SECTOR_OF: dict[str, str] = {sym: key for key, cat in _doc["categories"].items() for sym in cat["symbols"]}
