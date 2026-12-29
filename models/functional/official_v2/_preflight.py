"""Frozen same-input probes before the first real RK4 step. No optimizer or target access."""

import copy
import json
import os

import numpy as np
import torch

from . import _checks as b
from ._checks import need

PRE = ("u", "beta", "gamma", "I", "a", "b", "P", "D", "msg")
POST = ("L", "R", "F")
MODES = {"default32": 8, "det32": 3, "cpu64": 2}


def diff(got, ref, atol=2e-5, rtol=1e-5):
    need(got.shape == ref.shape, "comparison shape")
    good = torch.isfinite(got) & torch.isfinite(ref)
    close = torch.isclose(got, ref, atol=atol, rtol=rtol) & good
    d = (got.double() - ref.double()).abs()
    safe = torch.where(good, d, torch.zeros_like(d))
    scale = atol + rtol * torch.where(good, ref.double().abs(), torch.zeros_like(safe))
    return {
        "n": got.numel(),
        "nonfinite": int((~good).sum()),
        "failed": int((~close).sum()),
        "exact": bool(torch.equal(got, ref) and good.all()),
        "atol": atol,
        "rtol": rtol,
        "max_abs": float(safe.max()),
        "max_relative_floor_1e_12": float(
            (safe / ref.double().abs().nan_to_num().clamp_min(1e-12)).max()
        ),
        "max_scaled": float((safe / scale).max()),
    }


def deterministic(enabled):
    torch.use_deterministic_algorithms(enabled, warn_only=False)
    need(
        torch.are_deterministic_algorithms_enabled() == enabled
        and not torch.is_deterministic_algorithms_warn_only_enabled(),
        "determinism switch",
    )


def fixed_sum(f, terms):
    # CPU double, original edge order, a single serial pass with no CUDA scatter.
    dst = f.dst.cpu().numpy()
    src = f.src.cpu().numpy()
    data = terms["msg"].double().cpu().numpy()
    I = terms["I"].double().cpu().numpy()
    out = I.copy()
    for mask in (src == dst, src != dst):
        acc = np.zeros_like(I)
        np.add.at(acc, dst[mask], data[mask])
        out += acc
    return torch.from_numpy(out)


def replay(f, terms):
    loop = f.src == f.dst

    def add(k):
        return torch.zeros_like(terms["I"]).index_add(0, f.dst[k], terms["msg"][k])

    return terms["I"] + add(loop) + add(~loop)


def sample(model, xs, clock, out, mode, i):
    x = xs[2]
    ref = model.f.components(x)
    z = model.initial(xs, clock)
    X = diff(z[: model.n], x)
    latent_bad = int((~torch.isfinite(z[model.n :])).sum())
    if not X["exact"] or latent_bad:
        b.emit(
            out,
            "diagnostic",
            {"mode": mode, "iteration": i, "X": X, "latent_bad": latent_bad},
        )
        need(X["exact"], "initial expression copy")
        need(not latent_bad, "nonfinite latent")
    got = {}
    model._capture = got
    try:
        state = model(z)
    finally:
        del model._capture
    got["F"] = state[: model.n]
    checks = {k: diff(got[k], ref[k]) for k in PRE + POST}
    extra = {
        k: diff(got[k], torch.zeros_like(got[k]))
        for k in (
            ("eta", "delta", "velocity")
            if hasattr(model.extra, "velocity")
            else ("eta", "delta")
        )
    }
    need(
        torch.equal(got["alpha"], model.alpha0.expand_as(got["alpha"])), "initial speed"
    )
    a = {
        "mode": mode,
        "iteration": i,
        "X": X,
        "latent_bad": latent_bad,
        "terms": checks,
        "zero": extra,
        "state_bad": int((~torch.isfinite(state)).sum()),
        "first_difference": next(
            (k for k in PRE + POST if not checks[k]["exact"]), None
        ),
    }
    return a, ref, got


def verify_row(a):
    mode = a["mode"]
    need(a["X"]["exact"] and a["latent_bad"] == 0, "initial X or latent")
    need(
        a["state_bad"] == 0 and all(not x["nonfinite"] for x in a["terms"].values()),
        "nonfinite field",
    )
    need(
        all(v["exact"] for v in a["zero"].values()),
        "latent correction at initialization",
    )
    need(all(a["terms"][k]["exact"] for k in PRE), "pre-aggregation mismatch")
    need(a["fixed_messages"] and a["fixed_intrinsic"], "unstable pre-reduction input")
    if mode != "default32":
        need(
            all(a["terms"][k]["failed"] == 0 for k in POST),
            "deterministic field parity",
        )
        need(
            all(
                a[k]["exact"]
                for k in (
                    "official_repeat",
                    "augmented_repeat",
                    "replay_repeat",
                    "replay_vs_official",
                )
            ),
            "deterministic repeat",
        )
    if mode == "cpu64":
        need(
            a["serial_vs_official"]["failed"] == 0
            and a["serial_vs_augmented"]["failed"] == 0,
            "independent FP64 sum",
        )


