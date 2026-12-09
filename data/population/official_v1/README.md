# Official population observations

Read the Population Observation Contract before use. From the repository root, with `PYTHONDONTWRITEBYTECODE=1`:

```python
from data.population.official_v1.api import PopulationObservations
p = PopulationObservations('/data/projects/VirtualGenome/GeneCoDy')
indices, weights = p.membership(0)
r = p.rna(0, selected_only=True)
h = p.hic(0)
# Primary distributions: r['p_equal'], h['p_equal']; p_pool sensitivity.
```

Population index is 0..189. `windows.tsv` contains the exact accepted U30D metadata; `weights.tsv` the exact accepted memberships. No alternative active windows, no dense contact matrices. RNA selected view is not renormalized. Hi-C weighted mass4 divided by four is weighted contact mass; weighted depth is not total raw window count. Archive provenance is immutable, not used by the runtime API. No `__pycache__` writes into official directories; use Python -B. No automatic Git commit/push/publication.
