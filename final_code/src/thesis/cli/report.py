"""CLI: render ablation tables + figures from the registry."""
from __future__ import annotations

from pathlib import Path

import typer

from thesis.autoresearch.registry import load_registry
from thesis.autoresearch.report import ablation_table, primary_grid_heatmap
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


if __name__ == "__main__":
    app()
