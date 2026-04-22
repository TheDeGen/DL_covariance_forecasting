"""26-ETF cross-asset universe (thesis Table 1)."""
from __future__ import annotations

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

GROUPS: dict[str, str] = {
    **dict.fromkeys(["XLB","XLE","XLF","XLI","XLK","XLP","XLU","XLV","XLY","VOX","IYR"],
                    "US Equity Sectors"),
    **dict.fromkeys(["SPY","QQQ","IWM"], "US Equity Indices"),
    **dict.fromkeys(["EFA","EEM"], "International Equity"),
    **dict.fromkeys(["SHY","IEF","TLT","LQD","HYG","AGG"], "Fixed Income"),
    **dict.fromkeys(["GLD","USO","DBC","VNQ"], "Real Assets"),
}

GROUP_COLORS: dict[str, str] = {
    "US Equity Sectors":     "#1f77b4",
    "US Equity Indices":     "#2ca02c",
    "International Equity":  "#9467bd",
    "Fixed Income":          "#d62728",
    "Real Assets":           "#ff7f0e",
}


def universe(name: str = "etf26") -> tuple[str, ...]:
    if name == "etf26":
        return TICKERS_ETF26
    raise ValueError(f"unknown universe: {name}")
