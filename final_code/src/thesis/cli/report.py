"""CLI: render ablation tables, figures, and statistical-significance reports from the registry."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import typer

from thesis.aggregation.registry import load_registry
from thesis.aggregation.report import (
    ablation_table,
    block_metrics_table,
    dendrogram_figure,
    dsr_table,
    friedman_nemenyi_table,
    horizon_robustness_table,
    jkm_sharpe_pairs,
    per_fold_qlike_diffs_table,
    portfolio_master_table,
    quasidiag_heatmap_pair,
)
from thesis.logging import get_logger

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


_HORIZON_COL = "cfg.target.horizon_F"


def _split_metrics(raw: str | None) -> list[str]:
    """Split a comma- or whitespace-separated list of metric names."""
    if not raw:
        return []
    return [m for m in re.split(r"[\s,]+", raw.strip()) if m]


def _emit_for_metric(
    reg: pd.DataFrame,
    out_dir: Path,
    *,
    metric: str,
    skip_stats: bool,
    facet_horizon: bool,
    do_fnem: bool,
) -> None:
    """Run the full report bundle for a single ``metric`` into ``out_dir``."""
    out_dir.mkdir(parents=True, exist_ok=True)

    # ---- ablation table (pooled + optionally per-horizon) ----
    pooled = ablation_table(reg, metric=metric)
    pooled.to_csv(out_dir / "ablation_table.csv")
    typer.echo(f"\n[{metric}] ablation_table (pooled, top 20):")
    typer.echo(pooled.round(4).head(20).to_string())

    if facet_horizon and _HORIZON_COL in reg.columns:
        horizons = sorted(reg[_HORIZON_COL].dropna().unique().tolist())
        for h in horizons:
            sub = reg[reg[_HORIZON_COL] == h]
            if sub.empty:
                continue
            tbl = ablation_table(sub, metric=metric)
            tbl.to_csv(out_dir / f"ablation_table_F{int(h)}.csv")
            typer.echo(f"\n[{metric}] ablation_table (F={int(h)}, top 10):")
            typer.echo(tbl.round(4).head(10).to_string())

    # ---- statistical significance ----
    if not skip_stats:
        # Friedman-Nemenyi
        if do_fnem:
            try:
                fn = friedman_nemenyi_table(reg, metric=metric)
                fn.to_csv(out_dir / f"friedman_nemenyi_{metric}.csv")
                typer.echo(f"\n[{metric}] Friedman-Nemenyi (top 10 by avg_rank):")
                typer.echo(fn.round(4).head(10).to_string())
            except (KeyError, ValueError) as e:
                log.warning("[%s] Friedman-Nemenyi skipped: %s", metric, e)

    # Horizon-robustness appendix table: 2 orderings × {F=60, F=20} aggregated
    # from the registry. Populates the cells of tab:horizon-robustness.
    try:
        hr = horizon_robustness_table(reg, out_csv=out_dir / "horizon_robustness.csv")
        if not hr.empty:
            typer.echo("\nhorizon_robustness_table:")
            typer.echo(hr.round(4).to_string(index=False))
    except (KeyError, RuntimeError) as e:
        log.warning("horizon_robustness_table skipped: %s", e)


@app.command()
def main(
    out_dir: Path = typer.Option(Path("writing/figures"), "--out"),
    metric: str = typer.Option(
        "test_qlike", "--metric",
        help="primary research metric per thesis Sec 1.3 / 4.2 is forecast accuracy. "
             "QLIKE (test_qlike) is the standard loss for covariance forecast "
             "comparisons. test_frob_cov is the headline deviation metric. "
             "gmv_sharpe / hrp_sharpe / rp_sharpe are secondary "
             "(Sec 4.3). When --metrics is also given, that takes precedence."),
    metrics: str | None = typer.Option(
        None, "--metrics",
        help="Optional comma- or space-separated list of metrics. When given, "
             "emit a subdirectory `<out>/by_metric/<metric>/` with the full report "
             "bundle per metric. Overrides --metric for the per-subdir layout."),
    facet_horizon: bool = typer.Option(
        True, "--facet-horizon/--no-facet-horizon",
        help="Emit per-horizon_F ablation tables (ablation_table_F5/F20/F60.csv) in "
             "addition to the pooled table. Per the thesis (line 524), F=20 is the "
             "primary horizon and the pooled view dominates the long-horizon scale. "
             "Default ON; pooled remains for the appendix."),
    do_fnem: bool = typer.Option(
        False, "--fnem/--no-fnem",
        help="Emit Friedman-Nemenyi rank table (friedman_nemenyi_<metric>.csv). "
             "Default OFF (TODO 6 stat-test trim — kept opt-in for offline use)."),
    do_dsr: bool = typer.Option(
        True, "--dsr/--no-dsr",
        help="Emit Deflated Sharpe Ratio table (dsr.csv) for each portfolio "
             "strategy across cfg_hashes. Reports n_trials = number of cfg_hashes "
             "with non-NaN Sharpe. Default ON (TODO 6 stat-test trim — DSR is the "
             "surviving portfolio Sharpe test)."),
    skip_stats: bool = typer.Option(False, "--skip-stats",
        help="Skip Friedman-Nemenyi tables (registry might be too small)."),
    do_block_table: bool = typer.Option(
        True, "--block-table/--no-block-table",
        help="Phase 6.1: emit block_metrics_table.csv (per-cfg_hash mean/std/count "
             "across folds × seeds for the test_block_* registry columns)."),
    do_portfolio_table: bool = typer.Option(
        True, "--portfolio-table/--no-portfolio-table",
        help="Phase 6.2: emit portfolio_master_table.csv. Joins DSR p-values "
             "(--dsr) when that flag is also on."),
    do_dendrogram: bool = typer.Option(
        True, "--dendrogram/--no-dendrogram",
        help="Phase 6.3: emit dendrogram_fold{N}.pdf (representative fold)."),
    dendrogram_fold: int = typer.Option(
        6, "--dendrogram-fold",
        help="Fold id (1..11) for dendrogram_figure. Default 6 (mid-sweep)."),
    do_quasidiag: bool = typer.Option(
        True, "--quasidiag/--no-quasidiag",
        help="Phase 6.4: emit quasidiag_heatmap_fold{N}.pdf (asset-class-grouped vs HRP)."),
    quasidiag_fold: int = typer.Option(
        6, "--quasidiag-fold",
        help="Fold id (1..11) for quasidiag_heatmap_pair. Default 6."),
) -> None:
    reg = load_registry()
    if reg.empty:
        typer.echo("registry empty; run some sweeps first"); raise typer.Exit(1)
    out_dir.mkdir(parents=True, exist_ok=True)

    metric_list = _split_metrics(metrics)

    if metric_list:
        # By-metric layout: <out>/by_metric/<metric>/...
        base = out_dir / "by_metric"
        base.mkdir(parents=True, exist_ok=True)
        for m in metric_list:
            _emit_for_metric(
                reg, base / m,
                metric=m, skip_stats=skip_stats,
                facet_horizon=facet_horizon,
                do_fnem=do_fnem,
            )
    else:
        _emit_for_metric(
            reg, out_dir,
            metric=metric, skip_stats=skip_stats,
            facet_horizon=facet_horizon,
            do_fnem=do_fnem,
        )

    # DSR is portfolio-level (not per-metric): one CSV at the top level.
    dsr_df = None
    if do_dsr and not skip_stats:
        try:
            dsr_df = dsr_table(reg)
            dsr_path = out_dir / "dsr.csv"
            dsr_df.to_csv(dsr_path, index=False)
            typer.echo("\nDeflated Sharpe Ratio (per strategy, cfg):")
            typer.echo(dsr_df.round(4).head(20).to_string())
        except Exception as e:
            log.warning("DSR skipped: %s", e)

    # ---- JKM pairwise Sharpe-difference tests ----
    if do_dsr and not skip_stats:
        try:
            jkm = jkm_sharpe_pairs(reg)
            if jkm.empty:
                log.warning("jkm_sharpe_pairs empty")
            else:
                jkm.to_csv(out_dir / "jkm_sharpe_pairs.csv", index=False)
                typer.echo("\nJKM-Memmel pairwise Sharpe tests (top 10 by p):")
                typer.echo(jkm.round(4).head(10).to_string(index=False))
        except Exception as e:
            log.warning("jkm_sharpe_pairs skipped: %s", e)

    # ---- Per-fold QLIKE differentials (regime-conditional audit trail) ----
    try:
        pf_diffs = per_fold_qlike_diffs_table(reg)
        if pf_diffs.empty:
            log.warning("per_fold_qlike_diffs_table empty")
        else:
            pf_diffs.to_csv(out_dir / "per_fold_qlike_diffs.csv", index=False)
            typer.echo("\nper_fold_qlike_diffs (quasi_diag minus baselines, neg = qd wins):")
            typer.echo(pf_diffs.round(4).to_string(index=False))
    except (KeyError, ValueError) as e:
        log.warning("per_fold_qlike_diffs_table skipped: %s", e)

    # ---- Phase 6.1: block-aware metrics aggregate ----
    if do_block_table:
        try:
            block_df = block_metrics_table(reg)
            if block_df.empty:
                log.warning("block_metrics_table empty (no test_block_* columns in registry)")
            else:
                block_df.to_csv(out_dir / "block_metrics_table.csv", index=False)
                typer.echo("\nblock_metrics_table (top 20):")
                typer.echo(block_df.round(4).head(20).to_string(index=False))
        except Exception as e:
            log.warning("block_metrics_table skipped: %s", e)

    # ---- Phase 6.2: portfolio master table ----
    if do_portfolio_table:
        try:
            master = portfolio_master_table(
                reg, dsr_results=dsr_df,
            )
            if master.empty:
                log.warning("portfolio_master_table empty")
            else:
                master.to_csv(out_dir / "portfolio_master_table.csv", index=False)
                typer.echo("\nportfolio_master_table (top 20):")
                typer.echo(master.round(4).head(20).to_string(index=False))
        except Exception as e:
            log.warning("portfolio_master_table skipped: %s", e)

    # ---- Phase 6.3 / 6.4: dendrogram + quasidiag side-by-side heatmap ----
    # Both require: returns frame + a Run config + the chosen fold. Derive
    # the universe / vendor from the registry so the visual reflects the
    # actual swept data. When the registry is empty fall back to the
    # canonical fmp32/fmp default.
    if do_dendrogram or do_quasidiag:
        try:
            from thesis.cli._common import load_returns
            from thesis.config import Run
            from thesis.walkforward.folds import build_folds

            cfg = Run()
            if not reg.empty and "cfg.data.universe" in reg.columns:
                uni = reg["cfg.data.universe"].mode().iat[0]
                ven = reg["cfg.data.vendor"].mode().iat[0]
                cfg = cfg.model_copy(update={
                    "data": cfg.data.model_copy(update={"universe": uni, "vendor": ven}),
                })
                log.info("dendrogram/quasidiag: deriving universe=%s vendor=%s from registry", uni, ven)
            returns = load_returns(cfg)
            folds = build_folds()
            if do_dendrogram:
                fold = folds[max(0, min(dendrogram_fold - 1, len(folds) - 1))]
                cfg_d = cfg.model_copy(update={"fold_id": fold.fold_id})
                dendrogram_figure(
                    returns, cfg_d, fold,
                    out_path=out_dir / f"dendrogram_fold{fold.fold_id}.pdf",
                    cluster_labels_path=out_dir / f"cluster_labels_fold{fold.fold_id}.csv",
                )
                typer.echo(f"wrote dendrogram_fold{fold.fold_id}.pdf -> {out_dir}")
            if do_quasidiag:
                fold = folds[max(0, min(quasidiag_fold - 1, len(folds) - 1))]
                cfg_q = cfg.model_copy(update={"fold_id": fold.fold_id})
                quasidiag_heatmap_pair(
                    returns, cfg_q, fold,
                    out_path=out_dir / f"quasidiag_heatmap_fold{fold.fold_id}.pdf",
                )
                typer.echo(f"wrote quasidiag_heatmap_fold{fold.fold_id}.pdf -> {out_dir}")
        except Exception as e:
            log.warning("dendrogram/quasidiag emission skipped: %s", e)


if __name__ == "__main__":
    app()