def validate(out):
    rows = [json.loads(x) for x in (out / "diagnostic.jsonl").read_text().splitlines()]
    need(
        [(x["mode"], x["iteration"]) for x in rows]
        == [(k, i) for k, n in MODES.items() for i in range(n)],
        "probe coverage",
    )
    for a in rows:
        verify_row(a)
    ordinary = rows[: MODES["default32"]]
    # A mismatch requires identical inputs to the scatter but distinct aggregate rates.
    missed = sum(v["terms"]["F"]["failed"] > 0 for v in ordinary)
    varied = any(
        not a[k]["exact"]
        for a in ordinary
        for k in (
            "replay_repeat",
            "replay_vs_official",
            "official_repeat",
            "augmented_repeat",
        )
    )
    if missed:
        need(varied, "default mismatch without reduction evidence")
    summary = {
        "default_outside_tolerance": missed,
        "default_trials": len(ordinary),
        "reduction_variation": varied,
        "finding": "REDUCTION_DIFFERENCE_REPRODUCED"
        if missed
        else "ORIGINAL_FAILURE_NOT_REPRODUCED",
        "deterministic_trials": MODES["det32"],
        "fp64_trials": MODES["cpu64"],
        "det32_vs_cpu64_official": rows[-1]["det32_vs_cpu64_official"],
        "det32_vs_cpu64_augmented": rows[-1]["det32_vs_cpu64_augmented"],
    }
    return summary


@torch.no_grad()
def probe(model, xs, t, out):
    if xs[0].is_cuda:
        need(os.environ.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8", "cuBLAS config")
    clock = [t[0], t[2], t[11]]
    stamp = b.param_hash(model.named_parameters())
    edge = model.extra.edge_y.weight
    head = model.extra.yx
    nzero = sum(int(torch.count_nonzero(p)) for p in (edge, head.weight, head.bias))
    if hasattr(model.extra, "velocity"):
        nzero += int(torch.count_nonzero(model.extra.velocity.weight))
    b.emit(
        out,
        "stages",
        {"stage": "zero_initialization", "nonzero": nzero, "parameters": stamp},
    )
    need(nzero == 0, "zero initial layers")
    for mode, reps in MODES.items():
        deterministic(mode != "default32")
        b.emit(
            out,
            "stages",
            {
                "stage": mode,
                "deterministic": torch.are_deterministic_algorithms_enabled(),
            },
        )
        m, x = (
            (copy.deepcopy(model).cpu().double(), tuple(v.cpu().double() for v in xs))
            if mode == "cpu64"
            else (model, xs)
        )
        for i in range(reps):
            a, ref, got = sample(m, x, clock, out, mode, i)
            if i == 0:
                origin = ref
                first = got["F"]
                serial = fixed_sum(m.f, origin)
            repeat = replay(m.f, origin)
            if i == 0:
                first_replay = repeat
            a.update(
                fixed_messages=torch.equal(origin["msg"], ref["msg"]),
                fixed_intrinsic=torch.equal(origin["I"], ref["I"]),
                official_repeat=diff(ref["F"], origin["F"]),
                augmented_repeat=diff(got["F"], first),
                replay_repeat=diff(repeat, first_replay),
                replay_vs_official=diff(repeat, origin["F"]),
                serial_vs_official=diff(serial, ref["F"].cpu().double()),
                serial_vs_augmented=diff(serial, got["F"].cpu().double()),
            )
            if mode == "det32" and i == 0:
                det_ref, det_got = ref["F"].cpu().double(), got["F"].cpu().double()
            if mode == "cpu64":
                a.update(
                    det32_vs_cpu64_official=diff(det_ref, ref["F"]),
                    det32_vs_cpu64_augmented=diff(det_got, got["F"]),
                )
            b.emit(out, "diagnostic", a)
            verify_row(a)
    need(stamp == b.param_hash(model.named_parameters()), "diagnostic mutation")
    summary = validate(out)
    b.dump(out / "probe.json", summary)
    print(
        "initial parity probe",
        summary["finding"],
        summary["default_outside_tolerance"],
        flush=True,
    )
    need(torch.are_deterministic_algorithms_enabled(), "lost determinism")
    return summary
