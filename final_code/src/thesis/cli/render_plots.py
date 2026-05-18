"""CLI: thin orchestrator for sweep-level aggregate plots.

The actual plot-rendering implementations live in
:mod:`thesis.aggregation.report` (Phase 6.5 refactor). This module exposes:

1. A Typer ``thesis-render-plots`` command with ``--include`` switches
   (``dendrogram,quasidiag,equity,drawdown,...``) and a ``--facet`` knob
   threaded into the cross-run plotters.
2. Backwards-compat shim wrappers ``render_equity_curves``,
   ``render_drawdown``, ``render_rolling_sharpe``, ``render_qlike_box``,
   ``render_residual_hist``, ``render_diag_residuals``,
   ``render_leading_eig``, ``render_turnover_box``, ``render_sharpe_bars``
   matching the pre-refactor positional ``(reg, out_path, group_by=...)``
   signature (return value: ``None`` for legacy callers / tests). Internally
   delegates to the per-facet implementations in
   :mod:`thesis.aggregation.report` with ``facet='ordering'``.
"""
from __future__ import annotations

from pathlib import Path

import typer

from thesis.aggregation.registry import load_registry
from thesis.aggregation.report import (
    render_diag_residuals as _render_diag_residuals_full,
    render_drawdown as _render_drawdown_full,
    render_equity_curves as _render_equity_curves_full,
    render_leading_eig as _render_leading_eig_full,
    render_loss_curves as _render_loss_curves_full,
    render_qlike_box as _render_qlike_box_full,
    render_residual_hist as _render_residual_hist_full,
    render_rolling_sharpe as _render_rolling_sharpe_full,
    render_ordering_delta as _render_ordering_delta_full,
    render_sharpe_bars as _render_sharpe_bars_full,
    render_turnover_box as _render_turnover_box_full,
)
from thesis.logging import get_logger
from thesis.paths import run_dir  # noqa: F401  (re-exported for test monkeypatch compat)

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


# ---------------------------------------------------------------------------
# Backwards-compat shims. Legacy signature: positional ``out_path``, ``group_by``
# kwarg, return None. Tests in tests/test_render_plots.py and other call sites
# rely on these names.
# ---------------------------------------------------------------------------


