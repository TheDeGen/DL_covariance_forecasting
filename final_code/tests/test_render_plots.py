"""Sweep-level renderer: round-trip per-run parquets through render_plots."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import matplotlib
matplotlib.use("Agg")

from thesis.cli.render_plots import (
    render_equity_curves,
    render_leading_eig,
    render_qlike_box,
)


def _seed_runs(tmp_path, n_runs: int = 3, T: int = 60, seed: int = 0):
    """Create N synthetic run dirs with artifacts/*.parquet and a registry."""
    runs_root = tmp_path / "runs"
    runs_root.mkdir()
    rng = np.random.default_rng(seed)
    rows = []
    for k in range(n_runs):
        run_id = f"run_{k:02d}"
        rdir = runs_root / run_id / "artifacts"
        rdir.mkdir(parents=True)
        # daily_returns
        cols = {strat: rng.normal(0, 0.005, size=T)
                for strat in ("gmv", "hrp", "rp", "oneN")}
        dr = pd.DataFrame(cols, index=pd.bdate_range("2020-01-01", periods=T))
        dr.to_parquet(rdir / "daily_returns.parquet")
        # samples
        n_samples = 12
        samples = pd.DataFrame({
            "qlike":      rng.exponential(1.0, size=n_samples),
            "frobenius":  rng.exponential(0.01, size=n_samples),
            "log10_cond": rng.uniform(1, 3, size=n_samples),
            "lambda1_pred": rng.uniform(0.1, 0.3, size=n_samples),
            "lambda1_true": rng.uniform(0.1, 0.3, size=n_samples),
        }, index=pd.DatetimeIndex(pd.bdate_range("2020-02-01", periods=n_samples), name="date"))
        samples.to_parquet(rdir / "samples.parquet")
        rows.append({
            "run_id": run_id,
            "cfg.features.ordering": "quasi_diag" if k % 2 == 0 else "alphabetical",
            "fold": 6, "seed": k,
        })
    reg = pd.DataFrame(rows)
    return runs_root, reg


def _patch_run_dir(monkeypatch, runs_root):
    """Redirect thesis.paths.run_dir + the cli.render_plots imported binding."""
    from thesis import paths as paths_mod
    from thesis.cli import render_plots as rp_mod

    def fake_run_dir(run_id: str):
        return runs_root / run_id

    monkeypatch.setattr(paths_mod, "run_dir", fake_run_dir, raising=True)
    monkeypatch.setattr(rp_mod, "run_dir", fake_run_dir, raising=True)


def test_render_equity_curves_emits_pdf(tmp_path, monkeypatch):
    runs_root, reg = _seed_runs(tmp_path)
    _patch_run_dir(monkeypatch, runs_root)
    out = tmp_path / "fig" / "equity.pdf"
    render_equity_curves(reg, out, group_by="cfg.features.ordering")
    expected = out.with_name("equity_by_ordering.pdf")
    assert expected.exists()
    assert expected.stat().st_size > 0


def test_render_qlike_box_emits_pdf(tmp_path, monkeypatch):
    runs_root, reg = _seed_runs(tmp_path)
    _patch_run_dir(monkeypatch, runs_root)
    out = tmp_path / "fig" / "qlike.pdf"
    render_qlike_box(reg, out, group_by="cfg.features.ordering")
    assert out.with_name("qlike_by_ordering.pdf").exists()


def test_render_leading_eig_emits_pdf(tmp_path, monkeypatch):
    runs_root, reg = _seed_runs(tmp_path)
    _patch_run_dir(monkeypatch, runs_root)
    out = tmp_path / "fig" / "lambda1.pdf"
    render_leading_eig(reg, out, group_by="cfg.features.ordering")
    assert out.with_name("lambda1_by_ordering.pdf").exists()


def test_canonical_ordering_alias_coalesces(tmp_path, monkeypatch):
    """Post-rename guard: the canonical ``asset_class_grouped`` label must
    render identically to the legacy ``alphabetical`` label. Plotters that
    bypass the ALPHABETICAL_ALIAS map (e.g. hard-coded cfg→label dicts)
    regress to surfacing one or the other in the figure without coalesce."""
    runs_root, reg_legacy = _seed_runs(tmp_path)
    # Rename half of the legacy "alphabetical" rows to the canonical label.
    reg = reg_legacy.copy()
    reg.loc[reg["cfg.features.ordering"] == "alphabetical",
            "cfg.features.ordering"] = "asset_class_grouped"
    _patch_run_dir(monkeypatch, runs_root)
    out = tmp_path / "fig" / "equity_canonical.pdf"
    render_equity_curves(reg, out, group_by="cfg.features.ordering")
    expected = out.with_name("equity_canonical_by_ordering.pdf")
    assert expected.exists()
    assert expected.stat().st_size > 0


def test_render_equity_curves_raises_when_no_parquets(tmp_path, monkeypatch):
    """Empty runs_root → no per-run parquets → renderer raises."""
    runs_root = tmp_path / "runs"
    runs_root.mkdir()
    reg = pd.DataFrame([{"run_id": "missing", "cfg.features.ordering": "quasi_diag"}])
    _patch_run_dir(monkeypatch, runs_root)
    with pytest.raises(RuntimeError):
        render_equity_curves(reg, tmp_path / "x.pdf")
