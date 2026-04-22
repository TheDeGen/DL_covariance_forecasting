"""Optimiser + LR schedule factories (Sec 3.5.5)."""
from __future__ import annotations

import torch

from thesis.config import TrainCfg


def make_optimizer(model: torch.nn.Module, cfg: TrainCfg) -> torch.optim.Optimizer:
    return torch.optim.AdamW(model.parameters(), lr=cfg.lr0, weight_decay=cfg.weight_decay)


def make_scheduler(opt: torch.optim.Optimizer, cfg: TrainCfg, t_max: int):
    """Linear warmup over 2 epochs (1% -> 100% of lr0), then cosine to lr_min over t_max.

    Warmup stabilises the first AdamW steps: with no schedule decay early on (T_max=200 for
    a 10-epoch smoke run), the optimiser would otherwise hit full lr0 against a randomly
    initialised CNN/LSTM stack and bounce around before settling.
    """
    warmup_epochs = 2
    warmup = torch.optim.lr_scheduler.LinearLR(
        opt, start_factor=0.01, end_factor=1.0, total_iters=warmup_epochs
    )
    cosine = torch.optim.lr_scheduler.CosineAnnealingLR(
        opt, T_max=max(1, t_max - warmup_epochs), eta_min=cfg.lr_min
    )
    return torch.optim.lr_scheduler.SequentialLR(
        opt, schedulers=[warmup, cosine], milestones=[warmup_epochs]
    )
