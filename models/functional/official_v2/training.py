"""Supervised X3 fitting. No held-out expression is loaded by fit()."""

import math
import time
from pathlib import Path

import torch

from . import _checks as b
from ._checks import need
from ._preflight import diff, probe
from .model import build_model
from .sampling import overlap, targets
from .solver import discrepancy, integrate

AUDITS = (0, 1, 10, 50, 100, 250, 500, 750, 1000, 1200, 1400, 1500, 1600, 1750, 2000)


def rate(i):
    return 1e-5 + (0.001 - 1e-5) * 0.5 * (
        1 + math.cos(math.pi * max(0, i - 1200) / 800)
    )


def groups(model):
    named = list(model.named_parameters())
    prefixes = {
        "F": ("f.",),
        "EF": ("extra.enc.",),
        "FY": ("extra.lam", "extra.fy.", "extra.msg."),
        "YX": ("extra.yx.",),
        "edgeY": ("extra.edge_y.",),
    }
    prefixes["speed"] = ("extra.speed.",)
    prefixes["velocity"] = ("extra.velocity.",)
    prefixes["trunk"] = ("extra.trunk.",)
    ix = {
        k: [i for i, (name, _) in enumerate(named) if name.startswith(v)]
        for k, v in prefixes.items()
    }
    need(
        all(ix.values())
        and sorted(i for v in ix.values() for i in v) == list(range(len(named))),
        "parameter partition",
    )
    ix["all"] = list(range(len(named)))
    return named, ix


def vectors(g, ix):
    return {
        k: torch.cat([g[i].detach().double().flatten() for i in idx])
        for k, idx in ix.items()
    }


def compare(a, c, ix):
    u, v = vectors(a, ix), vectors(c, ix)
    result = {}
    for k in ix:
        err = float((u[k] - v[k]).norm())
        ref = float(v[k].norm())
        need(math.isfinite(err + ref), "gradient comparison")
        result[k] = {"error": err, "reference": ref, "relative": err / max(1e-8, ref)}
    return result


def parity(model, xs, t, y, out):
    named, ix = groups(model)
    params = [v for _, v in named]
    with torch.no_grad():
        f = model.f.components(xs[2])["F"]
        z = model.initial(xs, [t[0], t[2], t[11]])
        b.emit(
            out,
            "stages",
            {"stage": "initial_expression", "error": diff(z[: model.n], xs[2])},
        )
        need(torch.equal(z[: model.n], xs[2]), "initial expression")
        actual = model(z)[: model.n]
        b.emit(out, "stages", {"stage": "initial_rate", "error": diff(actual, f)})
        need(torch.allclose(actual, f, rtol=1e-5, atol=2e-5), "initial native field")

    def one(ck):
        u = integrate(model, xs, t, [0, 2, 11], 14, checkpointed=ck)[-1]
        v = (u[: model.n].double() - y[0].double()).square().mean()
        return u.detach(), torch.autograd.grad(v, params)

    u, a = one(True)
    v, c = one(False)
    m = compare(a, c, ix)
    b.emit(
        out,
        "stages",
        {
            "stage": "checkpoint_parity",
            "state": diff(u, v, 1e-6),
            "gradient": m,
            "atol": 1e-8,
            "rtol": 1e-4,
        },
    )
    need(torch.allclose(u, v, rtol=1e-5, atol=1e-6), "checkpoint state")
    need(
        all(x["error"] <= max(1e-8, 1e-4 * x["reference"]) for x in m.values()),
        "checkpoint gradient",
    )
    return m


def path_terms(pred, y, anchor):
    u = pred.double() - y.double()
    center = lambda t: t - t.mean(0)
    return torch.stack(
        (
            u.square().sum(),
            (y.double() - anchor.double()).square().sum(),
            center(u).square().sum(),
            center(y.double()).square().sum(),
        )
    )


def defects(a, b, y, x0, x1, n):
    # Both predicted states and the Y normalization stay in the autograd graph.
    x, z = a.double().split([n, 8 * n], 1)
    w, v = b.double().split([n, 8 * n], 1)
    den = 0.5 * (
        (y.double() - x0.double()).square().mean()
        + (y.double() - x1.double()).square().mean()
    )
    power = 0.5 * (z.square().mean() + v.square().mean())
    return torch.stack(
        ((x - w).square().mean(), den, (z - v).square().mean(), power + 0.01)
    )


