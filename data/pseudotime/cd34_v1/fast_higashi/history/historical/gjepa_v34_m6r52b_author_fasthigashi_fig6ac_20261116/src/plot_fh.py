"""Draw the Fast-Higashi Fig 6a/6c panels and the same-cell comparison.

The Scanpy calls follow the public notebook for Fig 6a and the locked
PCA-2 / 20-neighbor / 10-component diffusion / DPT rule for Fig 6c.
Coordinates are not rotated toward the published figure.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scanpy as sc
from anndata import AnnData
from scipy import sparse
from sklearn.neighbors import NearestNeighbors

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
R52 = REPO / "reports/gjepa_v34_m6r52_gageseq_full837_fig6ac_20261116"
R24 = REPO / "reports/gjepa_v32_m6r24_geometric_softbackground_20261110"
R48 = REPO / "reports/gjepa_v34_m6r48_signed_sketch_readout_20261116"
COLORS = {"HSC": "#4C78A8", "MPP": "#F58518", "LMPP": "#54A24B", "MEP": "#E45756", "MLP": "#B279A2", "B-NK": "#72B7B2"}
FOCUS = ("LMPP", "MLP", "MEP")
ORDER_PAIRS = (("HSC", "MPP"), ("MPP", "MLP"), ("MLP", "B-NK"))
ROOT_ID = "CD-0722-4_C2,F2"


def read_cohort() -> list[dict]:
    rows = list(csv.DictReader((ROOT / "manifests" / "cohort837.tsv").open(), delimiter="\t"))
    if len(rows) != 837:
        raise RuntimeError(len(rows))
    return rows


def fit_scale(values: np.ndarray, rows: np.ndarray) -> tuple[np.ndarray, float]:
    block = np.asarray(values[rows], dtype=np.float64)
    center = block.mean(axis=0)
    scale = float(np.sqrt(np.mean(np.sum((block - center) ** 2, axis=1))))
    return center, scale


def apply_scale(values: np.ndarray, center: np.ndarray, scale: float) -> np.ndarray:
    return (np.asarray(values, dtype=np.float64) - center) / scale


def comparison_matrices(rows: list[dict]) -> dict[str, np.ndarray]:
    calibration = np.load(R52 / "cache" / "calibration_indices.npy")
    expected = json.loads((R52 / "results" / "scale_manifest.json").read_text())
    legacy_train = np.load(R24 / "results" / "fullview_arrays.npz")["legacy"]
    center, scale = fit_scale(legacy_train, calibration)
    if abs(scale - expected["legacy"]["scale"]) > 1e-8:
        raise RuntimeError("legacy scale")
    out = {"legacy": apply_scale(np.load(R52 / "cache" / "legacy_837.npz")["embeddings"], center, scale)}
    ids = np.load(R52 / "cache" / "legacy_837.npz")["cell_ids"].astype(str)
    if list(ids) != [row["author_cell_id"] for row in rows]:
        raise RuntimeError("legacy order")
    for seed in (20261171, 20261172):
        train = np.load(R48 / "cache" / f"sketch_seed{seed}_e15.npy")
        center, scale = fit_scale(train, calibration)
        if abs(scale - expected[f"sketch_E15_seed{seed}"]["scale"]) > 1e-8:
            raise RuntimeError(seed)
        sketch = apply_scale(np.load(R52 / "cache" / f"sketch_seed{seed}_e15_837.npz")["embeddings"], center, scale)
        sketch_ids = np.load(R52 / "cache" / f"sketch_seed{seed}_e15_837.npz")["cell_ids"].astype(str)
        if list(sketch_ids) != list(ids):
            raise RuntimeError("sketch order")
        out[f"sketch_E15_seed{seed}"] = sketch
        out[f"combined_E15_seed{seed}"] = np.concatenate([out["legacy"], sketch], axis=1) / np.sqrt(2.0)
    return out


def run_fig6a(embedding: np.ndarray, labels: list[str]) -> tuple[np.ndarray, AnnData]:
    adata = AnnData(np.asarray(embedding, dtype=np.float32))
    adata.obs["cell_type"] = labels
    sc.pp.pca(adata, random_state=0)
    sc.tl.pca(adata, n_comps=20, svd_solver="arpack", random_state=0)
    sc.pp.neighbors(adata, n_neighbors=30, n_pcs=8, random_state=0)
    sc.tl.umap(adata, min_dist=0.05, random_state=0)
    return np.asarray(adata.obsm["X_umap"], dtype=np.float64), adata


def run_fig6c(embedding: np.ndarray, labels: list[str], root: int) -> tuple[np.ndarray, np.ndarray, AnnData]:
    adata = AnnData(np.asarray(embedding, dtype=np.float32))
    adata.obs["cell_type"] = labels
    sc.tl.pca(adata, n_comps=2, svd_solver="arpack", random_state=0)
    sc.pp.neighbors(adata, n_neighbors=20, n_pcs=2, random_state=0)
    sc.tl.diffmap(adata, n_comps=10, random_state=0)
    adata.uns["iroot"] = root
    sc.tl.dpt(adata)
    coords = np.asarray(adata.obsm["X_diffmap"][:, 1:3], dtype=np.float64)
    dpt = np.asarray(adata.obs["dpt_pseudotime"], dtype=np.float64)
    return coords, dpt, adata


def knn_tables(space: np.ndarray, labels: list[str], k: int) -> dict:
    model = NearestNeighbors(n_neighbors=k + 1, metric="euclidean")
    model.fit(space)
    index = model.kneighbors(return_distance=False)[:, 1:]
    names = np.asarray(labels)
    predicted = []
    for row in index:
        values, counts = np.unique(names[row], return_counts=True)
        predicted.append(values[np.argmax(counts)])
    predicted = np.asarray(predicted)
    purity = float(np.mean(predicted == names))
    per_type = {}
    for label in FOCUS:
        chosen = names == label
        neighbor_labels = names[index[chosen]]
        per_type[label] = {
            "nn_purity": float(np.mean(neighbor_labels == label)),
            "nn_recall": float(np.mean(names[index[chosen, 0]] == label)),
            "n": int(chosen.sum()),
        }
    return {"knn_purity": purity, "k": k, "per_type": per_type}


def dpt_metrics(labels: list[str], dpt: np.ndarray, graph: sparse.spmatrix, root: int) -> dict:
    names = np.asarray(labels)
    pairs = {}
    for left, right in ORDER_PAIRS:
        a = np.where(names == left)[0]
        b = np.where(names == right)[0]
        total = 0
        ordered = 0
        for i in a:
            later = dpt[i] < dpt[b]
            ordered += int(later.sum())
            total += len(b)
        pairs[f"{left}<{right}"] = ordered / total
    components, membership = sparse.csgraph.connected_components(graph, directed=False, connection="weak")
    root_component = int(membership[root])
    inside = membership == root_component
    return {
        "order": pairs,
        "components": int(components),
        "root_component_fraction": float(inside.mean()),
        "root_component_types": sorted(set(names[inside])),
    }


def scatter(ax, coords: np.ndarray, labels: list[str], title: str, size: float) -> None:
    names = np.asarray(labels)
    for label, color in COLORS.items():
        chosen = names == label
        if not np.any(chosen):
            continue
        ax.scatter(coords[chosen, 0], coords[chosen, 1], s=size, c=color, alpha=0.85, linewidths=0, label=label, rasterized=True)
    ax.set_title(title, fontsize=8)
    ax.set_xticks([])
    ax.set_yticks([])


def write_coords(path: Path, rows: list[dict], coords: np.ndarray, extra: dict[str, np.ndarray] | None = None) -> None:
    fields = ["author_cell_id", "cell_type", "local_split", "x", "y"]
    if extra:
        fields.extend(extra)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for i, row in enumerate(rows):
            item = {
                "author_cell_id": row["author_cell_id"],
                "cell_type": row["cell_type"],
                "local_split": row["local_split"],
                "x": coords[i, 0],
                "y": coords[i, 1],
            }
            if extra:
                for key, values in extra.items():
                    item[key] = values[i]
            writer.writerow(item)


def one_panel(path: Path, coords: np.ndarray, labels: list[str], title: str, xlabel: str, ylabel: str) -> None:
    fig, ax = plt.subplots(figsize=(6.2, 5.4))
    scatter(ax, coords, labels, title, 8)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend(frameon=False, fontsize=7, markerscale=2)
    fig.tight_layout()
    fig.savefig(path)
    fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)


def main() -> None:
    rows = read_cohort()
    fh_path = ROOT / "results" / "fh_computed_embedding.npz"
    if not fh_path.exists():
        raise SystemExit("FAST-HIGASHI EMBEDDING MISSING")
    fh = np.load(fh_path, allow_pickle=True)
    if list(fh["cell_ids"].astype(str)) != [row["author_cell_id"] for row in rows]:
        raise RuntimeError("embedding order")
    embedding = np.asarray(fh["embeddings"], dtype=np.float64)
    if str(fh["embedding_key"]) != "embed_l2_norm_correct_coverage_fh":
        raise RuntimeError(fh["embedding_key"])
    labels = [row["cell_type"] for row in rows]
    umap, adata6a = run_fig6a(embedding, labels)
    space6a = np.asarray(adata6a.obsm["X_pca"][:, :8], dtype=np.float64)
    metrics6a = {"fasthigashi": knn_tables(space6a, labels, 30)}
    four = [row for row in rows if row["trajectory_621"] == "1"]
    four_index = np.asarray([int(row["author_order"]) for row in four], dtype=np.int64)
    root_hits = [i for i, row in enumerate(four) if row["author_cell_id"] == ROOT_ID]
    if len(root_hits) != 1 or four[root_hits[0]]["cell_type"] != "HSC":
        raise RuntimeError(f"root {root_hits}")
    root = root_hits[0]
    dc, dpt, adata6c = run_fig6c(embedding[four_index], [row["cell_type"] for row in four], root)
    metrics6c = {
        "fasthigashi": dpt_metrics(
            [row["cell_type"] for row in four],
            dpt,
            adata6c.obsp["connectivities"],
            root,
        )
    }
    (ROOT / "figures").mkdir(parents=True, exist_ok=True)
    one_panel(
        ROOT / "figures" / "fig6a_FASTHIGASHI_RECOMPUTED_837.png",
        umap,
        labels,
        "Fast-Higashi 500kb, 837-cell author-method reimplementation",
        "UMAP1",
        "UMAP2",
    )
    one_panel(
        ROOT / "figures" / "fig6c_FASTHIGASHI_RECOMPUTED_621.png",
        dc,
        [row["cell_type"] for row in four],
        "root-adapted author-method reproduction",
        "DC1",
        "DC2",
    )
    write_coords(ROOT / "results" / "fh_fig6a_coords.tsv", rows, umap)
    write_coords(ROOT / "results" / "fh_fig6c_coords.tsv", four, dc, {"dpt": dpt})
    matrices = comparison_matrices(rows)
    panels = [
        ("Fast-Higashi", embedding),
        ("ARCH3D legacy", matrices["legacy"]),
        ("sketch E15 seed 20261171", matrices["sketch_E15_seed20261171"]),
        ("sketch E15 seed 20261172", matrices["sketch_E15_seed20261172"]),
        ("combined E15 seed 20261171", matrices["combined_E15_seed20261171"]),
        ("combined E15 seed 20261172", matrices["combined_E15_seed20261172"]),
    ]
    stored = {"Fast-Higashi": (umap, dc)}
    for name, values in panels[1:]:
        umap_i, adata_i = run_fig6a(values, labels)
        dc_i, dpt_i, adata_c = run_fig6c(values[four_index], [row["cell_type"] for row in four], root)
        stored[name] = (umap_i, dc_i)
        metrics6a[name] = knn_tables(np.asarray(adata_i.obsm["X_pca"][:, :8], dtype=np.float64), labels, 30)
        metrics6c[name] = dpt_metrics([row["cell_type"] for row in four], dpt_i, adata_c.obsp["connectivities"], root)
    fig, axes = plt.subplots(len(panels), 2, figsize=(8.4, 16))
    for row, (name, _) in enumerate(panels):
        scatter(axes[row, 0], stored[name][0], labels, f"{name} 837", 4)
        scatter(axes[row, 1], stored[name][1], [item["cell_type"] for item in four], f"{name} 621", 4)
    axes[0, 0].legend(frameon=False, fontsize=6, markerscale=2, loc="best")
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "fig6ac_same_cells_method_comparison.png", dpi=160)
    plt.close(fig)
    with (ROOT / "results" / "fig6a_comparison_metrics.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["representation", "knn_k", "knn_purity", "type", "nn_purity", "nn_recall", "n"], delimiter="\t")
        writer.writeheader()
        for name, payload in metrics6a.items():
            for label, item in payload["per_type"].items():
                writer.writerow(
                    {
                        "representation": name,
                        "knn_k": payload["k"],
                        "knn_purity": payload["knn_purity"],
                        "type": label,
                        "nn_purity": item["nn_purity"],
                        "nn_recall": item["nn_recall"],
                        "n": item["n"],
                    }
                )
    with (ROOT / "results" / "fig6c_comparison_metrics.tsv").open("w", newline="") as handle:
        fields = ["representation", "components", "root_component_fraction", "root_component_types"] + [f"{a}<{b}" for a, b in ORDER_PAIRS]
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for name, payload in metrics6c.items():
            item = {
                "representation": name,
                "components": payload["components"],
                "root_component_fraction": payload["root_component_fraction"],
                "root_component_types": ",".join(payload["root_component_types"]),
            }
            item.update(payload["order"])
            writer.writerow(item)
    (ROOT / "results" / "figure_metrics.json").write_text(json.dumps({"fig6a": metrics6a, "fig6c": metrics6c}, indent=2))
    print("PLOTS_OK", flush=True)


if __name__ == "__main__":
    main()
