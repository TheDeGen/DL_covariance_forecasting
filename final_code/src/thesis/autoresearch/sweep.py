"""Outer-grid Cartesian expansion + Optuna inner hyperparameter search.

The outer grid is specified in YAML with a ``grid:`` block whose keys are dotted paths
into the :class:`Run` schema:

.. code-block:: yaml

    base:
      target: {horizon_F: 20}
    grid:
      features.cov_window: [60, 90, 120]
      features.ordering:   [quasi_diag, alphabetical]
      target.horizon_F:    [5, 20, 60]
      train.seed:          [0, 1, 2, 3, 4]
"""
from __future__ import annotations

import itertools
from pathlib import Path
from typing import Any, Callable, Iterable

import yaml

from thesis.config import Run, _deep_merge


def expand_grid(yaml_path: Path | str) -> list[Run]:
    raw = yaml.safe_load(Path(yaml_path).read_text()) or {}
    base = raw.get("base", {})
    grid = raw.get("grid", {})
    keys, value_lists = list(grid.keys()), list(grid.values())
    out: list[Run] = []
    for combo in itertools.product(*value_lists):
        merged = {}
        _deep_merge(merged, base)
        for k, v in zip(keys, combo):
            _set_dotted(merged, k, v)
        out.append(Run.model_validate(merged))
    return out


def _set_dotted(d: dict, key: str, value: Any) -> None:
    parts = key.split(".")
    cur = d
    for p in parts[:-1]:
        cur = cur.setdefault(p, {})
    cur[parts[-1]] = value


# -----------------------------------------------------------------------------
# Optuna inner loop
# -----------------------------------------------------------------------------

def suggest_inner(trial) -> dict[str, Any]:
    """Suggest a single inner-loop configuration. Returns dotted overrides."""
    return {
        "train.lr0":               trial.suggest_float("lr0", 1e-4, 3e-3, log=True),
        "train.weight_decay":      trial.suggest_categorical("wd", [1e-5, 1e-4]),
        "model.variational_drop":  trial.suggest_categorical("do", [0.1, 0.2, 0.3]),
    }


def run_inner_optuna(
    base_cfg: Run,
    objective: Callable[[Run], float],
    n_trials: int = 15,
    seed: int = 0,
    pruner_patience: int = 10,
) -> tuple[Run, float]:
    """Run Optuna search on ``suggest_inner`` fields, returning the best ``Run`` + its score."""
    import optuna
    sampler = optuna.samplers.TPESampler(seed=seed)
    pruner  = optuna.pruners.MedianPruner(n_warmup_steps=pruner_patience)
    study   = optuna.create_study(direction="minimize", sampler=sampler, pruner=pruner)

    def _wrap(trial):
        overrides = suggest_inner(trial)
        merged: dict[str, Any] = {}
        _deep_merge(merged, base_cfg.model_dump(mode="json"))
        for k, v in overrides.items():
            _set_dotted(merged, k, v)
        cfg = Run.model_validate(merged)
        return objective(cfg)

    study.optimize(_wrap, n_trials=n_trials, show_progress_bar=False)
    best_params = study.best_params
    merged = {}
    _deep_merge(merged, base_cfg.model_dump(mode="json"))
    _set_dotted(merged, "train.lr0", best_params["lr0"])
    _set_dotted(merged, "train.weight_decay", best_params["wd"])
    _set_dotted(merged, "model.variational_drop", best_params["do"])
    return Run.model_validate(merged), float(study.best_value)


def filter_to(runs: Iterable[Run], folds: Iterable[int], seeds: Iterable[int]) -> list[Run]:
    """Replicate a base Run across (fold, seed) pairs."""
    out: list[Run] = []
    for r in runs:
        for f in folds:
            for s in seeds:
                payload = r.model_dump(mode="json")
                payload["fold_id"] = int(f)
                _set_dotted(payload, "train.seed", int(s))
                out.append(Run.model_validate(payload))
    return out