def batch(model, d, X, i, r=1, ck=True, coarse=None):
    """Compute a paired path objective and gradients without stepping Adam."""
    need(
        1 <= i <= 2000
        and ((r == 1 and coarse is None) or (r == 2 and len(coarse) == 2)),
        "paired grid",
    )
    pair = d.batches[i - 1]
    both = overlap(pair, d.legal)
    need(len(both) >= 3, "overlap")
    stats = []
    paths = []
    join = []
    grids = []
    for row in pair:
        h = row[:3]
        v = targets(row, d.legal)
        need(len(v) >= 3 and v[-1] == row[3], "complete path")
        log = []
        prior = coarse[len(grids)] if coarse is not None else None
        path = integrate(
            model,
            [X[j] for j in h],
            d.t,
            h,
            row[3],
            checkpointed=ck,
            record=log,
            refine=prior,
        )
        grids.append(log)
        pred = path[[j - h[2] for j in v], : model.n]
        stats.append(path_terms(pred, torch.stack([X[j] for j in v]), X[h[2]]))
        join.append(path[[j - h[2] for j in both]])
        paths.append(path.detach())
    D = defects(
        *join, torch.stack([X[j] for j in both]), X[pair[0][2]], X[pair[1][2]], model.n
    )
    values = torch.stack([*stats, D])
    need(torch.isfinite(values).all() and (values[:, 1::2] > 0).all(), "path variance")
    ratios = values[:, ::2] / values[:, 1::2]

    lam = 0.1 * min(1.0, i / 400)
    loss = ratios[:2].mean() + lam * ratios[2].mean()
    grad = torch.autograd.grad(loss, tuple(model.parameters()))
    need(
        torch.isfinite(loss)
        and torch.isfinite(torch.cat([x.flatten() for x in grad])).all(),
        "objective or gradient",
    )
    return (
        paths,
        {
            "pair": pair,
            "grids": grids,
            "values": values.detach().tolist(),
            "coefficient": lam,
            "loss": float(loss.detach()),
        },
        grad,
    )


def audit(model, d, X, i, base, ix, out, k):
    z, info, g = base
    u, fine, h = batch(model, d, X, i, 2, coarse=info["grids"])
    comp = compare(g, h, ix)
    errors = [discrepancy(x, y, model.n) for x, y in zip(z, u, strict=True)]
    rec = {
        "step": k,
        "update": i,
        "coarse": info,
        "fine": fine,
        "states": errors,
        "gradient": comp,
    }
    b.emit(out, "audit", rec)

    need(all(x <= 0.001 for e in errors for x in e.values()), "state refinement")
    need(
        abs(info["loss"] - fine["loss"]) <= 2e-6 + 1e-4 * abs(fine["loss"]),
        "loss refinement",
    )
    need(
        all(v["error"] <= max(1e-8, 0.02 * v["reference"]) for v in comp.values()),
        "gradient refinement",
    )


def fit(inputs, d, out, device):
    """Fit from scratch into a new private directory. Call only in a dedicated process."""
    device = torch.device(device)
    out = Path(out).resolve()
    need(not out.is_relative_to(d.repo), "store checkpoints outside the repository")
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    X = d.read(inputs, device, phase="train")
    model = build_model(inputs, device)
    return _train(model, d, X, out, device)


