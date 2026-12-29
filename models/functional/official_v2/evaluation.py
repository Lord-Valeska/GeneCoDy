"""Frozen endpoint evaluation. Training endpoints and held targets have different support."""

import math
from collections import defaultdict
from statistics import fmean

import torch

from ._checks import need, param_hash
from .sampling import BANDS, evaluation_paths, targets
from .solver import forecast
from .training import path_terms


class Panel:
    def __init__(self):
        self.histories = defaultdict(list)
        self.sse = self.persistence = 0.0
        self.count = 0

    def add(self, h, pred, y, anchor):
        e, p, m, t = path_terms(pred, y, anchor).tolist()
        need(
            p > 0 and all(math.isfinite(q) for q in (e, p, m, t)),
            "undefined persistence score",
        )
        self.histories[h].append(
            (100 * (1 - e / p), 100 * (1 - m / t) if t > 0 else None)
        )
        self.count += y.numel()
        self.sse += e
        self.persistence += p

    def result(self):
        def mean(i):
            values = [
                [v[i] for v in rows if v[i] is not None]
                for rows in self.histories.values()
            ]
            return fmean(fmean(xs) for xs in values if xs) if any(values) else None

        return {
            "histories": len(self.histories),
            "paths": sum(map(len, self.histories.values())),
            "MSESS_pct": mean(0),
            "centered_pct": mean(1),
            "RMSE_CPM": math.sqrt(self.sse / self.count),
            "persistence_RMSE_CPM": math.sqrt(self.persistence / self.count),
        }


@torch.no_grad()
def evaluate(model, inputs, fold):
    """Score a frozen A1 or X3 endpoint after training exits. No observation feedback."""
    need(
        not model.training and not any(p.requires_grad for p in model.parameters()),
        "freeze the endpoint first",
    )
    need(
        getattr(model, "endpoint", None)
        == (fold.fold, param_hash(model.named_parameters())),
        "missing, altered or mismatched endpoint",
    )
    need(
        torch.are_deterministic_algorithms_enabled()
        and not torch.is_deterministic_algorithms_warn_only_enabled(),
        "enable deterministic algorithms",
    )
    device = model.f.meta.device
    if device.type == "cuda":
        need(
            not torch.backends.cuda.matmul.allow_tf32
            and not torch.backends.cudnn.allow_tf32,
            "disable TF32",
        )
    train = fold.read(inputs, device, phase="train")
    held = fold.read(inputs, device, phase="frozen_eval")
    panels = defaultdict(Panel)
    for h, draws in evaluation_paths(fold.rows, fold.legal):
        c = h[-1]
        requests = [
            (k, targets((*h, end), fold.legal), train)
            for k, ends in draws.items()
            for end in ends
        ]
        if c < fold.held[0]:
            requests.append(("held", fold.held, held))
            for k, (lo, hi) in BANDS.items():
                ix = [i for i in fold.held if lo <= i - c <= hi]
                if ix:
                    requests.append(("held" + k, ix, held))
                if len(ix) == 9:
                    requests.append(("held" + k + "/all9", ix, held))
        if not requests:
            continue
        end = max(ix[-1] for _, ix, _ in requests)
        z = forecast(model, [train[i] for i in h], fold.t, h, end)
        for name, ix, obs in requests:
            panels[name].add(
                h,
                z[[j - c for j in ix], : model.n],
                torch.stack([obs[j] for j in ix]),
                train[c],
            )
    out = {k: v.result() for k, v in panels.items()}
    out["train_equal_bands_pct"] = fmean(out[k]["MSESS_pct"] for k in BANDS)
    return out
