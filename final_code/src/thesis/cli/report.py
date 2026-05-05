"""CLI: render ablation tables, figures, and statistical-significance reports from the registry."""
from __future__ import annotations

from pathlib import Path

import typer

from thesis.autoresearch.registry import load_registry
from thesis.autoresearch.report import (
    ablation_table,
    dm_pairwise_table,
    equity_curves,
    friedman_nemenyi_table,
    primary_grid_heatmap,
)
from thesis.logging import get_logger

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@app.command()
def main(
    out_dir: Path = typer.Option(Path("writing/figures"), "--out"),
    metric: str = typer.Option(
        "test_frob_cov", "--metric",
        help="primary research metric per thesis Sec 1.3 / 4.2 is forecast accuracy "
             "(test_frob_cov or test_qlike). gmv_sharpe / hrp_sharpe / sample_gmv_sharpe "
             "etc. are secondary (Sec 4.3)."),
    skip_stats: bool = typer.Option(False, "--skip-stats",
        help="skip Friedman-Nemenyi + Diebold-Mariano tables (registry might be too small)"),
    skip_equity: bool = typer.Option(False, "--skip-equity",
        help="skip cross-run equity curves (no per-run backtest parquets present yet)"),
) -> None:
    reg = load_registry()
    if reg.empty:
        typer.echo("registry empty; run some sweeps first"); raise typer.Exit(1)
    out_dir.mkdir(parents=True, exist_ok=True)
    tbl = ablation_table(reg, metric=metric)
    tbl.to_csv(out_dir / "ablation_table.csv")
    typer.echo(tbl.round(4).head(20).to_string())
    try:
        primary_grid_heatmap(metric=metric, out_path=out_dir / "primary_grid_heatmap.pdf")
    except Exception as e:
        log.warning("heatmap skipped: %s", e)

    if not skip_stats:
        try:
            fn = friedman_nemenyi_table(reg, metric=metric)
            fn.to_csv(out_dir / "friedman_nemenyi.csv")
            typer.echo("\nFriedman-Nemenyi (top by avg_rank):")
            typer.echo(fn.round(4).head(10).to_string())
        except (KeyError, ValueError) as e:
            log.warning("Friedman-Nemenyi skipped: %s", e)
        try:
            dm = dm_pairwise_table(reg, metric=metric)
            dm.to_csv(out_dir / "dm_pairwise.csv", index=False)
            typer.echo("\nDiebold-Mariano (vs best baseline, lowest p first):")
            typer.echo(dm.round(4).head(10).to_string())
        except (KeyError, ValueError) as e:
            log.warning("Diebold-Mariano skipped: %s", e)

    if not skip_equity:
        try:
            equity_curves(reg, out_path=out_dir / "equity_curves.pdf")
        except (KeyError, RuntimeError) as e:
            log.warning("equity curves skipped: %s", e)


if __name__ == "__main__":
    app()
