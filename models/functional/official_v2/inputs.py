"""Static functional inputs only, without cached expression or contact observations."""

import json
from pathlib import Path

import numpy as np
import torch

from ..official_v1.inputs import GRAPH, B, decode_graph, evidence, metadata, need, rows
from ._checks import sha


def verify_assets(repo, fold=None):
    """Only training needs the population crosswalk and an FCELL manifest."""
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if fold is not None and (
            name.startswith("data/node/") or name.endswith("/graph.h5")
        ):
            continue
        if (
            name.startswith("data/training/")
            and name != f"data/training/official_v1/m3_fcell_{fold}.json"
        ):
            continue
        if fold is None and (
            name.startswith("data/pseudotime/")
            or (
                name.startswith("data/population/") and not name.endswith("windows.tsv")
            )
        ):
            continue
        need(
            sha(Path(repo) / name) == digest,
            f"Input digest mismatch for {name}. Check the revision and Git LFS files.",
        )


class NodeObservations:
    def __init__(self, repo):
        repo = Path(repo).resolve()
        self.assets = repo / "data/node/official_v1"
        need(
            self.assets == (repo / "data/node/official_v1").resolve(),
            "node API repository identity",
        )
        self.schema = json.loads((self.assets / "schema.json").read_text())
        self.gene_id = tuple(self.schema["gene_id"])
        self._M = np.load(self.assets / "genomic.npy", allow_pickle=False)
        self._B = np.load(self.assets / "functional_extra.npy", allow_pickle=False)
        need(
            self._M.shape == (9756, 4)
            and self._B.shape == (2000, 2)
            and self._M.dtype == np.float64
            and self._B.dtype == np.int64
            and len(self.gene_id) == 2000,
            "node array axes",
        )
        need(
            self.schema["genomic_feature_names"]
            == ["node_type_id", "chromosome_id", "relative_midpoint", "log1p_length_kb"]
            and self.schema["functional_extra_feature_names"]
            == ["biotype_id", "is_human_tf"],
            "metadata field order",
        )
        need(
            np.array_equal(self._M[:, 0], np.r_[np.zeros(2000), np.ones(7756)])
            and np.all(
                (self._M[:, 1] >= 1)
                & (self._M[:, 1] <= 24)
                & (self._M[:, 1] == np.floor(self._M[:, 1]))
            )
            and np.all(
                (self._B[:, 0] >= 0)
                & (self._B[:, 0] < len(self.schema["biotype_vocabulary"]))
            )
            and np.all(np.isin(self._B[:, 1], [0, 1])),
            "metadata categorical domains",
        )

    def functional_categorical(self):
        return np.column_stack((self._M[:2000, :2].astype(np.int64), self._B))

    def functional_continuous(self):
        return self._M[:2000, 2:].copy()


class FunctionalInputs:
    def __init__(self, repo):
        repo = Path(repo).resolve()
        verify_assets(repo)
        node = NodeObservations(repo)
        # Avoid constructing EdgeObservations, which initializes unrelated structural data.
        # Its contract pins this exact original G04 graph path; no duplicate graph is created.
        path = repo / GRAPH
        ids = tuple(node.gene_id)
        g = rows(repo / "data/functional/cd34_2000_v1/genes.tsv")
        need(
            len(ids) == NG
            and list(ids) == sorted(set(ids))
            and [r["gene_id"] for r in g] == list(ids),
            "gene order",
        )
        cat = node.functional_categorical()
        con = node.functional_continuous()
        need(
            cat.dtype == np.int64
            and cat.shape == (NG, 4)
            and con.dtype == np.float64
            and con.shape == (NG, 2),
            "metadata axes",
        )
        need(
            node.schema["biotype_vocabulary"] == ["lncRNA", "protein_coding"],
            "frozen vocabulary",
        )
        need(
            np.all(cat[:, 0] == 0)
            and np.all((cat[:, 1] >= 1) & (cat[:, 1] <= 24))
            and np.all((cat[:, 2] >= 0) & (cat[:, 2] < B))
            and np.isin(cat[:, 3], [0, 1]).all()
            and cat[:, 3].sum() == 177,
            "categorical values",
        )
        need(
            np.isfinite(con).all()
            and np.all((con[:, 0] >= 0) & (con[:, 0] <= 1))
            and np.all(con[:, 1] > 0),
            "continuous values",
        )
        need(np.array_equal(cat[:, 3], [int(r["tf"]) for r in g]), "TF reconciliation")
        s, j, raw, counts = decode_graph(path, ids, cat[:, 3])
        need(
            counts
            == json.loads(
                (repo / "data/functional/cd34_2000_v1/expected_counts.json").read_text()
            ),
            "relation counts",
        )
        w = rows(repo / "data/population/official_v1/windows.tsv")
        need(
            len(w) == 190
            and [r["window"] for r in w] == [f"U30D_{k:03d}" for k in range(190)],
            "window axis",
        )
        need(
            [int(r["segment"]) for r in w] == [0] * 126 + [1] * 64
            and all(int(r["size"]) == 30 for r in w),
            "segments",
        )
        rho = np.array([float(r["rho_center"]) for r in w])
        tau = np.array([float(r["tau_center"]) for r in w])
        prog = (rho - rho[0]) / (rho[-1] - rho[0])
        need(np.isfinite(prog).all() and np.all(np.diff(prog) > 0), "progress")
        t = lambda a: torch.tensor(a, dtype=torch.float64)
        self.meta = metadata(
            torch.tensor(cat[:, 1]),
            torch.tensor(cat[:, 2]),
            t(cat[:, 3]),
            t(con[:, 0]),
            t(con[:, 1]),
            B,
        )
        self.src = torch.tensor(s)
        self.dst = torch.tensor(j)
        self.e = evidence(torch.tensor(raw))
        self.raw = raw
        self.counts = counts
        self.gene_id = ids
        self._s = prog
        self._tau = tau

    def progress(self):
        return self._s.copy()


NG = 2000
