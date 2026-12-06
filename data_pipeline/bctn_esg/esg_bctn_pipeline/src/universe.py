r"""
Universe loader and validator.
Source of truth: universe_file in config/pipeline.yaml (default: <pipeline>/Universe.json)
Validates exactly 48 tickers without duplicates.
"""

from pathlib import Path
import json
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger("bctn.universe")


class UniverseValidationError(Exception):
    """Raised when Universe.json is invalid or does not contain exactly 48 unique tickers."""
    pass


def load_universe(universe_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Loads Universe.json from the specified path or project root.
    """
    if universe_path is None:
        from src.config import get_base_dir
        universe_path = get_base_dir() / "Universe.json"
    
    universe_path = Path(universe_path)
    if not universe_path.exists():
        msg = f"UNIVERSE_VALIDATION_ERROR: Universe file not found at {universe_path}"
        logger.error(msg)
        raise UniverseValidationError(msg)

    with open(universe_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data


def validate_universe(universe_data: Dict[str, Any]) -> List[str]:
    """
    Validates universe data structure and ticker integrity.
    Requires:
      - 'symbols_list' present and non-empty
      - len(symbols_list) == 48
      - total_symbols == 48
      - No duplicate tickers
    Returns list of verified uppercase ticker symbols.
    """
    if "symbols_list" not in universe_data:
        msg = "UNIVERSE_VALIDATION_ERROR: 'symbols_list' field missing in Universe.json"
        logger.error(msg)
        raise UniverseValidationError(msg)

    symbols = universe_data.get("symbols_list", [])
    total_symbols = universe_data.get("total_symbols")

    # Check length
    if len(symbols) != 48:
        msg = f"UNIVERSE_VALIDATION_ERROR: Expected 48 tickers in symbols_list, found {len(symbols)}"
        logger.error(msg)
        raise UniverseValidationError(msg)

    if total_symbols != 48:
        msg = f"UNIVERSE_VALIDATION_ERROR: total_symbols property is {total_symbols}, expected 48"
        logger.error(msg)
        raise UniverseValidationError(msg)

    # Check duplicates and normalize
    normalized_symbols = [str(s).strip().upper() for s in symbols]
    unique_symbols = set(normalized_symbols)
    if len(unique_symbols) != 48:
        msg = f"UNIVERSE_VALIDATION_ERROR: Duplicate tickers found! Unique count: {len(unique_symbols)} / 48"
        logger.error(msg)
        raise UniverseValidationError(msg)

    logger.info("UNIVERSE VALIDATED SUCCESSFULLY: Exactly 48 unique tickers confirmed.")
    return sorted(list(unique_symbols))


def get_universe_tickers(universe_path: Optional[Path] = None) -> List[str]:
    """Convenience function to load and validate universe tickers in one call."""
    data = load_universe(universe_path)
    return validate_universe(data)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    tickers = get_universe_tickers()
    print(f"Total Tickers: {len(tickers)}")
    print("Tickers list:")
    print(", ".join(tickers))
