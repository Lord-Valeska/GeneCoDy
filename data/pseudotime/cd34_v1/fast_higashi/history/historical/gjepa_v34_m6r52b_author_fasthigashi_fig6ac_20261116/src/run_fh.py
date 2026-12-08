"""Run the locked Fast-Higashi decomposition on the 837-cell 500 kb matrices.

Labels stay out of the pickle. The output vector is the author key
embed_l2_norm_correct_coverage_fh, with QC order restored.
"""

from __future__ import annotations

import csv
import json
import os
import pickle
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "sandbox" / "pydeps"))
sys.path.insert(0, str(ROOT / "sandbox" / "Fast-Higashi"))

_np_load = np.load


def _load_compat(*args, **kwargs):
    if "allow_pickle" in kwargs:
        return _np_load(*args, **kwargs)
    try:
        return _np_load(*args, **kwargs)
    except ValueError as exc:
        if "allow_pickle" not in str(exc):
            raise
        kwargs["allow_pickle"] = True
        return _np_load(*args, **kwargs)


np.load = _load_compat

from fasthigashi.FastHigashi_Wrapper import FastHigashi  # noqa: E402


def main() -> None:
    started = time.time()
    log_path = ROOT / "logs" / "fast_higashi.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log = log_path.open("a")

    def say(message: str) -> None:
        line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {message}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    import torch

    say(f"torch={torch.__version__} cuda={torch.cuda.is_available()} numpy={np.__version__}")
    say(f"device_count={torch.cuda.device_count()} opt_einsum_target={ROOT / 'sandbox' / 'pydeps'}")
    say("numpy.load allow_pickle fallback is a 1.26 compatibility adapter")
    cohort = list(csv.DictReader((ROOT / "manifests" / "cohort837.tsv").open(), delimiter="\t"))
    if len(cohort) != 837:
        raise RuntimeError(len(cohort))
    meta = ROOT / "cache" / "fh_meta"
    work = ROOT / "cache" / "fh_work"
    raw = work / "raw"
    meta.mkdir(parents=True, exist_ok=True)
    raw.mkdir(parents=True, exist_ok=True)
    source = ROOT / "cache" / "fh_raw"
    for name in [f"chr{i}" for i in range(1, 23)]:
        src = source / f"{name}_sparse_adj.npy"
        dst = raw / f"{name}_sparse_adj.npy"
        if not src.exists():
            raise RuntimeError(src)
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(src)
    frame = pd.DataFrame({"placeholder": np.ones(837, dtype=np.float64), "cell_id": [row["author_cell_id"] for row in cohort]})
    if "cell_type" in frame.columns:
        raise RuntimeError("label leak")
    with (meta / "label_info.pickle").open("wb") as handle:
        pickle.dump(frame, handle, protocol=4)
    config = {
        "chrom_list": [f"chr{i}" for i in range(1, 23)],
        "resolution": 500000,
        "resolution_fh": [500000],
        "temp_dir": str(work),
        "data_dir": str(meta),
        "genome_reference_path": str(ROOT / "cache" / "hg38.chrom.sizes"),
    }
    sizes = ROOT / "cache" / "hg38.chrom.sizes"
    if not sizes.exists():
        source_sizes = Path("/data/projects/VirtualGenome/Virtual-Genome/src/third_party/arch3d/digitalcell/data/ref/hg38.chrom.sizes")
        kept = []
        for line in source_sizes.read_text().splitlines():
            if line.split()[0] in set(config["chrom_list"]):
                kept.append(line)
        sizes.write_text("\n".join(kept) + "\n")
    config_path = ROOT / "configs" / "fasthigashi_837.json"
    config_path.write_text(json.dumps(config, indent=2))
    result_dir = ROOT / "results" / "fh_fit"
    result_dir.mkdir(parents=True, exist_ok=True)
    say("construct FastHigashi off_diag=100 filter=False do_conv=False do_rwr=True do_col=False no_col=False")
    model = FastHigashi(
        config_path=str(config_path),
        path2input_cache=str(work),
        path2result_dir=str(result_dir),
        off_diag=100,
        filter=False,
        do_conv=False,
        do_rwr=True,
        do_col=False,
        no_col=False,
    )
    say(f"selected_device={model.device} gpu_id={model.gpu_id}")
    model.prep_dataset(batch_norm=True)
    say(f"final_do_col={model.final_do_col} good_qc_num={model.good_qc_num}")
    model.run_model(dim1=0.6, rank=64, n_iter_parafac=1, tol=1e-5, extra="r52b837")
    if torch.cuda.is_available():
        say(f"peak_allocated_bytes={torch.cuda.max_memory_allocated()}")
    store = model.fetch_cell_embedding(final_dim=64, restore_order=True)
    key = "embed_l2_norm_correct_coverage_fh"
    if key not in store:
        raise RuntimeError(sorted(store))
    embedding = np.asarray(store[key], dtype=np.float64)
    if embedding.shape[0] != 837 or not np.isfinite(embedding).all():
        raise RuntimeError(embedding.shape)
    cell_ids = np.asarray([row["author_cell_id"] for row in cohort])
    np.savez(
        ROOT / "results" / "fh_computed_embedding.npz",
        embeddings=embedding,
        cell_ids=cell_ids,
        source=np.asarray(["r52b_fasthigashi_fit"] * 837),
        embedding_key=np.asarray(key),
        commit=np.asarray("71182a9bdee2b96cd1676e1448285c5705a354e7"),
        rank=np.asarray(64),
        final_do_col=np.asarray(bool(model.final_do_col)),
        good_qc_num=np.asarray(int(model.good_qc_num)),
    )
    qc = np.load(work / "qc.npy")
    reorder = np.load(work / "reorder.npy")
    with (ROOT / "manifests" / "fast_higashi_fit_cells.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["author_order", "author_cell_id", "cell_type", "local_split", "qc_pass", "packed_position"],
            delimiter="\t",
        )
        writer.writeheader()
        inverse = np.empty(len(reorder), dtype=np.int64)
        inverse[reorder] = np.arange(len(reorder))
        for row in cohort:
            order = int(row["author_order"])
            writer.writerow(
                {
                    "author_order": order,
                    "author_cell_id": row["author_cell_id"],
                    "cell_type": row["cell_type"],
                    "local_split": row["local_split"],
                    "qc_pass": int(qc[order] > 0),
                    "packed_position": int(inverse[order]),
                }
            )
    say(f"embedding {embedding.shape} seconds={time.time()-started:.1f}")
    log.close()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        (ROOT / "logs").mkdir(parents=True, exist_ok=True)
        text = traceback.format_exc()
        (ROOT / "logs" / "errors.log").open("a").write(text)
        (ROOT / "results").mkdir(parents=True, exist_ok=True)
        (ROOT / "results" / "fit_error.txt").write_text(text)
        raise
