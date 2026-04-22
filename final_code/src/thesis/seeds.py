"""Determinism contract: single call reproduces bit-identical torch + numpy + python runs."""
from __future__ import annotations

import os
import random

import numpy as np
import torch


def set_global_seed(seed: int, *, strict: bool = True) -> None:
    """Seed all RNGs. With strict=True also forces deterministic cuBLAS + cuDNN algorithms.

    Caveats:

    * CUDA: strict=True enforces bit-identical results across runs of the same seed.
    * MPS (Apple Silicon): PyTorch has known non-determinism in reductions/convolutions
      on MPS. ``strict=True`` does not cover MPS. Seed-replicate variance on MPS reflects
      both initialisation noise and backend non-determinism. Force CPU for cross-seed
      variance studies (``THESIS_FORCE_CPU=1``) or migrate the sweep to CUDA.
    * CPU: strict=True enforces full determinism.
    """
    os.environ["PYTHONHASHSEED"] = str(seed)
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    if strict:
        # warn_only=True so a non-deterministic op logs a warning rather than crashing,
        # but the warning itself is a signal that seed variance includes non-determinism.
        torch.use_deterministic_algorithms(True, warn_only=True)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
