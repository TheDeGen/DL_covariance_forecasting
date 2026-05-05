"""Block-aware covariance forecast diagnostics (Sec 3.6.4 extension).

Decomposes covariance forecast error into diagonal-variance, within-block, and
between-block components on unique upper-triangular entries (``i < j``). Block-
averaged normalisation prevents large blocks from dominating: per sample we
average squared error within each block (or block pair), then average across
blocks (or pairs); the per-sample component is then averaged across the test
batch. Singleton blocks contribute no within-block pairs and are excluded from
``L_W`` (counted separately as ``n_within_blocks_used``).

Used in fair-comparison form with economic asset-class labels and, for quasi-
diagonalised runs, in explanatory form with HRP cluster labels derived from the
fold-training dendrogram (see :func:`thesis.features.cluster.fit_training_hrp_labels`).
"""
from __future__ import annotations

import itertools
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from thesis.data.universe import GROUPS


@dataclass(frozen=True)
class BlockMetricResult:
    L_D: float
    L_W: float
    L_B: float
    L_block: float
    n_diagonal: int
    n_within_blocks_used: int
    n_between_pairs_used: int

    @property
    def L_D_rmse(self) -> float:
        """Human-readable RMSE companion of the diagonal MSE (sqrt of L_D)."""
        return float(np.sqrt(self.L_D))

    @property
    def L_W_rmse(self) -> float:
        """Human-readable RMSE companion of the within-block MSE."""
        return float(np.sqrt(self.L_W))

    @property
    def L_B_rmse(self) -> float:
        """Human-readable RMSE companion of the between-block MSE."""
        return float(np.sqrt(self.L_B))

    @property
    def L_block_rmse(self) -> float:
        """Human-readable RMSE companion of the aggregate block loss."""
        return float(np.sqrt(self.L_block))

    def as_flat_dict(self, suffix: str) -> dict[str, float]:
        """Map to flat registry keys with the given block-source suffix
        (``econ``, ``hrp``, ``econ_logcov``, ``hrp_logcov``).

        Surfaces both MSE (``test_block_*_mse_{suffix}``) and the RMSE companion
        (``test_block_*_rmse_{suffix}``) so thesis tables can quote whichever is
        more readable. RMSE is the square root of the corresponding MSE.
        """
        return {
            f"test_block_diag_mse_{suffix}":            float(self.L_D),
            f"test_block_within_mse_{suffix}":          float(self.L_W),
            f"test_block_between_mse_{suffix}":         float(self.L_B),
            f"test_block_loss_{suffix}":                float(self.L_block),
            f"test_block_diag_rmse_{suffix}":           self.L_D_rmse,
            f"test_block_within_rmse_{suffix}":         self.L_W_rmse,
            f"test_block_between_rmse_{suffix}":        self.L_B_rmse,
            f"test_block_loss_rmse_{suffix}":           self.L_block_rmse,
            f"test_block_within_blocks_used_{suffix}":  int(self.n_within_blocks_used),
            f"test_block_between_pairs_used_{suffix}":  int(self.n_between_pairs_used),
        }

    def as_nested_dict(self) -> dict[str, float | int]:
        """Map to a nested-friendly dict (used for diagnostics JSON)."""
        return {k.removeprefix("test_block_"): v for k, v in {
            "test_block_diag_mse":           self.L_D,
            "test_block_within_mse":         self.L_W,
            "test_block_between_mse":        self.L_B,
            "test_block_loss":               self.L_block,
            "test_block_diag_rmse":          self.L_D_rmse,
            "test_block_within_rmse":        self.L_W_rmse,
            "test_block_between_rmse":       self.L_B_rmse,
            "test_block_loss_rmse":          self.L_block_rmse,
            "test_block_within_blocks_used": self.n_within_blocks_used,
            "test_block_between_pairs_used": self.n_between_pairs_used,
        }.items()}


