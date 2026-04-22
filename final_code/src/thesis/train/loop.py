"""Training loop (Sec 3.5.5): AdamW + cosine annealing + early stopping."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import torch

from thesis.config import Run
from thesis.logging import get_logger
from thesis.losses import get_loss
from thesis.models import build_model
from thesis.seeds import set_global_seed
from thesis.train.checkpoint import save as ckpt_save
from thesis.train.schedules import make_optimizer, make_scheduler

log = get_logger(__name__)


@dataclass
class TrainHistory:
    train_loss: list[float] = field(default_factory=list)
    val_loss:   list[float] = field(default_factory=list)
    best_val:   float = float("inf")
    best_epoch: int = -1


def _pick_device() -> torch.device:
    import os
    if os.environ.get("THESIS_FORCE_CPU"):
        return torch.device("cpu")
    if torch.cuda.is_available():
        return torch.device("cuda")
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def _batches(X: np.ndarray, Y: np.ndarray, batch: int, shuffle: bool, seed: int,
             device: torch.device):
    n = len(X)
    idx = np.arange(n)
    if shuffle:
        rng = np.random.default_rng(seed); rng.shuffle(idx)
    for i in range(0, n, batch):
        sel = idx[i: i + batch]
        yield (torch.from_numpy(X[sel]).to(device), torch.from_numpy(Y[sel]).to(device))


def train_one_run(
    cfg: Run,
    X_tr: np.ndarray, Y_tr: np.ndarray,
    X_va: np.ndarray, Y_va: np.ndarray,
    *,
    ckpt_path: Path | None = None,
    epochs_override: int | None = None,
    device: torch.device | None = None,
    verbose: bool = True,
) -> tuple[torch.nn.Module, TrainHistory]:
    """Train for up to ``cfg.train.epochs_max`` epochs with validation-loss early stopping.

    Returns the model reloaded from the best-val checkpoint and the per-epoch history.
    """
    set_global_seed(cfg.train.seed, strict=True)
    device = device or _pick_device()
    N = X_tr.shape[-1]
    T = X_tr.shape[1]

    model = build_model(cfg.model, N=N, T=T).to(device)
    opt   = make_optimizer(model, cfg.train)
    epochs = int(epochs_override if epochs_override is not None else cfg.train.epochs_max)
    # Cosine T_max is tied to cfg.train.epochs_max, not the (possibly shortened) actual epoch
    # budget, so a --epochs smoke override does not collapse lr toward lr_min before the model
    # has trained meaningfully. Early stopping (via patience) still bounds the real training.
    sched = make_scheduler(opt, cfg.train, t_max=cfg.train.epochs_max)
    loss_fn = get_loss(cfg.train.loss)

    hist = TrainHistory()
    since_best = 0
    best_state: dict | None = None

    mixup_gen = torch.Generator(device="cpu").manual_seed(cfg.train.seed)
    for epoch in range(epochs):
        model.train()
        losses: list[float] = []
        for xb, yb in _batches(X_tr, Y_tr, cfg.train.batch_size, True, cfg.train.seed + epoch, device):
            # Input-noise augmentation: per-entry scaler already normalises xb to unit std,
            # so a fixed additive sigma perturbs each feature channel proportionally. Fights
            # the overfit seen in cycle 1 (best val at epoch 4 of 25).
            xb = xb + 0.05 * torch.randn_like(xb)
            # Mixup: linearly interpolate pairs of samples and their targets. lam ~ Beta(0.4,
            # 0.4) which concentrates near 0 and 1 (gentle mixing) while still sometimes
            # putting the model on interpolated regimes. Complementary to input noise.
            alpha = 0.4
            lam = float(torch.distributions.Beta(alpha, alpha).sample().item())
            idx = torch.randperm(xb.shape[0], generator=mixup_gen).to(xb.device)
            xb = lam * xb + (1.0 - lam) * xb[idx]
            yb = lam * yb + (1.0 - lam) * yb[idx]
            opt.zero_grad(set_to_none=True)
            loss = loss_fn(model(xb), yb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.train.grad_clip)
            opt.step()
            losses.append(float(loss.item()))
        sched.step()
        train_l = float(np.mean(losses))

        model.eval()
        with torch.no_grad():
            vsum, vcnt = 0.0, 0
            for xb, yb in _batches(X_va, Y_va, 64, False, 0, device):
                l = float(loss_fn(model(xb), yb).item()) * len(xb)
                vsum += l; vcnt += len(xb)
            val_l = vsum / max(vcnt, 1)

        hist.train_loss.append(train_l); hist.val_loss.append(val_l)
        improved = val_l < hist.best_val
        if improved:
            hist.best_val = val_l; hist.best_epoch = epoch
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            since_best = 0
        else:
            since_best += 1

        if verbose:
            log.info("epoch %03d  train=%.4f  val=%.4f  lr=%.2e  best=%.4f",
                     epoch, train_l, val_l, sched.get_last_lr()[0], hist.best_val)

        if since_best >= cfg.train.patience:
            log.info("early stop at epoch %d (patience %d)", epoch, cfg.train.patience)
            break

    assert best_state is not None, "no epoch completed"
    model.load_state_dict(best_state)
    if ckpt_path is not None:
        ckpt_save({"state_dict": best_state, "history": hist.__dict__,
                   "cfg_json": cfg.model_dump_json()}, ckpt_path)
    return model, hist
