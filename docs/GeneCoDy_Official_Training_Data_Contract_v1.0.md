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

For start index k and positive integer spacing d, the ordered six canonical window indices are J=(k,k+d,k+2d,k+3d,k+4d,k+5d), within 0..189. The spacing, eligible starts and partition assignments must be explicitly approved and recorded in a versioned manifest before training. No particular spacing or partition is authorized by this contract at present. All times are the actual canonical s values, not uniform substitutes or locally normalized time.

- The first three complete paired observations are conditioning; the final three complete paired observations are forecast targets. The six supervision observations are exactly these same six windows; there is no independent second panel at a timepoint. Context observations also serve as their own supervision targets.
- Under the current official coupled operator, X(s0) is the first RNA observation directly; RNA observations at positions 1 and 2 supervise the trajectory, not the initializer. Z(s0) is inferred from the three conditioning contacts and their times by the official structural encoder. The remaining three observations never enter the initializer, RHS, resets or teacher forcing. Their times may be known.
- Integrate a single continuous path to all six observation times, using the same model throughout. Native and coupled comparisons use the same manifest, times, memberships and targets. All dynamical training is M3; no M1/M2 alternatives.
- RNA s0 prediction equals its target by construction. The data protocol retains all six targets; the choice of functional objective is governed separately. If forward KL is subsequently approved, the initial RNA term is exactly zero using the zero-mass convention, not an infinity or a reason to smooth observations.

## 4. Gap and trajectory overlap

No pseudobulk aggregates cells across the frozen gap. The dynamical system evolves continuously across it using its existing vector field, actual rank-clock interval and no state reset, gap-specific operator, inserted observation or fabricated supervision. The approved training manifest must include cross-gap trajectories spanning both sides of the gap, including trajectories whose forecast portion crosses it. The solver must meet the approved numerical accuracy gates on these intervals before training. Supervision exists only at actual observation times. The observed endpoints constrain the integrated evolution; they do not uniquely identify the interior dynamics.

Canonical windows intentionally overlap in cell membership. Within-trajectory and within-partition overlap is allowed and retained; this is distinct from within-window splitting. Record the shared cells between each forecast window and the union of the three conditioning windows. Report forecast horizons separately and do not describe overlapping examples as independent replicates or all forecasts as independent-cell predictions.

## 5. Partition and evaluation requirements

The specific split, fold boundaries, spacing, and trajectory manifest are pending scientific approval. They must be added to this contract before training begins; do not use any implicit default, previous split, or agent-selected alternative.

- Assign complete windows to partitions; never split their cell memberships. For each approved fold, the union of author-cell IDs across all training inputs and targets must be disjoint from the union across all validation inputs and targets (and any separately designated test partition). Check exact memberships, not only window IDs. If necessary exclude overlapping boundary windows whole.
- All six windows of a trajectory belong to the same approved eligible partition block. No excluded window may enter an example. Training includes cross-gap examples as specified in Section 4.
- Evaluate distribution shift across candidate partitions before selection, including pseudotime and cell-type coverage, modality distributions, and usable trajectory counts. A cell-disjoint temporal split need not be in-distribution; distinguish interpolation from extrapolation and label any held-out-region shift. Do not select split boundaries using model prediction performance.
- Training-derived initialization, scaling, fit statistics and learned weights must not use validation observations. Validation may select checkpoints only under an approved protocol. A fold's held-out observations may not be reused as training inputs or targets in that fold. Shared upstream pseudotime and gene selection mean downstream held-out-observation validation is not an independent biological cohort. Do not claim an untouched test or independent gap validation without a suitable held-out design.
- Native and coupled baselines must use identical splits and sample manifests. Report results by horizon and segment, and distinguish cross-gap from same-segment trajectories. Report the gap's position in crossing trajectories and whether the results are training fit or validation. No full-cohort refit without separate approval.

## 6. Manifest and mandatory preflight

After the split and spacing are approved, create a single immutable versioned manifest per approved fold. Record source commit and payload hashes; canonical window ID, segment, actual s, ordered 30 author IDs/API indices and equal weights; partition; ordered six windows/times and context/forecast roles; cross-gap flag and crossing interval; forecast-context membership overlap. Stable trajectory identity includes the spacing and start index, with fold identity recorded separately. Use the existing APIs and read-only membership tables; no duplicate large observation payloads are required for the manifest.

Before training, verify all of the following:

1. Canonical 621-cell axis, 190 windows, 5,700 membership rows, exactly 30 distinct paired IDs and equal weights per window, segment counts 126/64; gene and structural axes and exact RNA/Hi-C membership identity. RNA uses full-denominator equal-cell CPM; C1 upper-domain contact mass closes to M. Compare stored RNA CPM and population API at their declared precision.
2. The approved manifest satisfies exact cell disjointness across partitions, complete window membership, chronological six-point M3 examples, approved spacing and block eligibility, and required cross-gap paths. All counts match the approved configuration; no implicit split or extra direction variants.
3. Future observation values cannot enter the initializer or RHS. The initial RNA tensor exactly equals the first observation in the chosen representation. Both native and coupled experiments consume the same manifest.
4. Validate numerical integration, including cross-gap intervals, under the approved solver configuration. Any failed gate blocks execution; no silent changes to data, model, split, spacing, objective or solver.

## 7. Contract status and canonical sources

The observation unit, M3 roles, continuous gap integration and partition requirements above are binding. Concrete spacing, split, fold boundaries and manifest are not yet approved. This contract does not authorize training or data regeneration.

Canonical sources: `data/population/official_v1/windows.tsv`, `data/population/official_v1/weights.tsv`, and the official population, node and edge APIs named in Section 2. At source commit `8ceb2333975d4cb90c001755238d8e8f775da816`, the window and membership Git blobs are respectively `3b7c565fc7b131939caca14d40e6ff7dfa92e1cf` and `a6fe6d20870cbd7e866750ccdbf05dcf587d74ac`. Any change to this contract requires explicit owner approval.
