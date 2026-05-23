"""Pydantic v2 schema for a single training `Run`.

Annotations driving the aggregation loop:

- ``[fixed]`` constant across experiment
- ``[swept]`` outer-grid varies (primary or ablation)
- ``[inner]`` Optuna tunes per fold
- ``[fold]`` re-derived per walk-forward fold from training data only
"""
from __future__ import annotations

import hashlib
from datetime import date
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class DataCfg(_Frozen):
    universe: Literal["fmp32"] = "fmp32"                                    # [fixed]
    vendor:   Literal["fmp"] = "fmp"                                        # [fixed]
    start:    date = date(2008, 1, 2)                                       # [fixed]
    end:      date = date(2025, 12, 31)                                     # [fixed]
    qc_sigma: float = 4.0                                                   # [fixed]
    cache_version: int = 2                                                  # [fixed] bump => invalidate cache


class FeatureCfg(_Frozen):
    cov_window:       int  = 60                                             # [swept] {60,120}
    cov_shrinkage:    Literal["none", "lw"] = "none"                        # [swept]
    cluster_linkage:  Literal["ward", "average", "single"] = "ward"         # [swept]
    cluster_regime:   Literal["fold_frozen", "static"] = "fold_frozen"      # [swept]
    cluster_distance: Literal["mantegna"] = "mantegna"                      # [fixed]
    ordering:         Literal["quasi_diag", "asset_class_grouped", "alphabetical", "lexsorted", "random"] = "quasi_diag"  # [swept] CENTRAL KNOB; "alphabetical" is a deprecated legacy alias for "asset_class_grouped"
    tensor_T:         int  = 60                                             # [fixed] primary cell temporal depth
    tensor_channels:  int  = 1                                              # [fixed]
    input_scaling:    Literal["per_entry_train_fit", "global", "none"] = "per_entry_train_fit"


class TargetCfg(_Frozen):
    horizon_F:       int = 20                                               # [swept] {5,20,60}
    shrink_alpha:    float | Literal["lw_auto"] = 0.05                      # [swept]
    parametrisation: Literal["matlog"] = "matlog"                           # [fixed]
    eigen_floor:     float = 1e-6                                           # [fixed]


class ModelCfg(_Frozen):
    arch:               Literal["cnn_lstm_attn", "cnn_only"] = "cnn_lstm_attn"  # [swept]
    cnn_kernel:         tuple[int, int, int] = (5, 5, 5)                    # [swept]
    cnn_filters:        tuple[int, int] = (32, 64)                          # [fixed]
    proj_dim:           int  = 256                                          # [fixed]
    lstm_hidden:        int  = 128                                          # [swept]
    lstm_layers:        int  = 7                                            # [fixed]
    lstm_bidirectional: bool = False                                        # [swept]
    attn_heads:         int  = 16                                           # [swept]
    variational_drop:   float = 0.2                                         # [inner]


class TrainCfg(_Frozen):
    loss:              Literal["frobenius_sq", "qlike"] = "frobenius_sq"    # [swept]
    lr0:               float = 1e-3                                         # [inner]
    lr_min:            float = 1e-5                                         # [fixed]
    weight_decay:      float = 1e-4                                         # [inner]
    batch_size:        int   = 32                                           # [fixed]
    val_batch_size:    int   = 64                                           # [fixed]
    epochs_max:        int   = 200                                          # [fixed]
    patience:          int   = 20                                           # [fixed]
    grad_clip:         float = 1.0                                          # [fixed]
    input_noise_sigma: float = 0.05                                         # [fixed]
    seed:              int   = 0                                            # [swept] {0..4}


class EvalCfg(_Frozen):
    portfolios: tuple[str, ...] = ("gmv", "hrp", "rp", "oneN")
    weight_cap: float = 0.15
    tc_bps:     float = 10.0                                                # [swept]
    rebalance_days: int | None = None                                       # default = target.horizon_F
    benchmarks: tuple[str, ...] = ("dcc_garch", "dcc_nl", "lw_nl")
    # Test-time post-processing knobs (previously hard-coded on EvalPostProcessing).
    # Promoted from dataclass defaults so any sweep / sensitivity analysis can vary
    # them via YAML without code changes. Defaults preserve the historical numbers.
    diag_calibration_multiplier: float = 0.0
    diag_calibration_clip:       float = 0.3
    sample_blend_alpha:          float = 0.0
    sample_blend_shrinkage:      Literal["none", "lw"] = "none"


class Run(_Frozen):
    data:     DataCfg    = Field(default_factory=DataCfg)
    features: FeatureCfg = Field(default_factory=FeatureCfg)
    target:   TargetCfg  = Field(default_factory=TargetCfg)
    model:    ModelCfg   = Field(default_factory=ModelCfg)
    train:    TrainCfg   = Field(default_factory=TrainCfg)
    eval:     EvalCfg    = Field(default_factory=EvalCfg)
    fold_id:  int        = 1                                                # 1..11

    @model_validator(mode="after")
    def _sanity(self) -> "Run":
        if not (1 <= self.fold_id <= 11):
            raise ValueError(f"fold_id out of range: {self.fold_id}")
        if self.features.tensor_T > self.features.cov_window:
            raise ValueError("tensor_T cannot exceed cov_window")
        return self

    def hash(self) -> str:
        blob = self.model_dump_json(exclude={"fold_id", "train"}).encode()
        tr = self.train.model_dump_json(exclude={"seed"}).encode()
        return hashlib.sha1(blob + tr).hexdigest()[:12]

    def cfg_hash(self) -> str:
        """Hash over all feature/model/loss-affecting fields. Used for feature cache keying."""
        payload = {
            "data":     self.data.model_dump(mode="json"),
            "features": self.features.model_dump(mode="json"),
            "target":   self.target.model_dump(mode="json"),
        }
        return hashlib.sha1(str(sorted(_flatten(payload))).encode()).hexdigest()[:12]

    @property
    def run_id(self) -> str:
        return f"{self.hash()}_f{self.fold_id:02d}_s{self.train.seed}"


def _flatten(d: Any, prefix: str = "") -> list[tuple[str, Any]]:
    out: list[tuple[str, Any]] = []
    if isinstance(d, dict):
        for k in sorted(d):
            out.extend(_flatten(d[k], f"{prefix}.{k}" if prefix else k))
    else:
        out.append((prefix, d))
    return out


# ---- YAML I/O ---------------------------------------------------------------

def load_run(path: Path | str, **overrides: Any) -> Run:
    path = Path(path)
    with path.open() as fh:
        raw = yaml.safe_load(fh) or {}
    _deep_merge(raw, overrides)
    return Run.model_validate(raw)


def _deep_merge(base: dict, overrides: dict) -> None:
    for k, v in overrides.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _deep_merge(base[k], v)
        else:
            base[k] = v


def dump_run(run: Run, path: Path | str) -> None:
    Path(path).write_text(yaml.safe_dump(run.model_dump(mode="json"), sort_keys=False))
