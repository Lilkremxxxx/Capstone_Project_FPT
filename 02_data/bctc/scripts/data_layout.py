"""Resolve ticker folders to the shared three-PC data layout."""
from pathlib import Path

PC_BANG = frozenset("CII DXG FPT HAG HPG ITA KBC MWG NVL SBT VHM VIC VNM DGC DCM DPM".split())
PC_TUAN = frozenset("VRE KDH PDR SSI VND VCI NKG HSG MSN SAB GAS PLX POW PVD GMD HAH".split())
LAP_NAM = frozenset("ACB BID CTG HDB LPB MBB SHB STB TCB VCB VIB VPB BVH FRT PNJ VJC".split())


def ticker_directory(ticker: str, data_root: str | Path) -> Path:
    """Return a ticker's assigned machine directory under the shared root."""
    symbol = ticker.upper()
    if symbol in PC_BANG:
        machine = "PC_Bang"
    elif symbol in PC_TUAN:
        machine = "PC_Tuan"
    elif symbol in LAP_NAM:
        machine = "Lap_Nam"
    else:
        raise ValueError(f"Ticker is not assigned in the 48-symbol universe: {symbol}")
    return Path(data_root) / machine / symbol
