"""Tests for the Phase-3 diagnose split.

``cli/diagnose.py`` exposes two emit functions after the refactor:

- :func:`emit_run_artifacts` writes the parquet bundle + JSON metadata that
  the aggregate report consumes (called from sweep mode through
  ``run_pipeline``).
- :func:`emit_run_diagnostics` calls the above + emits the perf-table
  CSV/TXT, the curated six-plot list, and ``summary.txt`` (called by the
  standalone ``thesis-diagnose`` CLI).

This test exercises both paths against the synthetic fixture used by
``test_run_artifacts.py`` so signature / IO drift is caught early.
"""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")  # headless

from thesis.cli.diagnose import emit_run_artifacts, emit_run_diagnostics
from thesis.eval.run_artifacts import compute_run_artifacts

from .test_run_artifacts import _build_fixture


def test_emit_run_artifacts_writes_minimal_set(tmp_path, monkeypatch):
    """Sweep-mode emit: parquet bundle + JSON metadata, no plots, no perf CSV."""
    cfg, bundle, fold, returns, model = _build_fixture()
    monkeypatch.setattr("thesis.paths.RUN_DIR", tmp_path)
    monkeypatch.setattr("thesis.cli.diagnose.run_dir",
                         lambda rid: tmp_path / rid)

    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    emit_run_artifacts(
        artifacts=art, cfg=cfg, bundle=bundle, returns=returns, fold=fold,
    )

    rdir = tmp_path / cfg.run_id
    diag = rdir / "diagnostics"
    artifacts_dir = rdir / "artifacts"

    # Required minimal-emit set.
    assert (diag / "matrix_metrics.json").exists()
    assert (diag / "eval_metadata.json").exists()
    assert (diag / "eigenvalues_mean.csv").exists()
    assert (artifacts_dir / "samples.parquet").exists()
    assert (artifacts_dir / "diag_residuals.parquet").exists()
    assert (artifacts_dir / "rebalances.parquet").exists()
    assert (artifacts_dir / "daily_returns.parquet").exists()

    # Sweep-mode emit MUST NOT produce plots / perf CSV / summary.
    assert not list(diag.glob("*.png"))
    assert not (diag / "summary.txt").exists()
    assert not list(diag.glob("backtest_tc*.csv"))

    # JSON files round-trip.
    mm = json.loads((diag / "matrix_metrics.json").read_text())
    assert "test_qlike" in mm


def test_emit_run_diagnostics_emits_curated_six_plots(tmp_path, monkeypatch):
    """Standalone diagnose: parquet bundle + perf CSV + curated 6 plots + summary."""
    cfg, bundle, fold, returns, model = _build_fixture()
    monkeypatch.setattr("thesis.paths.RUN_DIR", tmp_path)
    monkeypatch.setattr("thesis.cli.diagnose.run_dir",
                         lambda rid: tmp_path / rid)

    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    history = {"train_loss": [10.0, 5.0, 4.5], "val_loss": [12.0, 6.0, 5.0]}
    # Must write cfg.json so the standalone _run path could pick it up later.
    (tmp_path / cfg.run_id).mkdir(parents=True, exist_ok=True)
    (tmp_path / cfg.run_id / "cfg.json").write_text(cfg.model_dump_json(indent=2))

    emit_run_diagnostics(
        run_id=cfg.run_id,
        artifacts=art,
        cfg=cfg, bundle=bundle, returns=returns, fold=fold,
        model=model, history=history,
        tc_bps=None, plots=True,
    )

    diag = tmp_path / cfg.run_id / "diagnostics"
    # Curated six plots — pred_target_scatter / eigenvalue_spectrum /
    # sharpe_bars / equity_curves / weights_heatmap_gmv / loss_curves.
    expected_plots = {
        "loss_curves.png",
        "pred_target_scatter.png",
        "eigenvalue_spectrum.png",
        "sharpe_bars.png",
        "equity_curves.png",
        "weights_heatmap_gmv.png",
    }
    actual_plots = {p.name for p in diag.glob("*.png")}
    missing = expected_plots - actual_plots
    assert not missing, f"missing plots: {missing}"

    # Tables.
    assert (diag / "summary.txt").exists()
    assert any(diag.glob("backtest_tc*.csv"))
    assert (diag / "train_history.csv").exists()
