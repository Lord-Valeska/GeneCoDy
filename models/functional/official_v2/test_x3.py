"""CPU regression checks. The graph fixture never opens external RNA or contact data."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import torch

from . import build_model, forecast, integrate, load_checkpoint
from ._checks import param_hash, sha
from .data import Fold
from .evaluation import Panel, evaluate
from .model import INITIAL_SHA256
from .sampling import evaluation_paths
from .solver import advance
from .training import audit, batch, groups, parity

ROOT = Path(__file__).resolve().parents[3]
DIGESTS = {
    "early0": (
        "71228d62141ca23d60b6c1f80c83292e03dda5ebd0fba70c56080880da144213",
        "ffd11abfdbaff13a436501548fe14538557df334177e37415328e471e872f2a3",
    ),
    "middle0": (
        "cb42f110f746be6c9203c37aa429ea431bdb606b463d9542bcb5ff7dd92d4aab",
        "6a4e395e2941ca72d25c0fff6d7d008862e81aa2370ff749db6ccbae58bff46a",
    ),
    "middle1": (
        "2d2263ca233b18a30ebee7e5ba0700677e22400168146bb1a1bb225c35705e85",
        "b20be23b1172a6589cb505a606fe182da9e8b9d0efae159d9db05396c8824f1c",
    ),
}


def digest(x):
    return hashlib.sha256(
        json.dumps(x, separators=(",", ":"), sort_keys=True).encode()
    ).hexdigest()


class X3Tests(unittest.TestCase):
    def setUp(self):
        n = 8
        gen = torch.Generator().manual_seed(927)

        def rand(*shape):
            return torch.rand(*shape, generator=gen)

        src = torch.arange(2 * n) % n
        inputs = SimpleNamespace(
            meta=rand(n, 29),
            src=src,
            dst=(src + torch.arange(2 * n) // n) % n,
            e=rand(2 * n, 8),
        )
        self.model = build_model(inputs)
        self.X = {i: 10 + rand(n) * 120 for i in range(190)}
        self.t = [i * 0.005 + (0.045 if i >= 126 else 0) for i in range(190)]

    def test_folds(self):
        for f, pair in DIGESTS.items():
            d = Fold(ROOT, f)
            self.assertEqual(
                (digest(d.batches), digest(list(evaluation_paths(d.rows, d.legal)))),
                pair,
            )
            self.assertEqual(len(d.batches), 2000)
            self.assertTrue(d.ids(d.train).isdisjoint(d.ids(d.held)))

    def test_state_and_gap(self):
        m = self.model
        self.assertEqual(param_hash(m.named_parameters()), INITIAL_SHA256)
        h = [119, 121, 123]
        xs = [self.X[j] for j in h]
        z = forecast(m, xs, self.t, h, 128)
        x, y = m.split(z)
        self.assertEqual(tuple(y.shape), (6, 8, 8))
        self.assertTrue(torch.equal(x[0], xs[-1]))
        self.assertTrue(torch.equal(m(z[0])[:8], m.f.components(xs[-1])["F"]))
        self.assertTrue(torch.equal(z[:3], forecast(m, xs, self.t, h, 125)))
        with self.assertRaises(RuntimeError):
            integrate(m, xs, self.t, [121, 119, 123], 128)
        with self.assertRaises(RuntimeError):
            m.initial([*xs[:2], -xs[2]], [0, 0.1, 0.2])

    def test_gradients(self):
        m = self.model
        h = [20, 22, 31]
        d = SimpleNamespace(
            t=self.t, legal=tuple(range(27)), batches=[[[0, 5, 7, 18], [2, 6, 9, 20]]]
        )
        with tempfile.TemporaryDirectory() as tmp:
            parity(m, [self.X[i] for i in h], self.t[20:35], [self.X[34]], Path(tmp))
            result = batch(m, d, self.X, 1)
            audit(m, d, self.X, 1, result, groups(m)[1], Path(tmp), 0)
            self.assertTrue(all(torch.isfinite(g).all() for g in result[2]))

    def test_domain_refinement(self):
        class Decay(torch.nn.Module):
            n = 1

            def forward(self, x):
                if x[0] < 0:
                    raise AssertionError("negative RK4 input")
                return -x * 300

        log = []
        u = torch.tensor([2.0, 1.0], dtype=torch.float64)
        z, fail = advance(Decay(), u, 0.005, 1, 1, False, log, {})
        self.assertIsNone(fail)
        self.assertEqual(log[0][4], "negative_X")
        self.assertTrue((z > 0).all())

    def test_scores(self):
        p = Panel()
        y = torch.tensor([[1.0], [3.0]])
        x = torch.zeros(1)
        p.add((0,), y, y, x)
        p.add((0,), y, y, x)
        p.add((1,), torch.zeros_like(y), y, x)
        self.assertEqual(p.result()["MSESS_pct"], 50.0)
        self.assertEqual(p.result()["centered_pct"], 50.0)

    def test_untrained_endpoint_cannot_read_held(self):
        m = self.model.eval().requires_grad_(False)
        with self.assertRaisesRegex(RuntimeError, "endpoint"):
            evaluate(m, None, SimpleNamespace(fold="early0"))

    def test_endpoint(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "state.pt"
            torch.save(
                {
                    "arm": "A1",
                    "step": 2000,
                    "parameters": self.model.state_dict(),
                    "config": {
                        "manifest": "data/training/official_v1/m3_fcell_middle0.json"
                    },
                },
                p,
            )
            self.assertEqual(
                load_checkpoint(self.model, p, fold="middle0", sha256=sha(p)),
                INITIAL_SHA256,
            )
            with self.assertRaises(RuntimeError):
                load_checkpoint(self.model, p, fold="middle1", sha256=sha(p))
            with self.assertRaises(RuntimeError):
                load_checkpoint(self.model, p, fold="middle0", sha256="wrong")
