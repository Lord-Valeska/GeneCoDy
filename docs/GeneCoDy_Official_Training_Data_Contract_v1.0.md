# GeneCoDy Official Training Data Contract v1.0

## 1. Authority and scope

This contract is the sole normative data specification for all functional-only, structural-only and coupled dynamical training. G06/G07 define the canonical population observations; the official functional, structural and coupled dynamics contracts define the operators and initial-state interfaces. This contract defines the observation unit, M3 examples, data roles and partition constraints. Model architecture, learned parameters, losses, solver, optimizer and schedules are governed by their respective contracts and approved configurations.

## 2. Canonical observation unit

Use the 190 existing U30D windows `U30D_000` through `U30D_189` from G06. Each is a single paired observation P_k=(X_k,C_k,s_k) with exactly 30 distinct paired GAGE-seq CD34 cells, each of weight 1/30. The cohort comprises 621 cells. Segment 0 comprises windows 0–125, segment 1 comprises windows 126–189. No window crosses the frozen gap. Realized rank-start strides are 3 (185) or 2 (3) within segments. Use the frozen memberships, not newly generated windows.

Let W_k be the author-cell-ID set for window k. For each cell c use the full RNA depth d_c^F over 27,565 RNA IDs and the official structural C1 captured-record composition p_c^S. For M=10^6:

    X_ki = M/30 * sum_{c in W_k} y_ci / d_c^F, i=1,...,2000
    C_k  = M/30 * sum_{c in W_k} p_c^S

The structural upper-domain size is 47,594,646, including diagonal, with official sparse pair IDs. RNA remains linear CPM with full denominator, not selected-panel renormalization. Structural contact CPM sums to M. Use equal-cell means rather than pooling raw depths. RNA and Hi-C must share identical IDs and weights at each k. Do not split, subsample, bootstrap, augment, impute, smooth, or reweight any window for production examples. No A/B or A1/A2 within-window splits. Missing counts are observed zeros, not evidence of biological absence.

Read through the existing official APIs:

- `data.population.official_v1.api.PopulationObservations`: `membership(k)`, `rna(k, selected_only=True)`, `hic(k, convention='C1')`.
- `data.node.official_v1.api.NodeObservations`: `expression(k)` (canonical X), gene axis and static metadata.
- `data.edge.official_v1.api.EdgeObservations`: `structural(k)` (canonical sparse contact CPM).

Use the existing frozen rank clock `s_k=(rho_center_k-rho_center_0)/(rho_center_189-rho_center_0)`. No physical-time claim, no per-trajectory time normalization, no re-estimation of pseudotime.

## 3. M3 trajectory and supervision

An M3 example consists of six ordered canonical window indices J=(k0,k1,k2,k3,k4,k5), within 0..189, with 2 <= k_(j+1)-k_j <= 10 for each of the five intervals. Intervals may vary independently within and between examples. All times are the actual canonical s values, not uniform substitutes or locally normalized time. The approved finite trajectory pools and validation examples are specified in Section 5; do not generate additional trajectories without an explicit amendment.

- The first three complete paired observations are conditioning; the final three complete paired observations are forecast targets. The six supervision observations are exactly these same six windows; there is no independent second panel at a timepoint. Context observations also serve as their own supervision targets.
- Under the current official coupled operator, X(s0) is the first RNA observation directly; RNA observations at positions 1 and 2 supervise the trajectory, not the initializer. Z(s0) is inferred from the three conditioning contacts and their times by the official structural encoder. The remaining three observations never enter the initializer, RHS, resets or teacher forcing. Their times may be known.
- Integrate a single continuous path to all six observation times, using the same model throughout. Native and coupled comparisons use the same manifest, times, memberships and targets. All dynamical training is M3; no M1/M2 alternatives.
- RNA s0 prediction equals its target by construction. The data protocol retains all six targets; the choice of functional objective is governed separately. If forward KL is subsequently approved, the initial RNA term is exactly zero using the zero-mass convention, not an infinity or a reason to smooth observations.

## 4. Gap and trajectory overlap

No pseudobulk aggregates cells across the frozen gap. The dynamical system evolves continuously across it using its existing vector field, actual rank-clock interval and no state reset, gap-specific operator, inserted observation or fabricated supervision. The approved training manifest must include cross-gap trajectories spanning both sides of the gap, including trajectories whose forecast portion crosses it. The solver must meet the approved numerical accuracy gates on these intervals before training. Supervision exists only at actual observation times. The observed endpoints constrain the integrated evolution; they do not uniquely identify the interior dynamics.

Canonical windows intentionally overlap in cell membership. Within-trajectory and within-partition overlap is allowed and retained; this is distinct from within-window splitting. Record the shared cells between each forecast window and the union of the three conditioning windows. Report forecast horizons separately and do not describe overlapping examples as independent replicates or all forecasts as independent-cell predictions.

