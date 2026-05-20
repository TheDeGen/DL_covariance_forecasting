"""Training loop (Sec 3.5.5): AdamW + cosine annealing + early stopping."""
from __future__ import annotations

import os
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

# CNN input shape is fixed across batches, so cudnn benchmark autotuning helps
# on Ada/Hopper-class GPUs. Off by default: autotune grabs near-all VRAM as
# workspace, which OOMs parallel-worker sweeps. Opt-in via THESIS_CUDNN_BENCHMARK=1
# for single-worker training where autotune is unambiguously a win.
torch.backends.cudnn.benchmark = os.environ.get("THESIS_CUDNN_BENCHMARK", "0") == "1"


def _amp_dtype() -> torch.dtype | None:
    """Return the autocast dtype requested via the ``THESIS_AMP`` env var.

    Recognised values: ``bfloat16`` / ``bf16`` → torch.bfloat16. Anything else
    (including the default unset state) disables AMP. fp16 is intentionally
    not supported: bf16 avoids GradScaler and is safer on the
    squared-Frobenius / QLIKE loss surfaces in use.
    """
    v = os.environ.get("THESIS_AMP", "").lower()
    if v in {"bfloat16", "bf16"}:
        return torch.bfloat16
    return None


def _maybe_compile(model: torch.nn.Module) -> torch.nn.Module:
    """Wrap with ``torch.compile`` when ``THESIS_TORCH_COMPILE=1``.

    Opt-in so legacy tests stay bit-for-bit reproducible. Falls back to the
    raw model on any compile error (typically Inductor missing on older
    CUDA images).
    """
    if os.environ.get("THESIS_TORCH_COMPILE", "0") != "1":
        return model
    try:
        return torch.compile(model, mode="reduce-overhead", dynamic=False)
    except Exception as e:  # noqa: BLE001
        log.warning("torch.compile failed (%s); falling back to eager", e)
        return model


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
    if device.type == "cuda":
        idx = device.index if device.index is not None else 0
        free_b, total_b = torch.cuda.mem_get_info(idx)
        log.info("device=cuda:%d name=%s vram_total=%.1fGB vram_free=%.1fGB",
                 idx, torch.cuda.get_device_name(idx),
                 total_b / 1024**3, free_b / 1024**3)
    else:
        log.info("device=%s", device)

    amp_dtype = _amp_dtype()
    use_amp = amp_dtype is not None and device.type == "cuda"
    if use_amp:
        log.info("autocast enabled dtype=%s", amp_dtype)

    N = X_tr.shape[-1]
    T = X_tr.shape[1]

    model = build_model(cfg.model, N=N, T=T).to(device)
    model = _maybe_compile(model)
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

    for epoch in range(epochs):
        model.train()
        losses: list[float] = []
        for xb, yb in _batches(X_tr, Y_tr, cfg.train.batch_size, True, cfg.train.seed + epoch, device):
            # Input-noise augmentation: per-entry scaler already normalises xb to unit std,
            # so a fixed additive sigma perturbs each feature channel proportionally. Fights
            # the overfit seen in cycle 1 (best val at epoch 4 of 25).
            if cfg.train.input_noise_sigma > 0:
                xb = xb + cfg.train.input_noise_sigma * torch.randn_like(xb)
            opt.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type,
                                dtype=amp_dtype or torch.float32, enabled=use_amp):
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
            for xb, yb in _batches(X_va, Y_va, cfg.train.val_batch_size, False, 0, device):
                with torch.autocast(device_type="cuda", dtype=amp_dtype or torch.float32,
                                    enabled=use_amp):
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

    if best_state is None:
        raise RuntimeError("training loop exited before any epoch completed")
    model.load_state_dict(best_state)
    if ckpt_path is not None:
        ckpt_save({"state_dict": best_state, "history": hist.__dict__,
                   "cfg_json": cfg.model_dump_json()}, ckpt_path)
    return model, hist