def render_equity_curves(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_equity_curves_full(reg, out_path, group_by=group_by, facet="ordering")


def render_drawdown(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_drawdown_full(reg, out_path, group_by=group_by, facet="ordering")


def render_rolling_sharpe(reg, out_path, *, group_by: str = "cfg.features.ordering",
                           window: int = 252) -> None:
    _render_rolling_sharpe_full(reg, out_path, group_by=group_by, window=window,
                                 facet="ordering")


def render_qlike_box(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_qlike_box_full(reg, out_path, group_by=group_by, facet="ordering")


def render_residual_hist(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_residual_hist_full(reg, out_path, group_by=group_by, facet="ordering")


def render_diag_residuals(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_diag_residuals_full(reg, out_path, group_by=group_by, facet="ordering")


def render_leading_eig(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_leading_eig_full(reg, out_path, group_by=group_by, facet="ordering")


def render_turnover_box(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_turnover_box_full(reg, out_path, group_by=group_by, facet="ordering")


def render_sharpe_bars(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_sharpe_bars_full(reg, out_path, group_by=group_by, facet="ordering")


# ---------------------------------------------------------------------------
# Typer CLI: ``--include`` selects which plots to emit; ``--facet`` is threaded
# into every cross-run plotter. ``--exclude`` overrides ``--include`` for the
# named entries.
# ---------------------------------------------------------------------------


_PLOT_DISPATCH: dict[str, str] = {
    # name -> output filename stem (Path.with_suffix(".pdf") inside the panel
    # implementation). The full set of cross-run plots from the legacy CLI
    # plus the two new figure-side outputs (dendrogram, quasidiag) wired in
    # via thesis-report.
    "equity":          "equity_curves.pdf",
    "drawdown":        "drawdown.pdf",
    "rolling_sharpe":  "rolling_sharpe_252d.pdf",
    "sharpe_bars":     "sharpe_bars.pdf",
    "turnover_box":    "turnover_box.pdf",
    "qlike_box":       "qlike_per_sample_box.pdf",
    "residual_hist":   "residual_hist.pdf",
    "diag_residuals":  "diag_residuals.pdf",
    "leading_eig":     "leading_eig.pdf",
    "loss_curves":     "loss_curves.pdf",
    "ordering_delta":  "ordering_delta.pdf",
}


@app.command()
def main(
    out_dir: Path = typer.Option(Path("writing/figures"), "--out"),
    group_by: str = typer.Option(
        "cfg.features.ordering", "--group-by",
        help="registry column for the ordering-faceted panels"),
    facet: str = typer.Option(
        "ordering", "--facet",
        help="ordering | fold | both. Default 'ordering': emit only the "
             "by_ordering variants the thesis actually uses. Pass 'both' "
             "to also emit the by_fold spaghetti variants (debugging)."),
    include: str = typer.Option(
        ",".join(_PLOT_DISPATCH.keys()), "--include",
        help="comma-separated plot names; default = all cross-run plots"),
    exclude: str = typer.Option(
        "", "--exclude",
        help="comma-separated plot names to omit (overrides --include)"),
) -> None:
    reg = load_registry()
    if reg.empty:
        typer.echo("registry empty"); raise typer.Exit(1)
    out_dir.mkdir(parents=True, exist_ok=True)

    requested = {n.strip() for n in include.split(",") if n.strip()}
    excluded  = {n.strip() for n in exclude.split(",") if n.strip()}
    selected  = requested - excluded

    plots = {
        "equity":          lambda: _render_equity_curves_full(
            reg, out_dir / _PLOT_DISPATCH["equity"], group_by=group_by, facet=facet),
        "drawdown":        lambda: _render_drawdown_full(
            reg, out_dir / _PLOT_DISPATCH["drawdown"], group_by=group_by, facet=facet),
        "rolling_sharpe":  lambda: _render_rolling_sharpe_full(
            reg, out_dir / _PLOT_DISPATCH["rolling_sharpe"], group_by=group_by, facet=facet),
        "sharpe_bars":     lambda: _render_sharpe_bars_full(
            reg, out_dir / _PLOT_DISPATCH["sharpe_bars"], group_by=group_by, facet=facet),
        "turnover_box":    lambda: _render_turnover_box_full(
            reg, out_dir / _PLOT_DISPATCH["turnover_box"], group_by=group_by, facet=facet),
        "qlike_box":       lambda: _render_qlike_box_full(
            reg, out_dir / _PLOT_DISPATCH["qlike_box"], group_by=group_by, facet=facet),
        "residual_hist":   lambda: _render_residual_hist_full(
            reg, out_dir / _PLOT_DISPATCH["residual_hist"], group_by=group_by, facet=facet),
        "diag_residuals":  lambda: _render_diag_residuals_full(
            reg, out_dir / _PLOT_DISPATCH["diag_residuals"], group_by=group_by, facet=facet),
        "leading_eig":     lambda: _render_leading_eig_full(
            reg, out_dir / _PLOT_DISPATCH["leading_eig"], group_by=group_by, facet=facet),
        "loss_curves":     lambda: _render_loss_curves_full(
            reg, out_dir / _PLOT_DISPATCH["loss_curves"], group_by=group_by, facet=facet),
        "ordering_delta":  lambda: _render_ordering_delta_full(
            reg, out_dir / _PLOT_DISPATCH["ordering_delta"], group_col=group_by),
    }
    for name, fn in plots.items():
        if name not in selected:
            continue
        try:
            fn()
            typer.echo(f"wrote {name} -> {out_dir}")
        except Exception as e:
            log.warning("%s skipped: %s", name, e)


if __name__ == "__main__":
    app()
