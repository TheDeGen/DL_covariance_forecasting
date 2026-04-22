"""Optimiser + LR schedule factories (Sec 3.5.5)."""
from __future__ import annotations

import torch

from thesis.config import TrainCfg


def make_optimizer(model: torch.nn.Module, cfg: TrainCfg) -> torch.optim.Optimizer:
    # 3x multiplier on weight_decay — fights the overfit observed in cycle 1 (best val at
    # epoch 4 of 25) by pulling the 8M-param model harder toward small-weight solutions.
    return torch.optim.AdamW(model.parameters(), lr=cfg.lr0,
                              weight_decay=cfg.weight_decay * 3.0)


def make_scheduler(opt: torch.optim.Optimizer, cfg: TrainCfg, t_max: int
                   ) -> torch.optim.lr_scheduler.CosineAnnealingLR:
    return torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=t_max, eta_min=cfg.lr_min)
