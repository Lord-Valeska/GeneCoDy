"""FCELL training and held-out expression access are separate operations."""

import json
from itertools import pairwise
from pathlib import Path

import numpy as np
import torch

from data.population.official_v1 import api

from ._checks import need
from .inputs import verify_assets
from .sampling import schedule


class Fold:
    def __init__(self, repo, fold):
        need(fold in ("early0", "middle0", "middle1"), "FCELL fold")
        repo = self.repo = Path(repo).resolve()
        self.fold = fold
        self.manifest = f"data/training/official_v1/m3_fcell_{fold}.json"
        verify_assets(repo, fold)
        m = json.loads((repo / self.manifest).read_text())
        need(m["schema"] == "GeneCoDy_M3_FCELL_v1" and m["fold"] == fold, "fold")
        self.context = [59, 61, 70] if fold == "early0" else [20, 22, 31]
        self.pop = api.PopulationObservations(repo)
        self.cells = {}
        rho = np.array([float(w["rho_center"]) for w in self.pop.windows])
        self.t = ((rho - rho[0]) / (rho[-1] - rho[0])).tolist()
        for w in m["windows"]:
            k = w["index"]
            ids, mass = self.pop.membership(k)
            need(
                w["index"] == k
                and list(ids) == w["api_indices"]
                and len(set(ids)) == len(ids) == 30
                and np.all(mass == 1 / 30),
                "members",
            )
            self.cells[k] = tuple(map(int, ids))
            need(abs(self.t[k] - w["s"]) < 1e-12, "M3 time")
            self.t[k] = float(w["s"])

        need(len(self.t) == 190 and np.all(np.diff(self.t) > 0), "clock")
        self.rows = [r["windows"] for r in m["train"]]
        self.val = [r["windows"] for r in m["validation"]]
        need(
            len(set(map(tuple, self.rows))) == len(self.rows) and len(self.val) == 3,
            "pool",
        )
        for r in m["train"] + m["validation"]:
            v = r["windows"]
            need(
                len(v) == 6
                and all(2 <= q - p <= 10 for p, q in pairwise(v))
                and np.max(np.abs([self.t[k] for k in v] - np.array(r["times"])))
                < 1e-12
                and self.overlap(v) == r["forecast_context_overlap"],
                "roles",
            )
        self.train = {k for v in self.rows for k in v}
        self.test = {k for v in self.val for k in v}
        self.targets = sorted({k for v in self.rows for k in v[3:]})
        self.held = sorted({k for v in self.val for k in v[3:]})

        self.legal = tuple(sorted(self.train))
        need(
            self.train == {w["index"] for w in m["windows"] if w["training"]},
            "train support",
        )
        need(
            self.held == [w["index"] for w in m["windows"] if w["validation_forecast"]],
            "forecast support",
        )
        need(
            self.ids(self.train).isdisjoint(self.ids(self.held)),
            "training cell overlap",
        )
        need(any(v[:3] == self.context for v in self.rows), "preflight history")
        self.batches = schedule(self.rows, self.legal)

    def ids(self, windows):
        return set().union(*(self.cells[k] for k in windows))

    def overlap(self, v):
        history = self.ids(v[:3])
        return [len(history.intersection(self.cells[k])) for k in v[3:]]

    def read(self, fi, device, *, phase):
        repo = self.repo
        need(np.max(np.abs(fi.progress() - self.t)) < 1e-12, "observation clock")
        need(phase in ("train", "frozen_eval"), "read phase")
        windows = self.train if phase == "train" else self.test
        ids = sorted(self.ids(windows))
        _, genes, index, X, tot = api.load_rna(repo, [self.pop.cells[i] for i in ids])
        need(
            tuple(genes) == tuple(fi.gene_id)
            and X.shape == (len(ids), 27565)
            and np.all(tot > 0)
            and np.array_equal(X.sum(1), tot),
            "RNA axes",
        )
        freq = dict(zip(ids, X[:, index] / tot[:, None], strict=True))
        keys = sorted(windows)
        a = np.stack(
            [np.stack([freq[i] for i in self.cells[k]]).mean(0) * 1e6 for k in keys]
        )
        need(
            a.shape == (len(keys), 2000)
            and np.isfinite(a).all()
            and (a >= 0).all()
            and (a.sum(1) <= 1e6).all(),
            "RNA domain",
        )
        return dict(
            zip(
                keys,
                torch.as_tensor(a, device=device, dtype=torch.float32).unbind(),
                strict=True,
            )
        )
