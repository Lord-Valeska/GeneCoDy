"""Functional field only. One state [X, Y] with eight signed latent attributes per gene."""

import math

import torch
from torch import nn

from ..official_v1.api import BoundFunctionalField
from ._checks import need, param_hash

INITIAL_SHA256 = "182f57c150c84b388b1a8ec9eda43e2d37db204feb64bc2d8efc22e133dceaee"
K = 1e6 / 27565


def cat(*t):
    return torch.cat(t, -1)


def small(layer):
    nn.init.xavier_uniform_(layer.weight, gain=0.1)
    nn.init.zeros_(layer.bias)
    return layer


def net(i, j, k):
    return nn.Sequential(nn.Linear(i, j), nn.Tanh(), nn.Linear(j, k), nn.Tanh())


class Latent(nn.Module):
    def __init__(self):
        super().__init__()
        self.enc = nn.ModuleList(
            [nn.Linear(38, 32), nn.Linear(64, 32), small(nn.Linear(32, 4))]
        )
        self.yx = net(34, 16, 2)
        self.msg = small(nn.Linear(64, 16))
        self.fy = net(50, 16, 4)
        small(self.fy[0])
        small(self.fy[2])
        self.lam = nn.Parameter(torch.zeros(4))
        nn.init.zeros_(self.yx[2].weight)
        nn.init.zeros_(self.yx[2].bias)
        self.edge_y = nn.Linear(8, 64, bias=False)
        nn.init.zeros_(self.edge_y.weight)