def _train(model, d, X, out, device):
    named, ix = groups(model)
    params = [v for _, v in named]
    xs = [X[k] for k in d.context]
    start = d.context[0]
    t = d.t[start : start + 15]
    probe(model, xs, t, out)
    digest = b.param_hash(named)
    parity0 = parity(model, xs, t, [X[start + 14]], out)
    opt = torch.optim.Adam(
        params,
        lr=0.001,
        betas=(0.9, 0.999),
        eps=1e-8,
        weight_decay=0.0,
        foreach=False,
        fused=False,
    )
    need(not opt.state, "Adam must start empty")
    private = out / "private"
    private.mkdir(mode=0o700)
    arm = "X3" if d.fold == "early0" else "A1"
    config = {"manifest": d.manifest, "fold": d.fold, "solver": "R2", "version": "2.0"}
    b.dump(
        out / "initial.json",
        {"parameters": digest, "parity": parity0, "config": config},
    )
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats()
    start = time.monotonic()
    for k in range(2000 + 1):
        need(
            torch.are_deterministic_algorithms_enabled()
            and not torch.is_deterministic_algorithms_warn_only_enabled(),
            "training determinism",
        )
        opt.zero_grad(set_to_none=True)
        if k in AUDITS:
            b.emit(
                out,
                "stages",
                {"stage": "audit_start", "step": k, "deterministic": True},
            )
            p = private / f"checkpoint_{k:04d}.pt"
            torch.save(
                {
                    "step": k,
                    "arm": arm,
                    "parameters": model.state_dict(),
                    "optimizer": opt.state_dict(),
                    "config": config,
                },
                p,
            )
            b.emit(
                out,
                "snapshots",
                {"step": k, "parameters": digest, "checkpoint_sha256": b.sha(p)},
            )
        i = min(k + 1, 2000)
        result = batch(model, d, X, i, 1)
        if k in AUDITS:
            audit(model, d, X, i, result, ix, out, k)
            need(b.param_hash(named) == digest, "audit mutation")
        if k == 2000:
            break
        _, info, g = result
        norms = {a: float(x.norm()) for a, x in vectors(g, ix).items()}
        if k < 2:
            b.emit(out, "stages", {"stage": "reachability", "step": k, "norm": norms})
            need(
                min(norms["edgeY"], norms["YX"], norms.get("velocity", 1)) > 0
                and (
                    k == 0
                    or min(
                        norms["EF"],
                        norms["FY"],
                        norms.get("trunk", 1),
                        norms.get("speed", 1),
                    )
                    > 0
                ),
                "latent pathway unreachable",
            )
        if k == 1:
            G = dict(zip((name for name, _ in named), g, strict=True))
            for j in range(2):
                need(
                    G[f"extra.trunk.{j * 2}.weight"][26:].norm() > 0,
                    "new hidden rows unreachable",
                )
            need(
                G["extra.velocity.weight"][:, 26:].norm() > 0,
                "new velocity columns unreachable",
            )
            need(
                all(G[f"extra.trunk.{j}.weight"][256:].norm() > 0 for j in [0, 2]),
                "wide trunk hidden rows",
            )
            need(
                G["extra.velocity.weight"][:, 256:].norm() > 0, "wide velocity columns"
            )
        old = 128
        if k == 1:
            need(
                G["extra.enc.2.weight"][:, old:].norm() > 0,
                "new encoder output columns",
            )
        if k == 2:
            G = dict(zip((name for name, _ in named), g, strict=True))
            need(
                all(G[f"extra.enc.{j}.weight"][old:].norm() > 0 for j in [0, 1]),
                "new encoder hidden rows",
            )
        lr = rate(i)
        opt.param_groups[0]["lr"] = lr
        for p, v in zip(params, g, strict=True):
            p.grad = v
        clip = float(
            torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
        )
        need(abs(clip - norms["all"]) < 1e-5 * max(1.0, clip), "norm")
        b.emit(out, "events", {"event": "start", "update": i})
        opt.step()
        b.emit(out, "events", {"event": "return", "update": i})
        need(
            len(opt.state) == len(params)
            and all(int(s["step"]) == i for s in opt.state.values()),
            "optimizer clock",
        )
        need(
            torch.isfinite(
                torch.cat(
                    [
                        x.detach().flatten()
                        for p in params
                        for x in (
                            p,
                            opt.state[p]["exp_avg"],
                            opt.state[p]["exp_avg_sq"],
                        )
                    ]
                )
            ).all(),
            "Adam finite",
        )
        after = b.param_hash(named)
        b.emit(
            out,
            "updates",
            {
                "update": i,
                "lr": lr,
                "objective": info,
                "norm": norms,
                "initial": digest,
                "final": after,
                "seconds": time.monotonic() - start,
                "allocated": torch.cuda.max_memory_allocated()
                if device.type == "cuda"
                else 0,
            },
        )
        digest = after
        if i % 50 == 0:
            print(
                arm,
                "completed",
                i,
                "loss",
                info["loss"],
                "elapsed",
                time.monotonic() - start,
                flush=True,
            )
    p_final = private / "checkpoint_2000.pt"
    b.dump(
        out / "complete.json",
        {
            "steps": 2000,
            "parameters": digest,
            "checkpoint_sha256": b.sha(p_final),
            "config": config,
        },
    )
    model.endpoint = (d.fold, digest)
    return model.eval()
