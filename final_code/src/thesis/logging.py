"""Structured logging: single root logger + optional per-run file sink."""
from __future__ import annotations

import logging
import sys
from pathlib import Path

_FMT = "%(asctime)s [%(levelname)s] [pid=%(process)d] %(name)s: %(message)s"
_DATE = "%Y-%m-%d %H:%M:%S"


def get_logger(name: str = "thesis", level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(level)
    h = logging.StreamHandler(sys.stderr)
    h.setFormatter(logging.Formatter(_FMT, _DATE))
    logger.addHandler(h)
    logger.propagate = False
    return logger


def attach_file_sink(logger: logging.Logger, path: Path) -> logging.Handler:
    path.parent.mkdir(parents=True, exist_ok=True)
    fh = logging.FileHandler(path, mode="a", encoding="utf-8")
    fh.setFormatter(logging.Formatter(_FMT, _DATE))
    logger.addHandler(fh)
    return fh
