# Functional Dynamics v2.0 · X3 / A1

The [contract](../../../docs/GeneCoDy_Official_Functional_Dynamics_Contract_v2.0.md) defines the standalone model. It shares the static graph decoder and native field with `../official_v1`. There is no runtime dependency on a transfer branch, job directory, environment-selected experiment arm or previous checkpoint.

## Install and check

Run from the repository root with Python 3.11 or 3.12. Install a PyTorch 2.6.0 wheel for the intended device first. The original GPU runs used CUDA 12.4. The regression suite runs on CPU, reads the three installed FCELL manifests and uses a small synthetic graph. It does not read private RNA.

```bash
python -m pip install -r models/functional/official_v2/requirements.txt
OMP_NUM_THREADS=1 python -m unittest -v models.functional.official_v2.test_x3
```

For the real model, restore the three existing LFS objects and check the pinned dependencies. A pointer alone fails validation. Use the original CD34 repository assets. Keep the Git LFS attributes intact.

```bash
git lfs pull --include="data/functional/cd34_2000_v1/graph.h5,data/node/official_v1/genomic.npy,data/node/official_v1/functional_extra.npy"
sha256sum -c models/functional/official_v2/inputs.sha256
python -c 'from models.functional.official_v2 import load_functional; fi, m = load_functional("."); print(m.n, sum(p.numel() for p in m.parameters()))'
```

Expected counts are 2,000 genes and 451,566 trainable parameters. Static binding never constructs a population expression cache or opens contact observations. For training or scoring the original external GSE238001 RNA H5AD must be present at the path defined by `data.population.official_v1.api.RNA`. The population API checks identifiers and full-depth counts.

## Inference with a local checkpoint

Use a dedicated deterministic process. Set `CUBLAS_WORKSPACE_CONFIG=:4096:8` before starting Python on CUDA and expose only the assigned idle GPU. No command here selects or starts a GPU job.

```python
from pathlib import Path
import torch
from models.functional.official_v2 import load_functional, load_checkpoint, forecast
from models.functional.official_v2.data import Fold

torch.use_deterministic_algorithms(True)
torch.backends.cuda.matmul.allow_tf32 = False
torch.backends.cudnn.allow_tf32 = False

def predict(repo, checkpoint, expected_sha256, device="cpu"):
    inputs, model = load_functional(repo, device)
    fold = Fold(Path(repo), "middle0")
    load_checkpoint(model, checkpoint, fold=fold.fold, sha256=expected_sha256)
    model.eval().requires_grad_(False)
    x = fold.read(inputs, device, phase="train")
    h = (20, 22, 31)
    path = forecast(model, [x[j] for j in h], fold.t, h, end=34)
    return model.split(path)
```

This returns expression `[4, 2000]` and latent attributes `[4, 2000, 8]` at indices 31–34. Supply three observed FP32 CPM vectors in graph order directly if using the standalone field without the RNA reader. Use the original clock from `inputs.progress().tolist()` and absolute indices. `model.initial(xs, times_at_three_observations)` returns the packed state. `model(state)` computes its autonomous derivative. `integrate` retains gradients. `forecast` validates the coarse trajectory against an independently integrated, nested refined grid. Neither uses observations after the third window.

## Training and frozen scoring

For a separately authorized fit, call `training.fit(inputs, fold, new_external_directory, device)` with a `FunctionalInputs` instance from `load_functional` and a `Fold` for early0, middle0 or middle1. The reference implementation uses one fresh initialization and the fixed 2,000-step schedule. Training reads only training cells. It records local audit ledgers and private snapshots. Wait for successful exit and `complete.json` before scoring. Preserve incomplete runs separately.

In a fresh deterministic process use `load_checkpoint` with the matching fold and the verified digest of `private/checkpoint_2000.pt`. Confirm the returned parameter digest against the receipt. Call `evaluation.evaluate(model.eval().requires_grad_(False), inputs, fold)` to score the training bands and held forecasts. It checks endpoint identity before the held read. S/M/L/F use training endpoints. Held slices use target distance. The `/all9` panels require all nine targets to be in one band. The implementation reports validated coarse scores. The [archived development ledgers](https://github.com/Lord-Valeska/GeneCoDy/blob/3bd19bca57261a8e4c91907070ea3416aae0ed9f/transfer/G09F7C/Functional_v2_Closeout_CN.md) include the original checkpoint identities, both grid summaries and separate gene-attribution results.

These endpoints are fold-specific. Retain the v1 package for coupled calls and G09E4D checkpoints. No release command retrains a model or publishes data.