def block_metrics(
    S_pred: np.ndarray,
    S_true: np.ndarray,
    labels: Sequence[str | int],
) -> BlockMetricResult:
    """Compute (L_D, L_W, L_B, L_block) for a batch of covariance forecasts.

    Parameters
    ----------
    S_pred, S_true : np.ndarray
        Shape ``(B, N, N)``. Symmetric covariance matrices in the same ordering as ``labels``.
    labels : Sequence[str | int]
        Length ``N``. Block label per asset, in the same order as the rows/columns of
        ``S_pred`` and ``S_true``. Singleton blocks are skipped for ``L_W``.

    Raises
    ------
    ValueError
        On shape mismatch, non-square matrices, label-length mismatch, non-finite input,
        or when no valid within-block group / between-block pair exists.
    """
    S_pred = np.asarray(S_pred)
    S_true = np.asarray(S_true)
    if S_pred.shape != S_true.shape:
        raise ValueError(f"shape mismatch: S_pred {S_pred.shape} vs S_true {S_true.shape}")
    if S_pred.ndim != 3:
        raise ValueError(f"expected (B, N, N), got {S_pred.shape}")
    B, N, M = S_pred.shape
    if N != M:
        raise ValueError(f"matrices must be square; got ({N}, {M})")
    if len(labels) != N:
        raise ValueError(f"labels length {len(labels)} != N={N}")
    if not np.all(np.isfinite(S_pred)):
        raise ValueError("non-finite values in S_pred")
    if not np.all(np.isfinite(S_true)):
        raise ValueError("non-finite values in S_true")

    diff_sq = (S_pred - S_true) ** 2  # (B, N, N)

    # ---- L_D: diagonal MSE, per-sample then averaged --------------------------------
    diag_sq = np.diagonal(diff_sq, axis1=-2, axis2=-1)  # (B, N)
    L_D = float(diag_sq.mean())

    labels_arr = np.asarray(list(labels))
    unique_labels = np.unique(labels_arr)

    # ---- L_W: per block, mean over unique within-block pairs (i<j), then mean over blocks
    per_sample_W = np.zeros(B, dtype=np.float64)
    n_within_blocks_used = 0
    for k in unique_labels:
        idx_k = np.where(labels_arr == k)[0]
        if idx_k.size < 2:
            continue
        i_idx, j_idx = np.triu_indices(idx_k.size, k=1)
        rows = idx_k[i_idx]
        cols = idx_k[j_idx]
        block_err = diff_sq[:, rows, cols].mean(axis=1)  # (B,)
        per_sample_W += block_err
        n_within_blocks_used += 1
    if n_within_blocks_used == 0:
        raise ValueError(
            "no valid within-block group: all labels are singletons; L_W is undefined"
        )
    per_sample_W /= n_within_blocks_used
    L_W = float(per_sample_W.mean())

    # ---- L_B: per block-pair, mean over unique cross pairs, then mean over pairs ----
    per_sample_B = np.zeros(B, dtype=np.float64)
    n_between_pairs_used = 0
    for ka, kb in itertools.combinations(unique_labels, 2):
        idx_a = np.where(labels_arr == ka)[0]
        idx_b = np.where(labels_arr == kb)[0]
        if idx_a.size == 0 or idx_b.size == 0:
            continue
        rows, cols = np.meshgrid(idx_a, idx_b, indexing="ij")
        rows = rows.ravel()
        cols = cols.ravel()
        lo = np.minimum(rows, cols)
        hi = np.maximum(rows, cols)
        pair_err = diff_sq[:, lo, hi].mean(axis=1)  # (B,)
        per_sample_B += pair_err
        n_between_pairs_used += 1
    if n_between_pairs_used == 0:
        raise ValueError(
            "no valid between-block pair: cannot compute L_B"
        )
    per_sample_B /= n_between_pairs_used
    L_B = float(per_sample_B.mean())

    L_block = (L_D + L_W + L_B) / 3.0
    return BlockMetricResult(
        L_D=L_D, L_W=L_W, L_B=L_B, L_block=L_block,
        n_diagonal=N,
        n_within_blocks_used=n_within_blocks_used,
        n_between_pairs_used=n_between_pairs_used,
    )


def economic_block_labels(returns_columns: Sequence[str]) -> list[str]:
    """Return economic-block label per column of ``returns``, in the column order.

    Looks up :data:`thesis.data.universe.GROUPS`. Raises :class:`KeyError` listing every
    column with no group entry rather than silently substituting a placeholder, so a
    sweep config that drops a ticker fails loudly instead of producing a malformed
    fair-comparison metric.
    """
    missing = [c for c in returns_columns if c not in GROUPS]
    if missing:
        raise KeyError(
            f"economic group label missing for tickers: {missing}; update "
            f"thesis.data.universe.GROUPS"
        )
    return [GROUPS[c] for c in returns_columns]
