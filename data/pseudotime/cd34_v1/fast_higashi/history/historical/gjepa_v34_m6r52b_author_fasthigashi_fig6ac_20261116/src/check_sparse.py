"""Compare three locked Train cells with the official data2mtx call.

The cells are the first author-order Train cell on each plate. This pass only
keeps those wells, then checks chr1, chr7, and chr19 against the saved matrices.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "sandbox" / "Fast-Higashi"))
from fasthigashi.Fast_process import data2mtx  # noqa: E402

PAIRS = {
    "CD34-1": REPO / "data/CD34-1/hic/GSM7657704_contact_CD-HiC-0722-1.pairs.gz",
    "CD34-2": REPO / "data/CD34-2/hic/GSM7657706_contact_CD-HiC-0722-2.pairs.gz",
    "CD34-3": REPO / "data/CD34-3/hic/GSM7657708_contact_CD-HiC-0722-4.pairs.gz",
}
CACHE = REPO / "reports/gjepa_pq_p0_m5r3_real_joint_steps_20261025/cache"
SIZES = REPO / "src/third_party/arch3d/digitalcell/data/ref/hg38.chrom.sizes"
RESOLUTION = 500000
TARGETS = ("chr1", "chr7", "chr19")


def sha_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def main() -> None:
    cohort = list(csv.DictReader((ROOT / "manifests" / "cohort837.tsv").open(), delimiter="\t"))
    qc = list(csv.DictReader((ROOT / "manifests" / "contacts_500kb_qc.tsv").open(), delimiter="\t"))
    chosen = []
    seen = set()
    for row in cohort:
        if row["local_split"] == "train" and row["local_plate"] not in seen:
            seen.add(row["local_plate"])
            chosen.append(row)
    sizes = {}
    for line in SIZES.read_text().splitlines():
        name, size = line.split()[:2]
        if name in TARGETS:
            sizes[name] = int(size)
    events = {row["author_cell_id"]: [] for row in chosen}
    wells = {row["local_plate"]: row["well_pair"] for row in chosen}
    for plate, path in PAIRS.items():
        well = wells[plate]
        author = next(row["author_cell_id"] for row in chosen if row["local_plate"] == plate)
        with gzip.open(path, "rt") as handle:
            for line in handle:
                parts = line.split()
                if len(parts) < 5 or parts[4] != well:
                    continue
                left = parts[0][5:] if parts[0].startswith("hg38_") else parts[0]
                right = parts[2][5:] if parts[2].startswith("hg38_") else parts[2]
                if left != right or left not in TARGETS:
                    continue
                pos1 = int(parts[1])
                pos2 = int(parts[3])
                if abs(pos2 - pos1) != 0 and abs(pos2 - pos1) < 2500:
                    continue
                events[author].append((left, pos1, right, pos2, 1))
        print(plate, "events", len(events[author]), flush=True)
    checks = []
    for row in chosen:
        frame = pd.DataFrame(events[row["author_cell_id"]], columns=["chrom1", "pos1", "chrom2", "pos2", "count"])
        order = int(row["author_order"])
        for name in TARGETS:
            n_bin = int(np.ceil(sizes[name] / RESOLUTION))
            part = frame[frame["chrom1"] == name]
            matrices, _cell = data2mtx(
                {"chrom_list": [name], "resolution": RESOLUTION},
                part,
                np.array([[0, n_bin]], dtype=np.int64),
                False,
                0,
                blacklist="",
            )
            official = matrices[0]
            mine = np.load(ROOT / "cache" / "fh_raw" / f"{name}_sparse_adj.npy", allow_pickle=True)[order]
            delta = official - mine
            probes = {}
            for i, j in ((10, 10), (10, 11), (20, 40)):
                probes[f"{i},{j}"] = [float(official[i, j]), float(mine[i, j])]
            item = {
                "author_cell_id": row["author_cell_id"],
                "chromosome": name,
                "official_sum": float(official.sum()),
                "local_sum": float(mine.sum()),
                "max_abs": float(np.abs(delta.data).max()) if delta.nnz else 0.0,
                "pixels": probes,
            }
            checks.append(item)
            print(item["author_cell_id"], name, item["max_abs"], item["official_sum"], flush=True)
    manifest = json.loads((CACHE / "manifest.json").read_text())
    by_sha = {item["sha256"]: item for item in manifest["cells"]}
    handles = {plate: open(CACHE / f"{plate}.bin", "rb") for plate in PAIRS}
    pair_checks = []
    for row in chosen:
        record = by_sha[sha_text(row["local_stem"])]
        handle = handles[record["plate"]]
        handle.seek(record["offset"])
        _keys = np.fromfile(handle, dtype=np.int64, count=record["n_pairs"])
        counts = np.fromfile(handle, dtype=np.uint32, count=record["n_pairs"])
        qc_row = next(item for item in qc if item["author_cell_id"] == row["author_cell_id"])
        pair_checks.append(
            {
                "author_cell_id": row["author_cell_id"],
                "local_stem": row["local_stem"],
                "pairstore_unique_pairs": int(record["n_pairs"]),
                "pairstore_contact_sum": int(counts.sum()),
                "raw_autosome_rows": int(qc_row["autosome_cis_rows"]) + int(qc_row["autosome_trans_rows"]),
                "raw_rows": int(qc_row["raw_rows"]),
            }
        )
    for handle in handles.values():
        handle.close()
    payload = {"qc_cells": [row["author_cell_id"] for row in chosen], "pixel_checks": checks, "pairstore_checks": pair_checks}
    (ROOT / "results" / "sparse_parity.json").write_text(json.dumps(payload, indent=2))
    if any(item["max_abs"] != 0.0 or item["official_sum"] != item["local_sum"] for item in checks):
        raise SystemExit("parity failed")
    print("PARITY_OK", flush=True)


if __name__ == "__main__":
    main()
