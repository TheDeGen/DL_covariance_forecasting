"""Asset universe.

``fmp32`` — 32 instruments pulled from Financial Modeling Prep, January 2008
to December 2025:

* FX vs USD direct pairs (8): AUD, CAD, CHF, EUR, GBP, JPY, NZD, NOK
* Equity index ETFs (10): SPY, QQQ, IWM, EFA, EEM, EWJ, EWU, FEZ, EWA, EWZ
* Commodity ETFs (6): GLD, SLV, USO, DBA, DBB, DBC
* Rates / fixed-income ETFs (8): SHY, IEF, TLT, TIP, LQD, HYG, EMB, BWX

All instruments are publicly listed and reproducible from FMP; HYG/EMB/BWX
have ETF-inception dates in 2007 which is why the canonical sample window
starts 2008-01-02 (full cross-section availability).
"""
from __future__ import annotations

from dataclasses import dataclass


# ---------------------------------------------------------------------------
# fmp32
# ---------------------------------------------------------------------------

TICKERS_FMP32: tuple[str, ...] = (
    # FX vs USD direct pairs (8)
    "AUDUSD", "CADUSD", "CHFUSD", "EURUSD", "GBPUSD", "JPYUSD", "NZDUSD", "NOKUSD",
    # Equity index ETFs (10)
    "SPY", "QQQ", "IWM", "EFA", "EEM", "EWJ", "EWU", "FEZ", "EWA", "EWZ",
    # Commodity ETFs (6)
    "GLD", "SLV", "USO", "DBA", "DBB", "DBC",
    # Rates / fixed-income ETFs (8)
    "SHY", "IEF", "TLT", "TIP", "LQD", "HYG", "EMB", "BWX",
)

FX_TICKERS: frozenset[str] = frozenset({
    "AUDUSD", "CADUSD", "CHFUSD", "EURUSD", "GBPUSD", "JPYUSD", "NZDUSD", "NOKUSD",
})

FMP32_GROUPS: dict[str, str] = {
    **dict.fromkeys(["AUDUSD","CADUSD","CHFUSD","EURUSD","GBPUSD","JPYUSD","NZDUSD","NOKUSD"], "FX"),
    **dict.fromkeys(["SPY","QQQ","IWM","EFA","EEM","EWJ","EWU","FEZ","EWA","EWZ"], "Equity"),
    **dict.fromkeys(["GLD","SLV","USO","DBA","DBB","DBC"], "Commodity"),
    **dict.fromkeys(["SHY","IEF","TLT","TIP","LQD","HYG","EMB","BWX"], "Rates"),
}

FMP32_GROUP_COLORS: dict[str, str] = {
    "FX":        "#1f77b4",
    "Equity":    "#2ca02c",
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
    "fmp32": UniverseSpec(TICKERS_FMP32, FMP32_GROUPS, FMP32_GROUP_COLORS),
}

# Module-level aliases for legacy callsites that read a single global mapping.
GROUPS: dict[str, str] = dict(FMP32_GROUPS)
GROUP_COLORS: dict[str, str] = dict(FMP32_GROUP_COLORS)


def universe(name: str = "fmp32") -> tuple[str, ...]:
    if name not in UNIVERSES:
        raise ValueError(f"unknown universe: {name}")
    return UNIVERSES[name].tickers


def universe_groups(name: str = "fmp32") -> dict[str, str]:
    if name not in UNIVERSES:
        raise ValueError(f"unknown universe: {name}")
    return UNIVERSES[name].groups


def universe_group_colors(name: str = "fmp32") -> dict[str, str]:
    if name not in UNIVERSES:
        raise ValueError(f"unknown universe: {name}")
    return UNIVERSES[name].group_colors
