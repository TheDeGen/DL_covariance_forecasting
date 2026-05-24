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
    render_attention_heatmap as _render_attention_heatmap_full,
    render_block_decomp_bar as _render_block_decomp_full,
    render_dcc_comparison_panel as _render_dcc_comparison_full,
    render_diag_residuals as _render_diag_residuals_full,
    render_drawdown as _render_drawdown_full,
    render_eig_per_rank as _render_eig_per_rank_full,
    render_equity_curves as _render_equity_curves_full,
    render_lambda_min_hist as _render_lambda_min_hist_full,
    render_leading_eig as _render_leading_eig_full,
    render_leading_eig_timeseries as _render_leading_eig_ts_full,
    render_loss_curves as _render_loss_curves_full,
    render_loss_curves_aggregate as _render_loss_curves_agg_full,
    render_per_fold_qlike_strip as _render_per_fold_qlike_full,
    render_portfolio_scatter_panel as _render_portfolio_scatter_full,
    render_qlike_box as _render_qlike_box_full,
    render_residual_hist as _render_residual_hist_full,
    render_rolling_sharpe as _render_rolling_sharpe_full,
    render_ordering_delta as _render_ordering_delta_full,
    render_sharpe_bars as _render_sharpe_bars_full,
    render_sharpe_forest as _render_sharpe_forest_full,
    render_turnover_box as _render_turnover_box_full,
    render_universe_stats_panel as _render_universe_stats_full,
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


def render_equity_curves(reg, out_path, *, group_by: str = "cfg.features.ordering",
                          orderings=None) -> None:
    _render_equity_curves_full(reg, out_path, group_by=group_by, facet="ordering",
                                orderings=orderings)


def render_drawdown(reg, out_path, *, group_by: str = "cfg.features.ordering",
                     orderings=None) -> None:
    _render_drawdown_full(reg, out_path, group_by=group_by, facet="ordering",
                           orderings=orderings)


def render_rolling_sharpe(reg, out_path, *, group_by: str = "cfg.features.ordering",
                           window: int = 252, orderings=None) -> None:
    _render_rolling_sharpe_full(reg, out_path, group_by=group_by, window=window,
                                 facet="ordering", orderings=orderings)