class FunctionalDynamics(nn.Module):
    """X3 autonomous field. Use build_model for the verified initialization."""

    def __init__(self, f):
        super().__init__()
        self.f = f
        self.n = f.meta.shape[0]
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(61200)
            self.extra = Latent().to(f.meta)
        self.width = 8
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(61201)
            self.extra.trunk = small(nn.Linear(50, 26)).to(f.meta)
            self.extra.yx = nn.Linear(26, 2).to(f.meta)
            nn.init.zeros_(self.extra.yx.weight)
            nn.init.zeros_(self.extra.yx.bias)
            self.extra.fy = small(nn.Linear(26, 4)).to(f.meta)
        # Exact parent construction, including RNG order and module names.
        need(
            param_hash(self.named_parameters())
            == "7b21fd2c58a2283fccef53bf3fbd3c6a32bb279416d12b038ca62875d9c16805",
            "P3 parent digest",
        )
        with torch.random.fork_rng(devices=[]), torch.no_grad():
            torch.random.default_generator.manual_seed(61204)
            e = self.extra
            # Retain every old coefficient at the same semantic input/output.
            enc = small(nn.Linear(32, 8)).to(f.meta)
            enc.weight[:4].copy_(e.enc[2].weight)
            enc.bias[:4].copy_(e.enc[2].bias)
            e.enc[2] = enc
            e.lam = nn.Parameter(f.meta.new_zeros(8))
            e.edge_y = nn.Linear(16, 64, bias=False).to(f.meta)
            e.edge_y.weight.zero_()
            trunk = small(nn.Linear(54, 26)).to(f.meta)
            trunk.weight[:, :5].copy_(e.trunk.weight[:, :5])
            trunk.weight[:, 9:].copy_(e.trunk.weight[:, 5:])
            trunk.bias.copy_(e.trunk.bias)
            e.trunk = trunk
            fy = small(nn.Linear(26, 8)).to(f.meta)
            fy.weight[:4].copy_(e.fy.weight)
            fy.bias[:4].copy_(e.fy.bias)
            e.fy = fy
            e.velocity = nn.Linear(26, 1, bias=False).to(f.meta)
            e.velocity.weight.zero_()
        need(
            param_hash(self.named_parameters())
            == "cfe10e6655473eb04337562d354b2bd83059539b0beaadd0a9ff55e0ce0349bd",
            "R3 parent digest",
        )
        self.register_buffer(
            "alpha0", f.meta.new_tensor([1, 1, 4, 4, 4, 4, 16, 16]), persistent=False
        )
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(61205)
            e = self.extra
            e.speed = nn.Linear(26, 8, bias=False).to(f.meta)
            nn.init.zeros_(e.speed.weight)
            need(
                param_hash(self.named_parameters())
                == "0a905350f490f3c13d45c25c6d736fff29e48d6cd492951495be06ae5179fa96",
                "S3 parent digest",
            )
            w = 256
            # One common bank. New readout columns are zero only at initialization.
            first = small(nn.Linear(54, 256))
            with torch.no_grad():
                first.weight[:26].copy_(e.trunk.weight.cpu())
                first.bias[:26].copy_(e.trunk.bias.cpu())
                layers = [nn.Linear(54, w)]
                layers[0].weight.copy_(first.weight[:w])
                layers[0].bias.copy_(first.bias[:w])
                deep = nn.Linear(w, w)
                nn.init.eye_(deep.weight)
                nn.init.zeros_(deep.bias)
                layers.extend([nn.Tanh(), deep])
                e.trunk = nn.Sequential(*layers).to(f.meta)
                for key in ("fy", "yx", "velocity", "speed"):
                    old = getattr(e, key)
                    new = nn.Linear(w, old.out_features, bias=old.bias is not None).to(
                        f.meta
                    )
                    new.weight.zero_()
                    new.weight[:, :26].copy_(old.weight)
                    if old.bias is not None:
                        new.bias.copy_(old.bias)
                    setattr(e, key, new)
        need(
            param_hash(self.named_parameters())
            == "2b348bd9195ab0037e6128e4ca631610446130508a1c0ec86a4c83764c5a40d2",
            "T3 parent digest",
        )
        with torch.random.fork_rng(devices=[]), torch.no_grad():
            torch.random.default_generator.manual_seed(61207)
            p, q, w = e.enc
            a, b, c = [
                layer.to(f.meta)
                for layer in (
                    nn.Linear(38, 128),
                    nn.Linear(256, 128),
                    nn.Linear(128, 8),
                )
            ]
            a.weight[:32].copy_(p.weight)
            a.bias[:32].copy_(p.bias)
            b.weight[:32].zero_()
            b.weight[:32, :32].copy_(q.weight[:, :32])
            b.weight[:32, 128:160].copy_(q.weight[:, 32:])
            b.bias[:32].copy_(q.bias)
            c.weight.zero_()
            c.weight[:, :32].copy_(w.weight)
            c.bias.copy_(w.bias)
            e.enc = nn.ModuleList([a, b, c])
        need(
            param_hash(self.named_parameters())
            == "a3655a71e931ef287d47fca3198e5217598f8cd97154ad69098b47f71738015d",
            "U3 parent digest",
        )
        with torch.random.fork_rng(devices=[]), torch.no_grad():
            torch.random.default_generator.manual_seed(61210)
            p, q, w = e.enc
            a, b, c = [
                layer.to(f.meta)
                for layer in (
                    nn.Linear(38, 256),
                    nn.Linear(512, 256),
                    nn.Linear(256, 8),
                )
            ]
            a.weight[:128].copy_(p.weight)
            a.bias[:128].copy_(p.bias)
            b.weight[:128].zero_()
            b.weight[:128, :128].copy_(q.weight[:, :128])
            b.weight[:128, 256:384].copy_(q.weight[:, 128:])
            b.bias[:128].copy_(q.bias)
            c.weight.zero_()
            c.weight[:, :128].copy_(w.weight)
            c.bias.copy_(w.bias)
            e.enc = nn.ModuleList([a, b, c])
        with torch.random.fork_rng(devices=[]), torch.no_grad():
            torch.random.default_generator.manual_seed(61211)
            p, _, q = e.trunk
            a = small(nn.Linear(54, 512)).to(f.meta)
            a.weight[:256].copy_(p.weight)
            a.bias[:256].copy_(p.bias)
            b = nn.Linear(512, 512)
            nn.init.eye_(b.weight)
            nn.init.zeros_(b.bias)
            b = b.to(f.meta)
            b.weight[:256, :256].copy_(q.weight)
            b.bias[:256].copy_(q.bias)
            e.trunk = nn.Sequential(a, nn.Tanh(), b)
            for key in ("fy", "yx", "velocity", "speed"):
                old = getattr(e, key)
                new = nn.Linear(512, old.out_features, bias=old.bias is not None).to(
                    f.meta
                )
                new.weight.zero_()
                new.weight[:, :256].copy_(old.weight)
                if old.bias is not None:
                    new.bias.copy_(old.bias)
                setattr(e, key, new)
        self.register_buffer(
            "degree",
            torch.bincount(f.dst, minlength=self.n).to(f.meta).clamp_min(1)[:, None],
            persistent=False,
        )

    def aggregate(self, x, v):
        s, d = self.f.src, self.f.dst
        psi = x.square() / (x.square() + K * K)
        return torch.zeros_like(v).index_add(0, d, (psi[:, None] * v)[s]) / self.degree

    def encode(self, xs, times):
        x, b, c = xs
        a = times[1] - times[0]
        d = times[2] - times[1]
        h = a + d
        need(a > 0 and d > 0, "history")

        def one(b, c):
            r, u, v = [w / (w + K) for w in (x, b, c)]
            l, m, n = [torch.log1p(w / K) for w in (x, b, c)]
            t = (u - r) * (0.1 / a)
            acc = (v - u) * (0.1 / d) - t
            log = (m - l) * (0.1 / a)
            phi = torch.stack(
                [
                    r,
                    l,
                    t,
                    (v - r) * (0.1 / h),
                    acc,
                    log,
                    (n - l) * (0.1 / h),
                    x.new_full(x.shape, math.log(a / 0.1)),
                    x.new_full(x.shape, math.log(d / 0.1)),
                ],
                1,
            )
            p, q, w = self.extra.enc
            z = p(cat(phi, self.f.meta)).tanh()
            return w(q(cat(z, self.aggregate(x, z))).tanh()).tanh()

        return one(b, c)

    def initial(self, xs, times):
        need(
            len(xs) == len(times) == 3 and all(math.isfinite(t) for t in times),
            "three finite history times",
        )
        for x in xs:
            self.f.validate_initial(x)
        return cat(xs[2], self.encode(xs, times).reshape(-1))

    def messages(self, x, y):
        # One directed edge embedding, signed head and shared sigmoid gate.
        f = self.f
        op = f.field
        s, d = f.src, f.dst
        r = x / (x + K)
        psi = x.square() / (x.square() + K * K)
        h = cat(r[:, None], f.meta)
        h0 = op.edge[0](cat(h[s], h[d], f.e))
        edge_y = y
        z = (h0 + self.extra.edge_y(cat(edge_y[s], edge_y[d]))).tanh()
        a = op.gate(z).squeeze(-1).sigmoid()
        signed = op.signed(z).squeeze(-1)
        q = psi[s] * a
        P = K * signed.relu() * q
        D = (-signed).relu() * q
        msg = self.extra.msg(z).tanh() * q[:, None]
        agg = msg.new_zeros((self.n, 16)).index_add(0, d, msg) / self.degree
        return P, D, agg, a, signed

    def native(self, x, y):
        f = self.f
        dst = f.dst
        P, D, agg, a, b = self.messages(x, y)
        rates = nn.functional.softplus(f.field.intrinsic(f.meta))
        beta = K * rates[:, 0]
        gamma = rates[:, 1]
        u = 1 - x.sum() / 1e6
        msg = u * P - x[dst] * D
        loop = f.src == dst

        def add(mask):
            return torch.zeros_like(x).index_add(0, dst[mask], msg[mask])

        I = u * beta - x * gamma
        L, R = add(loop), add(~loop)
        if hasattr(self, "_capture"):
            self._capture.update(
                I=I, L=L, R=R, u=u, P=P, D=D, b=b, a=a, msg=msg, beta=beta, gamma=gamma
            )
        return {
            "F": I + L + R,
            "P": P,
            "D": D,
            "agg": agg,
            "u": u,
            "beta": beta,
            "gamma": gamma,
        }

    def split(self, state):
        """Return expression and per-node latent attributes, preserving leading axes."""
        need(state.shape[-1] == self.n * 9, "packed functional state")
        return state[..., : self.n], state[..., self.n :].unflatten(-1, (self.n, 8))

    def forward(self, state):
        """Return the packed derivative d[X,Y]/ds for a single graph."""
        need(state.ndim == 1 and state.numel() == 9 * self.n, "flat functional state")
        e = self.extra
        x = state[: self.n]
        y = state[self.n :].view(self.n, self.width)
        f = self.native(x, y)
        A = f["beta"] + torch.zeros_like(x).index_add(0, self.f.dst, f["P"])
        B = f["gamma"] + torch.zeros_like(x).index_add(0, self.f.dst, f["D"])
        r = (x / (x + K))[:, None]
        v = cat(r, y, self.f.meta)
        M = f["agg"]
        h = e.trunk(cat(v, M)).tanh()
        ref = e.trunk(
            cat(r, torch.zeros_like(y), self.f.meta, torch.zeros_like(M))
        ).tanh()
        eta = e.yx(h).tanh() - e.yx(ref).tanh()
        drive = e.fy(h).tanh()

        def change(A, B, d):
            return f["u"] * A * d[:, 0].expm1() - x * B * d[:, 1].expm1()

        delta = change(A, B, eta)
        F = f["F"] + delta
        g = e.velocity(h - ref).squeeze(-1)
        residual = f["u"] * x * g
        F = F + residual

        if hasattr(self, "_capture"):
            self._capture.update(eta=eta, delta=delta, velocity=residual)
        alpha = self.alpha0.expand_as(y) * torch.exp2(e.speed(h).tanh())
        Y = alpha * (drive - nn.functional.softplus(e.lam) * y)
        if hasattr(self, "_capture"):
            self._capture.update(alpha=alpha)
        return cat(F, Y.reshape(-1))


def build_model(inputs, device="cpu"):
    """Construct fresh X3 parameters without touching the caller's random stream."""
    need(torch.get_default_dtype() == torch.float32, "X3 requires FP32 initialization")
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(31200)
        op = BoundFunctionalField(inputs, attention=True).to(
            dtype=torch.float32, device=device
        )
        model = FunctionalDynamics(op)
    need(
        param_hash(model.named_parameters()) == INITIAL_SHA256,
        "X3 initial parameter digest",
    )
    need(
        sum(p.numel() for p in model.parameters() if p.requires_grad) == 451566,
        "parameter count",
    )
    return model
