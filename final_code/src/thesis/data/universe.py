"""Asset universes.

Two are defined:

* ``etf26`` — original 26-ETF cross-asset universe (thesis Table 1; legacy).
* ``bbg25`` — 25 Bloomberg macro instruments bundled in ``final_code/DATA.xlsx``
  (FX vs USD, equity index futures, commodity futures, rates futures).

``UNIVERSES`` is the registry keyed by ``DataCfg.universe``; each entry
exposes the ordered ticker tuple, the per-ticker group label dict, and a
group-colour map used by the plotting layer.
"""
from __future__ import annotations

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# etf26 (legacy)
# ---------------------------------------------------------------------------

TICKERS_ETF26: tuple[str, ...] = (
    # US Equity Sectors (11)
    "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "VOX", "IYR",
    # US Equity Indices (3)
    "SPY", "QQQ", "IWM",
    # International Equity (2)
    "EFA", "EEM",
    # Fixed Income (6)
    "SHY", "IEF", "TLT", "LQD", "HYG", "AGG",
    # Real Assets (4)
    "GLD", "USO", "DBC", "VNQ",
)

ETF26_GROUPS: dict[str, str] = {
    **dict.fromkeys(["XLB","XLE","XLF","XLI","XLK","XLP","XLU","XLV","XLY","VOX","IYR"],
                    "US Equity Sectors"),
    **dict.fromkeys(["SPY","QQQ","IWM"], "US Equity Indices"),
    **dict.fromkeys(["EFA","EEM"], "International Equity"),
    **dict.fromkeys(["SHY","IEF","TLT","LQD","HYG","AGG"], "Fixed Income"),
    **dict.fromkeys(["GLD","USO","DBC","VNQ"], "Real Assets"),
}

ETF26_GROUP_COLORS: dict[str, str] = {
    "US Equity Sectors":     "#1f77b4",
    "US Equity Indices":     "#2ca02c",
    "International Equity":  "#9467bd",
    "Fixed Income":          "#d62728",
    "Real Assets":           "#ff7f0e",
}

# Backwards-compatible aliases. Populated after BBG25 is defined below.
GROUPS: dict[str, str]
GROUP_COLORS: dict[str, str]


# ---------------------------------------------------------------------------
# bbg25 (active)
# ---------------------------------------------------------------------------

TICKERS_BBG25: tuple[str, ...] = (
    # FX vs USD (8)
    "AUDUSD Curncy", "BRLUSD Curncy", "CADUSD Curncy", "CHFUSD Curncy",
    "EURUSD Curncy", "GBPUSD Curncy", "HKDUSD Curncy", "JPYUSD Curncy",
    # Equity index futures (9)
    "BZ1 Index", "ES1 Index", "HI1 Index", "NK1 Index", "NQ1 Index",
    "SM1 Index", "VG1 Index", "XP1 Index", "Z 1 Index",
    # Commodity futures (4)
    "CL1 Comdty", "CN1 Comdty", "GC1 Comdty", "SI1 Comdty",
    # Rates futures (4)
    "G 1 Comdty", "RX1 Comdty", "TY1 Comdty", "XM1 Comdty",
)

BBG25_GROUPS: dict[str, str] = {
    **dict.fromkeys(["AUDUSD Curncy","BRLUSD Curncy","CADUSD Curncy","CHFUSD Curncy",
                     "EURUSD Curncy","GBPUSD Curncy","HKDUSD Curncy","JPYUSD Curncy"], "FX"),
    **dict.fromkeys(["BZ1 Index","ES1 Index","HI1 Index","NK1 Index","NQ1 Index",
                     "SM1 Index","VG1 Index","XP1 Index","Z 1 Index"], "EquityIdx"),
    **dict.fromkeys(["CL1 Comdty","CN1 Comdty","GC1 Comdty","SI1 Comdty"], "Commodity"),
    **dict.fromkeys(["G 1 Comdty","RX1 Comdty","TY1 Comdty","XM1 Comdty"], "Rates"),
}

BBG25_GROUP_COLORS: dict[str, str] = {
    "FX":        "#1f77b4",
    "EquityIdx": "#2ca02c",
    "Commodity": "#ff7f0e",
    "Rates":     "#d62728",
}


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class UniverseSpec:
    tickers: tuple[str, ...]
    groups: dict[str, str]
    group_colors: dict[str, str]


UNIVERSES: dict[str, UniverseSpec] = {
    "etf26": UniverseSpec(TICKERS_ETF26, ETF26_GROUPS, ETF26_GROUP_COLORS),
    "bbg25": UniverseSpec(TICKERS_BBG25, BBG25_GROUPS, BBG25_GROUP_COLORS),
}

# Union views — populated for legacy callsites (plotting helpers, label lookups)
# that historically pulled a single global ``GROUPS``/``GROUP_COLORS`` dict.
# Tickers across the two universes do not collide (etf26 = US 3-letter, bbg25 =
# Bloomberg vendor strings with suffixes), so the merged view is unambiguous.
GROUPS = {**ETF26_GROUPS, **BBG25_GROUPS}
GROUP_COLORS = {**ETF26_GROUP_COLORS, **BBG25_GROUP_COLORS}


def universe(name: str = "etf26") -> tuple[str, ...]:
    if name not in UNIVERSES:
        raise ValueError(f"unknown universe: {name}")
    return UNIVERSES[name].tickers


def universe_groups(name: str = "etf26") -> dict[str, str]:
    if name not in UNIVERSES:
        raise ValueError(f"unknown universe: {name}")
    return UNIVERSES[name].groups


def universe_group_colors(name: str = "etf26") -> dict[str, str]:
    if name not in UNIVERSES:
        raise ValueError(f"unknown universe: {name}")
    return UNIVERSES[name].group_colors
