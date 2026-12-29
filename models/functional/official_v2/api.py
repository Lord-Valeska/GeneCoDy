"""Public standalone functional v2 entry points."""

from pathlib import Path

import torch

from ._checks import need, param_hash, sha
from .inputs import FunctionalInputs
from .model import build_model


def load_functional(repo, device="cpu"):
    """Bind the original graph without opening expression or contact arrays."""
    inputs = FunctionalInputs(repo)
    return inputs, build_model(inputs, device)


def load_checkpoint(model, path, *, sha256, fold):
    """Restore an explicitly identified local step-2000 checkpoint into a fresh X3."""
    need(
        fold in ("early0", "middle0", "middle1") and sha(path) == sha256,
        "fold or checkpoint digest",
    )
    state = torch.load(Path(path), weights_only=True, map_location="cpu")
    need(
        state["step"] == 2000 and state["arm"] == ("X3" if fold == "early0" else "A1"),
        "X3 endpoint",
    )
    need(
        state["config"]["manifest"]
        == f"data/training/official_v1/m3_fcell_{fold}.json",
        "checkpoint fold",
    )
    model.load_state_dict(state["parameters"], strict=True)
    need(
        all(torch.isfinite(p).all() for p in model.parameters()), "nonfinite checkpoint"
    )
    digest = param_hash(model.named_parameters())
    model.endpoint = (fold, digest)
    return digest
