"""Build the official Fast-Higashi 500 kb cis matrices for the locked 837 cells.

The contact rule is the pinned Fast_process.data2mtx: cis only, keep a pair
when abs(pos2-pos1) is 0 or at least 2500, bin by floor(pos/500000), then add
the transpose. Cell-type labels are not read by the matrix writer.
"""

from __future__ import annotations

import array
import csv
import gzip
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
FH = ROOT / "sandbox" / "Fast-Higashi"
sys.path.insert(0, str(FH))

from fasthigashi.Fast_process import data2mtx  # noqa: E402

R51 = REPO / "reports/gjepa_v34_m6r51_gage837_cohort_recovery_20261116/manifests"
CACHE = REPO / "reports/gjepa_pq_p0_m5r3_real_joint_steps_20261025/cache"
SIZES = REPO / "src/third_party/arch3d/digitalcell/data/ref/hg38.chrom.sizes"
PAIRS = {
    "CD34-1": REPO / "data/CD34-1/hic/GSM7657704_contact_CD-HiC-0722-1.pairs.gz",
    "CD34-2": REPO / "data/CD34-2/hic/GSM7657706_contact_CD-HiC-0722-2.pairs.gz",
    "CD34-3": REPO / "data/CD34-3/hic/GSM7657708_contact_CD-HiC-0722-4.pairs.gz",
}
RESOLUTION = 500000
CHROMS = [f"chr{i}" for i in range(1, 23)]
TRAJECTORY = {"HSC", "MPP", "MLP", "B-NK"}


def sha_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def chrom_sizes() -> dict[str, int]:
    sizes = {}
    for line in SIZES.read_text().splitlines():
        name, size = line.split()[:2]
        if name in CHROMS:
            sizes[name] = int(size)
    missing = [name for name in CHROMS if name not in sizes]
    if missing:
        raise RuntimeError(f"missing sizes {missing}")
    return sizes


def load_cohort() -> list[dict]:
    members = {}
    with (R51 / "author_837_membership.tsv").open() as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            members[row["author_cell_id"]] = row
    local = {}
    with (R51 / "local_crosswalk.tsv").open() as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["in_author_837"] == "1":
                local[row["author_cell_id"]] = row
    if len(members) != 837 or set(members) != set(local):
        raise RuntimeError(f"cohort {len(members)} {len(local)}")
    rows = []
    for index, author_id in enumerate(members):
        left = members[author_id]
        right = local[author_id]
        if left["well_pair"] != right["well_pair"] or left["cell_type"] != right["cell_type"]:
            raise RuntimeError(author_id)
        rows.append(
            {
                "author_order": index,
                "author_cell_id": author_id,
                "library": left["library"],
                "well_pair": left["well_pair"],
                "cell_type": left["cell_type"],
                "local_plate": right["local_plate"],
                "local_stem": right["local_stem"],
                "local_split": right["local_split"],
                "trajectory_621": int(left["cell_type"] in TRAJECTORY),
            }
        )
    counts = {name: sum(row["cell_type"] == name for row in rows) for name in ("HSC", "MPP", "LMPP", "MEP", "MLP", "B-NK")}
    if counts != {"HSC": 180, "MPP": 183, "LMPP": 141, "MEP": 75, "MLP": 40, "B-NK": 218}:
        raise RuntimeError(counts)
    if sum(row["trajectory_621"] for row in rows) != 621:
        raise RuntimeError("621")
    return rows


def official_matrix(frame: pd.DataFrame, chrom: str, size: int) -> sparse.csr_matrix:
    n_bin = int(np.ceil(size / RESOLUTION))
    chrom_start_end = np.array([[0, n_bin]], dtype=np.int64)
    config = {"chrom_list": [chrom], "resolution": RESOLUTION}
    matrices, _cell = data2mtx(config, frame, chrom_start_end, False, 0, blacklist="")
    return matrices[0]


