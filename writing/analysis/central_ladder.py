"""The covariance-forecasting value ladder (fig:central-ladder).

Single exhibit answering the central question on one axis: where does the
quasi-diagonal (QD) ordering land between a no-forecast floor and a
perfect-foresight oracle, relative to the asset-class-grouped (ACG) control, the
1/N benchmark, and the DCC-GARCH benchmark. Two facets (GMV | HRP), deep-side
harness, mean-of-Sharpe convention. Reads `central_ladder_data.json` produced by
`deep_side_comparison.py`; no thesis imports needed.

Run:
    final_code/.venv/bin/python writing/analysis/central_ladder.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = Path(__file__).resolve().parent / "figures"
DATA = json.loads((FIG / "central_ladder_data.json").read_text())
OUT = Path(__file__).resolve().parents[1] / "figures" / "central_ladder.pdf"

C_DEEP = "#4C72B0"      # ACG / QD deep cells
C_FLOOR = "#8C8C8C"     # no-forecast floor
C_ORACLE = "#55A868"    # perfect-foresight oracle
C_NAIVE = "#8172B2"     # 1/N
C_DCC = "#C44E52"       # DCC (cross-harness guest)


def _rows(facet: dict):
    """(label, sharpe, lo, hi, colour, marker, is_band) ordered by Sharpe asc."""
    r = [
        ("No-forecast floor",      facet["floor"], None, None, C_FLOOR, "D", False),
        ("Asset-class-grouped",    facet["acg"]["mean"], facet["acg"]["lo"], facet["acg"]["hi"], C_DEEP, "o", True),
        ("Quasi-diagonal",         facet["qd"]["mean"],  facet["qd"]["lo"],  facet["qd"]["hi"],  C_DEEP, "o", True),
        ("1/N benchmark",          facet["oneN"], None, None, C_NAIVE, "s", False),
        ("DCC-GARCH$^{*}$",        facet["dcc"],  None, None, C_DCC, "^", False),
        ("Perfect-foresight oracle", facet["oracle"], None, None, C_ORACLE, "D", False),
    ]
    return sorted(r, key=lambda x: x[1])


def _panel(ax, facet, title):
    rows = _rows(facet)
    ys = list(range(len(rows)))
    floor_x, oracle_x = facet["floor"], facet["oracle"]
    lo_b, hi_b = min(floor_x, oracle_x), max(floor_x, oracle_x)
    ax.axvspan(lo_b, hi_b, color=C_ORACLE, alpha=0.06, zorder=0)
    ax.axvline(floor_x, ls="--", lw=1.0, color=C_FLOOR, zorder=1)
    ax.axvline(oracle_x, ls="--", lw=1.0, color=C_ORACLE, zorder=1)
    for y, (lbl, x, lo, hi, col, mk, band) in zip(ys, rows):
        if band and lo is not None:
            ax.errorbar(x, y, xerr=[[x - lo], [hi - x]], fmt=mk, color=col,
                        ecolor=col, elinewidth=1.4, capsize=3, ms=6, zorder=3)
        else:
            ax.plot(x, y, mk, color=col, ms=7, zorder=3)
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    ax.set_title(title, fontsize=11)
    ax.set_xlabel("Post-cost annualised Sharpe", fontsize=9)
    ax.grid(axis="x", alpha=0.3)
    ax.margins(y=0.12)


def main() -> int:
    fig, (axg, axh) = plt.subplots(1, 2, figsize=(11, 3.8), sharex=False)
    _panel(axg, DATA["gmv"], "GMV")
    _panel(axh, DATA["hrp"], "HRP")

    g = DATA["gap_gmv"]
    axg.annotate(
        f"QD$-$ACG gap {g['mean']:+.3f}\n95\\%% CI [{g['lo']:+.3f}, {g['hi']:+.3f}]".replace("\\%%", "%"),
        xy=(0.02, 0.98), xycoords="axes fraction", va="top", ha="left", fontsize=7.5,
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", alpha=0.9))
    fig.suptitle("The covariance-forecasting value ladder (deep-side harness)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(OUT, bbox_inches="tight")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
