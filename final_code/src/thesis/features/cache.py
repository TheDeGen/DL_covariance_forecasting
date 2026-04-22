"""Content-addressed feature cache. Write-once semantics; rebuild requires `--rebuild`."""
from __future__ import annotations

from pathlib import Path

import numpy as np

from thesis.paths import feature_dir


_NEEDED = ["X_tr.npy", "Y_tr.npy", "X_va.npy", "Y_va.npy",
           "X_te.npy", "Y_te.npy", "perm.npy", "meta.npz"]


def cache_hit(cfg_hash: str, fold_id: int) -> bool:
    d = feature_dir(cfg_hash, fold_id)
    return all((d / n).exists() for n in _NEEDED)


def save_features(cfg_hash: str, fold_id: int, *,
                  X_tr: np.ndarray, Y_tr: np.ndarray,
                  X_va: np.ndarray, Y_va: np.ndarray,
                  X_te: np.ndarray, Y_te: np.ndarray,
                  perm: np.ndarray, meta: dict,
                  test_forward_returns: np.ndarray | None = None,
                  sample_dates_te_iso: np.ndarray | None = None,
                  rebuild: bool = False) -> Path:
    d = feature_dir(cfg_hash, fold_id)
    if cache_hit(cfg_hash, fold_id) and not rebuild:
        raise FileExistsError(f"feature cache already populated: {d}")
    np.save(d / "X_tr.npy", X_tr); np.save(d / "Y_tr.npy", Y_tr)
    np.save(d / "X_va.npy", X_va); np.save(d / "Y_va.npy", Y_va)
    np.save(d / "X_te.npy", X_te); np.save(d / "Y_te.npy", Y_te)
    np.save(d / "perm.npy", perm)
    if test_forward_returns is not None:
        np.save(d / "test_forward_returns.npy", test_forward_returns)
    if sample_dates_te_iso is not None:
        np.save(d / "sample_dates_te.npy", sample_dates_te_iso)
    np.savez(d / "meta.npz", **{k: np.asarray(v) for k, v in meta.items()})
    return d


def load_features(cfg_hash: str, fold_id: int) -> dict:
    d = feature_dir(cfg_hash, fold_id)
    if not cache_hit(cfg_hash, fold_id):
        raise FileNotFoundError(f"feature cache miss at {d}")
    meta = dict(np.load(d / "meta.npz", allow_pickle=False))
    out = {
        "X_tr": np.load(d / "X_tr.npy"), "Y_tr": np.load(d / "Y_tr.npy"),
        "X_va": np.load(d / "X_va.npy"), "Y_va": np.load(d / "Y_va.npy"),
        "X_te": np.load(d / "X_te.npy"), "Y_te": np.load(d / "Y_te.npy"),
        "perm": np.load(d / "perm.npy"),
        "meta": meta,
        "dir":  d,
    }
    if (d / "test_forward_returns.npy").exists():
        out["test_forward_returns"] = np.load(d / "test_forward_returns.npy")
    if (d / "sample_dates_te.npy").exists():
        out["sample_dates_te"] = np.load(d / "sample_dates_te.npy", allow_pickle=True)
    return out
