"""Shared RK4. Keep the original step whenever all its stages are admissible."""

import math

import torch
from torch.utils.checkpoint import checkpoint

from ._checks import need

MAX_DEPTH = 6
LOCAL_TOL = 5e-6


@torch.no_grad()
def estimate(model, u, dt, m, coarse):
    v = u.detach()
    for j in range(2 * m):
        v, stage, why = trial(model, v, dt / (2 * m))
        if why:
            if why == "nonfinite":
                return why, stage, j, 0.0
            margin = (
                -v[: model.n].min() if why == "negative_X" else v[: model.n].sum() - 1e6
            )
            return why, stage, j, float(margin)

    def err(q):
        y = v[q].double()
        return (coarse[q].double() - y).norm() / y.norm().clamp_min(1e-12)

    diff = float(torch.maximum(err(slice(None, model.n)), err(slice(model.n, None))))
    need(math.isfinite(diff), "finite step-doubling discrepancy")
    return ("accuracy" if diff > LOCAL_TOL else None), 0, 0, diff


@torch.no_grad()
def reason(u, n):
    x = u[:n]
    ok = torch.stack((torch.isfinite(u).all(), x.min() >= 0, x.sum() <= 1e6))
    if bool(ok.all()):
        return None
    if not bool(ok[0]):
        return "nonfinite"
    return "negative_X" if not bool(ok[1]) else "total_X"


def trial(model, u, dt):
    # u was checked at entry or was the result of a checked trial. Never call F outside the domain.
    k1 = model(u)
    a = u + dt * k1 / 2
    if why := reason(a, model.n):
        return a, 1, why
    k2 = model(a)
    c = u + dt * k2 / 2
    if why := reason(c, model.n):
        return c, 2, why
    k3 = model(c)
    d = u + dt * k3
    if why := reason(d, model.n):
        return d, 3, why
    k4 = model(d)
    z = u + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
    why = reason(z, model.n)
    return z, 4 if why else 0, why


def advance(model, u, dt, root, r, ck, record, parent):
    # Each root is one original substep. A refined grid always subdivides every accepted coarse step.
    need(0 < dt <= 0.00508 and r in (1, 2), "RK4 clock")
    depth0 = parent.get(root, 0) if r == 2 else 0
    need(0 <= depth0 <= MAX_DEPTH, "nested grid")
    for depth in range(depth0, MAX_DEPTH + 1):
        m = r * (1 << depth)
        cur = u
        for j in range(m):
            if ck and torch.is_grad_enabled():
                v, stage, why = checkpoint(
                    trial,
                    model,
                    cur,
                    dt / m,
                    use_reentrant=False,
                    preserve_rng_state=False,
                )
            else:
                v, stage, why = trial(model, cur, dt / m)
            if why:
                if why == "nonfinite":
                    return None, {
                        "reason": why,
                        "stage": stage,
                        "grid": r,
                        "substep": root,
                        "depth": depth,
                    }
                with torch.no_grad():
                    breach = float(
                        -v[: model.n].min()
                        if why == "negative_X"
                        else v[: model.n].sum() - 1e6
                    )
                record.append([root, depth, j, stage, why, breach])
                del v, cur
                break
            cur = v
        else:
            if r == 2:
                return cur, None
            why, stage, probe_j, breach = estimate(model, u, dt, m, cur.detach())
            if not why:
                return cur, None
            if why == "nonfinite":
                return None, {
                    "reason": why,
                    "stage": stage,
                    "grid": r,
                    "substep": root,
                    "depth": depth,
                }
            record.append(
                [
                    root,
                    depth,
                    probe_j,
                    stage,
                    "accuracy" if why == "accuracy" else "probe_" + why,
                    breach,
                ]
            )
            del v, cur
    return None, {
        "reason": why,
        "stage": stage,
        "grid": r,
        "substep": root,
        "depth": MAX_DEPTH,
    }


def levels(log):
    return {event[0]: event[1] + 1 for event in log}


def span(a, e):
    return e - a + 9 * int(a <= 125 < e)


def integrate(
    model, xs, times, history, end, *, checkpointed=False, record=None, refine=None
):
    """Return [t2 ... end] packed states. Pass the coarse record as refine for the nested grid."""
    first, second, start = history
    need(0 <= first < second < start <= end < len(times), "window indices")
    u = model.initial(xs, [times[i] for i in history])
    need(
        torch.equal(u[: model.n], xs[2]) and reason(u, model.n) is None, "initial state"
    )
    path = [u]
    root = 0
    if record is None:
        record = []
    need(not record and record is not refine, "provide an empty grid ledger")
    parent = levels(refine or [])
    grid = 1 if refine is None else 2
    for i in range(start, end):
        count = 10 if i == 125 else 1
        dt = (times[i + 1] - times[i]) / count
        for _ in range(count):
            root += 1
            u, fail = advance(model, u, dt, root, grid, checkpointed, record, parent)
            if fail:
                raise RuntimeError(f"RK4 failed at window {i + 1}: {fail}")
        path.append(u)
    need(root == span(start, end), "RK4 coverage")
    return torch.stack(path)


def discrepancy(z, u, n):
    def err(a, c):
        return float(
            (
                (a - c).double().norm(dim=1) / c.double().norm(dim=1).clamp_min(1e-12)
            ).max()
        )

    return {"X": err(z[:, :n], u[:, :n]), "Y": err(z[:, n:], u[:, n:])}


@torch.no_grad()
def forecast(model, xs, times, history, end):
    """Evaluate both grids and return the validated coarse trajectory including t2."""
    log = []
    z = integrate(model, xs, times, history, end, record=log)
    u = integrate(model, xs, times, history, end, refine=log)
    error = discrepancy(z, u, model.n)
    need(
        all(v <= 0.001 for v in error.values()), f"full-path grid disagreement {error}"
    )
    return z
