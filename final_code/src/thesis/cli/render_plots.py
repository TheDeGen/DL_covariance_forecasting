"""CLI: render sweep-level aggregated plots from per-run artifact parquets.

Reads ``runs/registry.parquet`` + each run's ``runs/{run_id}/artifacts/*.parquet``
(emitted by Step 7 of the consolidation) and writes faceted, run-aggregated PDFs
into ``writing/figures/``.

Default plots:

- ``equity_curves_<group>.pdf``      — median ± IQR cumulative return per strategy,
                                        faceted by ``--group-by`` (e.g. ordering)
- ``qlike_per_sample_box.pdf``       — distribution of per-sample QLIKE across runs,
                                        per architecture
- ``leading_eig_<group>.pdf``        — leading eigenvalue series, median ± IQR
- ``ablation_<metric>.pdf``          — bar chart of mean metric per outer-grid cell

Per-run PNGs are deliberately NOT emitted by sweeps (see ``thesis-sweep
--no-plots``). This CLI is the place to render anything that aggregates across
runs.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import typer

from thesis.autoresearch.registry import load_registry
from thesis.eval.artifacts_io import ARTIFACTS_DIRNAME
from thesis.logging import get_logger
from thesis.paths import run_dir

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


def _load_artifact(run_id: str, name: str) -> pd.DataFrame | None:
    p = run_dir(run_id) / ARTIFACTS_DIRNAME / f"{name}.parquet"
    if not p.exists():
        return None
    return pd.read_parquet(p)


def _group_runs(reg: pd.DataFrame, group_by: str | None) -> dict[object, list[str]]:
    """Map each unique value of ``group_by`` to a list of run_ids."""
    if group_by is None or group_by not in reg.columns:
        return {"all": reg["run_id"].tolist()}
    out: dict[object, list[str]] = {}
    for v, sub in reg.groupby(group_by):
        out[v] = sub["run_id"].tolist()
    return out


def _median_iqr_band(arrays: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Element-wise median + 25/75 quantile bands. Truncates to the shortest."""
    if not arrays:
        return np.array([]), np.array([]), np.array([])
    T = min(len(a) for a in arrays)
    stacked = np.vstack([a[:T] for a in arrays])
    return (np.median(stacked, axis=0),
            np.quantile(stacked, 0.25, axis=0),
            np.quantile(stacked, 0.75, axis=0))


