"""Atomic checkpoint save/load."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

import torch


def save(state: dict, path: Path | str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.stem + ".", suffix=".tmp", dir=str(path.parent))
    os.close(fd)
    try:
        torch.save(state, tmp)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def load(path: Path | str, map_location: str | torch.device | None = None) -> dict:
    return torch.load(str(path), map_location=map_location, weights_only=False)
