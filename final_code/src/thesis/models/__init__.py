"""Model registry. ``build_model(cfg, N, T)`` dispatches on ``cfg.model.arch``."""
from __future__ import annotations

from thesis.config import ModelCfg
from thesis.models.cnn_lstm_attn import CNNLSTMAttn
from thesis.models.cnn_only import CNNOnly


def build_model(cfg: ModelCfg, N: int, T: int):
    if cfg.arch == "cnn_lstm_attn":
        return CNNLSTMAttn(
            N=N, T=T,
            cnn_kernel=cfg.cnn_kernel,
            cnn_filters=cfg.cnn_filters,
            proj_dim=cfg.proj_dim,
            lstm_hidden=cfg.lstm_hidden,
            lstm_layers=cfg.lstm_layers,
            lstm_bidirectional=cfg.lstm_bidirectional,
            attn_heads=cfg.attn_heads,
            variational_drop=cfg.variational_drop,
        )
    if cfg.arch == "cnn_only":
        return CNNOnly(
            N=N, T=T,
            cnn_kernel=cfg.cnn_kernel,
            cnn_filters=cfg.cnn_filters,
            proj_dim=cfg.proj_dim,
        )
    raise ValueError(f"unknown arch: {cfg.arch}")
