"""Bloomberg 25-instrument static export loader.

Reads the bundled ``DATA.xlsx`` (sheet ``static``), returns the price panel
indexed by date with one column per Bloomberg ticker. Downstream code
converts to log returns via :func:`thesis.data.returns.log_returns`.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd


def load_bbg25(path: Path, start: date, end: date) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="static", engine="openpyxl")
    df = df.rename(columns={"Dates": "date"}).set_index("date")
    df.index = pd.DatetimeIndex(df.index)
    return df.loc[start:end]
