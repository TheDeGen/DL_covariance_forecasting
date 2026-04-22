"""Optimiser + LR schedule factories (Sec 3.5.5)."""
from __future__ import annotations

import torch

from thesis.config import TrainCfg


def _split_param_groups(model: torch.nn.Module, weight_decay: float) -> list[dict]:
    """Exclude 1-D params (BatchNorm/LayerNorm gammas/betas) and all biases from weight decay.

    Standard practice in timm/HuggingFace: decoupled weight decay on normalisation affine
    parameters over-shrinks the network's internal rescalings, which hurts convergence —
    especially under a short epoch budget where the lr schedule cannot fully compensate.
    """
    decay, no_decay = [], []
    for name, p in model.named_parameters():
        if not p.requires_grad:
            continue
        if p.ndim <= 1 or name.endswith(".bias"):
            no_decay.append(p)
        else:
            decay.append(p)
    return [
        {"params": decay,    "weight_decay": weight_decay},
        {"params": no_decay, "weight_decay": 0.0},
    ]


def make_optimizer(model: torch.nn.Module, cfg: TrainCfg) -> torch.optim.Optimizer:
    return torch.optim.AdamW(_split_param_groups(model, cfg.weight_decay), lr=cfg.lr0)


def make_scheduler(opt: torch.optim.Optimizer, cfg: TrainCfg, t_max: int
                   ) -> torch.optim.lr_scheduler.CosineAnnealingLR:
    return torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=t_max, eta_min=cfg.lr_min)