def render_qlike_box(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_qlike_box_full(reg, out_path, group_by=group_by, facet="ordering")


def render_residual_hist(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_residual_hist_full(reg, out_path, group_by=group_by, facet="ordering")


def render_diag_residuals(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_diag_residuals_full(reg, out_path, group_by=group_by, facet="ordering")


def render_leading_eig(reg, out_path, *, group_by: str = "cfg.features.ordering") -> None:
    _render_leading_eig_full(reg, out_path, group_by=group_by, facet="ordering")


def render_turnover_box(reg, out_path, *, group_by: str = "cfg.features.ordering",
                         orderings=None) -> None:
    _render_turnover_box_full(reg, out_path, group_by=group_by, facet="ordering",
                               orderings=orderings)


def render_sharpe_bars(reg, out_path, *, group_by: str = "cfg.features.ordering",
                        orderings=None) -> None:
    _render_sharpe_bars_full(reg, out_path, group_by=group_by, facet="ordering",
                              orderings=orderings)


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
    "equity":                 "equity_curves.pdf",
    "drawdown":               "drawdown.pdf",
    "rolling_sharpe":         "rolling_sharpe_252d.pdf",
    "sharpe_bars":            "sharpe_bars.pdf",
    "turnover_box":           "turnover_box.pdf",
    "qlike_box":              "qlike_per_sample_box.pdf",
    "residual_hist":          "residual_hist.pdf",
    "diag_residuals":         "diag_residuals.pdf",
    "leading_eig":            "leading_eig_by_ordering.pdf",
    "lambda_min_hist":        "lambda_min_hist.pdf",
    "loss_curves":            "loss_curves.pdf",
    "loss_curves_aggregate":  "loss_curves_aggregate.pdf",
    "eig_per_rank":           "eig_per_rank.pdf",
    "ordering_delta":         "ordering_delta.pdf",
}


def _parse_orderings(value: str) -> tuple[str, ...]:
    return tuple(v.strip() for v in value.split(",") if v.strip())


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
    orderings: str = typer.Option(
        "quasi_diag,asset_class_grouped", "--orderings",
        help="comma-separated ordering keys retained in the portfolio / "
             "λ_k figures (equity, drawdown, rolling_sharpe, sharpe_bars, "
             "turnover_box, leading_eig, loss_curves_aggregate, eig_per_rank). "
             "Default: quasi_diag,asset_class_grouped."),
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
    ord_tuple = _parse_orderings(orderings)

    plots = {
        "equity":          lambda: _render_equity_curves_full(
            reg, out_dir / _PLOT_DISPATCH["equity"], group_by=group_by, facet=facet,
            orderings=ord_tuple),
        "drawdown":        lambda: _render_drawdown_full(
            reg, out_dir / _PLOT_DISPATCH["drawdown"], group_by=group_by, facet=facet,
            orderings=ord_tuple),
        "rolling_sharpe":  lambda: _render_rolling_sharpe_full(
            reg, out_dir / _PLOT_DISPATCH["rolling_sharpe"], group_by=group_by, facet=facet,
            orderings=ord_tuple),
        "sharpe_bars":     lambda: _render_sharpe_bars_full(
            reg, out_dir / _PLOT_DISPATCH["sharpe_bars"], group_by=group_by, facet=facet,
            orderings=ord_tuple),
        "turnover_box":    lambda: _render_turnover_box_full(
            reg, out_dir / _PLOT_DISPATCH["turnover_box"], group_by=group_by, facet=facet,
            orderings=ord_tuple),
        "qlike_box":       lambda: _render_qlike_box_full(
            reg, out_dir / _PLOT_DISPATCH["qlike_box"], group_by=group_by, facet=facet),
        "residual_hist":   lambda: _render_residual_hist_full(
            reg, out_dir / _PLOT_DISPATCH["residual_hist"], group_by=group_by, facet=facet),
        "diag_residuals":  lambda: _render_diag_residuals_full(
            reg, out_dir / _PLOT_DISPATCH["diag_residuals"], group_by=group_by, facet=facet),
        "leading_eig":     lambda: _render_leading_eig_ts_full(
            reg, out_dir / _PLOT_DISPATCH["leading_eig"], orderings=ord_tuple),
        "lambda_min_hist": lambda: _render_lambda_min_hist_full(
            reg, out_dir / _PLOT_DISPATCH["lambda_min_hist"], group_by=group_by, facet=facet),
        "loss_curves":     lambda: _render_loss_curves_full(
            reg, out_dir / _PLOT_DISPATCH["loss_curves"], group_by=group_by, facet=facet),
        "loss_curves_aggregate": lambda: _render_loss_curves_agg_full(
            reg, out_dir / _PLOT_DISPATCH["loss_curves_aggregate"], orderings=ord_tuple),
        "eig_per_rank":    lambda: _render_eig_per_rank_full(
            reg, out_dir / _PLOT_DISPATCH["eig_per_rank"], orderings=ord_tuple),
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


# ---------------------------------------------------------------------------
# Main-text supplementary panels (§4.1.1 universe stats, §4.2.3 DCC comparison,
# §4.3.1 portfolio risk-return scatter). Each is a sibling Typer command;
# inputs are read from disk so the cross-run registry is not required.
# ---------------------------------------------------------------------------


@app.command("universe-stats")
def universe_stats_cmd(
    out: Path = typer.Option(Path("writing/figures/universe_stats.pdf"), "--out"),
    universe_name: str = typer.Option("fmp32", "--universe",
                                      help="universe key (fmp32)"),
    start: str = typer.Option("2008-01-02", "--start"),
    end: str = typer.Option("2025-12-31", "--end"),
) -> None:
    """Render the §4.1.1 cross-asset universe summary (per-asset vol + corr block)."""
    from datetime import date as _date

    from thesis.config import DataCfg
    from thesis.data import load_returns
    from thesis.data.universe import universe_group_colors, universe_groups

    cfg = DataCfg(universe=universe_name,
                  start=_date.fromisoformat(start),
                  end=_date.fromisoformat(end))
    returns = load_returns(cfg)
    out_path = _render_universe_stats_full(
        returns,
        groups=universe_groups(universe_name),
        group_colors=universe_group_colors(universe_name),
        out_path=out,
    )
    typer.echo(f"wrote {out_path}")


@app.command("dcc-comparison")
def dcc_comparison_cmd(
    out: Path = typer.Option(Path("writing/figures/dcc_comparison.pdf"), "--out"),
    folds: str = typer.Option("5,6,8,9,11", "--folds",
                              help="comma-separated fold ids (one per test-window regime bucket: "
                                   "5=calm, 6=COVID, 8=inflation, 9=tightening, 11=tariff)"),
    qlike_csv: Path = typer.Option(
        None, "--qlike-csv",
        help="optional override CSV with columns fold,model,qlike. If omitted, "
             "the CLI builds the table from load_registry() + per-run samples."),
) -> None:
    """Render the §4.2.3 grouped bar chart vs the DCC-GARCH(1,1) benchmark."""
    import pandas as pd

    fold_ids = [int(x) for x in folds.split(",") if x.strip()]

    if qlike_csv and qlike_csv.exists():
        qlike_table = pd.read_csv(qlike_csv)
    else:
        # Build from registry. Filter to chosen folds; tag rows by model name.
        reg = load_registry()
        if reg.empty:
            raise typer.BadParameter("registry empty and no --qlike-csv supplied")
        keep = reg[reg["fold"].isin(fold_ids)].copy()
        ordering_col = "cfg.features.ordering"
        model_col = "model_type" if "model_type" in keep.columns else None
        rows = []
        for _, r in keep.iterrows():
            if model_col and r.get(model_col) == "dcc_garch":
                m = "dcc_garch"
            else:
                m = r.get(ordering_col, "")
                if m not in {"quasi_diag", "alphabetical", "asset_class_grouped"}:
                    continue
            q = r.get("test_qlike", float("nan"))
            rows.append({"fold": int(r["fold"]), "model": m, "qlike": float(q)})
        qlike_table = pd.DataFrame(rows)
        if qlike_table.empty:
            raise typer.BadParameter(
                "no qlike rows after registry filter; supply --qlike-csv instead")

    out_path = _render_dcc_comparison_full(qlike_table, out_path=out)
    typer.echo(f"wrote {out_path}")


@app.command("portfolio-scatter")
def portfolio_scatter_cmd(
    table: Path = typer.Option(
        Path("writing/figures/portfolio_master_table.csv"), "--table",
        help="master portfolio table CSV"),
    out: Path = typer.Option(Path("writing/figures/portfolio_scatter.pdf"), "--out"),
    cov_window: float = typer.Option(60.0, "--cov-window"),
    horizon_f: float = typer.Option(60.0, "--horizon-f"),
) -> None:
    """Render the §4.3.1 risk-return scatter of the master portfolio table."""
    import pandas as pd
    if not table.exists():
        raise typer.BadParameter(f"table not found: {table}")
    df = pd.read_csv(table)
    out_path = _render_portfolio_scatter_full(
        df, out_path=out, cov_window=cov_window, horizon_F=horizon_f)
    typer.echo(f"wrote {out_path}")


@app.command("attention-heatmap")
def attention_heatmap_cmd(
    out: Path = typer.Option(
        Path("writing/figures/attention_heatmap_calm_stress.pdf"), "--out"),
    folds: str = typer.Option(
        "5:calm,6:COVID,8:inflation", "--folds",
        help="comma-separated fold_id:label pairs. Maps registry fold ids "
             "to regime labels for the side-by-side panels."),
) -> None:
    """Render the §3.5.3 mean-MHA-weight heatmap faceted by calm vs stress folds."""
    reg = load_registry()
    if reg.empty:
        raise typer.BadParameter("registry empty")
    mapping: dict[int, str] = {}
    for tok in folds.split(","):
        tok = tok.strip()
        if not tok or ":" not in tok:
            continue
        fid, label = tok.split(":", 1)
        mapping[int(fid)] = label.strip()
    if not mapping:
        raise typer.BadParameter("no valid fold:label pairs in --folds")
    out_path = _render_attention_heatmap_full(reg, out_path=out, regime_fold_map=mapping)
    typer.echo(f"wrote {out_path}")


@app.command("per-fold-qlike")
def per_fold_qlike_cmd(
    out: Path = typer.Option(Path("writing/figures/per_fold_qlike_strip.pdf"), "--out"),
    cov_window: float = typer.Option(60.0, "--cov-window"),
    horizon_f: float = typer.Option(60.0, "--horizon-f"),
) -> None:
    """Render the §4.2.3 per-fold QLIKE strip plot."""
    reg = load_registry()
    if reg.empty:
        raise typer.BadParameter("registry empty")
    out_path = _render_per_fold_qlike_full(
        reg, out_path=out, cov_window=cov_window, horizon_F=horizon_f)
    typer.echo(f"wrote {out_path}")


@app.command("sharpe-forest")
def sharpe_forest_cmd(
    table: Path = typer.Option(
        Path("writing/figures/portfolio_master_table.csv"), "--table",
        help="master portfolio table CSV"),
    out: Path = typer.Option(Path("writing/figures/sharpe_forest.pdf"), "--out"),
    cov_window: float = typer.Option(60.0, "--cov-window"),
    horizon_f: float = typer.Option(60.0, "--horizon-f"),
) -> None:
    """Render the §4.3.1 Sharpe forest plot (strategy × cov source)."""
    import pandas as pd
    if not table.exists():
        raise typer.BadParameter(f"table not found: {table}")
    df = pd.read_csv(table)
    out_path = _render_sharpe_forest_full(
        df, out_path=out, cov_window=cov_window, horizon_F=horizon_f)
    typer.echo(f"wrote {out_path}")


@app.command("block-decomp")
def block_decomp_cmd(
    table: Path = typer.Option(
        Path("writing/figures/block_metrics_table.csv"), "--table",
        help="block_metrics_table CSV"),
    out: Path = typer.Option(Path("writing/figures/block_decomp_bar.pdf"), "--out"),
    partition: str = typer.Option("econ_logcov", "--partition"),
    qd_cfg: str = typer.Option(None, "--qd-cfg",
        help="quasi_diag cfg_hash; if omitted, picked from the table's "
             "ordering=='quasi_diag' rows at the primary cell."),
    alpha_cfg: str = typer.Option(None, "--alpha-cfg",
        help="asset-class-grouped cfg_hash; if omitted, picked from the "
             "table's ordering=='asset_class_grouped' rows at the primary cell."),
) -> None:
    """Render the §4.2.4 block-aware decomposition bar chart."""
    import pandas as pd
    if not table.exists():
        raise typer.BadParameter(f"table not found: {table}")
    df = pd.read_csv(table)
    if qd_cfg is None or alpha_cfg is None:
        sub = df[(df["cov_window"] == 60.0) & (df["horizon_F"] == 60.0)]
        def _pick(label: str) -> str:
            cand = sub[sub["ordering"] == label]["cell_hash"].unique()
            if not len(cand):
                raise typer.BadParameter(f"no cfg_hash with ordering={label} at primary cell")
            return str(cand[0])
        if qd_cfg is None:
            qd_cfg = _pick("quasi_diag")
        if alpha_cfg is None:
            alpha_cfg = _pick("asset_class_grouped")
    out_path = _render_block_decomp_full(
        df, out_path=out, partition=partition,
        qd_cfg=qd_cfg, alpha_cfg=alpha_cfg,
    )
    typer.echo(f"wrote {out_path}")


if __name__ == "__main__":
    app()