## 5. Partition and evaluation requirements

Use forecast-cell holdout (FCELL), separately within each of the three development folds below. Let V_f be the union of the author-cell IDs of all forecast windows in that fold's validation examples, and T_f the union of author-cell IDs in all six windows of every training example. Require T_f intersect V_f = empty. Conditioning windows may be shared between training and validation if this condition holds. Validation contexts may share cells with their own forecast windows because canonical pseudobulks overlap. Never split or reweight a window. A validation forecast window cannot occur in any training role; an exact validation trajectory cannot occur in training.

The approved finite M3 pools are the following manifests. Each fold has three validation examples; the two additional examples are the central example shifted by -1 and +1 in all six indices. Every index denotes a full canonical window.

| Fold | Central validation (conditioning / forecast) | Training trajectories | Forecast cells held out | Cross-gap training trajectories |
|---|---|---:|---:|---:|
| early0 | 25,29,34 / 38,43,48 | 1020 | 66 | 517 |
| middle0 | 65,69,74 / 78,83,88 | 855 | 66 | 352 |
| middle1 | 133,137,142 / 147,151,157 | 1024 | 65 | 517 |

- `data/training/official_v1/m3_fcell_early0.json` SHA256 `72ab22a5fa208b70ecfbc327bbcbbffd3fcd9ce2261391c12bda15aef373a03a`.
- `data/training/official_v1/m3_fcell_middle0.json` SHA256 `0d905ce1923cc0508416633062189185a87694cde7f887345489ab2470249064`.
- `data/training/official_v1/m3_fcell_middle1.json` SHA256 `2d615eb504bb2bebec47304d95c6239f9bf5cd9e951012347cf2f304d748e9a7`.

The three folds are separately trained and evaluated. No weight or optimizer-state transfer between folds. Native and coupled comparisons use the same fold manifest. Train-only statistics and initialization must exclude held-out forecast cells: do not initialize from a historically trained checkpoint unless its complete training provenance is proven compatible with the current fold. Validation may select checkpoints only under an approved protocol. Report forecast horizons and folds separately, as well as same-segment and cross-gap training fit. The gap interior is unobserved; these folds do not provide independent gap validation. Shared upstream pseudotime and gene selection preclude claims of an independent biological cohort. These are development folds, not a sealed test. Temporal bracketing and coarse distribution diagnostics do not establish identical distributions. No full-cohort refit without separate approval.

The manifests specify the eligible finite training pools, not their sampling probabilities, epoch composition or optimizer schedule. Cross-gap examples are overrepresented in the enumerated pools; the approved G09E3 training configuration must determine weights/sampling and solver settings before training. Do not silently assume uniform sampling over pool entries.

## 6. Manifest and mandatory preflight

The versioned manifests in Section 5 are immutable. Each contains source commit and data hashes, canonical window ID, segment, actual s, ordered author IDs/API indices and equal weights, role membership flags, ordered six-window trajectories, times, crossing position, and forecast-context cell overlap. The first three positions are conditioning and the last three are forecast. The trajectory ID contains all six window indices; fold identity is recorded separately. Actual integration intervals are consecutive differences of recorded times. Read canonical values through the official APIs; do not duplicate large observation payloads.

Before training, verify all of the following:

1. Canonical 621-cell axis, 190 windows, 5,700 membership rows, exactly 30 distinct paired IDs and equal weights per window, segment counts 126/64; gene and structural axes and exact RNA/Hi-C membership identity. RNA uses full-denominator equal-cell CPM; C1 upper-domain contact mass closes to M. Compare stored RNA CPM and population API at their declared precision.
2. Each approved manifest satisfies FCELL against the union of all validation forecast cells, complete window membership, chronological six-point M3 examples, variable index intervals 2–10, and required cross-gap paths. All counts match Section 5; no implicit split or extra direction variants.
3. Future observation values cannot enter the initializer or RHS. The initial RNA tensor exactly equals the first observation in the chosen representation. Both native and coupled experiments consume the same manifest.
4. Validate numerical integration, including cross-gap intervals, under the approved solver configuration. Any failed gate blocks execution; no silent changes to data, model, split, spacing, objective or solver.

## 7. Contract status and canonical sources

The observation unit, M3 roles, variable intervals, continuous gap integration, FCELL folds and finite manifests above are binding. Training sampling probabilities, numerical settings, objective and optimization configuration require separate approval. This contract does not authorize training or data regeneration.

Canonical sources: `data/population/official_v1/windows.tsv`, `data/population/official_v1/weights.tsv`, and the official population, node and edge APIs named in Section 2. At source commit `8ceb2333975d4cb90c001755238d8e8f775da816`, the window and membership Git blobs are respectively `3b7c565fc7b131939caca14d40e6ff7dfa92e1cf` and `a6fe6d20870cbd7e866750ccdbf05dcf587d74ac`. Any change to this contract requires explicit owner approval.
