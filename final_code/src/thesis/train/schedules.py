"""Optimiser + LR schedule factories (Sec 3.5.5)."""
from __future__ import annotations

import torch

from thesis.config import TrainCfg


def make_optimizer(model: torch.nn.Module, cfg: TrainCfg) -> torch.optim.Optimizer:
    # lr0 halved: cycle-2 full run showed best val at epoch 1 (regularisation too aggressive
    # at full lr), so halving slows convergence and extends useful training epochs.
    # 5x weight_decay retained.
    return torch.optim.AdamW(model.parameters(), lr=cfg.lr0 * 0.5,
                              weight_decay=cfg.weight_decay * 5.0)


def make_scheduler(opt: torch.optim.Optimizer, cfg: TrainCfg, t_max: int
                   ) -> torch.optim.lr_scheduler.CosineAnnealingLR:
    return torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=t_max, eta_min=cfg.lr_min)