def render_equity_curves(reg: pd.DataFrame, out_path: Path,
                          group_by: str = "cfg.features.ordering") -> None:
    fig, ax = plt.subplots(figsize=(10, 4.5))
    palette = plt.get_cmap("tab10")
    color_idx = 0
    plotted = False
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        per_strategy: dict[str, list[np.ndarray]] = {}
        for run_id in run_ids:
            df = _load_artifact(run_id, "daily_returns")
            if df is None:
                continue
            for col in df.columns:
                per_strategy.setdefault(col, []).append(df[col].to_numpy())
        for strat, series_list in per_strategy.items():
            if not series_list:
                continue
            stacked_eq = [np.cumprod(1 + s) for s in series_list]
            med, q25, q75 = _median_iqr_band(stacked_eq)
            label = f"{grp_value}|{strat}"
            ax.plot(med, label=label, color=palette(color_idx % 10), lw=1.2)
            ax.fill_between(range(len(med)), q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1
            plotted = True
    if not plotted:
        plt.close(fig)
        raise RuntimeError("no daily_returns parquets found in runs/")
    ax.set_yscale("log"); ax.grid(alpha=0.3)
    ax.set_title(f"equity curves — median ± IQR by {group_by}")
    ax.legend(ncol=2, fontsize=7)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_qlike_box(reg: pd.DataFrame, out_path: Path,
                      group_by: str = "cfg.features.ordering") -> None:
    """Box plot of per-sample QLIKE distribution per architecture group."""
    groups = _group_runs(reg, group_by)
    series_per_group: dict[str, np.ndarray] = {}
    for grp_value, run_ids in groups.items():
        all_q = []
        for run_id in run_ids:
            df = _load_artifact(run_id, "samples")
            if df is None or "qlike" not in df.columns:
                continue
            all_q.append(df["qlike"].to_numpy())
        if all_q:
            series_per_group[str(grp_value)] = np.concatenate(all_q)
    if not series_per_group:
        raise RuntimeError("no samples parquets found in runs/")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.boxplot(list(series_per_group.values()), tick_labels=list(series_per_group.keys()),
                showmeans=True)
    ax.set_ylabel("per-sample QLIKE"); ax.set_title(f"QLIKE distribution by {group_by}")
    ax.grid(alpha=0.3, axis="y")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_drawdown(reg: pd.DataFrame, out_path: Path,
                     group_by: str = "cfg.features.ordering") -> None:
    """Drawdown ribbons per group × strategy: median + IQR underwater curves."""
    groups = _group_runs(reg, group_by)
    fig, ax = plt.subplots(figsize=(10, 4))
    palette = plt.get_cmap("tab10")
    color_idx = 0
    plotted = False
    for grp_value, run_ids in groups.items():
        per_strategy: dict[str, list[np.ndarray]] = {}
        for run_id in run_ids:
            df = _load_artifact(run_id, "daily_returns")
            if df is None:
                continue
            for col in df.columns:
                per_strategy.setdefault(col, []).append(df[col].to_numpy())
        for strat, series_list in per_strategy.items():
            if not series_list:
                continue
            dds = []
            for s in series_list:
                eq = (1 + s).cumprod()
                dds.append((eq / np.maximum.accumulate(eq) - 1) * 100)
            med, q25, q75 = _median_iqr_band(dds)
            ax.plot(med, label=f"{grp_value}|{strat}", color=palette(color_idx % 10), lw=1.0)
            ax.fill_between(range(len(med)), q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1; plotted = True
    if not plotted:
        plt.close(fig); raise RuntimeError("no daily_returns parquets found")
    ax.set_title(f"drawdown (%) — median ± IQR by {group_by}")
    ax.legend(ncol=2, fontsize=7); ax.grid(alpha=0.3)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_sharpe_bars(reg: pd.DataFrame, out_path: Path,
                        group_by: str = "cfg.features.ordering") -> None:
    """Sharpe bars per strategy, mean over runs, faceted by group."""
    if "gmv_sharpe" not in reg.columns:
        raise KeyError("registry missing portfolio sharpe columns")
    sharpe_cols = [c for c in reg.columns if c.endswith("_sharpe")]
    strats = [c.replace("_sharpe", "") for c in sharpe_cols]
    groups = _group_runs(reg, group_by)
    fig, ax = plt.subplots(figsize=(9, 4))
    width = 0.8 / max(len(groups), 1)
    palette = plt.get_cmap("tab10")
    x = np.arange(len(strats))
    for i, (grp_value, run_ids) in enumerate(groups.items()):
        sub = reg[reg["run_id"].isin(run_ids)]
        means = [sub[c].mean() for c in sharpe_cols]
        stds  = [sub[c].std()  for c in sharpe_cols]
        ax.bar(x + i * width - 0.4 + width / 2, means, width=width,
                yerr=stds, capsize=3,
                label=str(grp_value), color=palette(i % 10), alpha=0.85)
    ax.set_xticks(x); ax.set_xticklabels(strats, rotation=20)
    ax.set_ylabel("Sharpe (mean ± std over runs)")
    ax.set_title(f"Sharpe by strategy — grouped by {group_by}")
    ax.legend(); ax.grid(alpha=0.3, axis="y")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_turnover_box(reg: pd.DataFrame, out_path: Path,
                         group_by: str = "cfg.features.ordering") -> None:
    """Turnover distribution per (group × strategy) from rebalances.parquet."""
    groups = _group_runs(reg, group_by)
    series: dict[str, np.ndarray] = {}
    for grp_value, run_ids in groups.items():
        for run_id in run_ids:
            df = _load_artifact(run_id, "rebalances")
            if df is None:
                continue
            for strat, sub in df.groupby("strategy"):
                # one turnover per (rebalance_idx); same value repeated per ticker — dedupe.
                tov = sub.drop_duplicates("rebalance_idx")["turnover"].to_numpy()
                key = f"{grp_value}|{strat}"
                series[key] = np.concatenate([series.get(key, np.array([])), tov])
    if not series:
        raise RuntimeError("no rebalances parquets found")
    fig, ax = plt.subplots(figsize=(11, 4))
    keys = list(series.keys())
    ax.boxplot([series[k] for k in keys], tick_labels=keys, showmeans=True)
    ax.set_ylabel(r"$\ell_1$ turnover per rebalance"); ax.set_title("turnover distribution")
    ax.grid(alpha=0.3, axis="y"); plt.xticks(rotation=30, ha="right")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_residual_hist(reg: pd.DataFrame, out_path: Path,
                          group_by: str = "cfg.features.ordering") -> None:
    """Per-sample Frobenius distribution per group (proxy for residual spread)."""
    groups = _group_runs(reg, group_by)
    series: dict[str, np.ndarray] = {}
    for grp_value, run_ids in groups.items():
        all_f = []
        for run_id in run_ids:
            df = _load_artifact(run_id, "samples")
            if df is None or "frobenius" not in df.columns:
                continue
            all_f.append(df["frobenius"].to_numpy())
        if all_f:
            series[str(grp_value)] = np.concatenate(all_f)
    if not series:
        raise RuntimeError("no samples parquets found")
    fig, ax = plt.subplots(figsize=(8, 4))
    for k, vals in series.items():
        ax.hist(vals, bins=60, alpha=0.5, density=True, label=k)
    ax.set_xlabel("per-sample Frobenius (cov-space)")
    ax.set_title(f"forecast-error distribution by {group_by}")
    ax.legend(); ax.grid(alpha=0.3)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_diag_residuals(reg: pd.DataFrame, out_path: Path,
                            group_by: str = "cfg.features.ordering") -> None:
    """Per-asset diagonal RMSE bar — averaged across runs in each group."""
    groups = _group_runs(reg, group_by)
    fig, ax = plt.subplots(figsize=(10, 5))
    palette = plt.get_cmap("tab10")
    plotted = False
    bar_data: dict[str, pd.DataFrame] = {}
    for grp_value, run_ids in groups.items():
        rows = []
        for run_id in run_ids:
            df = _load_artifact(run_id, "diag_residuals")
            if df is None:
                continue
            rows.append(df.set_index("ticker")[["diag_rmse", "diag_bias"]])
        if not rows:
            continue
        combined = pd.concat(rows).groupby(level=0).mean()
        bar_data[str(grp_value)] = combined.sort_values("diag_rmse")
    if not bar_data:
        plt.close(fig); raise RuntimeError("no diag_residuals parquets found")
    keys = list(bar_data.keys())
    tickers = bar_data[keys[0]].index
    width = 0.8 / max(len(keys), 1)
    x = np.arange(len(tickers))
    for i, k in enumerate(keys):
        ax.bar(x + i * width - 0.4 + width / 2, bar_data[k].reindex(tickers)["diag_rmse"].values,
                width=width, label=k, color=palette(i % 10), alpha=0.85)
        plotted = True
    if not plotted:
        plt.close(fig); raise RuntimeError("no diag_residuals data")
    ax.set_xticks(x); ax.set_xticklabels(tickers, rotation=90, fontsize=8)
    ax.set_ylabel("diagonal RMSE (log-cov)"); ax.set_title("per-asset diagonal forecast error")
    ax.legend(); ax.grid(alpha=0.3, axis="y")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_rolling_sharpe(reg: pd.DataFrame, out_path: Path,
                           group_by: str = "cfg.features.ordering",
                           window: int = 252) -> None:
    """Rolling-Sharpe ribbon per group × strategy."""
    groups = _group_runs(reg, group_by)
    fig, ax = plt.subplots(figsize=(10, 4))
    palette = plt.get_cmap("tab10")
    color_idx = 0; plotted = False
    for grp_value, run_ids in groups.items():
        per_strategy: dict[str, list[np.ndarray]] = {}
        for run_id in run_ids:
            df = _load_artifact(run_id, "daily_returns")
            if df is None:
                continue
            for col in df.columns:
                s = df[col].rolling(window).mean() / df[col].rolling(window).std() * np.sqrt(252)
                per_strategy.setdefault(col, []).append(s.values)
        for strat, series_list in per_strategy.items():
            arrs = [a[~np.isnan(a)] for a in series_list]
            arrs = [a for a in arrs if len(a) > 10]
            if not arrs:
                continue
            med, q25, q75 = _median_iqr_band(arrs)
            ax.plot(med, label=f"{grp_value}|{strat}", color=palette(color_idx % 10), lw=1.0)
            ax.fill_between(range(len(med)), q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1; plotted = True
    if not plotted:
        plt.close(fig); raise RuntimeError("no daily_returns data")
    ax.axhline(0, c="k", lw=0.4)
    ax.set_title(f"rolling {window}-day Sharpe — median ± IQR by {group_by}")
    ax.legend(ncol=2, fontsize=7); ax.grid(alpha=0.3)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_leading_eig(reg: pd.DataFrame, out_path: Path,
                        group_by: str = "cfg.features.ordering") -> None:
    """Leading eigenvalue series, median + IQR over runs, per group."""
    groups = _group_runs(reg, group_by)
    fig, ax = plt.subplots(figsize=(10, 3.8))
    palette = plt.get_cmap("tab10")
    color_idx = 0
    plotted = False
    for grp_value, run_ids in groups.items():
        pred_series = []
        true_series = []
        for run_id in run_ids:
            df = _load_artifact(run_id, "samples")
            if df is None:
                continue
            if "lambda1_pred" in df.columns:
                pred_series.append(df["lambda1_pred"].to_numpy())
            if "lambda1_true" in df.columns:
                true_series.append(df["lambda1_true"].to_numpy())
        if pred_series:
            med, q25, q75 = _median_iqr_band(pred_series)
            ax.plot(med, label=f"{grp_value} pred λ₁", color=palette(color_idx % 10), lw=1.2)
            ax.fill_between(range(len(med)), q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1; plotted = True
        if true_series:
            med, q25, q75 = _median_iqr_band(true_series)
            ax.plot(med, label=f"{grp_value} realised λ₁", color=palette(color_idx % 10),
                     lw=1.0, linestyle="--")
            color_idx += 1; plotted = True
    if not plotted:
        plt.close(fig); raise RuntimeError("no samples parquets found in runs/")
    ax.legend(ncol=2, fontsize=8); ax.grid(alpha=0.3)
    ax.set_title(f"leading eigenvalue — median ± IQR by {group_by}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


@app.command()
def main(
    out_dir: Path = typer.Option(Path("writing/figures"), "--out"),
    group_by: str = typer.Option("cfg.features.ordering", "--group-by",
                                  help="registry column for faceting"),
    skip: list[str] = typer.Option([], "--skip", help="plot names to skip"),
) -> None:
    reg = load_registry()
    if reg.empty:
        typer.echo("registry empty"); raise typer.Exit(1)
    out_dir.mkdir(parents=True, exist_ok=True)

    plots = {
        "equity_curves":      lambda: render_equity_curves(reg, out_dir / "equity_curves.pdf",
                                                            group_by=group_by),
        "drawdown":           lambda: render_drawdown(reg, out_dir / "drawdown.pdf",
                                                       group_by=group_by),
        "rolling_sharpe":     lambda: render_rolling_sharpe(reg, out_dir / "rolling_sharpe_252d.pdf",
                                                              group_by=group_by),
        "sharpe_bars":        lambda: render_sharpe_bars(reg, out_dir / "sharpe_bars.pdf",
                                                          group_by=group_by),
        "turnover_box":       lambda: render_turnover_box(reg, out_dir / "turnover_box.pdf",
                                                           group_by=group_by),
        "qlike_per_sample":   lambda: render_qlike_box(reg, out_dir / "qlike_per_sample_box.pdf",
                                                        group_by=group_by),
        "residual_hist":      lambda: render_residual_hist(reg, out_dir / "residual_hist.pdf",
                                                            group_by=group_by),
        "diag_residuals":     lambda: render_diag_residuals(reg, out_dir / "diag_residuals.pdf",
                                                              group_by=group_by),
        "leading_eig":        lambda: render_leading_eig(reg, out_dir / "leading_eig.pdf",
                                                          group_by=group_by),
    }
    for name, fn in plots.items():
        if name in skip:
            continue
        try:
            fn()
            typer.echo(f"wrote {name} -> {out_dir}")
        except Exception as e:
            log.warning("%s skipped: %s", name, e)


if __name__ == "__main__":
    app()
