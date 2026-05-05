"""Per-run diagnostic plots.

Every plot function is pure: takes arrays + an output path. Designed so CI /
autoresearch can call them without touching the training pipeline. All figures
saved as PNG for fast inspection.

The :data:`REGISTRY` near the bottom of the module is the consolidation
entry point: it maps each plot's filename key to a thin wrapper that pulls the
right arrays from a :class:`RunArtifacts` + :class:`PlotContext`. Diagnose CLI
loops over it instead of importing 18 plot symbols and hand-wiring each call.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

if TYPE_CHECKING:
    from thesis.eval.run_artifacts import RunArtifacts


def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path.with_suffix(".png"), dpi=120)
    plt.close(fig)


# --- training curves --------------------------------------------------------

def plot_loss_curves(train: list[float], val: list[float], out: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.plot(train, label="train", lw=1.2)
    ax.plot(val,   label="val",   lw=1.2)
    ax.axvline(np.argmin(val), c="grey", ls="--", lw=0.8, label=f"best epoch={np.argmin(val)}")
    ax.set_xlabel("epoch"); ax.set_ylabel("loss"); ax.set_yscale("log")
    ax.set_title("training curves"); ax.legend(); ax.grid(alpha=0.3)
    _save(fig, out)


# --- matrix-level diagnostics ----------------------------------------------

def plot_pred_target_scatter(L_pred: np.ndarray, L_true: np.ndarray, out: Path) -> None:
    N = L_pred.shape[-1]
    diag_p = np.array([np.diag(l) for l in L_pred]).flatten()
    diag_r = np.array([np.diag(l) for l in L_true]).flatten()
    off_p  = np.concatenate([l[np.triu_indices(N, 1)] for l in L_pred])
    off_r  = np.concatenate([l[np.triu_indices(N, 1)] for l in L_true])

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, (xp, xr, name) in zip(axes, [(diag_p, diag_r, "diag"), (off_p, off_r, "off-diag")]):
        ax.scatter(xr, xp, s=3, alpha=0.15)
        lo, hi = min(xr.min(), xp.min()), max(xr.max(), xp.max())
        ax.plot([lo, hi], [lo, hi], "k--", lw=1)
        ss_res = np.sum((xp - xr) ** 2); ss_tot = np.sum((xr - xr.mean()) ** 2)
        r2 = 1 - ss_res / max(ss_tot, 1e-12)
        corr = float(np.corrcoef(xp, xr)[0, 1])
        ax.set_title(f"{name}  R²={r2:+.3f}  corr={corr:+.3f}")
        ax.set_xlabel("realised"); ax.set_ylabel("predicted"); ax.grid(alpha=0.3)
    fig.suptitle("log-cov predictions vs realised (test)")
    _save(fig, out)


def plot_residual_histograms(L_pred: np.ndarray, L_true: np.ndarray, out: Path) -> None:
    N = L_pred.shape[-1]
    diag = np.array([np.diag(l) for l in L_pred - L_true]).flatten()
    off  = np.concatenate([(l)[np.triu_indices(N, 1)] for l in (L_pred - L_true)])
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.hist(diag, bins=60, alpha=0.7, density=True, label="diag")
    ax.hist(off,  bins=60, alpha=0.7, density=True, label="off-diag", color="C1")
    ax.set_xlabel("pred - realised"); ax.set_title("log-cov residuals (test)")
    ax.legend(); ax.grid(alpha=0.3)
    _save(fig, out)


def plot_per_asset_rmse(L_pred: np.ndarray, L_true: np.ndarray, tickers: list[str],
                        inv_perm: np.ndarray | None, out: Path) -> pd.DataFrame:
    res = L_pred - L_true                                          # (S, N, N) permuted
    diag_res = np.stack([np.diag(r) for r in res])                  # (S, N)
    if inv_perm is not None:
        diag_res = diag_res[:, inv_perm]
    rmse = np.sqrt((diag_res ** 2).mean(axis=0))
    bias = diag_res.mean(axis=0)
    df = pd.DataFrame({"ticker": tickers, "diag_rmse": rmse, "diag_bias": bias}).sort_values("diag_rmse")

    fig, ax = plt.subplots(figsize=(8, max(3, len(tickers) * 0.25)))
    ax.barh(df["ticker"], df["diag_rmse"])
    ax.set_xlabel("diag log-cov RMSE"); ax.set_title("per-asset diagonal prediction RMSE")
    ax.grid(alpha=0.3, axis="x")
    _save(fig, out)
    return df


def plot_eigenvalue_spectrum(S_pred: np.ndarray, S_true: np.ndarray, out: Path) -> None:
    N = S_pred.shape[-1]
    eigs_pred = np.array([np.linalg.eigvalsh(s)[::-1] for s in S_pred])
    eigs_true = np.array([np.linalg.eigvalsh(s)[::-1] for s in S_true])
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.plot(np.arange(1, N + 1), eigs_true.mean(0), "o-", label="realised")
    ax.plot(np.arange(1, N + 1), eigs_pred.mean(0), "s-", label="predicted")
    ax.set_yscale("log"); ax.set_xlabel("rank"); ax.set_ylabel("mean eigenvalue")
    ax.set_title("eigenvalue spectrum (test mean)"); ax.legend(); ax.grid(alpha=0.3)
    _save(fig, out)


def plot_leading_eig_series(S_pred: np.ndarray, S_true: np.ndarray,
                            dates: pd.DatetimeIndex, out: Path) -> None:
    l1_pred = np.array([np.linalg.eigvalsh(s)[-1] for s in S_pred])
    l1_true = np.array([np.linalg.eigvalsh(s)[-1] for s in S_true])
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.plot(dates, l1_true, label="realised λ₁", lw=1)
    ax.plot(dates, l1_pred, label="predicted λ₁", lw=1, alpha=0.8)
    ax.set_title("leading eigenvalue over test period"); ax.legend(); ax.grid(alpha=0.3)
    _save(fig, out)


def plot_cond_number_hist(S: np.ndarray, out: Path) -> None:
    conds = np.log10([np.linalg.cond(s) for s in S])
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.hist(conds, bins=40, alpha=0.8, color="C2")
    ax.set_xlabel(r"$\log_{10}\kappa(\hat\Sigma)$"); ax.set_title("condition-number distribution (test)")
    ax.axvline(np.median(conds), ls="--", c="k", label=f"median={np.median(conds):.2f}")
    ax.legend(); ax.grid(alpha=0.3)
    _save(fig, out)


def plot_matrix_heatmap_pair(S_pred: np.ndarray, S_true: np.ndarray, out: Path) -> None:
    """Sample heatmap: first test sample, predicted vs realised side-by-side."""
    Sp, St = S_pred[0], S_true[0]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, M, title in zip(axes, [St, Sp, Sp - St],
                             ["realised", "predicted", "pred - realised"]):
        vmax = max(abs(M).max(), 1e-12)
        im = ax.imshow(M, cmap="RdBu_r", vmin=-vmax, vmax=vmax)
        ax.set_title(title); plt.colorbar(im, ax=ax, fraction=0.046)
    fig.suptitle("test sample 0: covariance heatmaps (original ordering)")
    _save(fig, out)


# --- portfolio / backtest plots --------------------------------------------

def plot_equity_curves(rets: dict[str, np.ndarray], out: Path, tc_bps: float) -> None:
    fig, ax = plt.subplots(figsize=(10, 3.8))
    for name, r in rets.items():
        eq = (1 + r).cumprod()
        ax.plot(eq, label=name, lw=1.2)
    ax.set_yscale("log"); ax.set_title(f"equity curves (tc={tc_bps} bps)")
    ax.legend(ncol=3, fontsize=9); ax.grid(alpha=0.3)
    _save(fig, out)


def plot_drawdown(rets: dict[str, np.ndarray], out: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 3.5))
    for name, r in rets.items():
        eq = (1 + r).cumprod()
        dd = eq / np.maximum.accumulate(eq) - 1
        ax.plot(dd * 100, label=name, lw=1)
    ax.set_title("drawdown (%)"); ax.legend(ncol=3, fontsize=9); ax.grid(alpha=0.3)
    _save(fig, out)


def plot_rolling_sharpe(rets: dict[str, np.ndarray], window: int, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 3.5))
    for name, r in rets.items():
        s = pd.Series(r)
        rs = s.rolling(window).mean() / s.rolling(window).std() * np.sqrt(252)
        ax.plot(rs.values, label=name, lw=1.1)
    ax.axhline(0, c="k", lw=0.5)
    ax.set_title(f"rolling {window}-day annualised Sharpe"); ax.legend(ncol=3, fontsize=9)
    ax.grid(alpha=0.3); _save(fig, out)


def plot_weight_stacked_area(weights: np.ndarray, tickers: list[str], groups: dict[str, str],
                              colors: dict[str, str], title: str, out: Path) -> None:
    W_ = weights
    n_rebal = W_.shape[0]
    fig, ax = plt.subplots(figsize=(10, 3.8))
    bottom = np.zeros(n_rebal)
    for i, t in enumerate(tickers):
        col = colors.get(groups.get(t, ""), "#888")
        ax.fill_between(range(n_rebal), bottom, bottom + W_[:, i], color=col, alpha=0.7)
        bottom += W_[:, i]
    from matplotlib.patches import Patch
    legend = [Patch(color=c, label=g) for g, c in colors.items()]
    ax.legend(handles=legend, fontsize=8, loc="upper right", ncol=len(colors))
    ax.set_xlabel("rebalance index"); ax.set_ylabel("weight"); ax.set_ylim(0, 1)
    ax.set_title(title); ax.grid(alpha=0.3)
    _save(fig, out)


def plot_turnover_boxplot(turnover_by_strategy: dict[str, np.ndarray], out: Path) -> None:
    names = list(turnover_by_strategy.keys())
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.boxplot([turnover_by_strategy[n] for n in names], tick_labels=names, vert=True, showmeans=True)
    ax.set_ylabel(r"$\ell_1$ turnover per rebalance"); ax.set_title("turnover distribution")
    ax.grid(alpha=0.3, axis="y"); plt.xticks(rotation=20); _save(fig, out)


def plot_turnover_timeseries(turnover_by_strategy: dict[str, np.ndarray], out: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 3.5))
    for name, tov in turnover_by_strategy.items():
        ax.plot(tov, label=name, lw=1)
    ax.set_title("turnover per rebalance"); ax.set_xlabel("rebalance index")
    ax.legend(ncol=3, fontsize=9); ax.grid(alpha=0.3); _save(fig, out)


def plot_sharpe_bars(perf_table: pd.DataFrame, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 3.2))
    s = perf_table["sharpe"].sort_values()
    ax.barh(s.index, s.values)
    ax.set_xlabel("annualised Sharpe"); ax.set_title("Sharpe by strategy")
    ax.grid(alpha=0.3, axis="x"); _save(fig, out)


def plot_weight_heatmap_over_time(weights: np.ndarray, tickers: list[str], strategy: str,
                                   out: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, max(4, len(tickers) * 0.22)))
    im = ax.imshow(weights.T, aspect="auto", cmap="viridis")
    ax.set_yticks(range(len(tickers))); ax.set_yticklabels(tickers, fontsize=7)
    ax.set_xlabel("rebalance index"); ax.set_title(f"{strategy} weights over rebalances")
    plt.colorbar(im, ax=ax, fraction=0.03); _save(fig, out)


# --- feature-level plots (fold context) ------------------------------------

def plot_correlation_heatmap(C: np.ndarray, tickers: list[str], title: str, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.5, 6))
    im = ax.imshow(C, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(tickers))); ax.set_xticklabels(tickers, rotation=90, fontsize=7)
    ax.set_yticks(range(len(tickers))); ax.set_yticklabels(tickers, fontsize=7)
    ax.set_title(title); plt.colorbar(im, ax=ax, fraction=0.045)
    _save(fig, out)


def plot_block_diagonality(C_raw: np.ndarray, C_qd: np.ndarray, out: Path) -> None:
    """|corr| mass within distance-k of diagonal, raw vs quasi-diag."""
    N = C_raw.shape[0]
    ks = list(range(1, min(9, N)))
    def _band(C, k):
        A = np.abs(C - np.diag(np.diag(C)))
        mask = np.abs(np.subtract.outer(np.arange(N), np.arange(N))) <= k
        return A[mask].sum() / max(A.sum(), 1e-12)
    raw = [_band(C_raw, k) for k in ks]
    qd  = [_band(C_qd,  k) for k in ks]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.plot(ks, raw, "o-", label="alphabetical")
    ax.plot(ks, qd,  "s-", label="quasi-diag")
    ax.set_xlabel("band half-width k"); ax.set_ylabel("|corr| share in band")
    ax.set_title("block-diagonality concentration"); ax.legend(); ax.grid(alpha=0.3)
    _save(fig, out)


# --- registry --------------------------------------------------------------
#
# REGISTRY is the single dispatch table consumed by `cli/diagnose.py`. Each
# entry's render function takes the canonical (artifacts, ctx, diag_dir) triple
# and is responsible for emitting one or more PNG files into diag_dir. Skipping
# is local: a renderer that needs data the context does not have (e.g. no
# training history) returns silently. Adding a new plot is one append here, not
# a two-file edit.


@dataclass
class PlotContext:
    """Per-run inputs that are not in :class:`RunArtifacts` but the plotting
    layer needs (tickers, inverse permutation, training-window correlation
    heatmaps, group colours, transaction-cost setting)."""

    tickers: list[str]
    inv_perm: np.ndarray
    history: dict | None
    train_corr_raw: np.ndarray | None
    train_corr_qd: np.ndarray | None
    qd_tickers: list[str]
    groups: dict[str, str]
    group_colors: dict[str, str]
    tc_bps: float
    sample_dates_te: pd.DatetimeIndex


PlotFn = Callable[["RunArtifacts", PlotContext, Path], None]


def _render_loss_curves(art, ctx, diag_dir):
    if not ctx.history:
        return
    train = ctx.history.get("train_loss", [])
    val   = ctx.history.get("val_loss",   [])
    if not train or not val:
        return
    plot_loss_curves(train, val, diag_dir / "loss_curves")


def _render_pred_target_scatter(art, ctx, diag_dir):
    plot_pred_target_scatter(art.ea.L_pred_calibrated, art.ea.L_true,
                              diag_dir / "pred_target_scatter")


def _render_residual_histograms(art, ctx, diag_dir):
    plot_residual_histograms(art.ea.L_pred_calibrated, art.ea.L_true,
                              diag_dir / "residual_histograms")


def _render_per_asset_rmse(art, ctx, diag_dir):
    df = plot_per_asset_rmse(art.ea.L_pred_calibrated, art.ea.L_true,
                              ctx.tickers, ctx.inv_perm,
                              diag_dir / "per_asset_rmse")
    df.to_csv(diag_dir / "per_asset_diag_rmse.csv", index=False)


def _render_eigenvalue_spectrum(art, ctx, diag_dir):
    plot_eigenvalue_spectrum(art.ea.S_pred_orig, art.ea.S_true_orig,
                              diag_dir / "eigenvalue_spectrum")


def _render_leading_eig_series(art, ctx, diag_dir):
    plot_leading_eig_series(art.ea.S_pred_orig, art.ea.S_true_orig,
                             ctx.sample_dates_te, diag_dir / "leading_eig_series")


def _render_cond_number_hist(art, ctx, diag_dir):
    plot_cond_number_hist(art.ea.S_pred_orig, diag_dir / "cond_number_hist")


def _render_matrix_heatmap_pair(art, ctx, diag_dir):
    plot_matrix_heatmap_pair(art.ea.S_pred_orig, art.ea.S_true_orig,
                              diag_dir / "matrix_heatmap_pair")


def _render_correlation_heatmap_alphabetical(art, ctx, diag_dir):
    if ctx.train_corr_raw is None:
        return
    plot_correlation_heatmap(ctx.train_corr_raw, ctx.tickers,
                              "training avg correlation (alphabetical)",
                              diag_dir / "corr_train_alphabetical")


def _render_correlation_heatmap_quasidiag(art, ctx, diag_dir):
    if ctx.train_corr_qd is None:
        return
    plot_correlation_heatmap(ctx.train_corr_qd, ctx.qd_tickers,
                              "training avg correlation (quasi-diag)",
                              diag_dir / "corr_train_quasidiag")


def _render_block_diagonality(art, ctx, diag_dir):
    if ctx.train_corr_raw is None or ctx.train_corr_qd is None:
        return
    plot_block_diagonality(ctx.train_corr_raw, ctx.train_corr_qd,
                            diag_dir / "block_diagonality")


def _render_equity_curves(art, ctx, diag_dir):
    if art.backtest is None:
        return
    rets = {k: r.daily_returns for k, r in art.backtest.items()}
    plot_equity_curves(rets, diag_dir / "equity_curves", tc_bps=ctx.tc_bps)


def _render_drawdown(art, ctx, diag_dir):
    if art.backtest is None:
        return
    rets = {k: r.daily_returns for k, r in art.backtest.items()}
    plot_drawdown(rets, diag_dir / "drawdown")


def _render_rolling_sharpe(art, ctx, diag_dir):
    if art.backtest is None:
        return
    rets = {k: r.daily_returns for k, r in art.backtest.items()}
    plot_rolling_sharpe(rets, 252, diag_dir / "rolling_sharpe_252d")


def _render_turnover_boxplot(art, ctx, diag_dir):
    if art.backtest is None:
        return
    tov = {k: r.turnover for k, r in art.backtest.items()}
    plot_turnover_boxplot(tov, diag_dir / "turnover_boxplot")


def _render_turnover_timeseries(art, ctx, diag_dir):
    if art.backtest is None:
        return
    tov = {k: r.turnover for k, r in art.backtest.items()}
    plot_turnover_timeseries(tov, diag_dir / "turnover_timeseries")


def _render_sharpe_bars(art, ctx, diag_dir):
    if art.perf_table is None:
        return
    plot_sharpe_bars(art.perf_table, diag_dir / "sharpe_bars")


def _render_weights_stacked(art, ctx, diag_dir):
    """Stacked-area weight composition for {gmv, sample_gmv, hrp}."""
    if art.backtest is None:
        return
    for name in ("gmv", "sample_gmv", "hrp"):
        res = art.backtest.get(name)
        if res is None:
            continue
        plot_weight_stacked_area(
            res.weights, ctx.tickers, ctx.groups, ctx.group_colors,
            title=f"{name} weight composition",
            out=diag_dir / f"weights_stacked_{name}",
        )


def _render_weights_heatmap(art, ctx, diag_dir):
    """Per-strategy weight heatmap for {gmv, sample_gmv, hrp}."""
    if art.backtest is None:
        return
    for name in ("gmv", "sample_gmv", "hrp"):
        res = art.backtest.get(name)
        if res is None:
            continue
        plot_weight_heatmap_over_time(
            res.weights, ctx.tickers, name,
            out=diag_dir / f"weights_heatmap_{name}",
        )


REGISTRY: dict[str, PlotFn] = {
    "loss_curves":                       _render_loss_curves,
    "pred_target_scatter":               _render_pred_target_scatter,
    "residual_histograms":               _render_residual_histograms,
    "per_asset_rmse":                    _render_per_asset_rmse,
    "eigenvalue_spectrum":               _render_eigenvalue_spectrum,
    "leading_eig_series":                _render_leading_eig_series,
    "cond_number_hist":                  _render_cond_number_hist,
    "matrix_heatmap_pair":               _render_matrix_heatmap_pair,
    "corr_train_alphabetical":           _render_correlation_heatmap_alphabetical,
    "corr_train_quasidiag":              _render_correlation_heatmap_quasidiag,
    "block_diagonality":                 _render_block_diagonality,
    "equity_curves":                     _render_equity_curves,
    "drawdown":                          _render_drawdown,
    "rolling_sharpe_252d":               _render_rolling_sharpe,
    "turnover_boxplot":                  _render_turnover_boxplot,
    "turnover_timeseries":               _render_turnover_timeseries,
    "sharpe_bars":                       _render_sharpe_bars,
    "weights_stacked":                   _render_weights_stacked,
    "weights_heatmap":                   _render_weights_heatmap,
}


def render_all(art: "RunArtifacts", ctx: PlotContext, diag_dir: Path) -> list[str]:
    """Iterate :data:`REGISTRY` and render every applicable plot. Returns the
    list of registry keys that produced output (some renderers no-op when their
    inputs are absent — e.g. no training history)."""
    diag_dir.mkdir(parents=True, exist_ok=True)
    rendered: list[str] = []
    for name, fn in REGISTRY.items():
        before = set(diag_dir.iterdir())
        fn(art, ctx, diag_dir)
        after = set(diag_dir.iterdir())
        if after - before:
            rendered.append(name)
    return rendered
