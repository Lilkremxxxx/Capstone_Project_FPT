from typing import Dict, List, Set

class SectorApplicabilityMatrix:
    """
    Defines indicator applicability across economic sectors and regulatory regimes.
    Academic grounding: Materiality guidelines (GRI 3, SASB Financials, CSI 2025).
    """

    VERSION = "v1.0"

    # 18 Standard indicators
    ALL_INDICATORS = [
        "E01", "E02", "E03", "E04", "E05", "E06",
        "S01", "S02", "S03", "S04", "S05", "S06",
        "G01", "G02", "G03", "G04", "G05", "G06"
    ]

    # Sector specific non-applicable overrides
    # e.g., Banks and pure Securities firms do not operate heavy industrial manufacturing facilities;
    # heavy industrial effluents (E04) are not applicable unless operating physical real estate.
    SECTOR_EXCLUSIONS: Dict[str, Set[str]] = {
        "ngân hàng": set(), # In VN, banks report office waste & energy, all indicators scored
        "chứng khoán": {"E04"}, # Industrial effluents/toxic waste not applicable for brokerage offices
        "securities": {"E04"},
        "banking": set(),
    }

    @classmethod
    def get_applicable_indicators(cls, sector: str, fiscal_year: int = 2023) -> List[str]:
        sec_clean = sector.strip().lower()
        excluded = set()
        for k, exc in cls.SECTOR_EXCLUSIONS.items():
            if k in sec_clean:
                excluded = exc
                break

        return [ind for ind in cls.ALL_INDICATORS if ind not in excluded]

    @classmethod
    def is_applicable(cls, indicator_id: str, sector: str, fiscal_year: int = 2023) -> bool:
        return indicator_id in cls.get_applicable_indicators(sector, fiscal_year)