def build() -> None:
    started = time.time()
    rows = load_cohort()
    (ROOT / "manifests").mkdir(parents=True, exist_ok=True)
    fields = list(rows[0])
    with (ROOT / "manifests/cohort837.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    sizes = chrom_sizes()
    bins = {name: int(np.ceil(sizes[name] / RESOLUTION)) for name in CHROMS}
    code = {name: index for index, name in enumerate(CHROMS)}
    raw_dir = ROOT / "cache" / "fh_raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    matrices = {name: [None] * 837 for name in CHROMS}
    qc = []
    check_ids = []
    for plate in ("CD34-1", "CD34-2", "CD34-3"):
        for row in rows:
            if row["local_plate"] == plate and row["local_split"] == "train":
                check_ids.append(row["author_cell_id"])
                break
    events = {row["author_cell_id"]: [] for row in rows if row["author_cell_id"] in check_ids}
    for plate, path in PAIRS.items():
        wanted = {row["well_pair"]: row for row in rows if row["local_plate"] == plate}
        print(f"stream {plate} cells={len(wanted)}", flush=True)
        per_cell = {
            well: {"raw": 0, "cis": 0, "trans": 0, "non_auto": 0, "model": 0, "bins": {name: (array.array("I"), array.array("I")) for name in CHROMS}}
            for well in wanted
        }
        with gzip.open(path, "rt") as handle:
            for line in handle:
                parts = line.split()
                if len(parts) < 5:
                    continue
                well = parts[4]
                slot = per_cell.get(well)
                if slot is None:
                    continue
                slot["raw"] += 1
                left = parts[0][5:] if parts[0].startswith("hg38_") else parts[0]
                right = parts[2][5:] if parts[2].startswith("hg38_") else parts[2]
                if left not in code or right not in code:
                    slot["non_auto"] += 1
                    continue
                pos1 = int(parts[1])
                pos2 = int(parts[3])
                if left != right:
                    slot["trans"] += 1
                    continue
                slot["cis"] += 1
                if abs(pos2 - pos1) != 0 and abs(pos2 - pos1) < 2500:
                    continue
                slot["model"] += 1
                slot["bins"][left][0].append(pos1 // RESOLUTION)
                slot["bins"][left][1].append(pos2 // RESOLUTION)
                if wanted[well]["author_cell_id"] in events:
                    events[wanted[well]["author_cell_id"]].append((left, pos1, pos2))
        for well, row in wanted.items():
            slot = per_cell[well]
            for name in CHROMS:
                a, b = slot["bins"][name]
                matrix = sparse.csr_matrix((np.ones(len(a), dtype=np.float32), (a, b)), shape=(bins[name], bins[name]))
                matrix.sum_duplicates()
                matrix = matrix + matrix.T
                matrices[name][row["author_order"]] = matrix
            qc.append(
                {
                    "author_order": row["author_order"],
                    "author_cell_id": row["author_cell_id"],
                    "local_plate": plate,
                    "local_stem": row["local_stem"],
                    "local_split": row["local_split"],
                    "well_pair": well,
                    "raw_rows": slot["raw"],
                    "autosome_cis_rows": slot["cis"],
                    "autosome_trans_rows": slot["trans"],
                    "non_autosome_rows": slot["non_auto"],
                    "model_rows": slot["model"],
                    "model_matrix_sum": int(sum(matrices[name][row["author_order"]].sum() for name in CHROMS)),
                }
            )
            slot["bins"].clear()
        print(f"done {plate} {time.time()-started:.1f}s", flush=True)
    missing = [name for name in CHROMS if any(item is None for item in matrices[name])]
    if missing:
        raise RuntimeError(missing)
    for name in CHROMS:
        np.save(raw_dir / f"{name}_sparse_adj.npy", np.array(matrices[name], dtype=object), allow_pickle=True)
    qc.sort(key=lambda item: item["author_order"])
    with (ROOT / "manifests/contacts_500kb_qc.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(qc[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(qc)
    zero = [item["author_cell_id"] for item in qc if item["model_rows"] == 0]
    checks = []
    for author_id in check_ids:
        frame_rows = events[author_id]
        by_chrom = {name: [] for name in ("chr1", "chr7", "chr19")}
        for chrom, pos1, pos2 in frame_rows:
            if chrom in by_chrom:
                by_chrom[chrom].append((chrom, pos1, chrom, pos2, 1))
        order = next(row["author_order"] for row in rows if row["author_cell_id"] == author_id)
        for name in ("chr1", "chr7", "chr19"):
            frame = pd.DataFrame(by_chrom[name], columns=["chrom1", "pos1", "chrom2", "pos2", "count"])
            official = official_matrix(frame, name, sizes[name])
            mine = matrices[name][order]
            delta = official - mine
            probes = [(10, 10), (10, 11), (20, 40)]
            checks.append(
                {
                    "author_cell_id": author_id,
                    "chromosome": name,
                    "official_sum": float(official.sum()),
                    "local_sum": float(mine.sum()),
                    "max_abs": float(np.abs(delta.data).max()) if delta.nnz else 0.0,
                    "pixels": {f"{i},{j}": [float(official[i, j]), float(mine[i, j])] for i, j in probes},
                }
            )
    pair_checks = []
    manifest = json.loads((CACHE / "manifest.json").read_text())
    by_sha = {row["sha256"]: row for row in manifest["cells"]}
    handles = {plate: open(CACHE / f"{plate}.bin", "rb") for plate in PAIRS}
    n_bins = 575010
    for author_id in check_ids:
        row = next(item for item in rows if item["author_cell_id"] == author_id)
        record = by_sha.get(sha_text(row["local_stem"]))
        if record is None or row["local_split"] != "train":
            pair_checks.append({"author_cell_id": author_id, "status": "NOT_IN_TRAIN_CACHE"})
            continue
        handle = handles[record["plate"]]
        handle.seek(record["offset"])
        keys = np.fromfile(handle, dtype=np.int64, count=record["n_pairs"])
        counts = np.fromfile(handle, dtype=np.uint32, count=record["n_pairs"])
        pair_checks.append(
            {
                "author_cell_id": author_id,
                "local_stem": row["local_stem"],
                "pairstore_unique_pairs": int(record["n_pairs"]),
                "pairstore_contact_sum": int(counts.sum()),
                "pairstore_max_bin": int(max(keys.max() // n_bins, keys.max() % n_bins)) if len(keys) else -1,
                "raw_autosome_rows": next(item["autosome_cis_rows"] + item["autosome_trans_rows"] for item in qc if item["author_cell_id"] == author_id),
            }
        )
    for handle in handles.values():
        handle.close()
    payload = {
        "cells": 837,
        "trajectory_621": 621,
        "zero_model_cells": zero,
        "qc_cells": check_ids,
        "pixel_checks": checks,
        "pairstore_checks": pair_checks,
        "seconds": time.time() - started,
        "resolution": RESOLUTION,
        "bin_rule": "floor(pos/500000)",
        "diagonal_rule": "csr + transpose, matching data2mtx",
    }
    (ROOT / "results").mkdir(parents=True, exist_ok=True)
    (ROOT / "results/sparse_build.json").write_text(json.dumps(payload, indent=2))
    if zero or any(item["max_abs"] != 0.0 or item["official_sum"] != item["local_sum"] for item in checks):
        raise SystemExit("sparse parity failed")
    print("SPARSE_OK", payload["seconds"], flush=True)


if __name__ == "__main__":
    build()
