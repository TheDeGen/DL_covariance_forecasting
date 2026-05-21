"""Outer-grid Cartesian expansion + Optuna inner hyperparameter search.

The outer grid is specified in YAML with a ``grid:`` block whose keys are dotted paths
into the :class:`Run` schema:

.. code-block:: yaml

    base:
      target: {horizon_F: 20}
    grid:
      features.cov_window: [60, 120]
      features.ordering:   [quasi_diag, asset_class_grouped]
      target.horizon_F:    [5, 20, 60]
      train.seed:          [0, 1, 2, 3, 4]
"""
from __future__ import annotations

import copy
import itertools
from pathlib import Path
from typing import Any, Callable, Iterable

import yaml

from thesis.config import Run, _deep_merge


def expand_grid(yaml_path: Path | str) -> list[Run]:
    """Expand a sweep YAML into Run configs.

    Two expansion modes, chosen by the top-level key:

    * ``grid:`` — Cartesian product over the dotted-path lists. Used by the
      primary grid (Sec 3.5.5).
    * ``oneAtATime:`` — list of dicts; each entry yields exactly one Run that
      applies that single perturbation on top of ``base:``. Used by the
      focused ablation (Sec 3.5.5) to avoid the combinatorial explosion of a
      full Cartesian over five factors.

    A YAML may set at most one of the two keys.
    """
    raw = yaml.safe_load(Path(yaml_path).read_text()) or {}
    base = raw.get("base", {})
    grid = raw.get("grid", {})
    one_at_a_time = raw.get("oneAtATime", [])
    if grid and one_at_a_time:
        raise ValueError(
            f"{yaml_path}: specify either 'grid:' or 'oneAtATime:', not both"
        )
    out: list[Run] = []
    if one_at_a_time:
        for perturbation in one_at_a_time:
            merged = copy.deepcopy(base)
            if not isinstance(perturbation, dict):
                raise ValueError(
                    f"{yaml_path}: oneAtATime entries must be dicts, got {perturbation!r}"
                )
            for k, v in perturbation.items():
                _set_dotted(merged, k, v)
            out.append(Run.model_validate(merged))
        return out
    keys, value_lists = list(grid.keys()), list(grid.values())
    for combo in itertools.product(*value_lists):
        merged = copy.deepcopy(base)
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
