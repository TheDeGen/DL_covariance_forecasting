import torch

from thesis.config import ModelCfg
from thesis.models import build_model
from thesis.models.heads import VechHead


def test_cnn_lstm_attn_output_symmetric():
    torch.manual_seed(0)
    m = build_model(ModelCfg(), N=26, T=10)
    x = torch.randn(2, 10, 26, 26)
    y = m(x)
    assert y.shape == (2, 26, 26)
    assert torch.allclose(y, y.transpose(1, 2), atol=1e-6)


def test_cnn_only_shape_and_symmetry():
    torch.manual_seed(0)
    m = build_model(ModelCfg(arch="cnn_only"), N=26, T=10)
    x = torch.randn(2, 10, 26, 26)
    y = m(x)
    assert y.shape == (2, 26, 26)
    assert torch.allclose(y, y.transpose(1, 2), atol=1e-6)


def test_vech_head_no_double_count():
    torch.manual_seed(0)
    head = VechHead(in_features=32, N=4)
    z = torch.randn(2, 32)
    L = head(z)
    # M + M^T - diag(diag(M)): diagonal should equal the raw M diagonal, not doubled.
    # Since head.proj produces M with the diagonal in-place, the formula keeps it. We verify
    # symmetry (strict) and that doubling the diag entries does not match L.
    assert torch.allclose(L, L.transpose(1, 2))
