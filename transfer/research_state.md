# GeneCoDy research state

Updated 2027-01-02 · [Published baseline](https://github.com/Lord-Valeska/GeneCoDy/commit/a364e1622864510d1600ba5cfe89d18f2dbeaf90) · [Transfer directory](./)

**G09G8 returned · G09G8_BLOCKED · review pending.** [Execution](./structural/G09G8/GeneCoDy_G09G8_Execution_v1.zip) · [Results](./structural/G09G8/GeneCoDy_G09G8_return_v1.zip) · [SHA-256](./structural/G09G8/GeneCoDy_G09G8_return_v1.zip.sha256)

2027-01-02 · The approved design supersedes the earlier middle0 proposal. Train all three full architectures from scratch on middle1, with no checkpoint input, an empty Adam state and EMA initialized from each fresh encoder. Keep G7_R1 initialization and loss. A has 96 memory attributes, B adds a direct velocity projection and C also adds a state-dependent rotation. Match the original 1,000 base updates (2,000 paths and 115,221 supervised future points per arm). Use three idle H100s among physical GPUs 4–7 in parallel, reserving the remaining card for Chromocon through evaluation. Evaluate only the frozen endpoints after the joint training audit. Compare each arm against the corresponding G7_R1 continuation and G6-C1000 on the same histories, including distinct start times, short internal change, nine-target detrended variation, long and very long displacement and full KL. No other run or contract change. Execution SHA-256 `ed0f0100dea02802067ea1a07e9bfb674e2f550cd47f2bd8cb439564ef1710e2`.

**G09G7_R1 returned · G09G7_R1_EXECUTION_PASS · accepted. No arm met all local criteria.** [Execution](./structural/G09G7/GeneCoDy_G09G7_R1_Execution_v1.zip) · [Results](./structural/G09G7/GeneCoDy_G09G7_R1_return_v1.zip) · [SHA-256](./structural/G09G7/GeneCoDy_G09G7_R1_return_v1.zip.sha256)

2027-01-02 · [Review (CN)](./structural/G09G7/G09G7_R1_Review_CN.md) · [Metrics](./structural/G09G7/G09G7_R1_metrics.csv) · [Deltas](./structural/G09G7/G09G7_R1_deltas.csv) · [Motion](./structural/G09G7/G09G7_R1_motion.csv) · [Paired contrasts](./structural/G09G7/G09G7_R1_paired.csv) · [Trends](./structural/G09G7/G09G7_R1_trends.csv) · [Target contrasts](./structural/G09G7/G09G7_R1_target_contrasts.csv) · [Initial rates](./structural/G09G7/G09G7_R1_rates.csv) · [Training](./structural/G09G7/G09G7_R1_training.csv) · [Timing](./structural/G09G7/G09G7_R1_timing.csv)

All three arms passed the matched C600 restore, 400-update continuation and terminal two-grid checks. A raised short displacement but lost short and nine-target centered skill. B improved all 52 short centered scores relative to A and G6-C1000, yet its +0.0154% path mean became −0.0696% by distinct t2 and −0.1818% pooled. Long displacement fell to 49.866%. C led on long/very-long displacement (54.728%/60.006%) and nine-target centered skill (1.844%), but short centered was −0.104%, full KL rose 0.000632 versus G6-C1000 and detrended nine-target skill was 0.0055%. Single-seed middle1 development interpolation. Favor C for whole-path replication and keep B for short horizons. No adoption. Proposed G09G8 would rebuild a shared G6-C600 parent from middle0 training data only, then compare baseline, B and C. No middle0 very-long held support. Await approval. No launch, main or contract changes.

2027-01-02 · [G7 blocked-run review](./structural/G09G7/G09G7_Blocked_Review_CN.md). All three private tracebacks confirm augmented history at restore.py line 92, after C600 restore and before any new updates or held-out evaluation. The original combined check did not identify the failing component. R1 records independent history differences and separately requires exact inherited U, Y and scores on each matched input, plus finite nonzero V. No change to the ODE, numerical tolerances, optimizer, paired schedule, GPU reservation or evaluation. No server rerun yet at issue. SHA-256 `1896761bd9316910b5881a0c9bad832964be26282e17c3435a304280c5f79339`.

**G09G7 returned · G09G7_BLOCKED · preflight reviewed.** [Execution](./structural/G09G7/GeneCoDy_G09G7_Execution_v1.zip) · [Results](./structural/G09G7/GeneCoDy_G09G7_return_v1.zip) · [SHA-256](./structural/G09G7/GeneCoDy_G09G7_return_v1.zip.sha256)

2027-01-01 · Approved G09G7 structural continuation. A adds 64 signed memory attributes to the existing 32. B adds a direct projection into the U derivative. C also adds a state-dependent skew term for the new attributes. All resume G6-C600 including the inherited Adam, EMA and scale tensors. Run matched steps 601–1000 with unchanged G6-C objective, 45,900 supervised future points per arm, three parallel H100s among physical 4–7, leaving one for Chromocon at all times. Evaluate only the terminal checkpoints after all training audits, including exact trend and detrended moments. Reuse archived G6-C1000 as the reference. Supersedes the pending proposals below. No main, Functional, coupled or contract changes. Execution SHA-256 `c5f685d90f87ec38e12c7b02f4c801b888530da6b90777bf918af8c026421a34`.

**G09G6 returned · G09G6_EXECUTION_PASS · accepted. Short internal criterion unmet.** [Execution](./structural/G09G6/GeneCoDy_G09G6_Execution_v1.zip) · [Results](./structural/G09G6/GeneCoDy_G09G6_return_v1.zip) · [SHA-256](./structural/G09G6/GeneCoDy_G09G6_return_v1.zip.sha256)

2027-01-01 · [G09G6 review](./structural/G09G6/G09G6_Review_CN.md) · [Curves](./structural/G09G6/G09G6_curves.png) · [Metrics](./structural/G09G6/G09G6_metrics.csv) · [Deltas](./structural/G09G6/G09G6_deltas.csv) · [Paired](./structural/G09G6/G09G6_paired.csv) · [Motion and lags](./structural/G09G6/G09G6_motion.csv) · [Training](./structural/G09G6/G09G6_training.csv) · [Rates](./structural/G09G6/G09G6_rates.csv) · [Timing](./structural/G09G6/G09G6_timing.csv)

Both G5 checkpoints resumed at 200 and completed 800 more updates each. Receipts and paired evaluation records passed. On middle1, held displacement rose from 22.273 to 37.363% for B and from 22.962 to 40.408% for C. At 1000 the nine-window centered scores reached 1.452 and 1.730%. B led short multi-target displacement (0.104 vs −0.339%). C led long and very long displacement (53.632 and 58.779%). Short centered skill stayed negative at every checkpoint in both arms. C1000 short centered cosine reached 0.0074 but skill was −0.124%. Its short training score was 2.909% across 12 paths and 0.437% on the ten within-segment paths. Optimization continued, with inconsistent late local gains. Training throughput rose 1.68× by updates, evaluation throughput 1.88× with a third GPU (1.26× per GPU-hour). Estimated phase total 11.40 h.

2027-01-01 · [G6 supplemental Structural ODE analysis](./structural/G09G6/G09G6_Structural_ODE_CN.md) · [Linear bounds](./structural/G09G6/G09G6_linear_bounds.csv) · [Weights](./structural/G09G6/G09G6_linear_weights.csv) · [Amplitude](./structural/G09G6/G09G6_amplitude.csv) · [Lag RMS](./structural/G09G6/G09G6_lag_rms.csv)

C1000 nine-target predictions have at least 95.7% of their centered energy in linear trends in pseudotime, versus at most 82.6% of the measured energy. The corresponding predictions on all ten within-segment short training paths are at least 98% linear individually. The best retrospective nonnegative scalar per path raises short held centered skill only from −0.124% to +0.116%. These bounds concern decoded profiles on the evaluated panels. They do not establish that all measured fluctuations are learnable. Both grids checked using the existing moments. The six-window loss proposal below is deferred. A new proposal would compare expanded memory, a direct velocity residual and a state-dependent change of direction. No follow-up is approved or running. No changes to main or contracts.

Earlier proposal · Use C1000 as a matched research comparator and keep B1000 for short displacement. Proposed G09G7 awaits approval. Resume C600 for a matched 400-step test of an additional within-segment six-window centered loss on the same uninterrupted paths. Reuse C1000 and evaluate the new endpoint once. No new run, contract promotion, Functional, coupled or main change.

2027-01-01 · The approved training-duration study supersedes the joint initializer proposal for G6. Resume G5-B and G5-C at step 200 with the original Adam and EMA states. Train through 1000, adding 91,800 supervised future points per arm. Compare fixed step 100, 200, 400, 600, 800 and 1000 on identical 48 train and 848 held paths per arm. Reuse the accepted step-200 results. Preserve both grids and all gates. Reduce repeated score computations and use two idle H100s among physical GPUs 4–7 for training with an optional third for frozen evaluation. Preserve Chromocon. No main, Functional, coupled or contract changes. Execution SHA-256 `4d6ff24414171f1be4339e74b9f96e9f4f0ef51ad7e87abf04f71bcf158360c8`.

**G09G5 returned · G09G5_EXECUTION_PASS · accepted.** [Execution](./structural/G09G5/GeneCoDy_G09G5_Execution_v1.zip) · [Results](./structural/G09G5/GeneCoDy_G09G5_return_v1.zip) · [SHA-256](./structural/G09G5/GeneCoDy_G09G5_return_v1.zip.sha256)

2027-01-01 · [G09G5 review](./structural/G09G5/G09G5_Review_CN.md) · [Main](./structural/G09G5/G09G5_metrics.csv) · [Paired](./structural/G09G5/G09G5_paired.csv) · [Local](./structural/G09G5/G09G5_local.csv) · [Motion](./structural/G09G5/G09G5_motion.csv) · [Channel decomposition](./structural/G09G5/G09G5_channels.csv) · [Exploratory projection](./structural/G09G5/G09G5_projection.csv)

Both 200-update runs and the numerical checks passed. G5-C (signed changes) improved short training fit and short displacement direction versus G2-C and G5-B (current level) on all 86 held histories. Short displacement reached +0.065% by history but −0.299% by distinct start. All 52 multi-target histories remained negative (−0.710% mean). Their centered cosine was −0.0244 vs B −0.0209. Nine-target centered skill was 1.211% vs B 1.300%, with only 1/848 wins. Long / very long skill was 34.826 / 33.974% vs B 33.475 / 34.942% and G2-C 33.092 / 33.242%. The per-gene total contact component accounted for 78% of the very-long decline vs B. Retain G2-C as reference. A proposed G6 joint level and slope initializer awaits approval. No new run or contract, Functional, coupled or main change.

2026-12-31 · Approved middle1 comparison. A reuses G2-C and its archived local and motion evaluations. Train B (duplicated current profile) and C (two signed profile changes divided by the actual intervals) on two idle physical GPUs among 4–7, preserving Chromocon. Both add a zero-initialized 44-to-32 linear map to gene memory before tanh, use train-only channel RMS, and retain the original G2-C rates, free rollout, loss and 200-step plan. Require both arms to pass before held-out evaluation. Prioritize short multi-target and within-block direction and skill, with long and very long accuracy and full KL checks. No Functional, coupled, contract or main changes. Execution SHA-256 `29d89980a7ffab5d59d4636d5d0c142d57e7eb1820ef7b9b1cc271b65515b428`.

**G09G4 returned · G09G4_EXECUTION_PASS · accepted.** [Execution](./structural/G09G4/GeneCoDy_G09G4_Execution_v1.zip) · [Results](./structural/G09G4/GeneCoDy_G09G4_return_v1.zip) · [SHA-256](./structural/G09G4/GeneCoDy_G09G4_return_v1.zip.sha256)

2026-12-31 · [G09G4 review](./structural/G09G4/G09G4_Review_CN.md) · [Main](./structural/G09G4/G09G4_metrics.csv) · [Paired](./structural/G09G4/G09G4_paired.csv) · [Local](./structural/G09G4/G09G4_local.csv) · [Motion](./structural/G09G4/G09G4_motion.csv) · [Rates](./structural/G09G4/G09G4_rates.csv)

G4-B passed execution but missed both short training and local generalization criteria. Keep G2-C. At t2, the second half of memory moved 4.23 times as fast by mean RMS derivative on 134 matched paths. Held short displacement improved from −0.588% to −0.488% through smaller predictions (+0.126 pp magnitude, −0.026 pp alignment). Short centered skill fell from −0.306% to −0.350%, with negative cosine on all 52 eligible histories in both arms. Nine-window centered skill fell from 1.177% to 1.086% on 848/848 histories. Long displacement fell from 33.092% to 32.427%, very long held near 33.24%. Single-seed middle1 development interpolation. G5 proposal pending approval to test signed observed contact differences in memory initialization against an equal-size level input. No G5 launch, Functional, coupled, contract or main change.

2026-12-31 · G4-A reuses the G2-C control. Train only G4-B on middle1, from the same fresh initialization, architecture and 200-update plan as G2-C. Change only the last 16 memory rates to 8–32 and retain 0.5–8 on the first 16. No G3 temporal difference term. Retain all numerical gates, paired main panels and 134 archived control paths. Measure increment magnitude and alignment and verify the original G2-C checkpoint for paired supplementary motion readouts when available. One idle GPU in physical 4–7, prefer 7. No Functional, coupled or main change. Execution SHA-256 `120a63c78f7c360c5bd06b3c5ce083766216d5f75346987abdd1a100b2d47037`.

**G09G3 returned · G09G3_EXECUTION_PASS · reviewed. Local fit and held criteria failed.** [Execution](./structural/G09G3/GeneCoDy_G09G3_Execution_v1.zip) · [Results](./structural/G09G3/GeneCoDy_G09G3_return_v1.zip) · [SHA-256](./structural/G09G3/GeneCoDy_G09G3_return_v1.zip.sha256)

2026-12-31 · [Review](./structural/G09G3/G09G3_Review_CN.md) · [Metrics](./structural/G09G3/G09G3_metrics.csv) · [Paired results](./structural/G09G3/G09G3_paired.csv) · [Local lags](./structural/G09G3/G09G3_local.csv) · [Within-block decomposition](./structural/G09G3/G09G3_within.csv). Verified 200 new updates and 10 reference comparisons, plus 896 primary and 134 supplementary paired-grid paths. G2-C → G3-B held displacement = 21.846 → 19.743%, S = −0.588 → 0.006%, L = 33.092 → 31.565%, F = 33.242 → 33.840%. Short displacement improved on 86/86 histories but remained negative on all 52 multi-target histories. Nine-target centered skill fell from 1.177 to 1.126% on 848/848 histories. Full KL improved. Keep G2-C as the research reference. Do not transfer the added loss to Functional X3. A proposed fast/slow memory experiment is pending approval. No new training, contract or main change.

2026-12-31 · The approved middle1 study supersedes the earlier middle0 proposal. G3-A reuses the accepted G2-C endpoint. Train only G3-B, freshly initialized with the same model and 200-step plan. Add 0.05 times normalized profile increment error at lags 3, 10, 30 and 60 along each continuous rollout. Exclude pairs crossing the segment gap or training embargo. Keep the original 12 paired panels and both grids. Score local change separately from overall displacement. Use a verified G2-C checkpoint only for supplemental local scores if available. One idle physical GPU from 4–7, prefer 7. Functional and coupled unchanged. Execution SHA-256 `a0a3d265ba506d36b650f5b9aeff0b3fa507c273614d42d564b0a26fb4235168`.

**G09G2 returned · G09G2_EXECUTION_PASS · accepted.** [Execution](./structural/G09G2/GeneCoDy_G09G2_Execution_v1.zip) · [Results](./structural/G09G2/GeneCoDy_G09G2_return_v1.zip) · [SHA-256](./structural/G09G2/GeneCoDy_G09G2_return_v1.zip.sha256)

2026-12-31 · [Independent review](./structural/G09G2/G09G2_Review_CN.md) · [Full panel metrics](./structural/G09G2/G09G2_metrics.csv) · [Matched targets](./structural/G09G2/G09G2_matched_windows.csv). G2-A is archived G1 R1 B. Verified 400 new updates, 20 reference comparisons, 1,792 paired-grid paths and all 7,776 panel rows including A. Held gene-profile skill A/B/C = 3.442 / 16.611 / 21.846%, short = −1.154 / −0.295 / −0.588%, very long = 3.305 / 27.350 / 33.242%. Nine-target centered skill = 0.450 / 0.925 / 1.177%. Within-block changes account for only 0.052 pp of C’s 18.404 pp improvement over A. Short centered skill deteriorated on all 52 eligible histories. All very long forecasts cross the segment boundary and 85 of 86 short histories straddle it at initialization. Both new arms pass vs A. C wins on profiles and B on full KL, with no unique winner under the registered rule. Proposed G09G3 is a matched middle0 retraining comparison in one evaluation segment, pending approval. No promotion or new run.

2026-12-30 · G2-A reuses the accepted G1 R1 B result without rerunning it. Only G2-B and G2-C train in parallel from matched fresh initializations. Keep Rich 128D, P35, middle1, 200 paired updates, full KL, overlap, both grids and all numerical gates. Give direct gene-profile change and centered change 50% or 100% of the dynamics loss respectively. Report all bands, history and distinct t2 weighting, within-block and mean-shift contributions. Only physical GPUs 4–7 are eligible, prefer 6 and 7 and leave capacity for Chromocon. Execution SHA-256 `17c95d282bfef192353b7dd54d035e14695ad84304a78e7cb9eac72acbe30b20`.

For subsequent reviews, archive the acceptance report and full metrics table in the corresponding task folder and update this research state on transfer/research-state. Keep raw data, private logs and model weights off the branch.

**G09G1 R1 returned · G09G1_R1_EXECUTION_PASS · accepted.** [Execution](./structural/G09G1/GeneCoDy_G09G1_R1_Execution_v1.zip) · [Results](./structural/G09G1/GeneCoDy_G09G1_R1_return_v1.zip) · [SHA-256](./structural/G09G1/GeneCoDy_G09G1_R1_return_v1.zip.sha256)

2026-12-30 · [Independent review](./structural/G09G1/G09G1_R1_Review_CN.md) · [Metrics](./structural/G09G1/G09G1_R1_metrics.csv). Verified 600 updates, 28 reference comparisons, 2,688 paired-grid paths and 7,776 panel rows from the returned ledgers. Select B (128D edge-aware) as the next research comparator under the registered rule. Held gene-profile skill A/B/C = 2.761% / 3.442% / 0.134%. B won mainly at M and lost every S and all-nine F comparison to A. Equal weighting of 121 distinct endpoints of the 848 histories reverses the A/B ordering (3.552% / 3.359%). Only 0.0394 percentage points of B's gain came from within-target variation. Retain A for comparison. No publication or default checkpoint change.

2026-12-30 · The R1 package keeps the original model, seed, 200-step plan, losses, safety thresholds and evaluation. The training fix moves the LRU decorator outside the no-gradient wrapper. Separate filenames protect the first return. Start all three arms from scratch in a new directory when dispatched. CPU synthetic tests passed all 20 cache refreshes per arm and a separate 26-update test of each arm including step-25 readback of live weights, EMA and Adam. Numerical reference checks were tested separately on the toy fixture. No R1 GPU run was started during review. SHA-256 `5ce70eb895e1a24a7064b2574763ac920e6d547433fb47513dfec68939347b69`.

**G09G1 v1 · G09G1_BLOCKED reviewed.** [Execution](./structural/G09G1/GeneCoDy_G09G1_Execution_v1.zip) · [Results](./structural/G09G1/GeneCoDy_G09G1_return_v1.zip) · [SHA-256](./structural/G09G1/GeneCoDy_G09G1_return_v1.zip.sha256)

[Original return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/f7744fc424e36d12590580d48c6cab025f42bad7). Verified return SHA-256 `4f323beac73299bf59469c53a86cfc23f8f3df774e45888a9d2927b10490cf8c`, 47 payload hashes and all 23 issued files. On GPUs 5/6/7 all three preflights passed, as did both step-1 warning audits for B and C. Each arm recorded steps 1–9. All failed with AttributeError at fit.py line 293, after Adam and EMA at step 10, before the ledger write and first scheduled checkpoint at 25. The outer no_grad wrapper hid cache_clear, reproduced on CPU using PyTorch 2.6.0. No held phase, no saved endpoint and no scientific verdict. GPU 4 was reserved for Chromocon.

2026-12-30 · [Functional](./functional/) · [Structural](./structural/) · [Coupled](./coupled/). Keep each new task in its subject directory. The archived F1/F2, F5A and F6A joint studies are in coupled. F3/F4 structural research is in structural. RNA-focused studies from F6B through F7C are in functional, including the early H-only studies. All historical task trees moved unchanged. Historical commit links continue to resolve at their original locations. Use the new locations for new returns, not the obsolete paths embedded in historical launchers.

G09G1 uses published main a364e162, fold middle1 and one matched seed. A = v1 single-frame encoder 128. B = edge-aware 128. C = edge-aware 256 with expanded factor rank. All use 32 memory channels, P35 fitted on the 159 legal windows, free rollout from t2, 200 paired updates and all legal future targets. Test 848 held histories and 12 training paths per band. Primary endpoint is gene contact profile displacement skill with full KL and refined-grid checks. Keep private weights and contacts on the server. Use three idle physical GPUs from 4–7 and leave one for Chromocon. No new coupled training or main changes. Execution SHA-256 `3d6e8969628c6f814a47e58a5b148a47c1f9e559ebafd409654c5850a30d9714`.


**Functional Dynamics v2.0 · development phase closed · X3 (A1) released on main.** [Closeout](./functional/G09F7C/Functional_v2_Closeout_CN.md) · [Metrics](./functional/G09F7C/Functional_v2_Metrics.csv)

**G09F7C reviewed · G09F7C_FIXED_A1_VALIDATION_PASS.** [Review](./functional/G09F7C/G09F7C_Review_CN.md) · [Execution](./functional/G09F7C/GeneCoDy_G09F7C_Execution_v1.zip) · [Results](./functional/G09F7C/GeneCoDy_G09F7C_return_v1.zip) · [SHA-256](./functional/G09F7C/GeneCoDy_G09F7C_return_v1.zip.sha256)

**G09F7B reviewed · G09F7B_FROZEN_ATTRIBUTION_PASS.** [Review](./functional/G09F7B/G09F7B_Review_CN.md) · [Execution](./functional/G09F7B/GeneCoDy_G09F7B_Execution_v1.zip) · [Results](./functional/G09F7B/GeneCoDy_G09F7B_return_v1.zip) · [SHA-256](./functional/G09F7B/GeneCoDy_G09F7B_return_v1.zip.sha256)

**G09F7A reviewed · G09F7A_MATCHED_TRAINING_PASS · A1 (X3) selected.** [Review](./functional/G09F7A/G09F7A_Review_CN.md) · [Execution](./functional/G09F7A/GeneCoDy_G09F7A_Execution_v1.zip) · [Results](./functional/G09F7A/GeneCoDy_G09F7A_return_v1.zip) · [SHA-256](./functional/G09F7A/GeneCoDy_G09F7A_return_v1.zip.sha256)

**G09F6Z_R2 reviewed · G09F6Z_R2_RESUMED_TRAINING_PASS · retain Z1 for comparison with X3 and Y1.** [Review](./functional/G09F6Z/G09F6Z_R2_Review_CN.md) · [Execution](./functional/G09F6Z/GeneCoDy_G09F6Z_R2_Execution_v1.zip) · [Results](./functional/G09F6Z/GeneCoDy_G09F6Z_R2_return_v1.zip) · [SHA-256](./functional/G09F6Z/GeneCoDy_G09F6Z_R2_return_v1.zip.sha256)

**G09F6Z_R1 reviewed · G09F6Z_R1_INCOMPLETE · Z1 complete, Z2 and Z3 stopped at 750.** [Review](./functional/G09F6Z/G09F6Z_R1_Review_CN.md) · [Execution](./functional/G09F6Z/GeneCoDy_G09F6Z_R1_Execution_v1.zip) · [Results](./functional/G09F6Z/GeneCoDy_G09F6Z_R1_return_v1.zip) · [SHA-256](./functional/G09F6Z/GeneCoDy_G09F6Z_R1_return_v1.zip.sha256)

**G09F6Z reviewed · G09F6Z_INCOMPLETE · RK4 stage outside expression domain in all three arms.** [Review](./functional/G09F6Z/G09F6Z_Review_CN.md) · [Execution](./functional/G09F6Z/GeneCoDy_G09F6Z_Execution_v1.zip) · [Results](./functional/G09F6Z/GeneCoDy_G09F6Z_return_v1.zip) · [SHA-256](./functional/G09F6Z/GeneCoDy_G09F6Z_return_v1.zip.sha256)

**G09F6Y reviewed · G09F6Y_MATCHED_TRAINING_PASS · two corrections recovered most training fits but reduced held skill.** [Review](./functional/G09F6Y/G09F6Y_Review_CN.md) · [Execution](./functional/G09F6Y/GeneCoDy_G09F6Y_Execution_v1.zip) · [Results](./functional/G09F6Y/GeneCoDy_G09F6Y_return_v1.zip) · [SHA-256](./functional/G09F6Y/GeneCoDy_G09F6Y_return_v1.zip.sha256)

**G09F6X_R1 reviewed · G09F6X_R1_MATCHED_TRAINING_PASS · X3 for trajectory fits, U3 for held performance.** [Review](./functional/G09F6X/G09F6X_R1_Review_CN.md) · [Execution](./functional/G09F6X/GeneCoDy_G09F6X_R1_Execution_v1.zip) · [Results](./functional/G09F6X/GeneCoDy_G09F6X_R1_return_v1.zip) · [SHA-256](./functional/G09F6X/GeneCoDy_G09F6X_R1_return_v1.zip.sha256)

**G09F6X reviewed · G09F6X_INCOMPLETE · 0 real updates in each arm.** [Review](./functional/G09F6X/G09F6X_Review_CN.md) · [Execution](./functional/G09F6X/GeneCoDy_G09F6X_Execution_v1.zip) · [Results](./functional/G09F6X/GeneCoDy_G09F6X_return_v1.zip) · [SHA-256](./functional/G09F6X/GeneCoDy_G09F6X_return_v1.zip.sha256)

**G09F6V reviewed · G09F6V_INCOMPLETE · U2 and U3 shortlisted, cross-fold refitting cancelled.** [Review](./functional/G09F6V/G09F6V_Review_CN.md) · [Execution](./functional/G09F6V/GeneCoDy_G09F6V_Execution_v1.zip) · [Results](./functional/G09F6V/GeneCoDy_G09F6V_return_v1.zip) · [SHA-256](./functional/G09F6V/GeneCoDy_G09F6V_return_v1.zip.sha256)

**G09F6U reviewed · G09F6U_FUNCTIONAL_FIT_PASS · retain T3.** [Review](./functional/G09F6U/G09F6U_Review_CN.md) · [Execution](./functional/G09F6U/GeneCoDy_G09F6U_Execution_v1.zip) · [U1](./functional/G09F6U/GeneCoDy_G09F6U_U1_return_v1.zip) · [SHA-256](./functional/G09F6U/GeneCoDy_G09F6U_U1_return_v1.zip.sha256) · [U2](./functional/G09F6U/GeneCoDy_G09F6U_U2_return_v1.zip) · [SHA-256](./functional/G09F6U/GeneCoDy_G09F6U_U2_return_v1.zip.sha256) · [U3](./functional/G09F6U/GeneCoDy_G09F6U_U3_return_v1.zip) · [SHA-256](./functional/G09F6U/GeneCoDy_G09F6U_U3_return_v1.zip.sha256)

**G09F6T reviewed · G09F6T_INCOMPLETE · T3 selected, T2 blocked.** [Review](./functional/G09F6T/G09F6T_Review_CN.md) · [Execution](./functional/G09F6T/GeneCoDy_G09F6T_Execution_v1.zip) · [T1](./functional/G09F6T/GeneCoDy_G09F6T_T1_return_v1.zip) · [SHA-256](./functional/G09F6T/GeneCoDy_G09F6T_T1_return_v1.zip.sha256) · [T2](./functional/G09F6T/GeneCoDy_G09F6T_T2_return_v1.zip) · [SHA-256](./functional/G09F6T/GeneCoDy_G09F6T_T2_return_v1.zip.sha256) · [T3](./functional/G09F6T/GeneCoDy_G09F6T_T3_return_v1.zip) · [SHA-256](./functional/G09F6T/GeneCoDy_G09F6T_T3_return_v1.zip.sha256)

**G09F6S reviewed · G09F6S_FUNCTIONAL_FIT_PASS · S3 selected with a tradeoff.** [Review](./functional/G09F6S/G09F6S_Review_CN.md) · [Execution](./functional/G09F6S/GeneCoDy_G09F6S_Execution_v1.zip) · [S1](./functional/G09F6S/GeneCoDy_G09F6S_S1_return_v1.zip) · [SHA-256](./functional/G09F6S/GeneCoDy_G09F6S_S1_return_v1.zip.sha256) · [S2](./functional/G09F6S/GeneCoDy_G09F6S_S2_return_v1.zip) · [SHA-256](./functional/G09F6S/GeneCoDy_G09F6S_S2_return_v1.zip.sha256) · [S3](./functional/G09F6S/GeneCoDy_G09F6S_S3_return_v1.zip) · [SHA-256](./functional/G09F6S/GeneCoDy_G09F6S_S3_return_v1.zip.sha256)

**Functional Dynamics v2.0 · X3 (A1) published.** [Official contract](https://github.com/Lord-Valeska/GeneCoDy/blob/a364e1622864510d1600ba5cfe89d18f2dbeaf90/docs/GeneCoDy_Official_Functional_Dynamics_Contract_v2.0.md) · [Code, dependencies and tests](https://github.com/Lord-Valeska/GeneCoDy/tree/a364e1622864510d1600ba5cfe89d18f2dbeaf90/models/functional/official_v2)

**G09F6R reviewed · G09F6R_FUNCTIONAL_FIT_PASS · P3 under the original criteria.** [Review](#g09f6r-review) · [Execution](./functional/G09F6R/GeneCoDy_G09F6R_Execution_v1.zip) · [R1](./functional/G09F6R/GeneCoDy_G09F6R_R1_return_v1.zip) · [SHA-256](./functional/G09F6R/GeneCoDy_G09F6R_R1_return_v1.zip.sha256) · [R2](./functional/G09F6R/GeneCoDy_G09F6R_R2_return_v1.zip) · [SHA-256](./functional/G09F6R/GeneCoDy_G09F6R_R2_return_v1.zip.sha256) · [R3](./functional/G09F6R/GeneCoDy_G09F6R_R3_return_v1.zip) · [SHA-256](./functional/G09F6R/GeneCoDy_G09F6R_R3_return_v1.zip.sha256)

**G09F6Q reviewed · G09F6Q_FUNCTIONAL_FIT_PASS · retain single-start.** [Review](#g09f6q-review) · [Execution](./functional/G09F6Q/GeneCoDy_G09F6Q_Execution_v1.zip) · [Return](./functional/G09F6Q/GeneCoDy_G09F6Q_return_v1.zip) · [SHA-256](./functional/G09F6Q/GeneCoDy_G09F6Q_return_v1.zip.sha256)

**G09F6P reviewed · G09F6P_FUNCTIONAL_FIT_PASS · lower raw held error, weaker Global motion for P4.** [Review](#g09f6p-review) · [Execution](./functional/G09F6P/GeneCoDy_G09F6P_Execution_v1.zip) · [P2](./functional/G09F6P/GeneCoDy_G09F6P_P2_return_v1.zip) · [SHA-256](./functional/G09F6P/GeneCoDy_G09F6P_P2_return_v1.zip.sha256) · [P3](./functional/G09F6P/GeneCoDy_G09F6P_P3_return_v1.zip) · [SHA-256](./functional/G09F6P/GeneCoDy_G09F6P_P3_return_v1.zip.sha256) · [P4](./functional/G09F6P/GeneCoDy_G09F6P_P4_return_v1.zip) · [SHA-256](./functional/G09F6P/GeneCoDy_G09F6P_P4_return_v1.zip.sha256)

**G09F6O reviewed · G09F6O_FUNCTIONAL_FIT_PASS · stronger training motion, mixed held-out results.** [Review](#g09f6o-review) · [Execution](./functional/G09F6O/GeneCoDy_G09F6O_Execution_v1.zip) · [Return](./functional/G09F6O/GeneCoDy_G09F6O_return_v1.zip) · [SHA-256](./functional/G09F6O/GeneCoDy_G09F6O_return_v1.zip.sha256)

**G09F6N reviewed · G09F6N_FUNCTIONAL_FIT_PASS · local recovery with a global tradeoff.** [Review](#g09f6n-review) · [Execution](./functional/G09F6N/GeneCoDy_G09F6N_Execution_v1.zip) · [Return](./functional/G09F6N/GeneCoDy_G09F6N_return_v1.zip) · [SHA-256](./functional/G09F6N/GeneCoDy_G09F6N_return_v1.zip.sha256)

**G09F6M_E1 reviewed · G09F6M_E1_FORWARD_PASS · A leads on raw held-out and global MSESS.** [Review](#g09f6m-e1-review) · [Execution](./functional/G09F6M/GeneCoDy_G09F6M_E1_Execution_v1.zip) · [Return](./functional/G09F6M/GeneCoDy_G09F6M_E1_return_v1.zip) · [SHA-256](./functional/G09F6M/GeneCoDy_G09F6M_E1_return_v1.zip.sha256)

**G09F6M reviewed · G09F6M_BLOCKED · B endpoint gradient refinement · no held-out scores.** [Review](#g09f6m-review) · [Execution](./functional/G09F6M/GeneCoDy_G09F6M_Execution_v1.zip) · [Return](./functional/G09F6M/GeneCoDy_G09F6M_return_v1.zip) · [SHA-256](./functional/G09F6M/GeneCoDy_G09F6M_return_v1.zip.sha256)

**G09F6L R2 reviewed · G09F6L_R2_FUNCTIONAL_FIT_PASS · BEATS_PERSISTENCE_ONLY.** [Execution](./functional/G09F6L/GeneCoDy_G09F6L_R2_Execution_v1.zip) · [Return](./functional/G09F6L/GeneCoDy_G09F6L_R2_return_v1.zip) · [SHA-256](./functional/G09F6L/GeneCoDy_G09F6L_R2_return_v1.zip.sha256)

**G09F6L R1 reviewed · G09F6L_R1_BLOCKED · startup conflict · 0 updates.** [Execution](./functional/G09F6L/GeneCoDy_G09F6L_R1_Execution_v1.zip) · [Return](./functional/G09F6L/GeneCoDy_G09F6L_R1_return_v1.zip) · [SHA-256](./functional/G09F6L/GeneCoDy_G09F6L_R1_return_v1.zip.sha256)

**G09F6L reviewed · G09F6L_BLOCKED · 0/2,000 updates · no fit result.** [Execution](./functional/G09F6L/GeneCoDy_G09F6L_Execution_v1.zip) · [Return](./functional/G09F6L/GeneCoDy_G09F6L_return_v1.zip) · [SHA-256](./functional/G09F6L/GeneCoDy_G09F6L_return_v1.zip.sha256)

**G09F6K reviewed · G09F6K_MATCHED_TRAINING_PASS · LEVEL_ONLY.** [Execution](./functional/G09F6K/GeneCoDy_G09F6K_Execution_v1.zip) · [Return](./functional/G09F6K/GeneCoDy_G09F6K_return_v1.zip) · [SHA-256](./functional/G09F6K/GeneCoDy_G09F6K_return_v1.zip.sha256)

**G09F6J reviewed · G09F6J_GLOBAL_PREFLIGHT_PASS · accepted.** [Execution](./functional/G09F6J/GeneCoDy_G09F6J_Execution_v1.zip) · [Return](./functional/G09F6J/GeneCoDy_G09F6J_return_v1.zip) · [SHA-256](./functional/G09F6J/GeneCoDy_G09F6J_return_v1.zip.sha256)

**G09F6I reviewed · G09F6I_TRAJECTORY_AUDIT_PASS · accepted.** [Execution](./functional/G09F6I/GeneCoDy_G09F6I_Execution_v1.zip) · [Return](./functional/G09F6I/GeneCoDy_G09F6I_return_v1.zip) · [SHA-256](./functional/G09F6I/GeneCoDy_G09F6I_return_v1.zip.sha256)

**G09F6H reviewed · G09F6H_RNA_SCALE_AUDIT_PASS · accepted.** [Execution](./functional/G09F6H/GeneCoDy_G09F6H_Execution_v1.zip) · [Return](./functional/G09F6H/GeneCoDy_G09F6H_return_v1.zip) · [SHA-256](./functional/G09F6H/GeneCoDy_G09F6H_return_v1.zip.sha256)

**G09F6G reviewed · G09F6G_RNA_RELIABILITY_AUDIT_PASS · accepted.** [Execution](./functional/G09F6G/GeneCoDy_G09F6G_Execution_v1.zip) · [Return](./functional/G09F6G/GeneCoDy_G09F6G_return_v1.zip) · [SHA-256](./functional/G09F6G/GeneCoDy_G09F6G_return_v1.zip.sha256)

**G09F6F reviewed · G09F6F_INTERVAL_AUDIT_PASS · accepted.** [Execution](./functional/G09F6F/GeneCoDy_G09F6F_Execution_v1.zip) · [Return](./functional/G09F6F/GeneCoDy_G09F6F_return_v1.zip) · [SHA-256](./functional/G09F6F/GeneCoDy_G09F6F_return_v1.zip.sha256)

**G09F6E reviewed · G09F6E_MATCHED_TRAINING_PASS · accepted.** [Execution](./functional/G09F6E/GeneCoDy_G09F6E_Execution_v1.zip) · [Return](./functional/G09F6E/GeneCoDy_G09F6E_return_v1.zip) · [SHA-256](./functional/G09F6E/GeneCoDy_G09F6E_return_v1.zip.sha256)

**G09F6D reviewed · G09F6D_OVERLAP_AUDIT_PASS · accepted.** [Execution](./functional/G09F6D/GeneCoDy_G09F6D_Execution_v1.zip) · [Return](./functional/G09F6D/GeneCoDy_G09F6D_return_v1.zip) · [SHA-256](./functional/G09F6D/GeneCoDy_G09F6D_return_v1.zip.sha256)

**G09F6C reviewed · G09F6C_MATCHED_TRAINING_PASS · accepted, SCIENTIFIC_NEGATIVE.** [Execution](./functional/G09F6C/GeneCoDy_G09F6C_Execution_v1.zip) · [Return](./functional/G09F6C/GeneCoDy_G09F6C_return_v1.zip) · [SHA-256](./functional/G09F6C/GeneCoDy_G09F6C_return_v1.zip.sha256)

**G09F6B reviewed · G09F6B_MATCHED_TRAINING_PASS · accepted, SCIENTIFIC_NEGATIVE.** [Execution](./functional/G09F6B/GeneCoDy_G09F6B_Execution_v1.zip) · [Return](./functional/G09F6B/GeneCoDy_G09F6B_return_v1.zip) · [SHA-256](./functional/G09F6B/GeneCoDy_G09F6B_return_v1.zip.sha256)

**G09F6A reviewed · G09F6A_RESEARCH_COMPLETE · accepted with corrections.** [Execution](./coupled/G09F6A/GeneCoDy_G09F6A_Research_Execution_v1.zip) · [Return](./coupled/G09F6A/GeneCoDy_G09F6A_return_v1.zip) · [SHA-256](./coupled/G09F6A/GeneCoDy_G09F6A_return_v1.zip.sha256)

**G09F5A reviewed · G09F5A_MATCHED_TRAINING_PASS · accepted.** [Execution](./coupled/G09F5A/GeneCoDy_G09F5A_Execution_v1.zip) · [Return](./coupled/G09F5A/GeneCoDy_G09F5A_return_v1.zip) · [SHA-256](./coupled/G09F5A/GeneCoDy_G09F5A_return_v1.zip.sha256)

**G09F4E reviewed · G09F4E_MATCHED_TRAINING_PASS · accepted.** [Execution](./structural/G09F4E/GeneCoDy_G09F4E_Execution_v1.zip) · [Return](./structural/G09F4E/GeneCoDy_G09F4E_return_v1.zip) · [SHA-256](./structural/G09F4E/GeneCoDy_G09F4E_return_v1.zip.sha256)

**G09F4D reviewed · G09F4D_RESEARCH_COMPLETE · candidate accepted with corrections.** [Execution](./structural/G09F4D/GeneCoDy_G09F4D_Research_Execution_v1.zip) · [Return](./structural/G09F4D/GeneCoDy_G09F4D_return_v1.zip) · [SHA-256](./structural/G09F4D/GeneCoDy_G09F4D_return_v1.zip.sha256)

**G09F4C reviewed · G09F4C_DIAGNOSTIC_PASS · accepted.** [Execution](./structural/G09F4C/GeneCoDy_G09F4C_Execution_v1.zip) · [Return](./structural/G09F4C/GeneCoDy_G09F4C_return_v1.zip) · [SHA-256](./structural/G09F4C/GeneCoDy_G09F4C_return_v1.zip.sha256)

**G09F4B reviewed · G09F4B_DIAGNOSTIC_PASS · accepted.** [Execution](./structural/G09F4B/GeneCoDy_G09F4B_Execution_v1.zip) · [Return](./structural/G09F4B/GeneCoDy_G09F4B_return_v1.zip) · [SHA-256](./structural/G09F4B/GeneCoDy_G09F4B_return_v1.zip.sha256)

**G09F4A R1 reviewed · G09F4A_MATCHED_TRAINING_PASS · SCIENTIFIC_NEGATIVE.** [Execution](./structural/G09F4A/GeneCoDy_G09F4A_R1_Execution_v1.zip) · [Return](./structural/G09F4A/GeneCoDy_G09F4A_R1_return_v1.zip) · [Return SHA-256](./structural/G09F4A/GeneCoDy_G09F4A_R1_return_v1.zip.sha256). Keep the original KL as the control. D33 is not adopted.

**Finding.** G09F6I verified stable integration through 190 windows. Both checkpoints show weak B1 trend alignment, fail to track B2, and lose globally to zero movement and their own straight-line projections. No promotion. G09F6J is approved for a zero-update preflight. Main remains unchanged.

## Published starting point

The last publication on main, `f62e2c87eeee6e051d21537c336b4f1a77d76d8c`, consolidated documentation and [G09E4D step-300 checkpoints](https://github.com/Lord-Valeska/GeneCoDy/tree/f62e2c87eeee6e051d21537c336b4f1a77d76d8c/models/checkpoints/G09E4D). Model code and ten contracts remain at [36f2c26](https://github.com/Lord-Valeska/GeneCoDy/commit/36f2c26943cd388f67a34ab0ad6f48209018b004). Structural dynamics use A3 tanh saturation with b = 4 and RK4_MAX020. REF16 and REF32 are numerical references. The F, S-A3 and C-A3 checkpoints support fixed-parameter diagnostics. G09F4A starts from fresh parameters.

## Progress since publication

| Task | Evidence | Interpretation |
| --- | --- | --- |
| [G09F1](./coupled/G09F1/GeneCoDy_G09F1_return_v1.zip) | Reanalysis of early0 at step 300. Disabling structure-to-function coupling H raised RNA forecast KL by 2.55%. Disabling function-to-structure coupling K raised Hi-C forecast KL by about 0.0000152 nats. | The two directions have different effect sizes. These are interventions on one fitted model, with one seed and three overlapping validation trajectories. They do not identify biological causality. |
| [G09F2A](./coupled/G09F2A/GeneCoDy_G09F2A_return_v1.zip) | DIAGNOSTIC_PASS. Fixed weights, 14 M3 development rows, 266 runs. Of 42 forecasts, H-off raised RNA KL in 37 and K-off raised structural KL in 15. | The structural contribution changed sign across forecasts. Comparisons to separately trained models also include training-path differences. |
| [G09F2B](./coupled/G09F2B/GeneCoDy_G09F2B_return_v1.zip) | DIAGNOSTIC_PASS. Reproduced 140 records. In the coupled model, the structural baseline-fit term was positive in 39/42 forecasts while the target-change term was negative in 33/42. | Static fit explained much of the apparent gain. F2A and F2B used zero optimizer updates and no validation observation reads. |
| [G09F3A](./structural/G09F3A/GeneCoDy_G09F3A_return_v1.zip) | Research review of measurement noise and objectives. Shared cells cancel in linear differences of equally weighted windows. | Check how much variation survives changes in cell membership before choosing a displacement loss. Keep cross-gap evidence separate. |
| G09F3B | [First run](./structural/G09F3B/GeneCoDy_G09F3B_return_v1.zip) blocked on group reconstruction. [R1](./structural/G09F3B/GeneCoDy_G09F3B_R1_return_v1.zip) RELIABILITY_PASS. Four maps, 60 windows, 490 cells, 181 within-segment and 18 cross-gap pairs. All 84 anchor comparisons reproduced. | At rank separation 60, estimated reliability for class × distance was 0.697 under a linear fit and 0.281 under a quadratic fit. Full-pair values were 0.031 and 0.014. These dependent, model-sensitive estimates support testing aggregation. Predictability remains open. |
| [G09F3C](./structural/G09F3C/GeneCoDy_G09F3C_return_v1.zip) | Proposed adding squared displacement in 33 class × distance groups to the original KL. The proposal used s2 as its anchor. | The approved F4A training design moved the anchor to s0 and included s1 and s2. The primary forecast evaluation still uses s2. |
| G09F4A | [Original execution](./structural/G09F4A/GeneCoDy_G09F4A_Execution_v1.zip) · [Blocked return](./structural/G09F4A/GeneCoDy_G09F4A_return_v1.zip). C0 failed the G_score gradient check. Relative error 4.6341 × 10⁻⁴ exceeded 10⁻⁴ and absolute error 3.2020 × 10⁻¹⁰ exceeded 10⁻¹². | Zero updates. D33 did not start. No scientific verdict. |
| G09F4A R1 | [Matched training return](./structural/G09F4A/GeneCoDy_G09F4A_R1_return_v1.zip). FP64 arithmetic before grouped scoring resolved preflight at the original tolerances. Both arms completed 300 updates and 104 evaluation records each. | Execution passed. The step-300 displacement and direction criteria failed. No change to the published model or contracts. |

## R1 acceptance review · 2026-12-16

The archive at [20b0564](https://github.com/Lord-Valeska/GeneCoDy/commit/20b056497f3ab844c1f578b140ce4d37b0003715) is byte-identical to the return at source commit `02fc8420003791a98c2642ff00ff60ea6718b967`. All 103 payload hashes and all 34 execution files matched. This review recomputed results from the returned records, without rerunning the GPU jobs or loading the server checkpoints.

- The two arms shared the seed, initial parameter hash and 300-row schedule. Both optimizer ledgers have 300 ordered START/RETURNED pairs with continuous parameter hashes. All 16 training and 78 evaluation comparisons per arm passed. The training receipts record zero validation observation reads. Step-0 predictions matched within tolerance. The official KL reproduced bitwise within each preflight.
- C0 used mean KL over all six M3 observations. D33 added λ times the mean squared error of the five 33-group changes from s0. The s1 and s2 terms supervise reconstruction. Cross-gap changes were masked with denominator fixed at five. Recalculation in schedule order gave 1,331 active and 169 masked terms, P_eff = 0.15096105164144294 and λ = 0.8280281479284824 in both arms.
- The primary endpoint uses s2 as the anchor for s3–s5. The nine forecasts come from three overlapping early0 trajectories and one seed. The decision point was fixed at step 300.

| Validation measure | C0 | D33 |
| --- | ---: | ---: |
| Normalized displacement error E_D | 2.137518 | 1.997212 |
| Alignment | −0.045058 | −0.042120 |
| Cosine with observed changes | −0.044026 | −0.044082 |
| Forecasts with positive dot product | 4/9 | 4/9 |
| E_D at s3 / s4 / s5 | 1.243 / 1.410 / 3.266 | 1.212 / 1.334 / 3.008 |
| Centered forecast error E_C | 1.486117 | 1.433625 |
| Forecast KL, nats | 3.984420 | 3.984397 |
| KL gain over holding the model at s2 | 0.001709 | 0.001727 |

**Decision.** The E_D reduction of 0.140306 exceeded 0.05 and the numerical threshold of 2.92 × 10⁻⁶. D33 still exceeded the required 0.95 and the zero-change baseline of 1. Alignment was negative. KL, class mass, weighted conditional KL and development gap safeguards passed. ANCHOR_SENSITIVITY_PASS reflects relative improvement. The disjoint subset consists of the same three s5 forecasts, so it provides no independent replication. Cross-gap development E_D fell from 1.693 to 1.622.

### Additional diagnostics from the archived predictions

1. **Amplitude and direction.** For observed displacement u and predicted displacement v, summing over all nine forecasts, E_D = 1 + R − 2A with R = Σ‖v‖² / Σ‖u‖² and A = Σ⟨u,v⟩ / Σ‖u‖². R fell from 1.047403 to 0.912972. This accounts for 95.8% of the error reduction algebraically. The cosine between the concatenated C0 and D33 predictions was 0.999912. All nine squared residuals decreased, yet aggregate alignment stayed negative. No positive uniform rescaling of either fixed prediction can beat zero change here.
2. **Where the movement occurs.** Across the nine forecasts, trans groups carried 21.68% of observed squared displacement and 96.37% of D33 predicted squared displacement. Region–region (RR) contacts in the first cis distance bin, including diagonal pairs, averaged 54.83% of observed contact probability and 2.24% of D33 probability. RR trans averaged 19.97% observed and 56.93% predicted. C0 showed essentially the same discrepancy. From s2 to s5, all three trajectories showed rising RR trans and falling first-bin RR cis mass. Both models predicted the reverse in all three.
3. **Limits.** The s0-anchored full-trajectory E_D was 0.9802 for C0 and 0.9521 for D33. It mixes reconstruction and forecasts and cannot replace the primary s2 endpoint. The mismatch in contact levels merits investigation. This run alone cannot distinguish insufficient training, scoring limitations, data effects or a weak response to the conditioning observations.

## G09F4B · Structural calibration and dynamics diagnosis

Approved for fixed-checkpoint diagnosis on 2026-12-16. The protocol separates GG and RR diagonals from the first cis bins, tests the geometry and latent score contributions at fixed states, decomposes the KL gain relative to s2 and measures the response to conditioning on a common time grid. The 52 native replay records are distinct from 78 context sensitivity records. Artificial input changes are diagnostic only.

### Acceptance review · 2026-12-16

**G09F4B_DIAGNOSTIC_PASS accepted.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/b91058786196151a35081d9fcbe37da6f1232e83) · SHA-256 `7c80655f61e5026fec11ca7aa346f3838ae7e08cb70bfecd3d237bebdf1875d8`. All 32 manifest entries and all 24 issued execution files matched. The server recorded eight unchanged checkpoints, zero updates and unchanged main. This review used the returned records and R1 anchors without reloading weights or rerunning the GPU jobs. It checked 52 native trajectories, 78 conditions with three solver runs each and 100 response comparisons. Grouped metrics, native parity, full gain closure, sensitivity and coverage passed. Regenerating the summary agreed within 4.5 × 10⁻¹⁶. The largest probe errors were 3.32 × 10⁻⁷ in relative state and 1.59 × 10⁻⁸ in grouped L1.

**Full pair scores.** The nine step-300 forecasts share three overlapping early0 trajectories and one seed. All entries below are mean nats per forecast. G compares each forecast with holding the model at s2. B evaluates that same change against the old s2 observation. T = G − B measures the incremental contribution of the change in the target.

| Panel and score | G | B | T |
| --- | ---: | ---: | ---: |
| C0 validation, full | +0.00170839 | +0.00175083 | −0.00004244 |
| D33 validation, full | +0.00172689 | +0.00177191 | −0.00004501 |
| D33 validation, 35 groups | +0.01131794 | +0.01125291 | +0.00006503 |
| D33 validation, within groups | −0.00959104 | −0.00948100 | −0.00011004 |
| D33 W14 same segment, full (38) | −0.00012505 | +0.00007614 | −0.00020119 |
| D33 W14 cross-gap, full (4) | −0.01343335 | −0.00457755 | −0.00885580 |

Full G was positive in 9/9 validation forecasts for each arm, but full T was positive in only 3/9. All three D33 trajectory means for T were negative. The small positive grouped T reverses sign once within-group changes are included. W14 is training-pool development evidence.

**Contact distribution.** On D33 validation, all diagonal pairs carried 36.785% observed probability and 0.0723% predicted. Averaging the binary diagonal versus off-diagonal KL per forecast gives 2.0033 of 3.9844 nats (50.3%). The complete 35-group KL was 2.5645 nats. These quantities are nested. The RR diagonal explains 64.65% of the first RR cis bin's mass deficit. The nearest distinct RR pairs alone carried 20.77% observed versus 2.18% predicted mass. After separately normalizing off-diagonal contacts these shares were 32.86% and 2.18%. Off-diagonal displacement still lost to zero change (C0 E_D 1.596, D33 1.534 with alignment −0.113). The off-diagonal view changes the denominator and is diagnostic only.

The official score has no separate diagonal term. Its D33 log-distance coefficient was positive at step 0 (+0.1703) and step 300 (+0.1763), favoring longer cis distances with other terms held fixed. Geometry alone and latent scores alone gave 35-group KL of 3.192 and 3.063 at the same states. These observations cannot separate limited training from model limitations. Within-node contacts belong in C1 supervision. The field excludes diagonal messages but uses the global normalizer in its contact gate.

**Conditioning.** All 100 movement differences cleared the numerical floor. For D33 validation the median distance between ordered forecast changes was 0.453% of their RMS norm at matched times. Repeating the first input gave 0.466% and exchanging the last two inputs gave 0.173%. Ordered differences on development S0 and S1 were 1.82% and 2.39%. The tested trajectories share a strong common movement. Numerical resolution alone cannot establish correct prediction or general insensitivity.

## G09F4C · Contact calibration and dynamics feedback

**Approved scope · 2026-12-16.** Use frozen C0 at step 300 to distinguish static contact calibration from feedback through the structural field. Derive fixed group logit offsets from W14 training-pool s2 observations and predictions only. Compare the original replay, readout-only offsets and identical offsets applied to both readout and contact dynamics. Separate a diagonal-only control from the 35-group correction. Keep M3, all pairs and the existing solver checks. At fixed states a time-independent offset cancels from full T because the remaining log-normalizer difference is constant across pairs and target changes sum to zero. Use this as a numerical control. Report calibration, full T, displacement, alignment and matched-clock response separately. No new training, λ sweep, model promotion, cleanup or publication is authorized.

**Frozen design.** A is the unchanged C0 replay. B2 and B35 share A states and correct only the readout. C2 and C35 use the same respective corrections in the field at every RK4 stage and in the readout. Two groups separate diagonal from off-diagonal pairs. The 35-group correction uses the F4B partition. Fit one log ratio of mean masses per group using only the 14 W14 s2 rows. Keep all offsets fixed. The primary feedback contrast is C35 versus B35. C2 versus B2 isolates the effect of changing contact strength through the global normalizer. Evaluate all arms against A.

**Archive controls only.** The F4B records allow exact recomputation of the readout controls. On the nine correlated validation forecasts, mean full KL for A / B2 / B35 was 3.98442 / 1.98154 / 1.42369. The corresponding 33-group displacement errors were 2.13752 / 17.06235 / 4.01496. Full T stayed at −0.00004244 nats. Scoring calibration can improve absolute fit while amplifying displacement errors. These controls give no result for feedback through the field.

**Execution and review.** Only physical GPU 7 is authorized for this run. Require 504 rollouts including numerical references, 85 native and 195 fixed-clock output records, 250 movement contrasts, baseline parity and unchanged C0 parameters. The only completion labels are G09F4C_DIAGNOSTIC_PASS or G09F4C_BLOCKED, both subject to independent review. Preserve all earlier runs.

### G09F4C acceptance review · 2026-12-16

**G09F4C_DIAGNOSTIC_PASS accepted.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/923a735bc56ee41361f35183966ce2785fde379e) · SHA-256 `800ff572729f6c46b9478a4fbc0de4e2588e5ef52ad8d263ac6b2a0cc6d884d1`. All 35 return manifest entries passed. The 27 execution files matched the issued archive. The server recorded 504 rollouts on GPU 7 in 4,457 seconds, unchanged main and checkpoint, and zero updates. Independent analysis used the returned records and F4B references without rerunning the GPU job. It verified the training-only coefficients, baseline and readout identities, 85 native records, 195 fixed-clock records and 250 response comparisons. Summary regeneration passed. Maximum recorded state, grouped L1 and native relative KL discrepancies were 3.38 × 10⁻⁷, 1.91 × 10⁻⁷ and 5.53 × 10⁻⁸.

**Primary results.** Step 300, early0, one seed, nine correlated forecasts from three overlapping trajectories. Full KL, its gain G over holding each model at its own s2 prediction and target-change contribution T are in nats per forecast. The primary E_D and alignment use the frozen 33-group metric.

| Arm | Full KL | Full G | Full T | E_D | Alignment | 35-group E_D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 3.984420 | +0.001708 | −0.00004244 | 2.1375 | −0.0451 | 1.5267 |
| B2 | 1.981538 | −0.012572 | −0.00004244 | 17.0623 | −0.1546 | 7.5679 |
| C2 | 1.966865 | −0.004067 | −0.00001300 | 3.7961 | −0.0127 | 2.0919 |
| B35 | 1.423694 | −0.010206 | −0.00004244 | 4.0150 | −0.1111 | 1.6260 |
| C35 | 1.410479 | −0.003098 | −0.00003187 | 1.6469 | +0.0148 | 0.8849 |

- C35 reduced E_D by 2.36808 versus B35 and 0.49063 versus A. Both differences cleared the numerical floor. C35 had lower squared displacement error in 8/9 forecasts versus B35 and 9/9 versus A, but only 3/9 versus zero change. From E_D = 1 + R − 2A, the reduction in predicted movement energy R accounts for 89.4% of the gain over B35. The C35 cosine with observed 33-group changes is 0.0180.
- The 35-group KL fell from 2.56439 for A to 0.00366 for B35 and 0.00340 for C35. C35's grouped KL gain over holding s2 was +0.00004725, with a within-group residual of −0.003145. Full G was negative on all nine forecasts. For W14 same-segment forecasts (38), C35 E_D was 1.1088 with alignment −0.0227. For four gap forecasts it was 1.2708 with alignment −0.0587. W14 was used for calibration and provides development evidence only.
- In the split view the RR diagonal and nearest distinct RR bin accounted for 74.0% of observed squared change. They moved in opposite directions on average. Combining the diagonal and first cis bins lowers the observed energy by 56.0% relative to the split view. The two metrics have different denominators. C35 35-group E_D was 0.812 / 0.632 / 1.236 at s3 / s4 / s5, with 18 / 3 / 0 context cells shared per forecast. Primary E_D was 1.015 / 0.951 / 2.590. On s5 all three observed RR trans changes were positive and all three predictions were negative. The 35-group E_D was 1.215 on same-segment W14. Keep the registered endpoint.
- In a post hoc check, replacing the three C35 validation movements by their common mean at each horizon changed 35-group E_D from 0.8849 to 0.8864. This is a descriptive control using only predicted movements. For ordered contexts at a fixed clock, the median 33-group movement difference relative to RMS movement increased from 2.97% (B35) to 3.69% (C35), while its absolute norm fell from 0.000245 to 0.000150. Relative sensitivity alone cannot establish history-specific prediction.

**Decision.** Retain calibration as a candidate for further study. No evidence here justifies adopting C35, changing the primary grouping, promoting D33 or opening coupled training. G09F4A R1 remains SCIENTIFIC_NEGATIVE.

## G09F4D · Structural contact background parameterization

**Decision · 2026-12-16.** The owner approved research on a static contact reference for the continuous structural ODE. This replaces the proposed statistical history benchmark. Hi-C is a partial observation. Three context windows still initialize the latent state. A comparable, calibrated and numerically stable structural-only baseline may proceed to coupling research even if it fails to outperform persistence. The forecast comparison remains mandatory. Failure alone does not establish a benefit from coupling.

**Scope.** Compare empirical, analytic and fold-safe exposure backgrounds and a hybrid. Derive how to retain dynamic changes, global normalization and consistent contact feedback. Preserve the original M3 KL and A3. Investigate identifiability and the separate sparse objective path. The published Psi0 includes whole-cohort frequencies. The F4C offset depends on the trained C0 distribution. Neither is a ready-to-use prior for a fresh model.

**Handoff.** Research Agent only. Use the pinned source snapshots and existing aggregate evidence, primary sources and synthetic CPU checks. Return one proposed specification or a documented blocker for review. A future G09F4E matched from-scratch structural-only comparison precedes the proposed G09D coupling study. No new observations, training, model publication or main edits in this task.

### G09F4D acceptance review · 2026-12-16

[Research return](https://github.com/Lord-Valeska/GeneCoDy/commit/d2b25b9c7c17f5976ef644ca31f7fbc8394afd0a) · SHA-256 `ebabf22d7bf8ec8a403992463d9812b670cb8505cf8b2f950b5c60c3685ce9de`. Both archives verified. All 30 return payload hashes and 22 issued files matched. The 21 NumPy checks reproduced their pass labels with small floating-point differences. Reference checks reproduced. The evidence is synthetic and archival. No new observation reads or model training. Literature supports the relevance of genomic distance, visibility biases and a latent state distinct from measurements. It does not establish this estimator or its predictive value.

**Accepted for a proposed experiment.** For each fold, take every distinct canonical window appearing in any of the six training positions once. Compute m_g as the mean of its equal-cell C1 probability masses in group g. Require positive group masses, correct normalization and exclusion of all held-out forecast cells. For each upper-triangle pair e in group g use π_e = m_g/n_g. With trainable residual score R_e(Z), q = softmax(log π + R). Count each diagonal once in the loss and global denominator and mask it in the contact messages. Never renormalize groups back to m during the trajectory. The mean KL over the training windows, restricted to uniform conditional distributions within groups, differs from its minimum by KL(m || proposed group masses). This justifies the static estimator for that restricted objective. Distinct windows can still share cells.

**Independent review corrections.**

- The synthetic offset test uses a uniform pair baseline. In that special case log(m_g/Q_g) already equals log π_e plus a global constant. It mistakenly adds log n_g again per pair. The real W14 s2 fixture has nonuniform C0 predictions. Its fitted offsets applied to a uniform pair baseline miss the target by 0.41958 total variation, while the proposed formula recovers the group masses at zero residual. Keep this slice as a regression test only.
- The review reproduced the F4B packed geometry digest `2b34c404bb7086182ec98572436e46a53697cc73cbd7a4106a7b518780252c85` before the diagonal split and all 35 counts after the split from the pinned node table. FP32 midpoints and log distances compared with FP64 bin edges changed 5,930 labels in the NumPy check. Freeze the canonical FP64 right-tie labels, then split the diagonals and reuse one packed table. The field's block geometry already supplies log1p(distance/1000). Do not apply that transform twice or use it to reconstruct bin membership. Add the same log prior once in block scores, sparse target scores and diagnostic paths, including recomputation in backward.
- The coupled contract sends native derivatives as well as states. At fixed X and Z, a changed G(Z) alters the input of both exchange maps and may change their outputs. Recompute G(0) with the same prior in the differentiable reference. Preserve the H/K zero-reference subtraction and do not subtract G(0) from the native ODE. At fixed parameters the observation rate is dq_e/ds = q_e (dR_e/ds − Σ_f q_f dR_f/ds). Apply this Jacobian separately to G and K. At Z = 0 the state-product derivative vanishes even if G(0) changes.
- The report gives limited quantitative treatment of analytic and hybrid alternatives. Positive fold-safe weights are possible, for example a product of fractional effective lengths with a diagonal convention. That does not establish good short-range calibration. The first RR cis bin spans midpoint separations up to 7.5 Mb. Within-bin fit needs measurement. The published Psi0 uses cohort counts and is excluded. A zero-residual identity alone cannot certify fitted calibration.
- The proposed two trained arms measure the total effect of the background during training and inference. A direct feedback test must fix weights, encoder output and readout and switch the field alone. A static reference scored by itself is distinct from rescoring a learned trajectory.

## G09F4E · Matched structural contact background training

**Approved scope · 2026-12-16.** Start with early0 only. Preflight the estimator, full support, hashes, numerical and gradient parity and coupled reference identities. Then compare two fresh matched structural models at 300 updates. Both start with zero trainable geometry coefficients, so the control differs from historical C0 initialization. Use the original six-point KL, A3, RK4_MAX020 and the full official REF16/REF32 checks. Include static π alone, a control trajectory rescored with π and the prior-trained trajectory replayed with field offsets removed at fixed prior readout. Separate dynamic evidence from eligibility for coupling. Report 33-group displacement, direction, full T and the zero-overlap s5 forecasts.

**Frozen handoff.** Use only physical GPU 7. Fit the P35 reference from the 158 distinct early0 training windows. Use a shared frozen packed label map and the same prior once in the ODE, sparse KL and readout. Both arms must clear preflight before the first update. Only open validation observations after both training receipts. Score step 300 only, with the registered controls and no selection. Require 600 ordered updates across two arms, 272 evaluation records and 204 evaluation comparisons. The static control is derived exactly from the observed entropy and prior.

**Prospective interpretation.** Require a numerically resolved reduction in full KL vs both C0 and Static, in 35-group KL vs C0 and in within-group KL vs Static on both validation and same-segment W14. Flag within-group degradation vs C0 above 0.01 nats for review. Dynamic evidence separately requires a resolved primary improvement over C0 plus E_D below one, positive alignment and positive full T on validation and disjoint s5. Dynamic failure alone does not bar later coupling research. G09F4E_MATCHED_TRAINING_PASS and G09F4E_BLOCKED both await independent review. No other fold, coupling training or official publication is authorized.

### G09F4E acceptance review · 2026-12-17

**G09F4E_MATCHED_TRAINING_PASS accepted.** Calibration passed on both required panels. Dynamic evidence failed. Use P35 as a candidate structural comparator for coupled research. Keep the six-point C1 KL and continuous M3 rollout. No publication, loss change, extra fold or follow-on run authorized.

[Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/1e6002fa18b0f12c1badd93477bfd708a564e973) · return SHA-256 `49ed3d076ffc4b87758c804ae97212c6fff79cc70e56322406ab4e34d361a599`. Both archive checksums, 65 return payload hashes and 23 execution payload hashes passed. All 24 embedded execution files matched the issued package. GPU 7, 18,101 seconds per receipt for the complete job. Review used the archived records and published inputs. No GPU rerun, private checkpoint access or raw contact replay.

- Rebuilt 47,594,646 pair labels from the published node geometry. The label digest, counts and prior digest matched. The 158 returned window mass vectors reproduced the reference and log offsets. The early0 manifest confirms 553 training cells and 66 validation forecast cells with zero shared cells. Both preflight and training receipts record zero validation observation reads.
- Reproduced the 225 + 75 schedule from the 1,020 training rows. Checked both common initialization and all 600 updates against the optimizer hash chains, loss means, guards and checkpoint parameter digests. No training warning. All 32 preflight/training and 204 evaluation solver comparisons passed. Maximum recorded relative state difference 4.37 × 10⁻⁷ or less, contact L1 below 1.93 × 10⁻⁶, relative gradient difference below 3.17 × 10⁻⁴.
- Recomputed the seven panels and numerical contrasts from 272 records. Flags matched and maximum absolute discrepancy was 2.0 × 10⁻¹⁵ or less. Independently recomputed the validation KL breakdown, G, T and displacement scores. These checks address arithmetic and integration error. One seed and three overlapping trajectories limit scientific interpretation.

**Step 300 · early0 validation.** Nine correlated forecasts. KL and full T in nats per forecast. E_D and A use the registered 33 groups. This C0 has the same zeroed geometry initialization as P35.

| Model or control | Full KL | Group KL35 | Within 35 | Class KL | E_D | A | Full T × 10⁶ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 | 4.302795 | 2.900804 | 1.401991 | 0.024898 | 3.1180 | −0.0628 | −70.29 |
| Static | 1.719231 | 0.005242 | 1.713989 | 0.000090 | 1.0000 | 0 | 0 |
| Readout | 1.564493 | 0.162503 | 1.401991 | 0.081681 | 13.1719 | +0.4661 | −70.29 |
| FeedbackOff | 1.240959 | 0.011777 | 1.229183 | 0.004007 | 2.5274 | −0.1838 | −21.87 |
| P35 | 1.238865 | 0.011851 | 1.227014 | 0.003645 | 1.2403 | +0.2613 | −24.01 |

P35 reduced full KL against all four controls on all nine forecasts. Compared with Static, within-group KL improved by 0.486975 while group KL worsened by 0.006609. The net gain was 0.480366. All registered calibration contrasts cleared the numerical threshold and neither panel triggered the within-group warning. Rescoring C0 preserved full T. At fixed P35 weights and readout, restoring the background in the field improved E_D and full KL, but full T remained negative. P35 versus Readout includes effects of training.

| P35 panel | n | Full KL | E_D | A | Full T × 10⁶ | 35-group E_D | Off-diagonal E_D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Validation | 9 | 1.238865 | 1.2403 | +0.2613 | −24.01 | 1.2710 | 0.8107 |
| s3 | 3 | 1.229484 | 1.3664 | −0.1013 | −11.6 | 1.2133 | 1.0007 |
| s4 | 3 | 1.244979 | 1.6796 | −0.0259 | −38.7 | 1.2658 | 0.7829 |
| s5 | 3 | 1.242132 | 0.8098 | +0.7126 | −21.72 | 1.3040 | 0.7701 |
| W14 same segment | 38 | 1.173230 | 0.9486 | +0.0481 | +27.05 | 0.9818 | 0.9957 |
| W14 same, disjoint | 21 | 1.173372 | 0.9395 | +0.0546 | +45.8 | 0.9808 | 0.9927 |
| W14 gap | 4 | 1.162810 | 1.1826 | +0.0342 | +116.9 | 0.9603 | 1.1071 |

- Validation E_D = 1 + 0.76295 − 2 × 0.26131. The excess above one was 0.24034 with numerical floor 1.02 × 10⁻⁶. All three s5 forecasts beat zero change individually. Each s5 target is disjoint from its context, but the three targets share 24 of 30 cells. W14 is development evidence from the training pool.
- Relative to holding the model's own s2 prediction, full G was positive in 9/9. Mean G = +0.0003126, B = +0.0003366 and T = −0.0000240. Only 1/9 full T values was positive. Both validation and s5 mean full T were negative beyond the numerical floors.
- **Post hoc decomposition.** T35 = ⟨ΔP35, Δlog Q35⟩ averaged +20.36 × 10⁻⁶ and the exact residual T − T35 averaged −44.37 × 10⁻⁶. The group contribution was positive and the within-group contribution negative in every forecast under all four numerical modes. RR diagonal mass rose on average at all three horizons while P35 predicted a decline. The restricted off-diagonal diagnostic renormalizes both distributions and cannot replace the primary endpoint.
- **Post hoc common velocity check.** For each of 38 W14 same-segment forecasts let h = s_j − s_2 and v = Q33_j − Q33_2. Compute c = Σ(hv)/Σ(h²) from P35 predictions alone. Across the nine validation forecasts, Σ‖v − hc‖²/Σ‖v‖² = 0.0006151. Replacing model displacements by hc gave E_D 1.2665 versus 1.2403. This describes a nearly common observable movement per unit pseudotime in these groups. It does not establish that the latent field ignores context or that a single Hi-C observation is sufficient.

**G09F5A · approved design.** Test whether RNA adds useful state information to the P35 structural trajectory under the existing continuous coupled equations. Compare fresh full H+K against a matched H-only training run with K disabled. Retain P35 alone as a reference. Pair this with a same-weight K-off replay to separate a direct field intervention from changes during optimization. Use identical M3 inputs and schedules, recompute G(0) with P35 and preserve the zero references. Check per-modality gradients, clipping, RNA forecast performance and contact-space J_D K versus J_D G. Report E_D, A, full T and its group and within-group terms alongside absolute KL, s5 and the common velocity diagnostic. Keep numerical, comparative and absolute dynamic decisions separate. See the frozen handoff below.

## G09F5A · Matched function-to-structure coupling

**Approved and packaged · 2026-12-17.** The two new training arms are HOnly and Full, each with 300 fresh updates on early0. HOnly keeps H and omits K from integration and Adam. Full trains both directions. KOff replays the Full weights with K disabled from the start. Use the archived G09F4E P35 records for structural comparison only after evaluation. No historical weights. Physical GPU 7 only. Execution archive SHA-256 `ffbe9ee9c5e93ed25003501fd0365aa57de56c794e97e68da418e99a0fe48427`.

**Frozen decisions.** Sum the two six-point mean KL losses with unit weights. Use matched initialization, P35, A3 and RK4_MAX020 throughout. Require two preflights before training and two training receipts before validation. Record per-modality audit gradients, clipping, updates and observable contributions H vs F and J_D K vs J_D G. Require 600 ordered updates, 32 fixed training comparisons, 204 new evaluation records, 153 evaluation comparisons and 67 mechanism records. Archive only aggregate evidence for review.

**Prospective interpretation.** Require numerically resolved lower validation E_D, higher alignment and higher full T against both HOnly and KOff for the paired K signal. Report each contrast and historical P35 separately. Assess absolute dynamics on validation and s5 independently of the paired comparison. Flag resolved worsening of full Hi-C or RNA forecast KL versus HOnly on validation and W14 same segment. Compare each model with a common velocity estimated only from its W14 same-segment predictions. Require an improvement over that proxy and a larger improvement than HOnly for the extra-gain flag. Numerical resolution does not establish statistical independence or biological causality. No automatic selection, publication, additional folds or next stage.

### G09F5A acceptance review · 2026-12-17

**G09F5A_MATCHED_TRAINING_PASS accepted.** Paired K signal, absolute dynamic evidence and the beyond-common-velocity criterion all failed. Full improved validation Hi-C forecast KL slightly against both controls. Removing K from the fitted Full model improved 33-group displacement error in every validation forecast. Retain P35 for comparison. No change to the published model or training policy.

[Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/0ee8c24245e51b162be2988fdd978215ab3eb002) · SHA-256 `b4ebae4d66b82b85abd810f5be67e3198ce4dd1bfe6768751086c3ccd7fbede8`. Both ZIP checksums passed. All 72 return payload hashes and all 25 embedded execution files matched. The receipt records 17,821 seconds on physical GPU 7. Review used returned records, the published FCELL manifest and the accepted F4E archive. No GPU rerun, private weight access or raw observation replay.

- The P35 prior file matched F4E byte for byte. Reconstructed the 225 + 75 schedule and checked training and forecast cell disjointness, common and structural initialization hashes, 600 ordered updates, six-point mean KL sums, monitors, checkpoint parameter digests and optimizer hash chains. Preflight and training receipts record zero validation observation reads. No recorded warning or gradient clipping.
- All 32 training-side and 153 evaluation comparisons passed. Maximum relative X and Z errors were below 5.71 × 10⁻⁷ and 4.37 × 10⁻⁷, contact L1 below 7.92 × 10⁻⁷ and relative gradient error below 4.64 × 10⁻⁴. All 67 mechanism records passed the anchor and norm checks. Disabled K gave zero contact contribution.
- Rebuilt all seven panels from the 204 new and 68 historical records. All flags matched. Maximum absolute difference across 3,556 floating-point values was 2.23 × 10⁻¹⁶ or less. Independently reproduced the main contrasts and velocity diagnostics from forecast records.

**Step 300 · early0 validation.** Three overlapping trajectories, nine dependent forecasts, one seed. KL and full T are in nats. A is the registered projection divided by observed energy. R is predicted energy divided by observed energy.

| Arm | Hi-C KL | RNA KL | E_D | A | R | Full T × 10⁶ | s5 E_D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P35 | 1.23886482 | — | 1.24034 | 0.26131 | 0.76295 | −24.012 | 0.80978 |
| HOnly | 1.23885125 | 0.05478258 | 1.22898 | 0.25842 | 0.74581 | −23.907 | 0.79504 |
| Full | 1.23884470 | 0.05478673 | 1.20787 | 0.25412 | 0.71611 | −23.786 | 0.76726 |
| KOff | 1.23884923 | 0.05478671 | 1.16964 | 0.24395 | 0.65753 | −24.504 | 0.72453 |

- Full minus HOnly gave ΔE_D −0.021111, ΔA −0.004298 and ΔR −0.029707. Lower movement energy explains the gain. Full improved Hi-C KL by 6.55 × 10⁻⁶ but raised RNA KL by 4.15 × 10⁻⁶, the only registered adverse flag. This is numerically resolved and small. HOnly still has an RNA gradient path through H into structure.
- Full minus KOff at identical weights gave ΔR +0.058578 and 2ΔA +0.020348, hence ΔE_D +0.038230 (floor 3.14 × 10⁻⁷). All nine had lower full Hi-C KL and higher squared displacement error with K enabled. The normalized movement cosine was 0.30030 for Full and 0.30084 for KOff. The improvement in the registered A alone cannot establish a better direction.
- Full E_D at s3/s4/s5 was 1.35287 / 1.64533 / 0.76726. Full T was negative on average on validation and s5. The validation T35 contribution averaged +19.51 × 10⁻⁶ and the within-group residual −43.30 × 10⁻⁶, with opposite signs in all nine cases. Full T was positive in only one. The s5 targets share no cells with their own contexts but share 24 of 30 cells with each other. W14 same-segment E_D was 0.94690 versus 0.94675 for KOff. Gap E_D was 1.16330 versus 1.14047. W14 remains training-pool development evidence.
- On the nine Full validation forecast states the median ‖J_D K‖/‖J_D G‖ was 0.04726, median cosine 0.08813. Median ‖H‖/‖F‖ was 0.69779. These are within-modality derivative ratios. They do not identify the relative information content of RNA and structure. Both step-300 Full audits showed nonzero K gradients dominated by Hi-C. The largest preclip global norm across training was 0.93657 or less.
- Full beat its own W14 common-velocity approximation by 0.01965 in validation E_D. HOnly gained 0.02141. The incremental criterion failed.

**Post hoc check of the K effect.** For each horizon define d = (Q33_j − Q33_2)_Full − (Q33_j − Q33_2)_KOff. Fit c = Σ(hd)/Σ(h²) on 38 same-segment W14 predictions only, with h the elapsed pseudotime from s2. On validation Σ‖d−hc‖²/Σ‖d‖² = 0.003259. The pooled cosine of d and KOff movement was 0.98564. Adding hc to the KOff movement gave E_D 1.21034, close to Full at 1.20787. Adding only the residual d−hc gave 1.16729 versus KOff at 1.16964. Repeat and both reference solvers preserved the pattern. This is a decomposition of integrated grouped predictions. It cannot establish whether the full latent K field uses sample-specific RNA.

**G09F5B · prior proposal, paused.** Use the retained Full step-300 weights for an RNA initial-state substitution diagnostic with zero updates. Hold structural context, times, parameters and continuous equations fixed. Compare matched X0 with a common training-only X0 and predeclared alternative training RNA starts. Keep F, H and K evolving throughout. Verify that changing X0 with K disabled leaves the structural path unchanged within numerical tolerance. Compare the matched advantage in E_D, A, full T and contact KL, including group versus within-group and common-velocity residuals. Separate reliance on RNA from sensitivity to mismatched states. No launch, retuning or publication authorized.

## G09F6A · History-based state estimation and trajectory continuity

**Research only · approved 2026-12-17.** Investigate how to estimate dynamical states for both networks from M3 while preserving continuous within-network and cross-network dynamics. Compare a three-observation smoother at s0 with an observer at s2 and the existing initializer. Study whether independently estimated states agree where trajectories overlap, and design a single-initialization rollout to test accumulated error. Preserve held-out cells and the frozen gap. No training, model change, checkpoint access or automatic follow-up.

**Coverage audit.** For the executed F5A schedule, the union of s0–s5 integration spans covers 156 of 189 adjacent window intervals (0–26 and 59–189). Starting the solver only at s2 would cover 139 (6–26 and 70–189). Cross-gap integrations would drop from 75 to 63. These are window-index endpoints and counts, not times, independent samples or proof of predictive accuracy. The same field can generate continuous paths from different initial states. Agreement of those paths needs a separate test.

### G09F6A acceptance review · 2026-12-17

**G09F6A_RESEARCH_COMPLETE accepted with corrections.** Decision PROPOSE for a controlled experiment. No empirical performance result for the new state, no approval to train, no change to an official contract. The proposed RNA substitution run G09F5B remains paused.

[Research return](https://github.com/Lord-Valeska/GeneCoDy/commit/399398cfa842a1ac18a648106d51a8b429184ef8) · [Archive](./coupled/G09F6A/GeneCoDy_G09F6A_return_v1.zip) · SHA-256 `468b08429692ff87084fb8022a4ece4b5a6dbbbf380354e26111c3731f032e21`. Both ZIPs passed CRC and SHA-256 checks. All 32 return manifest entries passed. All 24 embedded execution files matched the issue. The supplied coverage check reproduced exactly. The eight synthetic checks passed on replay with maximum absolute discrepancy 8.89 × 10⁻¹⁶ or less across 94 numeric entries. The verifier uses reduced synthetic operators. It does not test the complete proposed implementation, full-domain gradients, training, hardware cost or real predictive performance.

**Scientific assessment.** The shared continuous field gives a well-defined trajectory for a specified initial state under the stated existence and uniqueness conditions. Overlapping time ranges alone do not establish agreement of separately estimated states. A synthetic example achieved overlap error 1.11 × 10⁻¹⁶ and still gave E_D 3.155 and alignment −0.771. Another example had equal initial decoded contacts to rounding but future contact L1 divergence 0.1023. Consequently use continuity as a diagnostic first. Measure future accuracy and drift separately.

Preserve measured X0 and introduce a candidate 4-vector Y per gene inferred from the three RNA measurements and actual rank-clock intervals. Use separate modality encoders. Let (X,Y) evolve continuously under native functional and structure-to-function terms, and Z under native structural and function-to-structure terms. Keep the 128D structural state, P35, A3 and the continuous s0–s5 rollout. At identical X0 and Z0, history-dependent initial rates in a fixed autonomous system require some additional state information. The dimension four, the need for time-varying Y and the sufficiency of Z remain hypotheses. The parameter arithmetic checks out at 264,779 HOnly and 291,979 Full. Preserve s2 initialization as a secondary design option.

**Independent coverage audit.** Verified the three manifest digests, the F5A schedule and all training index lists. Each training graph has two time components under interval overlap, shared endpoints and shared endpoints after both contexts are available. These are potential comparisons, not measured state agreement. The early0 components span 0–26 and 59–189. The FCELL exclusion separates them. The 125–126 rank-clock gap is crossed during training but has no interior targets. The scheduled 300 rows cover 156 intervals from s0 versus 139 from s2, with 75 versus 63 cross-gap rows.

For reproducibility, deduplicate same-s2 histories by the three context indices. Count propagated estimates at a given window by context and forecast position. For checking subsequent agreement, require at least one later observed endpoint available to both estimates in the original rows. Counts below describe dependent opportunities in the training pool only.

| Pool | Same-s2 pairs | With common future | Propagated vs fresh s2 | With common future |
| --- | ---: | ---: | ---: | ---: |
| early0 | 4,398 | 2,010 | 25,213 | 5,343 |
| middle0 | 3,052 | 1,458 | 15,494 | 3,703 |
| middle1 | 4,844 | 2,701 | 26,609 | 8,101 |
| F5A schedule | 345 | 127 | 1,775 | 416 |

Within the 300-row schedule, 18 distinct context pairs share both first and third windows while differing at the middle window. Nine have a common later endpoint. Use them descriptively. Both paired modalities can change in such natural comparisons, so they cannot isolate an RNA effect alone.

**Corrections before any execution.**

- An order-insensitive encoder using different engineered statistics changes feature content as well as order. Prefer a weight-shared symmetrization of the same nonlinear RNA encoder over the two assignments of X1 and X2 at fixed ordered timestamps. Add a matched first-and-last RNA input control retaining the same time grid and all six supervision observations. This separates the value of the middle measurement from the advantage of seeing the latest expression. In the primary RNA perturbation hold all structural inputs fixed. Paired swaps answer a different question.
- Track gradient access at initialization and after the first update. At zero output heads in HOnly, gradients into the new encoder and Y field can start at zero. A nonzero hidden state does not certify gradient flow. Check the Y-to-X head first and the upstream paths once the head is active. Reproduce baseline parameter slices by feature identity. Check analytic K-off independence and gradients, then compare GPU differences to same-input replay noise. Do not infer leakage from FP32 rounding alone. Measure resources before quoting a production budget.
- For the one-start test, (0,5,7) and (0,9,11) occur in the 300-row schedule. (0,6,9) is in the wider early0 pool only. Label all outputs through the last context time as retrospective. Only windows 37–39, 42–44 and 47–49 are designated early0 validation forecasts. Exclude all remaining windows in 27–58, including 40–41 and 45–46, from primary scoring. The nine validation windows fall at s ≈ 0.186–0.247. Reporting to 189 tests stability and development fit through the late segment, without independent late validation. Compare starts as sensitivity, not a posterior interval. Use a finite displacement metric against raw RNA persistence when zero support would make KL infinite.
- The suggested maxsteps 0.02 and 0.01 give identical single substeps on 188 of 189 adjacent intervals. On the published clock those caps yield 191 and 194 steps overall, and 0.005 yields 384. For a genuine convergence check use n, 2n and 4n on each interval, n = ceil(Δs/0.02), alongside the required local REF16/REF32 checks. Compare actual observable derivatives at each state. Report absolute errors when the initial discrepancy is near zero.

**G09F6B · owner-approved scope.** First validate the complete adapter and gradients. Conditional on passing the frozen preflight, compare Base, endpoint-only RNA, symmetrized RNA and ordered RNA in matched HOnly early0 runs. H stays on and K stays off. Keep original M3 supervision, no continuity penalty, no validation-based checkpoint selection. Evaluate changes on held-out future points, the disjoint s5 subset, common-velocity and zero-change baselines, structural tradeoffs, overlap consistency and one-start long integration. Assess incremental history benefit separately from absolute dynamics and long-horizon reliability. A later bidirectional K comparison needs a separate review and authorization.

## G09F6B · registered design

Use the [closed execution package](./functional/G09F6B/GeneCoDy_G09F6B_Execution_v1.zip) on idle physical GPU 7. Source stays on f62e2c87. All four training-only preflights precede optimization. Require 300 fresh updates each in Base (258,505 optimized parameters), Endpoint, Symmetric and Ordered (264,779 each). Preserve the F5A early0 schedule, two audit rows, P35, A3, common initialization, the original unit-weight six-point RNA and Hi-C losses, H on and K off. Mask the middle-frame slots in Endpoint. Symmetric averages both outputs of one nonlinear encoder at fixed times. Check head gradients at step zero and upstream access after one update.

Evaluate only after all four training receipts. Compare Ordered with every control and against its own RNA-only perturbations. The package separates numerically resolved history effects, improvements over persistence and common drift, structural tradeoffs and no-reset reliability. Report the 13 training overlap pairs, both long starts and n/2n/4n refinements. Only nine dependent early0 targets count toward validation. A reliable long integration would still leave the isolated time components and late extrapolation unresolved. No automatic promotion or K run.

**RNA velocity feasibility.** The pinned population reader consumes one full-denominator count matrix. This alone cannot identify spliced and unspliced counts. The independent schema check records only selected H5AD layer names and shapes, with no data values. [GSE238001](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE238001) lists three hBM scRNA libraries and raw data in SRA. Verify barcode recovery and splice evidence before considering a molecular direction check. [RegVelo](https://doi.org/10.1016/j.cell.2026.04.022) is a potential comparator. Its directed TF prior differs from the complete HWG. No molecular velocity estimator, new data extraction or auxiliary loss is part of G09F6B.

## G09F6B · independent review, 2026-12-18

**Accepted execution, negative scientific result.** Reviewed the [return at 438a027](https://github.com/Lord-Valeska/GeneCoDy/blob/438a0274bf5afee4ed9d53513939a17f2a4ee443/transfer/G09F6B/GeneCoDy_G09F6B_return_v1.zip) against the issued 06aa889 package. The 2,852,714-byte return SHA-256 is `8d273e314273343289bf8274681af4bbbf9d7a9cc6f6f33757696679f3980e98`. Both ZIP manifests, CRCs and all 28 embedded execution files matched. GPU 7, 42,703 seconds. Confirmed 12 phase receipts, the four 300-update hash chains, all checkpoint parameter hash links to evaluation, 268 local solver comparisons and 272 evaluation records. No triggered audits or clipping. Maximum local X/Y/Z relative errors were 7.75e-7 / 4.51e-7 / 4.37e-7, full contact L1 8.03e-7. Separate Hi-C gradients to functional-only modules were zero. Upstream RNA gradients were zero as designed at initialization and active after one update. The final 100 Ordered updates had median encoder and latent field gradient norms 0.00375 and 0.000287.

The pinned early0 manifest reproduced the 225+75 schedule, 158 distinct prior windows, 553 training cells and 66 held-out forecast cells with zero intersection. Each validation trajectory has 18, 3 and 0 cells shared with context at s3, s4 and s5 respectively. Nine forecasts come from three related trajectories on a reused fold. Reaggregated 4,124 numeric summary fields to maximum absolute discrepancy 1.78e-15. Separately recomputed primary displacement from scalar energies and folded contact masses. Server-only weights, private traces and per-gene predictions were unavailable for independent forward replay.

| Step 300, early0 | RNA KL | RNA E_D | RNA A | RNA common E_D | RNA s5 E_D | Hi-C KL | Hi-C E_D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 0.054783 | 1.0268 | +0.01950 | 1.0378 | 1.0430 | 1.238851 | 1.2290 |
| Endpoint | 0.049969 | 1.0958 | −0.00440 | 1.0478 | 1.1383 | 1.238852 | 1.2277 |
| Symmetric | 0.049080 | 1.1414 | −0.02156 | 1.0468 | 1.1975 | 1.238854 | 1.2249 |
| Ordered | 0.049943 | 1.1240 | −0.01497 | 1.0480 | 1.1719 | 1.238853 | 1.2256 |

**Levels and changes.** Ordered vs Base reduced RNA KL at all nine points (8.83% on average) and worsened RNA displacement at all nine. Its mean KL advantage was already 0.008390 at the last context point and shrank to 0.002607 by s5. Ordered lost all nine KL comparisons to Symmetric and all nine displacement comparisons to Endpoint. The three Ordered-minus-control pooled RNA E_D effects were +0.097268, +0.028249 and −0.017395, all numerically resolved. Neither registered RNA criterion passed. The 38 W14 same-segment development forecasts show the same tradeoff vs Base (KL 0.06894 vs 0.07437, E_D 1.1034 vs 1.0348). The four gap forecasts give E_D 1.0282 vs 0.9863. For Hi-C the small Ordered E_D improvement vs Base coincides with a resolved KL increase of 1.84e-6 and negative full T (−2.39e-5). K remained disabled throughout.

**Direction check.** With u = observed change from s2 and v = modeled change from the model’s own s2, each Ordered u·v/||u||² was negative (−0.02421 to −0.00288) across all four solver modes. The same holds for Symmetric. For any positive rescaling c of these fixed displacements, E_D(c) = 1 + c²R − 2cA exceeds 1. Changing amplitude alone cannot correct this. This observation concerns the measured pseudobulk increments. It does not establish a reversed biological field.

| Ordered RNA-only probe | KL | E_D | A |
| --- | ---: | ---: | ---: |
| Unchanged | 0.049943 | 1.1240 | −0.01497 |
| Swap12 | 0.048844 | 1.1365 | −0.01982 |
| Rep0 | 0.054521 | 1.0356 | +0.01810 |
| UnifLag | 0.049902 | 1.1223 | −0.01448 |

Swap12 improves KL while worsening displacement. Repeating x0 restores positive inner products in eight of nine cases but still loses to zero change in aggregate. Maximum structural relative discrepancy across probes was 8.84e-8 or less. History affects the model. Correct ordering did not supply the registered benefit. Removing history at inference is a diagnostic only.

**Continuation.** Verified both 190-window rank clocks and 191/382/764 substeps. Maximum normalized X, Y and Z discrepancies across refinements were 1.21e-6, 5.18e-7 and 5.80e-7. Full contact L1 stayed below 6.15e-7. The table gives pooled RNA squared error divided by holding the last observed context constant on the nine early validation windows. This observable-level error uses a different anchor from local E_D.

| Arm | Start (0,5,7) | Start (0,9,11) |
| --- | ---: | ---: |
| Base | 1.454 | 1.436 |
| Endpoint | 1.515 | 1.451 |
| Symmetric | 1.492 | 1.416 |
| Ordered | 1.505 | 1.446 |

All eight trajectories lost to persistence on every validation target at every refinement. The relative difference between the two Ordered RNA starts grew to 22.1% at window 189. Late windows provide development and sensitivity evidence only. Among the 13 paired overlap checks per arm, the nine same-endpoint middle-frame pairs yielded median Ordered relative gaps of 0.96% in X and 10.99% in dX/ds at the shared point and 2.23% in X at the common future. These natural pairs change both modalities. Solver convergence alone cannot establish one history-independent inferred trajectory.

**RNA data check.** The server H5AD has X shape 27,619 × 27,565, zero layers and no raw/X. This file cannot supply paired spliced and unspliced counts directly. Other source files and read-level recoverability remain untested.

**Design motivation.** G09F6C will test a shared functional graph operator for all five dynamic attributes of each gene. Currently the signed expression edge and gate cannot read latent attributes directly. Compare a matched control masking just latent access to edge computation with full access, holding the history encoder, directed HWG, evidence features, native loops, joint state, expression constraints, H-only setting, solver and objective fixed. Use the same output parameterization in both arms. Add a paired forecast KL comparison against holding each model’s predicted s2 distribution fixed, with no extra loss. Keep the original displacement and no-reset checks. A gate-access benefit alone would not prove an ordering advantage. No change to the official models or velocity pipeline.

## G09F6C · approved experiment

The [execution package](./functional/G09F6C/GeneCoDy_G09F6C_Execution_v1.zip) specifies one paired early0 pilot on idle physical GPU 7. Masked and Unified have the same ordered RNA initializer, five dynamic attributes per gene, 265,771 allocated parameters, HWG, original self-loops, eight evidence features, H on, K off, P35, A3, 300 fresh updates each and the original six-point loss. All preflights precede training. Both training receipts must pass before evaluation.

One directed edge representation and one sigmoid attention gate feed expression production, degradation and latent messages. Masked zeroes the four latent input coordinates at each endpoint only during edge computation. Both arms otherwise use the full local state. The extra 64×8 input weights start at zero and stay inactive under masking. Effective capacity thus differs by 512 weights. Reported effects concern the whole edge map. Ordered history is held fixed.

For each future target compare forecast KL with the KL from holding the same model's predicted s2 distribution fixed. Positive gain favors continuation. EdgeOff reuses the exact predicted state at s2 and masks only subsequent edge access, with the same treatment in Masked as a null control. The package separately evaluates relative displacement, alignment and KL gain, post-s2 reliance, structural tradeoffs, absolute RNA dynamics, and two no-reset trajectories through 189. This comparison has no additional loss or automatic promotion rule.

CPU checks covered start parity, both directed endpoints, latent and expression gradients, boundary conditions, K-off independence, paired KL identities, matched s2 replay and continuous integration. A separate synthetic functional graph at the official node, edge and self-loop counts passed masking and gradient checks. These tests carry no biological result.

## G09F6C · independent review, 2026-12-19

**Execution accepted. Scientific result negative.** Reviewed the [return at e01aeaa](https://github.com/Lord-Valeska/GeneCoDy/blob/e01aeaa13e53128c6f0f0fe1555bf40df56b34c2/transfer/G09F6C/GeneCoDy_G09F6C_return_v1.zip) against the [issued package at 1b4ffad](https://github.com/Lord-Valeska/GeneCoDy/blob/1b4ffadcb6878b576c54f3d87e32d3eac6b87042/transfer/G09F6C/GeneCoDy_G09F6C_Execution_v1.zip). The 1,571,220-byte return SHA-256 is `c5347b45345d88fd397cd8b1862a9e4550fa1156cd6b2592a52663f80e833922`. Both manifests, CRCs and the 27 embedded execution files matched. GPU 7, 22,491 seconds. Both arms completed 300 fresh updates. Verified six phase receipts, the schedule, 600 optimizer transitions, hash links through step 300, 134 local solver comparisons, 136 evaluation records, 288 probe records and both full rank clocks. No clipping or triggered audits. Maximum local relative X/Y/Z discrepancies were 8.33e-6 / 8.00e-7 / 4.37e-7, with contact L1 below 8e-7. Reaggregated 2,062 summary values within 1.12e-15, and independently checked the primary energy, KL and continuation contrasts. No independent forward replay of private checkpoints or raw observations.

The historical 225+75 schedule and 158-window prior matched. Training and validation forecast cell sets were disjoint (553 and 66). Training receipts report zero validation observation reads. Both arms started from the same active parameter hash. The latent edge weight norm stayed zero in Masked and reached 0.52957 in Unified. Unified had nonzero edge gradients on every update, with non-loop gate RMS changes of 0.00865–0.00878 on the three validation s2 states when masked. The contrast involves the whole edge computation, including signed effects and vector messages. Neither an attention-only effect nor a causal gene-regulatory mechanism is identified.

### What improved and what deteriorated

For each future target, gain = KL(target || predicted s2) − KL(target || forecast). Positive gain favors continuation. RNA E_D compares predicted and observed changes, each relative to its own s2. A is their pooled inner product normalized by observed change energy. Zero change scores E_D=1. The nine targets belong to three correlated trajectories on a previously used early0 fold.

| Step 300 | Future RNA KL | Held-s2 KL | Gain | Positive gains | RNA E_D | A | Hi-C E_D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Masked | 0.049886 | 0.051936 | +0.002050 | 8/9 | 1.12590 | −0.01566 | 1.22546 |
| Unified | 0.049762 | 0.047562 | −0.002200 | 3/9 | 1.23420 | −0.06177 | 1.23168 |
| Unified with EdgeOff after s2 | 0.050707 | 0.047562 | −0.003145 | 0/9 | 1.01688 | +0.01469 | — |

Unified's s2 reconstruction KL was 0.030347 vs 0.042423. On the future targets it had a 0.004374 KL advantage if both arms held their own predicted s2 constant. Its lower continuation gain consumed 0.004250 (97.2%) of this advantage, leaving just 0.000124 lower mean forecast KL. Unified lost all nine paired gain and E_D comparisons. The pooled differences in gain and E_D were −0.0042496 and +0.108298 with numerical floors of 5.03e-8 and 7.73e-7. Lower alignment accounted for 85.1% of the E_D increase by E_D = 1 + R − 2A. Full contact KL also increased by 5.72e-6. These are numerical contrasts, without claims of statistical significance.

| Forecast | Shared cells out of 30 | Masked gain | Unified gain | Unified E_D | EdgeOff E_D |
| --- | ---: | ---: | ---: | ---: | ---: |
| s3 | 18 | +0.002935 | +0.002676 | 1.08740 | 0.99647 |
| s4 | 3 | +0.002892 | −0.001303 | 1.19270 | 1.00532 |
| s5 | 0 | +0.000323 | −0.007972 | 1.32772 | 1.03513 |

**Within the same trained model.** EdgeOff retained identical predicted expression, latent and structural state through s2. At every one of nine points the observed-versus-predicted displacement inner product changed from negative to positive and E_D decreased. The pooled E_D reduction was 0.217315. The mean KL cost was 0.000946, driven by s3 and s4. At s5 masking also reduced forecast KL on all three targets (mean 0.058133 to 0.056536). Results held across repeat, REF16 and REF32. Masked null replay changes were below 5e-11 in mean KL and 4e-9 in E_D. EdgeOff did not beat zero change overall and did not improve upon the model's own held-s2 KL. No recommendation to deploy a switch at s2.

**Reliability and overlap.** On the 38 W14 same-segment development targets, Unified gained over its own held s2 on 15/17 with shared cells (mean +0.002123) and 0/21 without (−0.006471). Masked achieved 16/17 and 10/21 respectively. Rechecked memberships directly. Shared-cell targets span 2–10 window increments, disjoint targets 10–24. Horizon and reuse covary. The four separate gap targets gave mean gains of −0.00791 Masked and −0.01798 Unified. No-reset integration converged numerically across n,2n,4n. On the nine designated validation points, pooled squared RNA error relative to holding the last observed context was 1.506 and 1.446 for Masked and 1.679 and 1.448 for Unified using the two starts. Both models lost at every target. At window 189 the relative between-start expression difference was 22.6% Masked and 43.6% Unified. Late points are development only.

**G09F6D · design motivation.** Use the two retained checkpoints without training to separate the influence of cell reuse from genuine forecasting. On these rows every target cell shared with context is in s2. For fixed predictions the paired KL gain is linear in the target distribution. Evaluate it on cells retained from s2 and newly entering cells separately at the same horizon, then verify that their cell-count-weighted mean reproduces each full target gain. Also compare the entering and exiting populations, and the predicted displacement against an anchor independent of context sampling where feasible. Keep disjoint targets and cross-gap development separate. This could test whether the short-horizon advantage survives on fresh cells before changing architecture or loss. The subsequent approval covers only the diagnostic below.

## G09F6D · approved checkpoint replay

The [execution package](./functional/G09F6D/GeneCoDy_G09F6D_Execution_v1.zip) locates both original G09F6C step-300 checkpoints by digest and reuses the exact Masked and Unified models. Use only physical GPU 7. Zero optimizer updates, no EdgeOff intervention, no new objectives and no changes to main. Verify the archived six-point RNA KL, held-s2 KL and per-target gain under MAX020, repeat, REF16 and REF32.

For a fixed forecast define g(P) = P · log(qj/q2) with each model's own predicted s2 distribution. Split the 30 equally weighted target cells into retained R and incoming I, and the s2 window into R and exiting X. If r is the retained fraction, check G = r g(R) + (1−r) g(I) and T = G − g(P2) = (1−r)[g(I)−g(X)]. Compute these per forecast before aggregation. Empty retained groups have zero contribution and no defined mean. Return only panel-level summaries and audit errors.

The primary comparison uses the six mixed validation targets, with separate s3 and s4 summaries. The three s5 targets have no shared cells. Keep W14 mixed (17), disjoint (21) and gap (4) panels distinct. For eight W14 rows, also compare displacement between two forecast endpoints that share no cells with the input context. No validation row qualifies for that last check. Matching horizons cannot remove cell composition or pseudotime differences. This diagnostic cannot establish causality.

Package checks covered original row identities and archived reference values, both synthetic checkpoint restores, equal-cell weighting, missing support, empty groups, 408 synthetic target replays, and return archive validation. Server replay and review are recorded below.

## G09F6D · independent review, 2026-12-19

**G09F6D_OVERLAP_AUDIT_PASS accepted.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/5f0a3ea1e284bc7fc07168f51f5de8bef98495d3) · [return](./functional/G09F6D/GeneCoDy_G09F6D_return_v1.zip) · SHA-256 `c455f37422d0a49e1787d2a6d43f33ee2f473d09cf1278dc615210602e09ae07`. Both archives passed CRC and manifest checks. All 20 execution files matched the issue. The receipt records physical GPU 7, 1,523 seconds, zero updates. Both reported checkpoint and parameter hashes match G09F6C step 300.

Verified memberships against the early0 manifest and the 136 archived evaluation records against the issued references. Recomputed panel gains from G09F6C held and forecast KL, and displacement from archived scalar energies across both arms and all four modes. Maximum differences were 4.69e-10 for gain and 1.62e-8 for displacement statistics. Rechecked summary identities, effects, numerical floors and paired differences. All registered effect signs were numerically resolved. The server reported 408 target evaluations with maximum replay error 1.68e-9, weighted closure error 1.05e-17, mass error 4.45e-16 and solver relative error 8.33e-6 or less. Original checkpoints, single-cell scores and per-target subgroup vectors stayed private. Independent review covers the released aggregates and prior records. A separate raw-data forward replay was unavailable.

### Which cells benefit from continuing beyond s2?

Gains are in 10⁻³ nats relative to holding each model's own predicted s2. A positive gain means lower KL. R, I and X denote unweighted group means for retained, incoming and exiting cells. T compares the change in fit to the future population with the change in fit to the s2 population. The weighted terms are formed within each forecast before averaging.

| Panel | Model | G | R | I | X | T | Positive I |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mixed validation (6) | Masked | +2.914 | +3.231 | +2.748 | +3.534 | −0.698 | 6/6 |
| Mixed validation (6) | Unified | +0.687 | +3.631 | −0.396 | +4.236 | −3.585 | 3/6 |
| s3 (18 retained) | Unified | +2.676 | +3.764 | +1.045 | +3.380 | −0.934 | 3/3 |
| s4 (3 retained) | Unified | −1.303 | +3.498 | −1.836 | +5.092 | −6.236 | 0/3 |
| s5 (0 retained) | Unified | −7.972 | — | −7.972 | +4.066 | −12.039 | 0/3 |
| W14 mixed (17) | Masked | +3.520 | +5.388 | +2.949 | +3.547 | −0.573 | 15/17 |
| W14 mixed (17) | Unified | +2.123 | +6.043 | +0.543 | +4.164 | −2.637 | 10/17 |
| W14 disjoint (21) | Masked | −0.602 | — | −0.602 | +2.742 | −3.344 | 10/21 |
| W14 disjoint (21) | Unified | −6.471 | — | −6.471 | +3.700 | −10.171 | 0/21 |

Both models show a retained advantage in both mixed panels. Only Unified on mixed validation meets the registered retained-only pattern in the aggregate. Its retained contribution was +1.304 and incoming contribution −0.617. At s3 both were positive (+2.258 and +0.418). At s4 the small retained contribution (+0.350) could no longer offset incoming harm (−1.653). The pattern does not extend to every horizon or to the W14 mixed mean. Masked incoming gains at s3/s4/s5 were +2.655, +2.842 and +0.323. Neither arm passes consistent incoming benefit. The four separate cross-gap development gains averaged −7.912 for Masked and −17.977 for Unified.

**Paired attribution.** Across all nine validation forecasts, Unified minus Masked gain was −4.2496 in these units, comprising +0.1336 from retained cells and −4.3832 from incoming cells. The same signs occur in W14 same-segment development (+0.1229 and −3.9913). This comparison concerns continuation relative to each arm's own baseline. The absolute mean future KL of Unified remained slightly lower in G09F6C. Unified's continuation improved the fit to the s2 population by +4.2030 on average, but T averaged −6.4026 and was negative in 9/9. Masked had T = −1.6532 with 8/9 negative. Even positive incoming gains can coexist with stronger improvement on exiting cells.

**Anchor sensitivity.** On the eight W14 endpoint pairs free of conditioning cells, pooled E_D and A were 0.98425 and +0.01903 for Masked, 0.98755 and +0.01718 for Unified. Six of these pairs shared cells between their endpoints. No validation row qualified. The weak improvement over zero change on these development pairs limits any claim that the vector field runs backwards. Three related validation trajectories, membership, pseudotime and the prediction horizon remain confounded. This audit supports differential scores, without establishing leakage, causality or independent generalization. Keep the G09F6C negative decision.

### G09F6E · design motivation

A secondary review of the 300 paired G09F6C pre-update logs found 600 context targets after s0, 431 mixed forecasts and 469 disjoint forecasts. Of 45,000 equal-weight cell appearances across s1–s5, 23,671 also occur in their own input context. This 52.6% describes target composition only. The mean Unified minus Masked RNA KL differences were −0.004950, −0.004113 and −0.001193 respectively. These are evolving training models, with different horizons in each subset. They do not measure gradient influence.

Test the RNA supervision window with a matched Unified control. Keep the same five attributes per node, shared directed graph, ordered initializer, continuous s0–s5 rollout, 300-row schedule and Hi-C objective. Compare original RNA KL with forecast-only RNA KL at s3–s5, preserving the total coefficient on nontrivial RNA terms (5/6). Retain full-window targets to preserve the population estimand. Report absolute future KL, s2 fit, incoming gain by horizon, T, displacement and Hi-C safeguards. A larger gain obtained by worsening the s2 baseline is insufficient. The subsequent approval covers the paired test below.

## G09F6E · approved matched training, 2026-12-19

[Execution package](./functional/G09F6E/GeneCoDy_G09F6E_Execution_v1.zip) · [SHA-256](./functional/G09F6E/GeneCoDy_G09F6E_Execution_v1.zip.sha256). Run once on idle physical GPU 7 using AGENT_TASK.md. Fresh Control and ForecastOnly fits share the G09F6C Unified model, all 265,771 active parameters at initialization, the ordered three-frame encoder, HOnly, P35, A3, actual M3 intervals and the 300-update early0 schedule. Both preflights precede optimization. Both training receipts must pass before step-300 evaluation. No history detachment, s2 reset, K, other fold or main edit.

Control uses the six-point mean RNA KL with s0 exactly zero. ForecastOnly uses (5/18) times the sum of the three forecast RNA KL terms. Hi-C retains its six-point mean in both fits. The complete s0–s5 forward path is differentiable in both. Audit all pointwise losses and the actual weighted objective. Equal nominal RNA coefficient sums do not imply equal gradient norms.

The predeclared comparison requires simultaneous improvement in absolute future RNA KL, displacement, alignment and continuation gain. Compare incoming absolute KL, incoming gain and turnover T on validation, s5 and W14 disjoint. Guard against deterioration in RNA and Hi-C KL and displacement. Score absolute dynamics separately, including the zero-change and common-drift controls. Keep the two continuous 190-window rollouts as diagnostics. Reused early0 and W14 provide dependent evidence. No automatic promotion or publication.

## G09F6E · independent review, 2026-12-19

**G09F6E_MATCHED_TRAINING_PASS accepted.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/66dac052ad714de31b21eea005c1e152c40371ae) · [return](./functional/G09F6E/GeneCoDy_G09F6E_return_v1.zip) · 1,601,526 bytes · SHA-256 `4ede5ee20747a63c7dd716534297d88411ea6ea03f2694d318f0594e682d32df`. Relative RNA and paired incoming criteria passed. Overall objective support and absolute RNA dynamic evidence both failed. Retain ForecastOnly for diagnosis. No change to official objectives or contracts.

**Execution checks.** GPU 7, 21,901 s. Both CRCs and manifests passed. All 29 embedded execution files matched the issue. Reconstructed the 225 + 75 schedule, prior and FCELL split (553 training cells, 66 held-out forecast cells, zero intersection). The two Unified fits share the pinned 265,771-parameter initialization. Verified six receipts, two 300-update Adam hash chains and links to step-300 evaluation. Recomputed the assigned RNA weights and joint losses at every update and all 48 scheduled audit records. No clipping or triggered audit. All 134 local solver comparisons passed. Peak relative X/Y/Z discrepancies were 8.33e−6 / 7.98e−7 / 4.37e−7 or less. Peak contact L1 was 8.01e−7 or less. Control reproduced G09F6C Unified validation RNA KL and E_D within 8e−9.

Reaggregated 136 evaluation rows, 408 RNA displacement records, turnover panels and both long starts. Across 2,938 numeric summary fields the largest discrepancy was below 8.5e−16. Checked membership counts and the released weighted identities separately. The server's maximum target-level turnover closure error was below 1.05e−17. The release contains aggregate subgroup scores and checkpoint digests. No independent raw-cell inference or checkpoint rehash was possible here.

### What changed when direct RNA reconstruction was removed?

Full-window RNA KL and gain use nats. Gain compares continuing integration with holding each arm's predicted s2. E_D uses the observed and predicted s2 as separate origins. A is the displacement inner product divided by observed change energy.

| Panel | Control KL | ForecastOnly KL | Control gain | ForecastOnly gain | Control E_D | ForecastOnly E_D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Validation (9) | 0.049762 | 0.048150 | −0.002200 | +0.001206 | 1.23420 | 1.15957 |
| s3 (3) | 0.039946 | 0.042444 | +0.002676 | +0.003464 | 1.08740 | 1.05682 |
| s4 (3) | 0.051207 | 0.049161 | −0.001303 | +0.002103 | 1.19270 | 1.13176 |
| s5 (3) | 0.058133 | 0.052845 | −0.007972 | −0.001949 | 1.32772 | 1.22392 |
| W14 same (38) | 0.067955 | 0.066114 | −0.002626 | +0.001463 | 1.16049 | 1.10806 |
| W14 disjoint (21) | 0.077146 | 0.072540 | −0.006471 | −0.000494 | 1.18154 | 1.12169 |
| W14 gap (4) | 0.157253 | 0.146185 | −0.017977 | −0.004737 | 1.06470 | 1.02899 |

**Absolute versus relative fit.** ForecastOnly reduced validation forecast KL by 3.24%. KL worsened at all three s3 points and improved at all six s4/s5 points. The s2 reconstruction KL rose from 0.030347 to 0.035357. When scored on future targets, the held-s2 KL rose from 0.047562 to 0.049356. Of the +0.003406 improvement in gain, 47.3% came from lower forecast KL and 52.7% from the weaker held baseline. At s5 the forecast accounted for 87.8% of the improvement. ForecastOnly still lost to its own held prediction on all three s5 targets. W14 disjoint KL improved on 21/21, but only 10/21 beat the arm's own held s2.

**Incoming cells.** Validation incoming KL fell from 0.068478 to 0.065866. Incoming gain rose from −0.002921 to +0.000732. By horizon, ForecastOnly incoming gains were +0.002414, +0.001731 and −0.001949. RNA turnover T improved from −0.006403 to −0.004311 but remained negative on 9/9. Continuing the rollout improved the fit to the old population more than the fit to the future one. Incoming KL, gain and T improved together on validation, s5 and W14 disjoint, passing the paired criterion. Consistent positive incoming benefit failed.

**Local displacement.** All nine targets improved in E_D and A, but every inner product was negative at all four solver settings. Pooled A moved from −0.06177 to −0.04330. By E_D = 1 + R − 2A, lower predicted energy accounts for 50.5% of the 0.07463 reduction. Both arms lost to zero displacement and the W14 common drift. On the eight development pairs with both endpoints disjoint from context, E_D moved from 0.98755 to 0.98206. Six of the pairs have internally overlapping endpoints.

**Hi-C safeguards.** Five resolved increases blocked objective support. Contact E_D rose by 0.003481 on validation and 0.003301 on s5. Full contact KL rose by 3.74e−6 on s5, 3.20e−6 on W14 same and 7.14e−6 on W14 disjoint. These effects exceed the registered numerical floors. Their small magnitude and the dependence among forecasts limit broader interpretation. Validation full contact KL decreased by 3.51e−7.

### Continuous rollouts and proposed follow-up

Both no-reset starts covered 190 windows and passed n/2n/4n numerical checks. The squared error relative to persistence of the last observed context fell from 1.679 to 1.338 for (0,5,7) and from 1.448 to 1.210 for (0,9,11). Both lost to persistence at every designated forecast. Relative between-start expression discrepancy at window 189 fell from 43.6% to 36.5%. Late windows remain development only.

An exploratory recheck of long-path energies found positive inner products on all nine targets from each start at all three refinements. ForecastOnly pooled A was +0.229 and +0.284. Both displacements use the same observed context origin there, unlike the local metric. A shared origin can create positive alignment. These scores cannot establish whether the model predicts the changes within the forecast interval.

**G09F6F design motivation.** Replay both step-300 checkpoints with zero updates. Score observed and predicted increments strictly between windows 37→47, 38→48 and 39→49, comparing local initialization with each of the two uninterrupted long starts on the identical intervals. Verify direction, E_D and the paired log-score advantage of assigning predictions to the correct temporal order over swapping endpoints. Include a common drift comparison. Each pair has disjoint endpoints and both are free of the long starts' context cells. For the local start the earlier endpoint shares 18 cells with context. Report this distinction and the dependence across pairs. The existing scalar records do not contain the required cross-time inner products. The subsequent approval covers the diagnostic below.

## G09F6F · approved matched interval audit, 2026-12-19

[Execution package](./functional/G09F6F/GeneCoDy_G09F6F_Execution_v1.zip) · [SHA-256](./functional/G09F6F/GeneCoDy_G09F6F_Execution_v1.zip.sha256). Replay the G09F6E Control and ForecastOnly step-300 checkpoints on physical GPU 7. Zero optimizer updates. Use the three original local M3 routes plus single starts (0,5,7) and (0,9,11), integrated from 0 through 49 without resetting. Verify each checkpoint against 408 local and 72 continuous RNA KL references including repeats. Use three identical pairs on each route. The six endpoint windows contain 66 distinct cells.

For each pair use observed and predicted endpoint differences, removing any shared starting observation from the displacement calculation. Compare the correct temporal assignment with the swapped assignment by the difference in summed KL. Compare pooled displacement with zero movement and the model's W14 same-segment common drift. Require numerically resolved positive A and time-order margin for direction. Interval benefit also requires E_D below one and improvement over common drift. Evaluate each long start separately and require both to pass for a robust long-start result. Return scalar interval evidence and aggregate comparisons only. No model promotion or changes to main.

## G09F6F · independent review, 2026-12-19

**G09F6F_INTERVAL_AUDIT_PASS accepted. Direction passed for Long7 and Long11 in both arms. No route passed interval benefit.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/57006c9f93babf4804cdea923275b7690d050638) · [return archive](./functional/G09F6F/GeneCoDy_G09F6F_return_v1.zip) · 68,645 bytes · SHA-256 `74666008b3aabca6771379c6dc8b24596468b97e81c509443d928820533137d8`.

**Execution and verification.** The receipt records GPU 7, 2,149 seconds and zero updates. Both CRCs and manifests passed. All 20 execution files matched the issue. Both checkpoint and parameter digests match the G09F6E step-300 ledgers. Checked the archived RNA references, W14 drift control, interval membership and clocks. Each arm reports 408 local and 72 continuous KL checks, with maximum error below 1.15e−9 across both arms. Maximum relative state discrepancies were 8.33e−6 for X, 7.98e−7 for Y and 4.08e−7 for Z or less.

Recomputed all 72 interval records across 24 route and solver combinations from the returned scalar energies and KL terms. All 144 correctly assigned endpoint KL values matched G09F6E within 5.19e−10. The largest KL identity discrepancy was below 4.28e−17. Recomputed 264 effects with their numerical floors and signs. Maximum discrepancy in the 528 values and floors was 1.12e−15 or less. The only six unresolved contrasts were the common drift compared with itself across routes. Raw vectors and checkpoint files stayed on the server. The independent review could verify recorded hashes and aggregate arithmetic, without rerunning inference.

### Matched changes at 37→47, 38→48 and 39→49

A is the pooled inner product divided by observed change energy. The order margin is swapped minus correct summed KL, averaged over pairs. Positive values favor the correct assignment. Hold gain is later-target KL under the earlier prediction minus KL under the later prediction. Drift gain is common-drift E_D minus model E_D. KL quantities are in nats.

| Arm | Route | E_D | A | Order margin | Hold gain | Drift gain | Endpoint KL |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Control | Local | 1.15697 | −0.03721 | −0.005881 | −0.007928 | −0.135576 | 0.04904 |
| Control | Long7 | 1.01673 | +0.01179 | +0.000293 | −0.014854 | +0.004660 | 0.08693 |
| Control | Long11 | 1.02315 | +0.00776 | +0.000290 | −0.012164 | −0.001756 | 0.07569 |
| ForecastOnly | Local | 1.10959 | −0.02686 | −0.004555 | −0.003333 | −0.095014 | 0.04764 |
| ForecastOnly | Long7 | 1.00973 | +0.01099 | +0.000272 | −0.010560 | +0.004848 | 0.07194 |
| ForecastOnly | Long11 | 1.01435 | +0.00834 | +0.000283 | −0.008542 | +0.000231 | 0.06472 |

**Direction survives the change of origin.** Both long starts have positive A and order margin on each pair in both arms. Both local fits have negative signs on each pair. The same signs hold across all solver modes. The long-start result cannot be attributed entirely to subtracting the same early observation. ForecastOnly pooled displacement cosines are only 0.0617 and 0.0474 for Long7 and Long11. The projection along the observed change remains small compared with the total predicted change.

**Ordering and prediction.** Both long starts prefer the earlier prediction for both observed endpoints on every pair. For ForecastOnly Long7, moving from the earlier to later prediction raises KL by 0.010831 on the earlier target and by 0.010560 on the later one. Their difference gives a positive order margin of 0.000272. Every route loses to holding the earlier prediction on the later target and to zero displacement on each pair. ForecastOnly beats the pooled W14 common drift from both long starts, but the drift itself exceeds E_D=1. Correct temporal assignment alone provides weak evidence.

**Effect of supervision.** ForecastOnly reduced mean endpoint KL and E_D on all three routes. On Long7 and Long11, order margins decreased by 2.13e−5 and 6.95e−6. By E_D = 1 + R − 2A, the Long7 reduction of 0.00700 comes from a 0.00860 drop in R partly offset by worse A. On Long11, R fell by 0.00763 and A rose by 0.00058. Forecast-only supervision improved levels and reduced motion, with no consistent improvement in time ordering. No model or loss is promoted.

### G09F6G · design motivation

The three pairs have disjoint endpoints internally, but adjacent earlier windows share 27/30 cells and adjacent later windows share 27/30. All six windows use only 66 distinct cells. This is one short, reused region. The local start shares the first 18 cells of each earlier endpoint with its context. Neither long start shares any. Elapsed integration time, observation reuse and context differ together.

Before a new training run, test whether the measured RNA change is reproducible across disjoint cell subsets. With the same fixed predictions, split the earlier and later endpoints at the same within-window ranks (first 18 and last 12). The last 12 in both endpoints are free of each corresponding local context. For all routes decompose the displacement inner product and order margin linearly, using weights 18/30 and 12/30. Check sensitivity to rank-balanced split halves. Keep subgroup scores aggregate and distinguish rank and composition effects from a causal effect of overlap. The subsequent approval covers the diagnostic below.

## G09F6G · approved RNA reproducibility and overlap audit, 2026-12-19

[Execution package](./functional/G09F6G/GeneCoDy_G09F6G_Execution_v1.zip) · [SHA-256](./functional/G09F6G/GeneCoDy_G09F6G_Execution_v1.zip.sha256). Replay G09F6E Control and ForecastOnly step-300 checkpoints on physical GPU 7. Verify the G09F6F full-window evidence across Local, Long7 and Long11 with no updates. Split both endpoints of 37→47, 38→48 and 39→49 into first 18 and last 12 by within-window rank. Keep all predictions fixed. The last 12 are absent from each corresponding local context, with reuse across adjacent rows possible.

Check observed direction across globally disjoint, rank-balanced halves of 33 distinct cells each. Separately calculate the exact expected inner product over adjacent-rank splits within each pair. Decompose the displacement inner product and order margin with 0.6 and 0.4 weights. Test the unweighted contrast to distinguish a group effect from group size. Report whether the Local versus continuous sign gap persists on the last 12 and whether both halves agree. The intervals remain dependent and composition can vary with rank. Only pooled subgroup scalars leave the server. No training or model promotion.

## G09F6G · independent review, 2026-12-19

**G09F6G_RNA_RELIABILITY_AUDIT_PASS accepted.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/b4f7f140bdc404c5e111c3be07983a18f0446858) · [return archive](./functional/G09F6G/GeneCoDy_G09F6G_return_v1.zip) · 122,622 bytes · SHA-256 `c09cd6aae84f50720a25d928434053fd3c17ff1c5fb4af6e0e75c6136162ac57`.

**Verification.** GPU 7, 2,188 seconds and zero updates per the receipt. Both archives passed CRC checks. The return manifest passed and all 22 embedded execution files matched the issue. Both checkpoint and parameter digests match G09F6E. Each arm reported 408 local and 72 continuous RNA KL checks. Maximum error was 1.07e−9 or less. Peak relative solver discrepancy was below 8.33e−6. Independently checked 72 G09F6F interval records, including 720 field comparisons. The largest deviation used 0.264% of its allowed tolerance or less. Recomputed 264 interval effects and 548 subgroup and contrast effects including floors and signs. Reconstructed the summary exactly using the issued aggregation code. Verified the 216 pooled cells of the scoring table, energy and log-score identities, and the two weighted decompositions. The largest reported per-interval closure discrepancy was below 2.78e−16. The membership manifest confirms globally disjoint halves of 33 distinct cells each. Raw expression, predictions and checkpoint bytes remained on the server. The review verified the returned moments, identities and digests without independently re-running inference or recovering per-cell quantities.

### Do the measured changes reproduce across cells?

Each row pools three dependent intervals from a single region. Fixed halves preserve each cell's assignment across windows. The adjacent-rank statistic is the ratio of the expected cross product to the expected mean half energy over within-pair swaps. Positive counts refer to intervals, with three possible in each column.

| Matched ranks at both endpoints | Fixed cosine | Fixed positive | Adjacent-rank ratio | Expected dot positive |
| --- | ---: | ---: | ---: | ---: |
| All 30 | +0.02698 | 3/3 | −0.01068 | 1/3 |
| First 18 | +0.05968 | 3/3 | +0.00326 | 2/3 |
| Last 12 | −0.04653 | 1/3 | +0.00536 | 2/3 |

Only the first 18 have both pooled signs positive. No group is positive on all intervals under both diagnostics. The full-window observed change energy is 4.723e−5 in probability units squared, close to the adjacent-rank scatter of 4.825e−5. This region provides weak evidence for a reproducible 2,000-gene displacement at this lag. This does not exclude signal in other regions, horizons or lower-dimensional projections.

### What changes when the overlapping ranks are excluded?

The earlier endpoint shares its first 18 positions with the corresponding Local context. The later endpoint shares none. Predictions stay fixed. In Control and ForecastOnly respectively, the first 18 account for 96.36% and 98.87% of negative Local A and 86.97% and 82.95% of negative order margin. The unweighted first-minus-last contrasts are negative for both metrics in both arms. Local is negative in both halves of first18. Its pooled sign stays negative in last12. Rank, cell composition and slice size also vary, and a cell can be reused across adjacent rows. The decomposition identifies concentration without establishing causality.

| Last 12 only | A | Order margin | E_D | Hold gain | Half 0 A | Half 1 A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Control Local | −0.001316 | −0.001916 | 1.03474 | −0.007949 | +0.011866 | −0.012868 |
| Control Long7 | +0.005544 | +0.000873 | 1.00459 | −0.014377 | +0.010363 | −0.004921 |
| Control Long11 | +0.002160 | +0.000940 | 1.01072 | −0.011664 | +0.009421 | −0.007191 |
| ForecastOnly Local | −0.000294 | −0.001942 | 1.02232 | −0.003452 | +0.011079 | −0.011133 |
| ForecastOnly Long7 | +0.005364 | +0.000736 | 1.00160 | −0.010109 | +0.010145 | −0.004877 |
| ForecastOnly Long11 | +0.003246 | +0.000822 | 1.00558 | −0.008117 | +0.009745 | −0.006484 |

The pooled directional signs remain (−,+,+) on last12 for both checkpoints. Neither checkpoint replicates this pattern across halves. All six routes have positive A on half 0 and negative A on half 1. All 18 whole-group scores across three groups, two checkpoints and three routes have E_D above one and negative hold gain. The absolute prediction criterion remains unmet.

**Additional paired check, exploratory.** On last12 each long start has lower E_D and higher order margin than Local in both fixed halves of both checkpoints. Yet its A is lower than Local in half 0 and higher in half 1. The lower relative error on half 0 is possible because predicted motion is smaller. Both long starts have worse endpoint KL and worse hold gain than Local in both halves. A relative improvement in displacement error offers insufficient grounds to adopt either start or revise the model.

### G09F6H · design motivation

First map RNA reproducibility against pseudotime separation using only the 553 early0 training cells. CPU only, no fitting, no checkpoints, no validation, no change to M3, and no crossing of the missing interval. Use the original equal-cell observations and linear 2,000-gene coordinates. Compare lags of 10, 20 and 30 window indices with actual clock distances. Stratify by contiguous training region, use common starts for matched comparisons, enforce disjoint endpoints by cell membership and report sensitivity to reuse. Check fixed global halves and exact adjacent-rank moments, including magnitudes and consistency across regions. Report all scales and avoid treating sliding pairs as independent samples.

Manifest feasibility only. Training regions 0–26, 59–125 and 126–189 contain 108, 227 and 218 distinct cells. The 10, 20 and 30 lags have 108, 98 and 71 eligible within-region pairs respectively. Twenty nominal lag-10 pairs still share one cell and must be excluded. There are 78 common starts for 10 versus 20 and 51 for all three lags, requiring disjointness from the start at every horizon. The shortest region cannot support lag 30. No RNA from these pairs has been evaluated in this review.

If a longer scale shows reproducible direction across the available regions, assess existing continuous rollouts at that scale before changing training. Development scores cannot establish generalization. If reproducibility remains weak, reassess the observation model and the RNA target before adding GAT capacity. The approval below covers the measurement audit only.

## G09F6H · approved RNA scale audit, 2026-12-19

[Execution package](./functional/G09F6H/GeneCoDy_G09F6H_Execution_v1.zip) · [SHA-256](./functional/G09F6H/GeneCoDy_G09F6H_Execution_v1.zip.sha256). CPU only. Restrict expression reads to 553 early0 training cells in 158 windows. No validation targets, checkpoint reads, model fitting, new M3 data or changes to main. Compare between-window changes in 2,000 linear expression coordinates using both globally fixed disjoint halves and exact adjacent-rank split moments. A 15-cell half can have lower precision than the 30-cell mean. Weak local agreement alone cannot rule out learning a shared vector field from the trajectory.

At separations of 10, 20 and 30 indices, evaluate all 108, 98 and 71 eligible pairs and compare scores on 78 common starts for the first two lags and 51 common starts for all three. Preserve actual clock differences. Show each contiguous training region separately. Report early-first and late-first greedy cell-disjoint subsets for each lag, with 7, 7 and 4 pairs in either order. Report full magnitudes and discordances. The sign checks describe consistency without establishing practical significance. Reused windows are dependent. No automatic selection of a training horizon or follow-up experiment.

## G09F6H · independent review, 2026-12-20

**G09F6H_RNA_SCALE_AUDIT_PASS accepted.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/e4665bcee1b533c76cba3ebd1152481c0ed3db73) · [return archive](./functional/G09F6H/GeneCoDy_G09F6H_return_v1.zip) · 24,821 bytes · SHA-256 `173c04e65bbc38d6438367e2ddaf459a0be53d677cc2d6fcca0e1d069568d01c`. No lag meets all registered sign checks. Longer separations merit a development diagnostic. No change to training or the official contracts.

**Scope and verification.** The receipt records CPU only, 5 s and zero updates. Both archive CRCs, SHA-256 files and internal manifests passed. The 11 embedded execution files match the issue byte for byte. The receipt matches the summary digest. The issued tests passed on replay. Rebuilt the training panel independently from the frozen early0 manifest and population tables. The 1,020 training rows cover 158 windows and 553 cells (global halves 277 and 276), disjoint from the 66 validation forecast cells. The 20 overlapping lag-10 pairs are excluded. Checked all 277 eligible pairs, start-list hashes, clock ranges, multiplicities, common starts and both greedy orders. Recomputed statistics and sign flags from the returned moments for 34 panel-by-lag entries and 13 matched contrasts. Across 364 numerical comparisons the largest absolute discrepancy was below 1.95e−16. Maximum relative half-energy closure error was below 1.84e−16. Counts reconcile across regions. The archive keeps individual moments and RNA on the server. Raw expression, the runtime read trace and individual signs could not be independently reconstructed here.

### How does agreement change with separation?

Each entry gives the fixed split cosine and the adjacent-rank ratio of expectations. Both use sums across intervals before dividing. More positive means greater agreement between estimated changes. Neither statistic measures the accuracy of an ODE. Positive signs near zero can be practically weak.

| Panel | Lag 10 | Lag 20 | Lag 30 |
| --- | ---: | ---: | ---: |
| All eligible, 108 / 98 / 71 pairs | +0.0062 / +0.0189 | +0.0476 / +0.0378 | +0.0724 / +0.0832 |
| Two lags, same 78 starts | −0.0283 / −0.0148 | +0.0408 / +0.0343 | unavailable |
| Three lags, same 51 starts | −0.0283 / −0.0203 | +0.0023 / −0.0142 | +0.0387 / +0.0470 |
| B1, same 27 starts | −0.0174 / −0.0008 | +0.0110 / +0.0155 | +0.0391 / +0.0567 |
| B2, same 24 starts | −0.0356 / −0.0334 | −0.0038 / −0.0341 | +0.0384 / +0.0408 |
| Cell-disjoint, early first, 7 / 7 / 4 | −0.0491 / −0.0264 | +0.0258 / +0.0244 | −0.0181 / −0.0172 |
| Cell-disjoint, late first, 7 / 7 / 4 | +0.0925 / +0.0920 | +0.1048 / +0.1086 | +0.2026 / +0.2274 |

**Relative evidence.** On the 51 common starts, lag 30 improves over lag 10 by +0.06693 / +0.06727 and over lag 20 by +0.03638 / +0.06118. Both contrasts increase in B1 and B2 individually. At lag 30, only 21/51 fixed and 26/51 expected inner products are positive. Large positive contributions can coexist with many negative intervals. Lag 20 versus 10 fails the consistency test on both matched panels. In the 78-start panel, B0 declines by 0.10232 / 0.06819 on seven starts. B0 cannot support lag 30. In the 51-start panel, the B2 adjacent ratio declines by 0.00070 from lag 10 to 20.

**Absolute evidence.** Lag 10 fails regional and disjoint checks. Lag 20 is positive in both disjoint orders, but B0 has −0.0869 / −0.0985. Lag 30 is positive in both available regions but changes sign across the two cell-disjoint orders. Each lag-30 order contains only four pairs. The two orders select different locations and may share cells with one another. They are sensitivity checks, with no inference of independence. Neither 15-cell half alone represents the precision of the full 30-cell mean.

### Exploratory checks after the registered review

**Where the pooled signal comes from.** Subtract the 51 matched lag-30 moment sums from all 71 before normalizing. The remaining 20 give +0.1421 / +0.1586 and contribute 64.0% of the total signed fixed inner product C and 61.9% of U−D. Their lag-10 counterparts share a cell internally and so are ineligible for matching. All 20 remain valid for lag 30. Within B1, starts 84–93 and endpoints 114–123 alone account for 48.7% of total C and 43.6% of total U−D across all 71. Mean annotated MPP share falls from 96.7% to 36.0%, while MLP rises from 2.0% to 64.0% across those windows. These proportions average overlapping windows. The ten pairs are highly redundant. The co-occurrence motivates a composition check and does not prove causation. The weak matched improvement also appears in B2, where all windows have the B-NK label. Finer composition, technical differences and the RNA-derived ordering remain possible contributors.

**Existing continuous forecasts.** Reaggregated G09F6E archived primary RNA KL over the 51 common starts and their endpoints. For ForecastOnly Long7 the means at offsets 0, 10, 20 and 30 are 0.17185, 0.18360, 0.19909 and 0.21158. For Long11 they are 0.15482, 0.16638, 0.18078 and 0.19262. Both Control series also rise. These means score predictions against different targets. They cannot isolate the benefit of moving versus holding at the same endpoint or establish interval direction.

### G09F6I · design motivation

Replay the two frozen G09F6E step-300 checkpoints and both uninterrupted starts, with zero updates and no validation target reads. Use the 51 common B1/B2 starts at all three lags as the primary development panel. All these intervals exclude both initialization contexts. Score incremental prediction against observed changes with separate model and observed origins, zero-movement E_D, signed projection, temporal assignment and later-target KL gain over holding the earlier prediction. Include a constant-rate control to ask whether the time-specific changes add value beyond shared drift. Report full and fixed-half results by region. Keep all eligible B1/B2 lag-30 intervals, the 20 outside common support and cell-disjoint selections as sensitivity checks. Preserve the same trajectories across panels. No ranking or selection on these training cells establishes generalization. The approved scope follows.

## G09F6I · approved uninterrupted trajectory audit, 2026-12-20

[Execution package](./functional/G09F6I/GeneCoDy_G09F6I_Execution_v1.zip) · [SHA-256](./functional/G09F6I/GeneCoDy_G09F6I_Execution_v1.zip.sha256). The owner prioritized the whole trajectory. Replay G09F6E step-300 Control and ForecastOnly on physical GPU 7 with zero updates. Use one initialization from (0,5,7) or (0,9,11) per path and carry X, Y and Z through all 190 time points. No resets or observation corrections. Only the prescribed initialization RNA and contacts enter the model. The remaining training RNA is read after integration. No validation targets.

Assess RNA shape, temporal assignment and absolute levels separately. There are 137 common development windows disjoint from both contexts, comprising 21–26, 59–125 and 126–189. Compare global centering with removal of each region's mean. Require evidence in B1 and B2 separately and report the short early segment. Compare against zero movement, each predicted path's constant-rate projection and the best straight line fitted to the observations as a descriptive reference. Check absolute levels against the held last-context prediction and raw persistence. Report terminal errors and sensitivity to initialization.

Reuse the same paths for the 51 common starts at 10, 20 and 30 windows. Include the predeclared cell-disjoint checks, extra lag-30 intervals and fixed cell halves. Do not use split signs to screen observations. Scoring uses development data. The trajectories cross gaps without intermediate observations and cannot establish continuous accuracy inside those gaps. No model promotion.

## G09F6I · independent review, 2026-12-20

**G09F6I_TRAJECTORY_AUDIT_PASS accepted. Continuous RNA trajectory skill was not demonstrated.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/c3bdf5298084eacf85e419b587ded8586ccebbac) · [archive](./functional/G09F6I/GeneCoDy_G09F6I_return_v1.zip) · 320,763 bytes · SHA-256 `8058bbd3df1b1651ecb793f6328c82e71e5e31162ebd3156ab6ac99a2a7c04b4`. Both checkpoints and both starts failed consistent motion, improvement over the best observed straight line, and absolute level benefit. Retain the numerical implementation. No model, objective or contract promotion.

**Verification.** GPU 7, 2,425 s and zero updates per receipt. Verified ZIP checks, both manifests and all 24 embedded execution files byte for byte. Checkpoint and parameter digests match the G09F6E training and evaluation ledgers. Both histories initialize at time zero. The code carries the full state across 189 intervals without a reset. Each arm recorded 16,792 monitor calls and 1,184 archived RNA KL comparisons (maximum discrepancy below 3.46e−9). Maximum X/Y/Z relative solver discrepancies were 8.53e−7 / 5.44e−7 / 5.81e−7 or less. Both 170-moment comparisons with G09F6H were exact.

Rebuilt the common grid and interval panels from the training manifest. Rechecked 1,056 aggregate records across four numerical modes, including closure, region sums and split mixtures. The largest energy identity discrepancy was below 7.8e−16. All 3,556 scalar effects including start differences matched on recomputation of values, floors and signs. Reaggregated 400 KL checks against the G09F6E archive (maximum difference below 2.84e−9). Checked level errors, terminal scores and start differences from the earlier archive. Raw observations, state vectors and weights stayed on the server. This review did not independently rerun GPU inference.

**Scope.** Integration spans 0–189. Only 21–26 (early), 59–125 (B1) and 126–189 (B2) are scored for the common trajectory. These 137 windows use training cells disjoint from both initialization histories. No validation target contributes. Observations cannot verify the path inside gaps. Assessment concerns RNA generated by the coupled model. No new contact accuracy, unique field identification or generalization claim follows.

### Continuous shape and absolute level

ED is centered squared trajectory error divided by observed centered energy. One is zero movement. The within column removes each region's own mean first. Rate ED scores the straight-line component of the prediction on the same clock. Level ratio is uncentered squared error relative to holding the last actual context. Positive hold gain means less KL than holding the model's last context prediction.

| Arm | Start | Global ED | Rate ED | Within ED | Early ED | B1 ED | B2 ED | Level ratio | Mean hold gain | Terminal KL |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Control | 7 | 1.02813 | 1.01046 | 1.01866 | 1.01583 | 0.99654 | 1.03406 | 1.31256 | −0.11255 | 0.35266 |
| Control | 11 | 1.02543 | 1.00780 | 1.01653 | 1.01244 | 0.99217 | 1.03350 | 1.24961 | −0.09481 | 0.31672 |
| ForecastOnly | 7 | 1.00895 | 0.99572 | 1.01032 | 1.00945 | 0.99032 | 1.02423 | 1.15625 | −0.06949 | 0.28603 |
| ForecastOnly | 11 | 1.00375 | 0.99052 | 1.00891 | 1.00657 | 0.98643 | 1.02455 | 1.12287 | −0.05902 | 0.25983 |

Global temporal order was positive on three paths and negative on Control Long7. All paths had positive global projection, yet ED exceeded one even after mean removal. None had better global shape than its own linear component. The best line fitted to the same observations achieved ED 0.46927 globally and 0.90243 after separate region centering. This is a descriptive in-sample reference. For ForecastOnly Long11 the model's deviations from its own straight trend add 0.01323 to global ED. The trend alone beats zero movement, but the full curve loses. Both ForecastOnly starts fail the global shape and level criteria despite improving on Control. No consistent motion pass on either fixed cell half.

The between-start expression difference grows from 14.8% to 43.6% for Control and from 11.2% to 36.5% for ForecastOnly at windows 26 and 189. This is sensitivity to different initial histories, not a numerical instability test. Initial conditions need not converge.

### Regional and multiscale evidence

In B1 all four paths beat zero motion by 0.35–1.36% after centering, but each loses to its own linear trend. In B2 A is negative on all four paths. In the ten overlapping B1 lag-30 pairs starting at 84–93, spanning a shift in MPP and MLP proportions, all four paths have positive displacement dot products on 10/10. ED is 0.9330–0.9440. All four lose to their own constant-rate projection and all have 0/10 positive hold gains. In the corresponding ten extra B2 pairs each has 0/10 positive dot products. These panels are dependent.

| ForecastOnly matched 51 starts | ED, Long7 / Long11 | Positive dot counts | Mean hold gain, Long7 / Long11 |
| --- | ---: | ---: | ---: |
| Lag 10 | 1.00458 / 1.00482 | 31 / 30 | −0.00831 / −0.00763 |
| Lag 20 | 1.01676 / 1.01681 | 35 / 36 | −0.01614 / −0.01500 |
| Lag 30 | 1.03003 / 1.03056 | 39 / 38 | −0.02392 / −0.02241 |

All matched lags have zero positive hold gains on all four paths. Longer separation can improve the direction count while forecast error grows. ForecastOnly Long11 ED at lag 30 is 1.03353 with early-first disjoint selection and 0.99782 with late-first selection. Neither the disjoint selections nor the fixed halves establish robust nonlinear motion.

### Additional diagnostics from existing aggregates

- The signed cross product attributable to region mean differences is UV_global minus UV_within. This accounts for 85.7–87.0% of the global signed inner product across the four paths. It is not a percentage of variance explained. Global shape cosine is only 0.111–0.138. Even allowing an optimally chosen scalar multiplier on each centered prediction gives minimum ED = 1 − A²/R of 0.98086–0.98770 on the same data. This is a retrospective bound, not a rescaling recommendation.
- Using the G09F6E primary archive, the ForecastOnly runs beat last-observed persistence in raw squared error on 8/137 and 18/137 windows. Neither beats it on any of the 67 B1 windows. Compare only development targets in B1/B2 with archived W14 local forecasts in the same segment and target membership disjoint from their own context. Average duplicates by target. All 17 distinct targets have lower local KL than either uninterrupted path for both arms. ForecastOnly means are 0.07476 local, 0.20083 Long7 and 0.18149 Long11. Local runs see newer observations. This comparison cannot isolate initialization from rollout length.
- In both 300-update schedules, the median and maximum forecast lengths after the third input are 15 and 29 window indices. Of 300 updates, 265 reach window 59 or later, but zero start at 0 and reach 59. Local training covers much of the clock through separate initializations. It provides no direct supervision for carrying one estimate from the origin into the later regions.

### G09F6J · design motivation

Prioritize testing the mismatch between local training and a single long rollout. First design and cost a matched training comparison. Keep Unified, the coupled fields, M3 source rows, data exclusions, initial weights, optimizer schedule, RNA target weights and Hi-C objective fixed. Compare local ForecastOnly with a branch in which a fixed portion of the same RNA forecast weight uses a continuous path from the early history to the same eligible later targets. Recompute each long path at current parameters. Never feed intervening observations into the solver. Changing the forward span beyond a single M3 row requires an explicit experimental extension. First verify gradients, memory, wall time and effective exposure. No change to the official contract.

Use the G09F6I global, within-region, B1 and B2 motion scores alongside absolute accuracy, local and Hi-C safeguards. Report the alternate initialization separately. Keep numerical continuity, direction, benefit beyond linear drift and true held-out accuracy separate. Only the feasibility probe below is authorized.

### G09F6J · global KL gradient and cost preflight · 2026-12-20

Approved for zero optimizer updates. [Execution package](./functional/G09F6J/GeneCoDy_G09F6J_Execution_v1.zip) · [SHA-256](./functional/G09F6J/GeneCoDy_G09F6J_Execution_v1.zip.sha256). Fresh and read-only ForecastOnly step 300, Unified H-only, early0 train, physical H100 7. No main changes. No validation reads. The model starts at 0 from [0,5,7] and integrates across the full clock with no observation resets. No scoring in windows 27–58.

- Keep the original local six-point Hi-C loss. Compare the G09F6E local RNA forecast objective with an equal local/global split on identical M3 forecast targets for 265 later rows. Leave the 35 early rows unchanged. The 50% split is a diagnostic setting. No additional shape gradient. Record centered trajectory metrics separately.
- In the original 300-row sequence, 795 of 900 forecast slots can be split. They cover 115 distinct later windows. The extra global paths would require 38,509 RK4 substeps alongside 2,987 local substeps. Measure full reverse costs before any training decision.
- Check three matched gradient probes per state at schedule positions 2, 8 and 23, including the terminal window. Check discrete reverse against direct differentiation on short paths and compare 191-step and 382-step global resolutions. Require the existing late checkpoint to reproduce historical Long7 KL. Estimate memory and time. A successful preflight cannot establish learning. G09F6K requires a fresh decision after review.

### G09F6J · independent acceptance · 2026-12-20

**G09F6J_GLOBAL_PREFLIGHT_PASS accepted.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/a14f4d19402be1785548fda853fab74d6ea12bca). The 118,076-byte return has SHA-256 `0a51f199b8948db1424e58bdc4f15a4d2f29f4de9290fcf0cfc27145a3636fd7`. All 32 ZIP entries were checked, including 27 byte-identical execution files. Reproduced the summary and CPU miniature gradient tests. Independently checked the 300 original schedule rows, early0 training membership, G09F6E parameter hashes and forecast archive, G09F6I motion scores, objective identities, gradient norms and inner products, replay gates, path counts and timing estimates. The review used the aggregate return and historical records. No second full GPU run. The receipt reports physical GPU 7, 4,559 s and zero updates. The issued path reads training observations only. No training or publication on main.

- Both parameter states covered 3,376 monitored stages each. Worst X/Y/Z relative difference for 191 versus 382 substeps was 6.08e-7 or less. Short discrete backward versus direct autograd differed by at most 1.78e-5 in group relative norm error. Across 288 checks (four comparisons, six probes, twelve groups), all thresholds passed. Global and mixed gradient refinement errors were at most 4.03e-5 and 4.95e-5. Both 150-point Long7 archive checks passed, maximum KL deviation 2.14e-9 or less.
- Peak allocated memory was 12.92 GiB (16.3% of device memory). Estimated cost under one row per optimizer update was about 0.98 h for the local path and an additional 17.8 h for 265 long paths. The estimate excludes loading, optimization, extra audits and evaluation. A and B cost estimates combine measured components.
- The following KL columns are ordinary three-target means, obtained by multiplying the RNA loss terms by 6/5. The two states are the original initialization and the existing G09F6E ForecastOnly checkpoint. No mixed model was trained. The cosine and ratio use unmodified RNA loss gradients over all active parameters, before Adam and clipping.

| Targets | Local KL, fresh → 300 | Long7 KL, fresh → 300 | Gradient cosine, fresh → 300 | Global/local gradient norm, fresh → 300 |
|---|---:|---:|---:|---:|
| 105,111,113 | 0.07151 → 0.06154 | 0.12031 → 0.14962 | −0.979 → −0.441 | 25.93 → 5.05 |
| 124,132,135 | 0.13636 → 0.11862 | 0.19328 → 0.22015 | −0.982 → +0.898 | 19.36 → 25.22 |
| 185,187,189 | 0.10749 → 0.08366 | 0.25503 → 0.27637 | −0.990 → +0.370 | 11.99 → 41.37 |

Local KL fell on these three probes while Long7 KL increased. Over all 795 eligible forecast slots at fixed weights the Long7 mean rose from 0.190444 to 0.219177 (+15.1%). These cover 115 unique later windows, with up to 23 appearances per window. The primary centered global137 E_D went from 0.99044 to 1.00895, within137 from 1.00339 to 1.01032 and B2 from 1.01544 to 1.02423. Even the initial global score lost to its own fitted linear component (0.98934). The evidence supports a mismatch between short-window performance and uninterrupted rollout skill in this run. It cannot identify the cause or show an effect of training with global KL.

At initialization the native functional field accounts for almost all of the negative inner product. Even including local Hi-C, the cosines of the 50% mixed gradient with the local RNA gradient were −0.879, −0.916 and −0.961. For RNA gradients with norm ratio r and negative cosine c, simultaneous first-order descent under a plain gradient step requires −c/(r−c) < λ < 1/(1−rc). The three fresh intervals are roughly 3.64–3.79%, 4.83–5.00% and 7.63–7.77%. They do not intersect. This calculation does not predict an Adam update. At step 300, gradients reach the latent and structural initial states on every probe. At the terminal probe the overall RNA cosine is +0.370 but the latent edge weights have cosine −0.914. Gradient access alone cannot demonstrate that a module improves forecasting.

### Earlier G09F6K continuation proposal · superseded

Test matched continuation from the same G09F6E ForecastOnly step 300 checkpoint and Adam state. Use A local and B with a small fixed share of the same eligible RNA targets on Long7. Propose λ = 0.02 as an experimental setting. The largest observed weighted global/local norm ratio would be 0.84, with no such guarantee for new batches. Keep the 35 early rows fully local and the local Hi-C objective unchanged. No shape penalty or latent matching. Use the same 300 rows in both arms, five consecutive rows per optimizer step for 60 updates. Share one freshly computed Long7 path within a batch, accumulating repeated target weights. Check that the combined reverse agrees with the row sum before training. No reuse across updates. This changes the optimizer schedule for both arms. It tests continuation, not a reproduction of the original 300 updates. The full schedule needs 10,839 extra forward substeps instead of 38,509. Simple scaling gives about 7 h for both arms together before extra checks and evaluation.

Judge paired changes in Long7 absolute KL and centered motion against the starting checkpoint and A. Require separate within-region, B2, straight-line, Long11 alternate-history, local RNA and Hi-C checks. Distinguish improved absolute fit from tracking motion. All these training-window diagnostics are development results. The subsequent owner decision below replaces the proposed checkpoint start.

### G09F6K · matched training from scratch · 2026-12-20

**Owner decision supersedes continuation.** [Execution](./functional/G09F6K/GeneCoDy_G09F6K_Execution_v1.zip) · [SHA-256](./functional/G09F6K/GeneCoDy_G09F6K_Execution_v1.zip.sha256). This authorizes only the packaged comparison on idle physical H100 7. No G09F6E checkpoint or optimizer loading. Preflight, A and B are independent fresh processes. Require the same initial parameter digest and new empty Adam state in each fit. No update to main or official contracts.

- A uses the local six-point Hi-C KL and the original forecast-only local RNA loss. B gives 2% of the same eligible RNA weight to a continuous path from [0,5,7] beginning in the first batch. The other 98% remains local. Both use Unified H-only and the same training data, model architecture and seeds. The 35 early rows stay entirely local. No shape term, alignment, intermediate observation resets or gradient balancing.
- Both use the 300 original early0 training rows in fixed consecutive batches of five and 60 Adam updates. Recompute one current-parameter global path per B batch through the latest target, applying repeated targets at their full multiplicity. Check shared and separate reverse calculations against one another before fitting. Record the actual parameter displacements and first-order local and global RNA changes.
- Development endpoints are the initialization, Local 60 and Mixed 60. Compare Long7 and Long11 at two resolutions. Distinguish absolute level, centered motion globally and within B1/B2, gain over linear drift and local RNA and Hi-C safeguards. The evaluation uses training windows and has no validation reads. No checkpoint selection or follow-on experiment. Preserve all checkpoints privately.

## G09F6K · independent review · 2026-12-21

**G09F6K_MATCHED_TRAINING_PASS accepted. Development verdict LEVEL_ONLY.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/a702d9697ca12081fa2e0e29787db0772a4f98c3) · [return archive](./functional/G09F6K/GeneCoDy_G09F6K_return_v1.zip) · 327,251 bytes · SHA-256 `46b080141022b4f44499e2b4088809a5ad0e1b772c14d1d5d49ff7de26b0cf56`. The 2% global share improved average RNA KL with both histories. Evidence for motion beyond linear drift across the entire trajectory remains insufficient. No promotion or additional training.

### Verification

Verified both outer checksums, archive CRCs, manifests and all 28 embedded execution files against the issued package. Reproduced the CPU miniature gradients and exact summary. Independently checked early0 training membership, the original G09F6E row sequence, substep counts, all 120 objective decompositions and Adam event chains, snapshot parameter hashes, grouped gradient identities, refinement thresholds, endpoint metric identities and decision flags. The review used the public aggregate records. The private raw states and checkpoint tensors were not rerun on the GPU.

Both fits began at fresh parameter digest `68d785191090cfe85d9bdbf0d847c968a1f17e665112bde273d8a9db736a6b1a`, with no checkpoint load or prior Adam state. Each processed 300 M3 rows in 60 consecutive batches of five. Both logged 60 completed updates and zero validation reads. Both used 2,987 local RK4 substeps. Mixed added 10,839 global substeps over 795 eligible slots, covering 115 distinct later windows. Maximum relative differences were 7.81e−7 or less across 24 strict preflight group checks and 1.05e−4 or less across 228 group refinement checks. No clipping. Mixed updates 37–41 triggered structural concentration audits with peak qmax 0.014623. All five passed refinement, with no collapse. These warnings cover the paths monitored in each arm, which differ in scope.

Physical GPU 7, 51,900 s (14 h 25 min) total. The recorded Local and Mixed update loops including audits took 1.99 h and 9.30 h. The earlier 7 h estimate excluded extra audits and evaluation and underestimated actual loop time. Maxima in the training allocation logs were 28.50 and 30.36 GiB.

### Fixed endpoint evidence

Long7 starts at window 0 with context [0,5,7]. Long11 uses [0,9,11]. All 137 evaluation windows are disjoint from the history cells but are training-region development data. These are correlated windows and two histories on one trajectory with a single seed.

| Long7 metric | Fresh | Local 60 | Mixed 60 | Mixed linear projection |
|---|---:|---:|---:|---:|
| RNA KL, 137 windows | 0.164444 | 0.160404 | 0.152509 | — |
| RNA KL, 795 weighted forecast slots | 0.190444 | 0.184999 | 0.175386 | — |
| Global centered E_D | 0.990435 | 0.982941 | 0.977706 | 0.974829 |
| Within-region centered E_D | 1.003389 | 0.999368 | 0.997139 | 1.000521 |
| B1 centered E_D | 0.986055 | 0.981016 | 0.977332 | 0.974917 |
| B2 centered E_D | 1.015439 | 1.012076 | 1.010839 | 1.011200 |

- Long7 and Long11 global KL improved 4.92% and 4.93% against Local. Long11 KL was 0.160411 vs 0.152500. On both histories and both resolutions Mixed reduced E_D on all four panels against Local and fresh. Only within137 passed the complete panel motion gate. The two histories give similar aggregate results. This does not imply the inferred states are identical.
- Long7 Mixed still lost in KL to holding its own predicted state at window 7 fixed (0.131762). It also lost in global and B1 centered error to the linear-in-time component of its own predicted expression. B2 motion was nearly orthogonal to observation (centered cosine −0.00149) with E_D above 1. Both initializations and both resolutions passed every safeguard. Local forecast RNA KL fell 0.091381 → 0.091260, disjoint local RNA KL 0.101579 → 0.101217, local Hi-C 1.248705 → 1.248703 and Long7 Hi-C 1.278967 → 1.278954.
- Eligible local vs global RNA gradients had negative cosine in 43/60 Mixed updates (median −0.927). The weighted global norm exceeded its eligible local counterpart in 25/60. The actual Adam displacement had negative first-order slope for both RNA terms on 29/60 updates, for local only on 27, global only on 3 and neither on 1. These are directional derivatives, not measured post-update changes.

### Additional decomposition after review

For uniform random permutation of predicted time labels on a fixed panel, the expected RNA KL equals the paired KL plus the recorded order statistic, the average inner product of centered observed probabilities and centered log predictions. This follows by replacing each assigned log prediction by its temporal mean in expectation. The Long7 paired Local minus Mixed gain is 0.00789529. The difference in the correct-pairing benefit is 0.00381524 − 0.00373691 ≈ 0.00007833. The remaining 0.00781696 (99.01%) would survive in expectation after permutation. The corresponding Long11 share is 99.00%. This describes the incremental advantage, not the fraction of all dynamics learned. No randomization significance test or retraining was performed.

For centered squared error, decompose the global residual sum of squares into between-region and within-region terms. The fraction of the global reduction due to region means is 1 − U_within × ΔE_within / (U_global × ΔE_global), where U is centered observed energy and Δ is Local minus Mixed. This yields 85.26% on Long7 and 85.17% on Long11. The Long7 predicted component orthogonal to a linear time trend accounts for 3.42% of centered expression energy globally and about 0.42% and 0.40% in B1 and B2 separately. Curvature exists but the full trajectory loses to its linear component. The archive contains no instantaneous derivatives. The scores cannot establish constant rates, latent collapse or a unique biological ODE.

### Earlier G09F6L proposal · superseded

First use the saved step 0, 20, 40 and 60 snapshots read-only. Compare uninterrupted expression rates and finite displacements on both starts, separately in B1 and B2. Inspect speed and direction changes, including native F and structural H contributions, and test whether the observed residual after removing regional linear trends repeats between the fixed cell halves. Score alignment of the model residual against each half. Use actual time intervals and retain local RNA and Hi-C checks. No inference of within-gap dynamics. Decide on any shape objective only after separating weak observable signal, near-linear predictions and curvature in the wrong direction. No follow-on package issued.

## G09F6L · Single functional trajectory overfitting test · 2026-12-21

The owner approved one functional-only B1 fit. This supersedes the proposed checkpoint analysis above. The question is whether the unified gene state can fit one continuous expression trajectory under direct squared-error supervision. No coupled training, Hi-C, validation outcomes or checkpoint loading.

- Start fresh with the three-observation RNA encoder on windows 59, 61 and 70. Integrate from 59 to 125 on the actual rank clock with 66 RK4 steps, without resets. Expression and four signed latent attributes per gene share functional messages.
- Optimize the squared error relative to holding X[70] fixed, with 2,000 full-path Adam updates on 71–125. Report MSESS in percent, temporal R², error in CPM, Pearson Delta and the gaps to retrospective per-gene constant and affine fits. Evaluate the fixed endpoint and check solver refinement at 13 snapshots.
- The 46 targets from 80 through 125 share no cells with the three context windows. They remain training targets. Both panels measure in-sample fit only. Execution success is separate from scientific interpretation. A negative result at this budget does not isolate model capacity from optimization.
- [Execution package](./functional/G09F6L/GeneCoDy_G09F6L_Execution_v1.zip) and [checksum](./functional/G09F6L/GeneCoDy_G09F6L_Execution_v1.zip.sha256). Physical GPU 7 only. Keep private checkpoints on the server. Return the aggregate receipt to this same task folder.

## G09F6L · independent review · 2026-12-21

**G09F6L_BLOCKED · archive integrity verified · scientific outcome unavailable.** The [return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/7d42fb8c47a3f2ed83d27a463ab325c7f392fd22) adds the return archive and checksum and updates this status. Both ZIPs pass SHA-256, CRC, unique member and complete internal manifest checks. All 16 returned execution files match the issued package byte for byte. Return size 27,818 bytes, SHA-256 `38f6f3418c7167fe02a62112949580c666f12e8fff57a38c13114baaf7289ab6`.

The only result is `results/receipt.json`. It records exit 1, reason `numerics`, 141 seconds to packaging, GPU field 7, audit incomplete and 0 Adam calls started or returned out of 2,000 planned. The packer receives the category from the operator, writes 7 as a constant and counts absent event data as zero. No independent GPU telemetry, event log, initial record, audit, update series or summary is available in the return. There is no measured MSESS, temporal R², linear comparison or convergence result on either panel. The test of single-trajectory fit remains open.

In the issued code, `run.sh` first calls CPU tests. Then `fit.py` checks inputs, device, panel and seed. It evaluates `parity()` before writing `initial.json`. That check covers initial expression and native field equality, valid RK4 stages over three intervals, and agreement of direct and checkpointed states and group gradients. The 66/132-step audit runs after that write. Under the normal file flow the evidence places this block before completion of the initial record. The receipt alone cannot identify a particular assertion or implicate long-horizon fitting.

**Traceback follow-up · 2026-12-21.** The operator report identifies the first failure as `initial native field` at fit.py line 70, after the real input and fresh parameter checks and before the first real RK4 or gradient comparison. The two reported scores were synthetic test outputs. The joint assertion did not log either predicate separately or any measured differences. In the issued code X[59] has passed the finite check and is concatenated unchanged as the first 2,000 values. The initial X-rate comparison is therefore the main suspect. With finite intermediates, the zero edge_y weights and zero final yx layer make the augmented X rate algebraically equal to the official field. The separate FP32 CUDA incoming-message reductions may differ in summation order. The trace does not establish this cause.

**Original recommendation, now approved as G09F6L R1.** Retain the original run. Separate the two assertions, record finite checks, first divergent operation, absolute and tolerance-scaled errors and counts before aborting. Repeat the official field against itself and the augmented field against itself at fixed inputs, compare edge messages before reduction, and check both independent implementations with deterministic accumulation and an FP64 reference. Preserve the original tolerances. No change to the functional model, B1 history, objective or 2,000-update budget. No retry or follow-on training has been launched.

## G09F6L R1 · deterministic initial field check and single-trajectory fit · 2026-12-21

Approved after the original `initial native field` block. [R1 execution](./functional/G09F6L/GeneCoDy_G09F6L_R1_Execution_v1.zip) · [R1 SHA-256](./functional/G09F6L/GeneCoDy_G09F6L_R1_Execution_v1.zip.sha256). Keep the original execution and blocked return. Use only the new R1 archive, a fresh working directory and idle physical GPU 7.

- Split the exact initial X and X-rate checks. Compare official and augmented fields at identical fixed inputs before and after reduction. Probe eight default FP32 pairs, three deterministic FP32 pairs and two CPU FP64 pairs, including fixed-message replay and independent double summation. Report if the original failure does not recur. The historical cause remains unmeasured.
- Keep deterministic algorithms enabled throughout the accepted run. Preserve the original tolerances, fresh seed, same functional equations, B1 history, targets, 66-step continuous trajectory, 132-step refinement checks and 2,000-update budget. No historical weights, validation observations, structural field or Hi-C. All scores are in-sample.
- Start training within the same invocation only after required checks pass. Retain diagnostic records and sanitized failure coordinates on a block. Return the R1 archive and checksum to the same folder. Keep private logs and checkpoints on the server.

## G09F6L R1 · independent review · 2026-12-21

**G09F6L_R1_BLOCKED · reproducible launcher defect · no scientific result.** Both archive checksums, ZIP CRCs and complete member manifests passed. All 18 execution files in the [return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/d5f3422a89d3dd55ba6780323ef45339e7a64de2) match the issued R1 bytes. The return is 35,452 bytes with SHA-256 `f6d7c57af06131541abbd9e0c611cd02dda9e65bac2655320e3160d3c66feb2c`.

The CPU receipt reports success. The failure record identifies `fit.py` line 200, gate `new external run`. The receipt records 204 seconds through packaging, zero optimizer calls, no verified GPU and no recorded training stage. After CPU tests, guard.py writes `cpu_pass.json` into the new results directory. R1 rejects any entry matching `*.json*` there. This guarantees rejection before main() and was reproduced from the released ZIP. The previous initial-rate discrepancy remains untested. No B1 scores or inference about the functional network follow from R1.

## G09F6L R2 · launcher correction · 2026-12-21

[Corrected execution](./functional/G09F6L/GeneCoDy_G09F6L_R2_Execution_v1.zip) · [SHA-256](./functional/G09F6L/GeneCoDy_G09F6L_R2_Execution_v1.zip.sha256). Prepared for separate owner dispatch. No GPU run started here. Retain both earlier attempts. No new scientific experiment, model change or change to any numerical gate.

The fit entry now requires only a valid `start_epoch` and the exact successful `cpu_pass.json` as regular files outside the repository. The launcher still creates the output directory from scratch. Missing, stale, malformed or extra entries are rejected. Local regression ran both packaged launchers through real CPU tests with a simulated GPU identifier and an intentionally incomplete repository. R1 reproduced the block and R2 passed the handoff and reached repository verification, where the fixture stopped as expected. A second launch into the existing directory was rejected. Synthetic full-size probes and mock update-ledger tests also passed. The original numerical diagnosis and real-data trajectory fit remain pending.

## G09F6L R2 · independent review · 2026-12-21

**G09F6L_R2_FUNCTIONAL_FIT_PASS accepted. Both training panels are BEATS_PERSISTENCE_ONLY.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/42fc75188a95d526aee98e1312a845b1c733d01a) · [return archive](./functional/G09F6L/GeneCoDy_G09F6L_R2_return_v1.zip) · 354,054 bytes · SHA-256 `2377ad9d8492af1b1ff0d26214929e02732e0a141b7a4788c39a3ee1b90bdf7f`. The continuous functional-only fit captures some time variation. Most of its improvement over holding X[70] fixed comes from adjusting gene means. A retrospective per-gene constant still fits better. This is an in-sample diagnostic, with no claim of forecasting, edge utility, unique velocities or biological dynamics.

### Independent checks

Both ZIPs passed SHA-256, CRC, unique membership and internal manifest checks. All 18 execution members matched the issue. Rebuilt the clock and memberships from the pinned early0 manifest, population weights and windows. The B1 trajectory spans 59–125, with 227 training cells and 63 context cells across 59, 61 and 70. None of the 66 validation forecast cells appear. All 55 targets at 71–125 were optimized. The 46 at 80–125 share no cells with the context. Of the 54 consecutive target pairs, 53 share 27 of 30 cells and one shares 28. These are dependent measurements.

The receipts report physical GPU 7, 7,818 seconds through packaging, fresh 12,066-parameter initialization, empty Adam state and no validation observation, checkpoint or contact reads. Verified 4,000 ordered start/return events for 2,000 updates, all parameter digest transitions, learning rates and gradient norm partitions, 13 snapshot identifiers, 13 diagnostic trials and 13 paired 66/132-step audits. Recomputed aggregate score identities across 52 panel-resolution-snapshot records. The largest state discrepancy was 9.04e−7, loss discrepancy 8.20e−8 and group gradient discrepancy 1.7295% (F at step 2,000, limit 2%). The refined verdict agrees on both panels. Raw RNA, predictions, checkpoints and private logs remain on the server. This review verifies recorded aggregates and scope, without an independent GPU replay or direct observation of runtime file reads.

**Numerical diagnosis.** Eight default FP32 pairs had identical pre-aggregation values and first differed in the non-self incoming sum. Six exceeded the rate tolerance. Replaying fixed messages also varied. The official and augmented rates matched exactly in all three deterministic FP32 pairs and both CPU FP64 pairs. X and the separate deterministic rate gate passed exactly. The same-precision results strongly support summation order as the mechanism of the original failure. The old run saved no measured divergence. In the separate cross-precision check, both implementations had one of 2,000 entries outside the nominal comparison band (maximum scaled error 1.798). This was a rounding diagnostic under the issued protocol. No threshold was changed.

### Fixed endpoint

| In-sample measure | 71–125, all 55 | 80–125, context-disjoint 46 |
|---|---:|---:|
| Initial MSESS | −3.42% | +1.80% |
| Final MSESS against X[70] | +43.85% | +47.39% |
| Best constant per gene | +48.61% | +52.25% |
| Best affine fit per gene | +62.23% | +68.30% |
| Temporal R², raw predictions | −0.0927 | −0.1018 |
| Centered skill, removing each path's own gene means | +13.59% | +16.35% |
| Centered cosine | 0.370 | 0.406 |
| Detrended residual cosine | 0.210 | 0.180 |
| Mean Pearson Delta | 0.639 | 0.676 |
| RMSE / MAE in CPM | 75.10 / 47.67 | 76.63 / 49.05 |

The two best fits use all targets in their respective panel. They assess fitting capacity and cannot serve as forecasts. On 55 targets the ODE's MSE is 9.27% above the constant and 48.66% above the affine fit. The common subtracted reference can inflate Pearson Delta. Training improved MSESS by 47.27 percentage points from initialization. The last two 200-update mean scores were 42.79% and 43.74%, a gain of 0.949 pp, so the preregistered plateau flag is false. Clipping occurred on 1,739 updates including only three of the last 200. The final two 50-update means differ by 0.034 pp during learning rate decay. Convergence and a capacity ceiling remain unestablished.

### Post hoc breakdown of skill

Project each gene time series onto its mean, its centered linear trend in the published clock and the residual orthogonal to both. Let P be persistence SSE, V the observed temporal SST, B the mean-bias SSE, E the ODE SSE and Q the SSE of the ODE's own affine projection against observations. The three orthogonal contributions to MSESS in percentage points are 100(P−V−B)/P, 100(V−Q+B)/P and 100(Q−E)/P. This is an identity on the returned sums, not attribution to particular model parameters.

| Gain versus persistence | All 55 | Context-disjoint 46 |
|---|---:|---:|
| Gene means | +36.866 pp | +39.586 pp |
| Linear trends | +5.484 pp | +6.986 pp |
| Beyond linear trends | +1.500 pp | +0.819 pp |
| Total | +43.850 pp | +47.391 pp |

On the main panel 84.07% of the gain is in means. Of the observed time-varying sum of squares, 26.50% is linear and 73.50% is detrended. Relative to zero prediction of each component, the model reduces trend error by 40.27% and detrended error by 3.97% (43.53% and 2.58% on 46). The small positive contribution of curvature survives solver refinement. The remaining residual includes sampling variation and cannot be read as an unmet biological target.

### Prior evidence and earlier G09F6M split proposal · superseded

As context, rechecked the [G09F6I archive](./functional/G09F6I/GeneCoDy_G09F6I_return_v1.zip) on the wider B1 grid 59–125. The observed trajectories there have two fixed, cell-disjoint halves of 15 per window. For any shared linear projection, half inner product equals twice the whole squared norm minus half the sum of half squared norms. Using the returned centered energies U and affine residual fractions oracle_ED gives split cosines 0.0986 for centered observations, 0.3327 for their linear trends and 0.0442 for detrended observations. These describe different targets from the R2 panels. They are neither a performance bound nor an independent test of R2.

Prioritize a reciprocal cell split on the same single B1 trajectory before changing the ODE. Assign each cell consistently across its overlapping windows. Fit on half A only, using A for all three history observations and for training. Score the uninterrupted prediction against B at the same times. Reverse the roles from a fresh initialization. Compare with persistence, per-gene means and per-gene affine fits derived only from the fitting half. Report the two directions separately, including the error change from keeping the predicted curvature versus projecting the same prediction to its affine component. This tests replication across cells at fixed pseudotimes. The existing R2 weights saw both halves and cannot be used for this comparison. No follow-on run or package has been issued.

## G09F6M design review

2026-12-21 · **Historical proposal. See the approved [paired training plan](#g09f6m-paired-functional-training) below.** The objective is still one continuous functional-only B1 fit. The proposed reciprocal cell split, free per-gene latent offsets and a multiple-shooting-only trial are withdrawn as next steps. No changes to main, official contracts, scientific inputs, models or training runs. The working reference is [G09F6L R2](./functional/G09F6L/GeneCoDy_G09F6L_R2_Execution_v1.zip), specifically field.py, fit.py and scores.py. The [published functional contract](https://github.com/Lord-Valeska/GeneCoDy/blob/f62e2c87eeee6e051d21537c336b4f1a77d76d8c/docs/GeneCoDy_Official_Functional_Dynamics_Contract_v1.0.md) describes the earlier expression-only field. R2 already integrates four signed latent attributes alongside expression at every node.

### What transfers from robot dynamics

| Primary study | Modeling and training result | Implication for GeneCoDy |
|---|---|---|
| [Sanchez-Gonzalez et al., ICML 2018](https://proceedings.mlr.press/v80/sanchez-gonzalez18a/sanchez-gonzalez18a.pdf), Algorithm 1 and sections 3, 5 | Edge messages are summed, then a node network sees the aggregate and current node. The forward models learn normalized increments. The recurrent model performed better on real JACO arm data. | Give the expression rate direct access to a nonlinear function of the incoming vector. Keep memory in the integrated state. |
| [Sanchez-Gonzalez et al., ICML 2020](https://arxiv.org/pdf/2002.09405), sections 4 and 5.4 | In particle simulation, residual graph blocks process interactions before integration. Additional processor steps helped on GOOP at additional cost. | Graph computation depth inside one derivative evaluation and RK4 subdivision are different choices. Exploit the vector already computed in R2 before adding a second pass over 233,632 edges. |
| [Lutter and Peters](https://arxiv.org/pdf/2110.01894), continuous-time robot models | Parameterizing the dynamics through known mechanical structure restricts the learned model to mechanically meaningful forms. | Retain the CPM boundary conditions and directed support. There is no supplied law of inertia or energy conservation for RNA pseudotime. |
| [Xu et al., NeRD](https://arxiv.org/pdf/2508.15755), sections 3–4 | Uses a 10-frame history, robot-relative state changes, teacher forcing and output normalization. Its inputs include controls and contact information. | Use history and distinguish fitting level from fitting changes. Robot supervision does not justify repeated replacement of the RNA state, an imposed second derivative, or treating window differences as true velocity. |
| [Beintema, Schoukens and Tóth, ICLR 2023](https://arxiv.org/abs/2204.09405), sections 3–5 and [EMPS implementation](https://github.com/GerbenBeintema/CT-subnet/blob/main/EMPS-train-and-analysis.ipynb) | A history encoder initializes short simulations. The derivative scale matters for continuous-time identification. EMPS uses a 200-step training horizon and a longer simulation evaluation. | Keep a shared initializer. Make latent response times adjustable in the published clock. Do not transfer specific horizon or scale values from electromechanical data. |
| [Heiden et al., ICRA 2022](https://arxiv.org/pdf/2109.08815), section III.C, [Vantilborgh et al., AIM 2022](https://biblio.ugent.be/publication/8765725) and [Turan and Jäschke](https://arxiv.org/pdf/2109.06786) | Multiple shooting introduces intermediate states and continuity conditions to facilitate fitting. The Acrobot example uses numerical experiments with partial observations. | Exact state matching with identical discrete flows gives the single-shooting feasible paths. Finite penalties may leave gaps. This method alone cannot remove the algebraic restriction below. |

Real robot trajectories often follow the same physical object under measured commands. GeneCoDy observes overlapping populations on a rank clock. Consecutive R2 targets share 27 or 28 of 30 cells. Neither successive windows nor their differences are independent measurements of one tracked cell. A continuous interpolant between observations is not uniquely identified.

### A restriction of the instantaneous field

For node i, write v_i = [r_i,Y_i,m_i] with 34 coordinates. The shared edge embedding reads both endpoints including their latent coordinates. R2 computes a 16-dimensional weighted incoming vector M_i in messages(), and uses it in the network for dY_i/ds. Its expression derivative instead uses two scalar sums and target-only log-rate modulation. With u the remaining mass fraction and A_i, B_i the intrinsic rates plus incoming P and D respectively,

$
F^X_i = u A_i \exp(\eta^+_i) - X_i B_i \exp(\eta^-_i), \qquad
\eta_i = g(v_i)-g([r_i,0,m_i]).
$

Fix all X, the receiver state and the other nodes. Vary the latent attributes of two distinct non-self parents j and k. Since the gate is edgewise sigmoid, each incoming scalar rate depends on at most one of those parents. For every setting of the weights,

$
F_i^X(1,1)-F_i^X(1,0)-F_i^X(0,1)+F_i^X(0,0)=0.
$

Here 0 and 1 denote two chosen settings of each parent. This finite-difference identity also holds at ReLU kinks. It applies to the instantaneous expression derivative at fixed X. Variation of X changes the shared composition factor. Latent derivatives can combine neighbors nonlinearly, and later flow can transmit such interactions to X. This distinction prevents an overclaim about the entire trajectory. Making the edge MLP wider, adding more RK4 substeps or changing the shooting method leaves the identity intact.

### Other restrictions and what the evidence supports

- R2's source factor is X²/(X²+c²) with c = 10⁶/27565. At 1, 5 and 10 CPM the factors are 0.000759, 0.01864 and 0.07062 before the sigmoid. At zero, all outgoing messages are zero even if latent coordinates differ. The 16-vector also uses an in-degree mean, so sparse active neighbors may be diluted. These facts do not quantify the influence of low-expression genes in the fitted network. Preserve the zero-source convention in this revision.
- Each latent coordinate obeys Y′ = b − λY with |b| ≤ 1 and λ = softplus(lam) > 0. Over span h the difference from free decay has magnitude at most (1−exp(−λh))/λ ≤ h. B1 spans exactly 1/3, the 55 targets span 0.27242. A single typical step spans 0.00508. At initial λ = log 2, the upper bound over B1 is 0.29763. This bounds the forced contribution, not total displacement, network gain or attainable frequency.
- After demeaning each gene, let U be observed and V be predicted variation. The best scalar rescaling of the fixed V achieves skill cos²(U,V). On the 55 R2 targets that is 13.679% versus 13.591% already achieved. On the 46 it is 16.512% versus 16.347%. Global amplitude recalibration alone has little room. This says nothing about changing directions, relative amplitudes or timing by retraining.
- Of R2's 43.85 pp gain, 36.87 pp came from matching means, 5.48 pp from linear trends and 1.50 pp from deviations from those trends. This is a decomposition of the improvement, not a decomposition of the gradients. Subtracting the same X[70] from prediction and target inside an MSE cancels exactly. It cannot increase the emphasis on motion. Earlier G09F6C/D/E results caution that improving level scores can coexist with worsening continuation. Those runs used different tasks and cannot isolate the R2 bottleneck.

### Candidate for one training run

Reuse M_i exactly as computed in R2, including the native self-loops. Introduce a shared node MLP J with 50 inputs, 32 tanh hidden units and two linear outputs without output bias. Use the same weights on a zero-message reference. Define

$
d_i=\tanh\!\left(J([v_i,M_i])-J([v_i,0])\right),\qquad
\dot X_i=u A_i e^{\eta_i^+ + d_i^+}-X_i B_i e^{\eta_i^- + d_i^-}.
$

Call J **joint_rate** in the implementation. This remains inside the functional network. It adds no connection outside the directed candidate graph. The new joint contribution can be reported as the change in the rate at fixed state after enabling d. Its allocation to a unique causal incoming edge is not identified. Preserve the existing pairwise contributions separately. If coupling is later restored, the two modulated nonnegative gross rates are the functional quantities to pass to the coupling calculation, subject to a separate interface review.

The gain is one at zero incoming vector. At X_i = 0, the derivative is nonnegative. At sum X = 10⁶, all expression derivatives are nonpositive. The exact flow respects the same domain. RK4 still requires stage checks. Keep the R2 latent head and add one positive speed multiplier per coordinate, shared across genes,

$
\dot Y_{i\ell}=a_\ell \left(b_{i\ell}-\lambda_\ell Y_{i\ell}\right),\qquad
a_\ell=\exp(\log(8)\tanh\xi_\ell).
$

The range (1/8, 8) is a proposed design choice in rank-clock units, not a measured biological time constant. Zero-initialize the final joint_rate matrix and ξ, leave the hidden layer nonzero and train everything. With identical values of the original parameters, d = 0 and a = 1 reproduce R2 exactly. The extra 1,696 + 4 parameters give 13,766 total, with no new integrated variables or extra edge traversal. Do not change the graph, M3 history, observation space, state size or add independent initial offsets.

**Constructive check on a synthetic graph.** CPU FP64, no fitting. Two source nodes with X = c send to a third with X = 0, no loops. Set all metadata and evidence features to zero for this algebraic example. The two latent inputs p and q are each 0 or 1. Set the first edge embedding coordinate to tanh of its source input, signed output to 0.2 times that coordinate, gate to 0.5, and first message value to tanh of that coordinate before gating. Use zero intrinsic logits and zero target modulation. For the production head only choose J = 0.8 tanh(10 M₁ − 1.2). Using the R2 code for all shared terms gives the following rates in CPM per unit rank.

| Source settings | R2 | Candidate |
|---|---:|---:|
| 00 | 25.1441 | 25.1441 |
| 10 or 01 | 26.5254 | 37.6165 |
| 11 | 27.9068 | 59.1141 |
| Mixed difference | 0 | +9.0251 |

The zero-initialized extension exactly matched the original derivative in eight additional synthetic states. Simple boundary checks passed. This demonstrates an additional representable interaction under the stated inputs. The observation-space benefit on the real graph remains unknown.

### Training and decision

Use a single fresh deterministic B1 training run, the same history 59/61/70, uninterrupted integration 59–125, equal observations 71–125, and R2's 2,000-update Adam budget, clipping, numerical gates and 66/132-step audits. For the trajectory error e = predicted X − observed X, let C remove each gene's own temporal mean. Use the following training proposal, with sums across all genes and times,

$
L=(1-w)\frac{\|e\|^2}{\|X-X_{70}\|^2}
+w\frac{\|Ce\|^2}{\|CX\|^2}.
$

Start w at 0.5 for updates 1–1,200, decrease by cosine to zero over 1,201–1,600, then use the original objective through 2,000. The initial ratio of relative weights on centered versus mean squared error is 2.946 on B1. This favors fitting motion early without using noisy point derivatives or any target correction during integration. Unlike high-frequency derivative matching it treats linear and nonlinear centered components alike. This schedule is a design choice. Joint changes test the complete training recipe and cannot apportion a gain among the changes.

Evaluate only the fixed final uninterrupted path with the original unweighted scores. Compare with R2 at 43.85%, the in-sample gene mean at 48.61% and the in-sample affine fit at 62.23%. Require better centered skill than 13.59% and a larger contribution beyond the prediction's own line than 1.50 pp to claim better motion on the 55 targets, with the same direction versus R2 on the 46-target panel and under solver refinement. Differences should exceed the respective numerical discrepancies. Report whether the model also beats the mean or line in raw error. These are in-sample milestones. There is no claim about generalization, the causal importance of the graph or a unique biological vector field.

## G09F6M paired functional training

2026-12-21 · Owner-approved execution. Supersedes the B1-only training plan in the design review. [Execution](./functional/G09F6M/GeneCoDy_G09F6M_Execution_v1.zip) · [Checksum](./functional/G09F6M/GeneCoDy_G09F6M_Execution_v1.zip.sha256) · SHA-256 `00b9a0531e9f58b8b873ebc99b7dc498ac4ccbbda725b103978572b7ca606629`. Use the enclosed AGENT_TASK.md and SCIENTIFIC_SPECIFICATION.md. The issuance records no GPU result.

- Both arms start fresh with identical shared parameters. A uses the G09F6L R2 field. B adds joint_rate and four trainable latent speed factors initialized to recover A. Keep structural terms and coupling disabled. Only idle physical H100 7 may be used. No historical checkpoint input.
- Both use the same fixed shuffled early0 M3 batches. Four six-point histories and forecasts per batch cover B0, B1, B2 and cross-gap regions in proportions 12.5%, 32.5%, 30% and 25%. The first 1,200 updates cover all 1,020 rows. Of the 6,400 local draws through step 1,600 the final four have zero loss weight at the transition endpoint.
- Each fit runs 2,000 Adam updates. Use local training through 1,200, cosine transition to global through 1,600 and pure global training for the last 400 updates. The centered component decreases from half to zero during the transition. Integrate from [0,5,7] to 189 without resets, weighting the 131 unique training forecast times equally. Global RK4 uses 198 steps and 396 at refinement. No multiple shooting.
- Hold out all 66 early0 validation forecast cells from training. Only after both training ledgers pass, evaluate fixed steps 1,200 and 2,000 on all local rows, the uninterrupted global path, B1 55/46 and the nine held-out times under local and global inference. Keep checkpoints and raw data private. Return sanitized ledgers with hashes to [G09F6M](./functional/G09F6M/).
- Primary comparison is step 2,000 B minus A global train MSESS in percentage points. Also report centered skill and held-out differences beyond solver discrepancies. The two checkpoints describe change with additional optimization and a changed objective. They cannot isolate the effect of the curriculum. A and B isolate the two architecture changes jointly. Execution success is separate from scientific review.

## G09F6M review

2026-12-22 · **G09F6M_BLOCKED confirmed. Both arms completed training updates. No held-out scores.** [Return](./functional/G09F6M/GeneCoDy_G09F6M_return_v1.zip) at [166de2a](https://github.com/Lord-Valeska/GeneCoDy/commit/166de2a1343b80c35274a5210b1c4fae49a01cca), 869,147 bytes, SHA-256 `b58f1f8a98b536c3cc3a3de41aacce562c82b3fe4654de2884317cfcef332409`. Execution on physical H100 7 took 42,220 seconds. No scientific promotion.

### Evidence and failure

- Both outer digests, ZIP integrity, all 39 returned manifest entries and byte equality of the 19 execution files verified. Reconstructed the sampling sequence against pinned early0 metadata, with 553 training cells disjoint from 66 validation forecast cells. All 1,020 candidates appear within the first 1,200 updates. The two independent ledgers match all 1,600 batches, loss weights, learning rates, parameter chains and 2,000 Adam start/return pairs each. A clipped 1,058 times, B 1,244. Initial native expression and rate parity and short derivative checks passed.
- The only failing audit is B after update 2,000. The 198 vs 396 step gradient norm differences relative to fine gradients were 2.6230% for F, 3.3038% for EF, 2.1041% for edgeY and 2.5321% overall. All exceeded max(1e−8, 2% of the reference norm). J and speed were within tolerance. Earlier scheduled gradient checks passed. The endpoint gradient was measured after the last update and was never used to update weights. This does not rule out sensitivity at intervening updates.
- All recorded state and loss checks passed. B endpoint maximum relative X and Y differences were 3.827e−6 and 9.312e−7. The raw loss difference was 9.239e−8. The runner saved the endpoint snapshot and wrote the audit before failing. A's training receipt is complete. B has snapshot records and the full update chain, without the post-training private-file verification. The public return has hashes only. Neither arm reached frozen evaluation or validation expression loading.

### What can be recovered

For each archived global audit, convert the two unweighted global ratios R, Q separately to 100(1−R), 100(1−Q). These are whole-path training scores for one initialization [0,5,7], propagated to 189 and scored on the 131 unique train forecasts. They are independent of the mixing coefficient. The step 1,200 state is the state before update 1,201. The last row uses the post-update audit.

| Completed updates | A MSESS % | B MSESS % | A centered % | B centered % |
|---:|---:|---:|---:|---:|
| 1200 | −39.805 | −82.516 | −10.955 | −27.230 |
| 1400 | 25.817 | 22.769 | 10.355 | 9.026 |
| 1500 | 32.119 | 26.285 | 14.773 | 10.684 |
| 1600 | 35.992 | 29.634 | 17.074 | 13.076 |
| 1750 | 38.698 | 35.033 | 18.913 | 16.517 |
| 2000 | 40.397 | 39.040 | 20.412 | 19.174 |

At 2,000, B−A is −1.357497 pp raw and −1.237441 pp centered. Refined differences are −1.357506 and −1.237436 pp. Solver envelopes are 0.00000936 and 0.00001010 pp. B has 2.28% more raw squared error and 1.55% more centered squared error relative to A. Both directional differences exceed the envelopes. These observations are conditional on the frozen weights. Gradient convergence and statistical replication remain separate questions.

During updates 1,001–1,200, mean pre-update local row skills were 6.25% for A and 9.53% for B, with centered skills −1.70% and 1.73%. B led on 164/200 and 192/200 matched batches respectively. These are averages of changing-model ratios, distinct from a pooled frozen evaluation. During updates 1,601–2,000, A led on both global scores at all 400 pre-update observations. B narrowed the gap, without a demonstrated crossover. Repeated optimizer observations are dependent.

**Interpretation.** Local fit and long autonomous rollout have different rankings. Both fields improve substantially during the transition and subsequent global training. The current evidence favors retaining A as the reference for autonomous fit. Do not infer a generalization ranking, a unique biological flow, a causal effect of the curriculum, or the isolated effect of either added module. Temporal R², improvement beyond an affine trend, frozen pooled local scores, B1 results and both held panels remain missing.

### G09F6M E1 frozen evaluation

[Forward-only package](./functional/G09F6M/GeneCoDy_G09F6M_E1_Execution_v1.zip) · [SHA-256](./functional/G09F6M/GeneCoDy_G09F6M_E1_Execution_v1.zip.sha256). Separate descriptive evaluation, now [completed and reviewed](#g09f6m-e1-review). No training, tuning, continuation or replacement of the original verdict. Verify original logs and four private snapshots against the returned hashes. First reproduce both global scores at both resolutions within 0.001 pp before any held-out access. Then evaluate all predeclared panels at steps 1,200 and 2,000, prioritizing global and held-out records. Compare held_global9 and held_local separately. If B improves only local predictions, keep A for autonomous simulation and test the training horizon before adding capacity. If B improves held_global9, preserve this as a possible generalization tradeoff and replicate before promotion.

## G09F6M E1 review

2026-12-22 · **G09F6M_E1_FORWARD_PASS accepted. Retain A as the comparison model. B did not improve endpoint global or held-out MSESS.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/402f11e174664a8f1c3a74e93415123a1760da0a) · [Archive](./functional/G09F6M/GeneCoDy_G09F6M_E1_return_v1.zip) · 72,029 bytes · SHA-256 `6715fcd88d0bb13638ef05f9e26db809e4a0f48fa0c497233f56a1f08796af94`. The original G09F6M_BLOCKED decision stands because B did not meet the endpoint gradient criterion.

### Verification

The server ran forward evaluation on GPU 7 for 5,647 seconds with zero optimizer calls. Verified both exterior checksums and CRCs, 28 returned manifest entries and all 20 execution files byte for byte. Reconciled source ledger hashes, all four snapshot identities and both resolution references with the original return. The server verified the private files. The public evidence contains no private weights or expression arrays. Maximum deviation across 16 replays of global training metrics was 4.27e−14 pp or less. Maximum relative state difference across all panels was 7.84e−5, below 0.001. The recorded order places all replays before validation access. Recalculated score identities, local strata, all B−A and within-arm checkpoint contrasts and solver envelopes from aggregate records.

### Frozen forward scores

The table reports MSESS in percent. Positive values beat the appropriate persistence baseline. B−A is in percentage points at the fixed endpoint. Ranking by endpoint MSESS was unchanged on the refined grid in all six panels.

| Panel | A 1200 | B 1200 | A 2000 | B 2000 | B−A at 2000 |
|---|---:|---:|---:|---:|---:|
| Global train, 131 times | −39.80 | −82.52 | 40.40 | 39.04 | −1.36 |
| Global held, 9 times | −42.35 | −43.21 | 18.93 | 16.50 | −2.43 |
| Local held, 9 slots | −4.60 | −2.89 | −1.68 | −14.19 | −12.52 |
| Local train, 3,060 slots | 10.58 | 10.98 | −1.40 | −2.67 | −1.27 |
| B1, 55 times | −14.65 | −15.45 | 15.23 | 3.00 | −12.22 |
| B1, context-disjoint 46 | −14.20 | −15.17 | 18.06 | 6.32 | −11.74 |

The previous moving-batch local comparison overstated the size of the frozen advantage. At 1,200 the pooled local advantage for B was only 0.40 pp. Both arms lost local accuracy as the objective shifted toward a single global origin. Final B had lower MSESS but higher centered skill on both local panels. B's local held centered skill was 0.034% versus −6.690% for A. B's larger error in the mean level outweighed the reduction in local motion error. On the three forecasts with zero cell overlap with their own context, A had +7.63% and B −5.77% MSESS. These are all third-horizon forecasts, so overlap and horizon are confounded. The held rows are at indices 24–49 in the early validation region. The generic region helper's B1 label for held rows is an artifact of applying a train-region classifier outside its domain. The held rows are separate from the B1 training panel.

| Continuous panel at 2000 | Centered skill % | Temporal R² | Mean-level gain pp | Linear motion pp | Additional nonlinear gain pp |
|---|---:|---:|---:|---:|---:|
| A global train | 20.4117 | −0.2987 | 31.0297 | 8.5625 | 0.8050 |
| B global train | 19.1742 | −0.3283 | 30.2401 | 8.3312 | 0.4684 |
| A global held | 0.8904 | −2.4232 | 18.7207 | 0.2040 | 0.0069 |
| B global held | 0.8884 | −2.5257 | 16.2942 | 0.2089 | 0.0015 |

Let P be persistence SSE, T the observed time-centered sum of squares, E the prediction SSE and M its centered error. The mean-level gain is 100[(P−T)−(E−M)]/P. The motion contribution is 100(T−M)/P. Split motion at the per-gene affine projection of the prediction, with nonlinear gain 100(own-line SSE−E)/P. These contributions sum to raw MSESS. A's motion term is only 0.211 pp of 18.932 pp on held observations. The centered prediction-to-observation cosines are 0.0944 and 0.0955. Scaling the predicted centered paths uniformly could reach at most 0.8904% and 0.9127% centered skill on these data. The limited match in direction cannot be addressed by a single scalar rescaling. This does not establish a specific biological mechanism.

Global and local held use the same nine targets and different persistence references. At 2,000 the global RMSE values were 79.37 and 80.55 CPM for A and B. Local RMSE was 79.60 and 84.36 CPM. Carrying forward each local context's last observation gave 78.94 CPM. It has access to later observations than the global origin. The primary global comparison uses X[7]. The nine validation times 37–39, 42–44 and 47–49 share cells and come from one early0 fold, with 66 forecast cells disjoint from all 553 training cells. This is a held region within the training time span. Neither independent long-range extrapolation nor reproducible dynamics across development stages has been demonstrated.

### Proposed next comparison

Keep A fixed. Test retaining a 25% local loss floor during the transition and final stage against the original schedule. Use the same early0 sampling policy, initialization, optimizer and two-grid checks. Assess uninterrupted held-out centered skill jointly with raw error and time-local performance. Keep evaluation available for frozen snapshots even if a separate final gradient audit flags a discrepancy, while reporting both statuses explicitly. This proposal was subsequently approved as [G09F6N](#g09f6n-local-supervision-during-global-training). E1 evaluated the joint-rate and latent-speed changes together. A fully shared five-output node update was not tested.

## G09F6N local supervision during global training

2026-12-22 · Owner-approved execution. [Package](./functional/G09F6N/GeneCoDy_G09F6N_Execution_v1.zip) · [Checksum](./functional/G09F6N/GeneCoDy_G09F6N_Execution_v1.zip.sha256) · SHA-256 `f84f029d20589bec6a5dc4c3786791a2628db9db0b52cd30ae27c99471f8bd45`. Use the enclosed AGENT_TASK.md and SCIENTIFIC_SPECIFICATION.md. No server result at issuance.

- Train one original functional model A from scratch for 2,000 Adam updates on idle physical H100 7. No pretrained weights or structural terms. Compare to the archived [G09F6M_E1 A results](#g09f6m-e1-review). The parameter initialization, optimizer, numerical grids, validation split, centered-loss annealing and original functional field are unchanged.
- Updates 1–1,200 are local. Over 1,201–1,600 the local share decreases by cosine from 100% to 25%. Updates 1,601–2,000 retain 25% local and 75% global. Keep the centered component at 50% through 1,200 and anneal it independently to zero by 1,600. Accumulate all paths before one clip and one Adam step. The four M3 draws per update give 8,000 local paths, continuing the same queues after the original 1,600 batches. Each of the last 800 updates includes one uninterrupted global path.
- Compare the common 1,200-update parameter history and fixed snapshots at 1,200 and 2,000. Check recovery of local and held-local accuracy together with global train and held-out MSESS, held-out centered skill and nonlinear contribution. Report all six panels on both grids. This is a reused development fold.
- Keep the original 2% relative or 1e−8 absolute gradient tolerance. If only the unused final diagnostic gradient fails after all updates, retain the failed training status and report frozen evaluation independently. All other required gates remain blocking. Keep checkpoints and raw observations private.

## G09F6N review

2026-12-22 · **G09F6N_FUNCTIONAL_FIT_PASS accepted. Local accuracy recovered at some cost to the global trajectory. No improvement in held-out global motion.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/0260fa1a8a5993c3b3e8a76df7166c125114aee9) · [Return ZIP](./functional/G09F6N/GeneCoDy_G09F6N_return_v1.zip) · 482,187 bytes · SHA-256 `51102e5a3f7827ef1020e5200145ccf710f436bea27c76dc5465f1eaa9f1d975`. The comparison is the original A architecture under the schedule in [G09F6M](#g09f6m-e1-review), using its frozen E1 evaluation.

### Verification and scope

- Verified both outer digests, archive integrity, 35 manifest entries, and byte equality of all 20 issued execution files. Reconstructed the 2,000 batches and their 8,000 draws from the early0 manifest. The first 1,600 batches match M, followed by 400 additional local batches. All 1,200 initial parameter-update records match M A on starting and ending parameter hashes, loss components, gradient norms and learning rate. The first differing post-update hash is at 1,201. Both grids match at step 1,200 on all six panels. The validation region label was corrected in N and the membership is unchanged.
- Verified 2,000 Adam start and return pairs, the full hash chain, schedule, mixed-objective arithmetic and 15 refinement audits. The terminal gradient passed. Maximum relative gradient discrepancy was 0.19471% or less against a 2% gate. Maximum relative evaluation state discrepancy was 4.09e−5 or less. The audit and frozen global scores agree within 2.85e−14 pp. The receipt records 24,558 seconds on physical H100 7. The training fold has 553 cells disjoint from the 66 forecast cells. The held-out read followed training. The check used public aggregate records and metadata. Raw RNA and private checkpoints remained on the server.
- Recomputed score identities, horizon, region and overlap subtotals, checkpoint contrasts, level and motion contributions, and resolution envelopes. Both methods use 2,000 updates. The late local paths in N require more computation. This comparison measures the full change in the local weight schedule, including the cosine transition.

### Results at step 2000

MSESS and centered skill are percentages. Changes are N minus M A in percentage points. All raw score directions agree on both grids and exceed the numerical envelopes. This does not address sampling uncertainty.

| Panel | M A MSESS | N MSESS | Change | M A centered | N centered |
|---|---:|---:|---:|---:|---:|
| Local train, 3,060 slots | −1.399 | 9.728 | +11.126 | −0.943 | −0.196 |
| Local held, 9 slots | −1.677 | 2.645 | +4.321 | −6.690 | −6.313 |
| Global train, 131 times | 40.397 | 37.638 | −2.759 | 20.412 | 17.698 |
| Global held, 9 times | 18.932 | 18.680 | −0.252 | 0.890 | 0.840 |
| B1, 55 times | 15.226 | 18.356 | +3.130 | 3.156 | 2.793 |
| B1, context-disjoint 46 | 18.059 | 20.625 | +2.566 | 3.644 | 2.898 |

Local train MSESS at the shared 1,200 checkpoint was 10.582%. With the local floor N retained most of that performance while M A fell below persistence. Local train scores improved in every region, including across the gap (−3.36% to 8.47%). Global train error increased 4.63% versus M A. Global held error rose 0.31% and RMSE moved from 79.37 to 79.50 CPM. The difference is small but measurable on these predictions. No noninferiority margin was specified.

| Held local horizon | Cells shared with history | M A MSESS % | N MSESS % |
|---|---:|---:|---:|
| First | 18 | −43.81 | −29.32 |
| Second | 3 | 5.80 | 7.52 |
| Third | 0 | 7.63 | 10.43 |

Local held SSE fell 4.25% versus M A. RMSE moved from 79.60 to 77.89 CPM, below the 78.94 CPM local persistence baseline. All three horizons improved, including the three forecasts with no context cells shared. Horizon and overlap are confounded. The two held protocols score the same nine targets with different available histories and persistence references. Their MSESS percentages should not be directly compared. This is one reused early0 development region with correlated windows.

### Interpretation and next step

Decomposing the change in MSESS with the previously defined orthogonal mean and time-centered error terms, 10.925 of the 11.126 pp local train gain and 4.215 of the 4.321 pp local held gain came from better per-gene level estimates. Local held motion contributed only 0.106 pp of the improvement. Its centered skill remains negative. N global held MSESS consists of 18.481 pp level and 0.199 pp motion, of which 0.003 pp comes from deviations beyond the prediction's own linear fit. The global held centered cosine is 0.0917. For the full training path, nonlinear contribution fell from 0.805 to 0.504 pp. Better level prediction from varied starts has not established better autonomous dynamics.

**[G09F6O](#g09f6o-constant-centered-supervision) subsequently approved.** Keep A and the N local/global curriculum. Keep the existing centered term at half weight for both local and global losses through the endpoint, instead of annealing it to zero. Keep the same examples, updates, solver, raw targets and six evaluation panels. Contrast against N with held-global and held-local centered skills as the main motion readouts, reporting raw MSESS, RMSE, nonlinear contribution and the loss of any existing gain separately. M A remains the stronger uninterrupted baseline. No official model changed.

## G09F6O constant centered supervision

2026-12-22 · Owner-approved execution. [Package](./functional/G09F6O/GeneCoDy_G09F6O_Execution_v1.zip) · [Checksum](./functional/G09F6O/GeneCoDy_G09F6O_Execution_v1.zip.sha256) · SHA-256 `20a952935aba83266530274435495c1c9b4bc8ed8a1f7e94183a897e61e3d962`.

Train original A from scratch on idle physical H100 7 for 2,000 updates. Match G09F6N seeds, 8,000 local draws, 800 uninterrupted global rollouts, solver and local/global curriculum. Keep centered weight 0.5 in every active path through the endpoint. The final loss weights are 1/8 each for local raw and centered losses and 3/8 each for global raw and centered losses. Check the first 1,200 parameter digests and the fixed step-1200 snapshot against N.

After fitting, evaluate both fixed checkpoints on six panels at both resolutions. Primary contrasts are separate step-2000 changes in held_global9 and held_local centered skill against [G09F6N](#g09f6n-review). Report endpoint signs, solver sensitivity, MSESS, RMSE, temporal R² and nonlinear gains where defined. These are correlated early0 development forecasts. Preserve all original numerical gates and report a terminal gradient failure separately. No retries, no change to main.

## G09F6O review

2026-12-23 · **G09F6O_FUNCTIONAL_FIT_PASS accepted. Stronger motion fit on the training path, mixed development results.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/12b434c9fb09a6262190c0d1c0eb19271702a30e) · [ZIP](./functional/G09F6O/GeneCoDy_G09F6O_return_v1.zip) · 479,172 bytes · SHA-256 `50a65fb9d71c9b6d1c1c8de509fcd06f3fc2dcd760314dc51227b1ef16a29e26`. No change to main or official model.

### Independent checks

- Verified both issued and returned ZIP digests, CRCs and manifests, all 35 return entries and byte equality of the 20 issued files. Used the [N return](./functional/G09F6N/GeneCoDy_G09F6N_return_v1.zip) directly. Rebuilt all 2,000 batches and 8,000 draws from pinned early0 metadata. The 553 training cells are disjoint from the 66 held forecast cells. The recorded held read followed training. Checks use aggregate records and metadata. Private checkpoints and raw RNA stayed on the server.
- Confirmed deterministic native parity and FP64 summation checks. Six of eight ordinary FP32 probes showed reduction differences. These were read-only probes. Checked all 2,000 Adam event pairs, the parameter hash chain, learning rates, objective components and 15 refinement audits including terminal gradients. The first 1,200 steps exactly match N on parameter digests, loss components and gradient norms. All six panels match at 1,200 on both grids. The first different parameter digest is at 1,201. The only change is retaining 50% centering within both paths. The final Local/Global split stays 25/75.
- Verified panel identities, raw and centered scores, RMSE, subgroup sums, both resolution contrasts and level/motion decompositions. Maximum relative gradient discrepancy was 0.19468% or less against 2%. Maximum relative evaluation state discrepancy was 2.90e−5 or less against 0.001. Global score replay error was below 2.85e−14 pp. Physical H100 7, 24,555 seconds.

### Fixed step 2,000

Scores are percentages and changes are O minus N in percentage points. RMSE is in CPM. The held panels share the same nine forecast times but differ in history, persistence reference and centering scope.

| Panel | N → O MSESS | Change | N → O centered skill | Change | N → O RMSE |
|---|---:|---:|---:|---:|---:|
| Global train 131 | 37.638 → 39.040 | +1.402 | 17.698 → 21.177 | +3.479 | 157.02 → 155.24 |
| Global held 9 | 18.680 → 18.897 | +0.217 | 0.840 → 0.769 | −0.071 | 79.50 → 79.39 |
| Local train 3,060 | 9.728 → 7.173 | −2.555 | −0.196 → −0.271 | −0.075 | 131.46 → 133.31 |
| Local held 9 | 2.645 → 1.516 | −1.129 | −6.313 → −5.206 | +1.107 | 77.89 → 78.34 |
| B1 55 | 18.356 → 15.371 | −2.985 | 2.793 → 1.766 | −1.026 | 90.56 → 92.20 |
| B1 context-disjoint 46 | 20.625 → 17.690 | −2.935 | 2.898 → 1.864 | −1.034 | 94.13 → 95.85 |

The primary Global and Local held centered changes are −0.070903 and +1.107479 pp. Refined changes are −0.070920 and +1.107448 pp, beyond the respective solver envelopes 0.0000173 and 0.0000349 pp. This checks numerical resolution only. Both use one seed and the same reused early0 region. These nine correlated windows lie inside the training time range. No independent replication or late extrapolation claim.

- **Continuous fit.** From one uninterrupted rollout, centered training SSE fell 4.23%. Global centered skill was 17.967% at 1,600 and 21.177% at 2,000 versus 15.581% and 17.698% for N. The O endpoint exceeds the earlier M A centered score of 20.412% while trailing its raw 40.397%. Temporal R² improved from −0.359 to −0.328. The nonlinear gain over each prediction's own time-linear projection rose from 0.504 to 0.905 pp of raw MSESS. The gain did not extend to the B1 restart.
- **Global held.** Decompose the raw change as +0.234 pp for the per-gene level and −0.017 pp for motion. Motion contributes only 0.182 pp of O's 18.897% raw skill. Nonlinear gain rose from 0.0030 to 0.0053 pp. Centered cosine fell from 0.09168 to 0.08830. Even a hindsight optimal single scalar on the centered O predictions would give only 100 times cosine squared, or 0.780% centered skill. This bound applies only to scaling fixed predictions. Temporal R² moved from −2.434 to −2.425.
- **Local held.** The change is −1.441 pp for level plus 0.313 pp for motion. Centered skill still trails a constant prediction. First, second and third horizon MSESS moved from −29.32, 7.52, 10.43% to −35.89, 6.91, 10.91%. The first horizon accounts for −1.096 pp of the pooled −1.129 pp. History overlaps are 18, 3 and 0 cells. Horizon and overlap effects cannot be separated. Temporal R² moved from −2.450 to −2.490. Held-local persistence RMSE is 78.94 CPM, using later observations than the global reference. Retain N for local comparisons and O for full-path motion comparisons.

### G09F6P three-arm plan

2026-12-23 · The owner retained P2, P3 and P4 only. Reserve physical GPU 4 for Chromocon throughout this round. Use physical GPUs 5–7 only when idle, one independent run per GPU, without preemption or fallback to GPU 4. The owner approved the following assignments for parallel execution. [Issued ZIP](./functional/G09F6P/GeneCoDy_G09F6P_Execution_v1.zip) · [Checksum](./functional/G09F6P/GeneCoDy_G09F6P_Execution_v1.zip.sha256) · SHA-256 `c3bea0001b63aef8e2f3e509ef54d850157d2a41dbdc41715c5ff0a4c1ea6137`.

| Arm | Physical GPU | Node update | Global loss |
|---|---:|---|---|
| P2 | 6 | A | 0.5 R + 0.25 Q + 0.25 Qshort |
| P3 | 5 | Shared node network for X and four Y derivatives | 0.5 R + 0.5 Q |
| P4 | 7 | Same as P3 | Same as P2 |

Keep matched seeds, 2,000 fresh updates, M3 schedule, the 25/75 endpoint split, original grids, numerical gates and frozen evaluations. In every arm anneal Local centering as in N while retaining 50% total Global centering as in O.

Compute Qshort by pooling centered error energy divided by pooled centered target energy over nine-point subgroups of the **same uninterrupted** global path. Center each gene within each group. Use only the 131 training targets. Offsets 0,1,2,5,6,7,10,11,12 give 4, 36 and 52 eligible starts within B0, B1 and B2, respectively. No cross-gap groups, new observations, intermediate initialization or additional ODE solves. These 92 overlapping groups change loss weighting and are correlated. The design uses the known development forecast spacing. Reserve a separate region for later confirmation.

The shared alternative should use one shared hidden representation of the receiving state, metadata and aggregated neighbor vector for all five derivatives, preserving expression domain constraints and the original latent time scale. M B combined an additional rate adjustment with a speed change. P4 minus P2 isolates the shared update under multiscale supervision. P4 minus P3 isolates multiscale supervision within the shared model. P2 and P3 differ in both factors. Omitting P1 precludes a full interaction estimate. N and O remain historical references because neither used the same pair of Local and Global centering schedules. The primary endpoint is held_global9 centered skill at step 2,000. Report held_local separately, together with raw error, B1 restarts and full-path fit.

P2 has 12,066 parameters. P3 and P4 each have 12,076 using a shared 50-to-26 tanh layer and constrained readouts for one expression and four latent derivatives. Check the common seed subset and parameter histories for P2 against N and P3 against P4 through step 1,200. Each arm uses the same two-grid checks. Frozen evaluation begins only after every arm has finished optimization or stopped with a failure. Publish the three aggregate returns and their checksums together. Keep private checkpoints and logs on the server. No change to main.

## G09F6P review

2026-12-23 · **G09F6P_FUNCTIONAL_FIT_PASS accepted for P2, P3 and P4. Both registered contrasts decrease held_global9 centered skill.** [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/92465ecef9ab6d7d62e6cccd029d996cfe3a2437) · [Execution plan](#g09f6p-three-arm-plan). P4 is the strongest of these three on raw held prediction error. No change to the official model.

### Verification

| Return | Physical GPU | Bytes | SHA-256 |
|---|---:|---:|---|
| [P2](./functional/G09F6P/GeneCoDy_G09F6P_P2_return_v1.zip) | 6 | 499929 | `93a505a9a67baf46e5cfb62ddf1b679585c296667350d80590d4d2768e2ce98c` |
| [P3](./functional/G09F6P/GeneCoDy_G09F6P_P3_return_v1.zip) | 5 | 523319 | `8c1693f6c8a8435d0f98ef38d83ec04a2d1c40db6ca4b8a2e3f1cdaaf50a579b` |
| [P4](./functional/G09F6P/GeneCoDy_G09F6P_P4_return_v1.zip) | 7 | 523361 | `88fe1764c44d991a040c2928c4a504877966d5a09cc4f9c6de29434281fb3103` |

- Checked all four archive checksums and CRCs, all 41 manifest entries per return and byte equality of the 22 issued files in each. Cohort, barrier and comparison records match across all returns. The controller records 25,754 s wall time. All three arms reached the training barrier before held evaluation. The manifest separates 553 training cells from the 66 held forecast cells. Verification used the published source, metadata and aggregate ledgers. Private checkpoints and RNA remained on the server.
- Reconstructed all 2,000 batches per arm from early0 and confirmed 4 + 36 + 52 short groups. Checked initialization, deterministic probes, 6,000 paired Adam events, parameter chains, loss weights and arithmetic, and 45 two-grid audits. P2 matches N and P4 matches P3 on all parameter digests, gradient norms, active loss components and learning rates through update 1,200. Both pairs match on both grids for the six panels at that snapshot and first differ in post-update digest at 1,201.
- Maximum relative gradient discrepancies were 0.1947%, 0.3515% and 0.4065% against the 2% limit. Maximum relative frozen state discrepancy was below 9.0e−5. Independently verified score identities, subgroup sums, level and motion contributions, both registered contrasts and solver envelopes. Global and short replay differences were below 1.12e−13 pp.

### Frozen endpoint at update 2,000

Each entry is raw MSESS / centered skill in percent. Short92 uses only the pooled centered score on the uninterrupted training path.

| Panel | P2 A, multiscale | P3 shared, standard | P4 shared, multiscale |
|---|---:|---:|---:|
| Held Global 9 | 17.527 / 0.857 | 18.601 / 0.638 | 19.176 / 0.602 |
| Held Local 9 | 2.321 / −6.295 | 4.141 / −2.471 | 4.830 / −2.323 |
| Global train 131 | 37.092 / 18.431 | 34.908 / 17.966 | 32.770 / 15.410 |
| Short92 | 0.092 | 0.197 | 0.228 |
| Local train 3,060 slots | 10.036 / −0.285 | 9.331 / 0.742 | 9.607 / 0.868 |
| B1 restart 55 | 17.005 / 2.530 | 16.308 / 3.051 | 17.438 / 3.635 |
| B1 context-disjoint 46 | 19.221 / 2.601 | 18.494 / 3.158 | 19.621 / 3.701 |

- **Shared update under multiscale supervision, P4 minus P2.** Primary held Global centered change −0.254447 pp, refined −0.254462 pp, solver envelope 0.00001484 pp. Raw held Global MSESS gained 1.648 pp, comprising +1.709 pp level and −0.060 pp motion. Held Local gained 2.509 pp raw and 3.972 pp centered. Its first horizon supplies 1.997 pp of the raw gain, with 18 context cells shared. Third-horizon MSESS with zero overlap went from 10.096% to 10.484%. Horizon and overlap covary.
- **Multiscale supervision with shared updates, P4 minus P3.** Primary held Global centered change −0.035411 pp, refined −0.035409 pp, solver envelope 0.00002319 pp. Short92 rose 0.030 pp and Global train centered fell 2.556 pp. Raw held Global gained 0.575 pp through +0.583 pp level and −0.008 pp motion. Held Local gained 0.689 pp raw and 0.148 pp centered. Both contrasts favor P4 for B1 restart motion, a training-region result.
- **Interpretation.** P4 held Global RMSE is 79.25 CPM and held Local RMSE is 77.01 CPM. The two protocols have different observed histories and persistence denominators. P4's 19.176% held Global score decomposes into 19.033 pp level and 0.143 pp motion. Its nonlinear contribution over its own time-linear projection is −0.00072 pp. The short-group skill remains below 0.23% even on training data. Report raw gains separately from evidence of temporal generalization. Solver agreement addresses numerical error only. The nine forecasts share cells, reuse a single early0 development region and use a single seed. P1 was omitted, so effects are conditional on the paired setting.

### Historical proposal superseded by the P3 decision

Keep P4 for local prediction comparisons and retain A for uninterrupted trajectory comparisons. Test whether training the same vector field from multiple early M3 histories improves full-path motion. The manifest contains 14 distinct training histories ending before target 11. Rotate one history per Global update, then integrate continuously through 189 with no resets. Preserve the 131 targets, 92 short groups and fixed original evaluation history [0,5,7]. Compare against matched fixed-history controls, keeping the loss normalization fixed across histories. This tests sensitivity to the training origin within one trajectory. Reserve a separate region for later confirmation. See the approved single-run design below.

## Functional Dynamics v2.0 candidate and G09F6Q

2026-12-23 · **Owner decision.** [Functional Dynamics v2.0 candidate.1](https://github.com/Lord-Valeska/GeneCoDy/blob/7be6daad5220a1794ff3163fd728eb676a00bf38/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md) · [Contract checksum](https://github.com/Lord-Valeska/GeneCoDy/blob/7be6daad5220a1794ff3163fd728eb676a00bf38/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md.sha256) · [G09F6Q ZIP](./functional/G09F6Q/GeneCoDy_G09F6Q_Execution_v1.zip) · [ZIP checksum](./functional/G09F6Q/GeneCoDy_G09F6Q_Execution_v1.zip.sha256).

The selected mechanism is **G09F6P P3**, with one trainable five-attribute node state, a shared node update and 12,076 trainable parameters. The final loss retains 25% Local and 75% Global. Local centering decays to zero. Global keeps equal raw and centered weights. Short92 is evaluation only. The only open training choice at issuance was the sampling of Global histories. See the [completed review](#g09f6q-review). This candidate supersedes the previous suggestion to pursue several architectures. The official v1.0 contract and main remain unchanged.

- G09F6Q runs one fresh fit on idle physical H100 7. Use the same training seed, local schedule and optimizer as the [archived P3 control](./functional/G09F6P/GeneCoDy_G09F6P_P3_return_v1.zip). No new control training, no second seed and no use of other GPUs. During the last 800 updates rotate one of fourteen legal early training histories, 57 or 58 uses each. Carry the state continuously to 189 and retain all 131 training targets and the fixed X[7] normalization. No observation resets.
- At 1,200 verify the shared parameter history. At 2,000 compare Q minus P3 on the original [0,5,7] held_global9 centered skill, reporting raw and centered tradeoffs, Local and B1. Assess all fourteen origins on both grids. An exact, hash-verified private P3 endpoint may be used only after Q evaluation to measure paired sensitivity. If absent, preserve the fixed comparison and report the missing pairing. This is a single-seed early0 development comparison.
- Prefer multi-start only with a resolved improvement on both the fixed primary and the paired mean, no resolved loss in either raw held MSESS, matched prefix and passing gates. Otherwise retain the single-start reference and report limitations. The owner retains the publication decision. No final evaluation or publication launched.

Contract SHA-256 `951d45969e4c0209a70185235522fa455a63d08fc6b5b40e08291cd3d6123962`. Execution SHA-256 `d4ca6757f3783d678edf3cab762d9c5d38fb553f6c8f8aa6cff4d0b950d5850d`.

## G09F6Q review

2026-12-24 · **G09F6Q_FUNCTIONAL_FIT_PASS. Retain P3 single-start.** [Candidate.2](https://github.com/Lord-Valeska/GeneCoDy/blob/8afe17358d46af2ccf81306fe3c520d3952e2bb2/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md) · [Checksum](https://github.com/Lord-Valeska/GeneCoDy/blob/8afe17358d46af2ccf81306fe3c520d3952e2bb2/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md.sha256) · [Q return](./functional/G09F6Q/GeneCoDy_G09F6Q_return_v1.zip) · [P3 control](./functional/G09F6P/GeneCoDy_G09F6P_P3_return_v1.zip)

**Decision.** The fixed and paired held Global centered gains both exceeded solver variation. Raw held Local improved. Raw held Global fell by 1.741657 percentage points on the base grid and 1.741700 on the refined grid, against a combined grid difference of 0.000559. This fails the prespecified no-harm condition. Keep one fixed three-observation Global history per split, [0,5,7] for early0. Initialize the node once at the first observation and carry it continuously through 189. Local still samples six-point rows. No history selection or ensembling. No change to the P3 field, loss, optimizer or step count.

### Fixed comparison at update 2,000

All skills are percentages. Deltas are Q minus P3 in percentage points. B1 is a separate restart within training. The 46-window subset shares no cells with its conditioning history.

| Panel | P3 MSESS | Q MSESS | Change | P3 centered | Q centered | Change |
|---|---:|---:|---:|---:|---:|---:|
| Global training, 131 targets | 34.9081 | 31.7408 | −3.1674 | 17.9660 | 16.4890 | −1.4770 |
| Global held, 9 targets | 18.6006 | 16.8589 | −1.7417 | 0.6376 | 0.6862 | +0.0486 |
| Local training | 9.3309 | 8.9425 | −0.3884 | 0.7425 | 0.7120 | −0.0305 |
| Local held | 4.1406 | 4.4365 | +0.2960 | −2.4712 | −3.8842 | −1.4130 |
| B1 all55 | 16.3079 | 15.9771 | −0.3308 | 3.0509 | 4.0569 | +1.0060 |
| B1 disjoint46 | 18.4940 | 18.2154 | −0.2786 | 3.1582 | 4.7214 | +1.5632 |
| short92 | — | — | — | 0.1975 | 0.2140 | +0.0165 |

The fixed held Global centered gain was +0.048630 pp (+0.048632 refined, envelope 0.000023). On the persistence scale, the mean-level contribution fell from 18.44956 to 16.69639 pp while motion rose from 0.15099 to 0.16251 pp. RMSE rose from 79.534 to 80.381 CPM and SSE rose 2.14%. Held Local showed the opposite tradeoff. Its mean contribution rose from 4.838 to 5.533 pp and motion fell from −0.697 to −1.096 pp. Local RMSE fell from 77.291 to 77.171 CPM.

The uninterrupted training trajectory lost both level and motion fit. Training temporal R² moved from −0.418 to −0.487. The gain over each prediction's own per-gene linear projection fell from 0.549 to 0.355 pp on global131 and was effectively zero on held Global (−0.000486 to −0.000929 pp). The better B1 centered results measure recovery from another starting history. They do not establish improved long-range nonlinear forecasting.

### Sensitivity to the starting history

Equal-weight means over the same 14 contexts for each model. Each raw skill uses persistence from the last observation of that history. Counts are resolved increases / decreases / unresolved across both grids. Lower RMSE is better.

| Panel | Metric | P3 | Q | Change | Counts |
|---|---|---:|---:|---:|---:|
| Global training | Centered % | 16.3398 | 16.5080 | +0.1683 | 8 / 6 / 0 |
| Global training | History MSESS % | 30.7277 | 31.0450 | +0.3173 | 8 / 6 / 0 |
| Global training | RMSE CPM | 164.891 | 164.529 | −0.362 | 6 / 8 / 0 |
| Global held | Centered % | 0.4501 | 0.6057 | +0.1556 | 13 / 1 / 0 |
| Global held | History MSESS % | 13.0024 | 14.6107 | +1.6083 | 10 / 4 / 0 |
| Global held | RMSE CPM | 81.545 | 80.806 | −0.740 | 4 / 10 / 0 |

The paired held centered gain was +0.155597 pp (+0.155594 refined, mean envelope 0.000017). Its across-history population standard deviation fell from 0.1458 to 0.0655 pp for the scores, and the minimum rose from 0.1492% to 0.4800%. The worst raw history MSESS fell from −2.773% to −4.013%. The benefit is clearest for centered sensitivity. All histories share the same nine correlated development targets and one training seed. Solver checks do not establish statistical significance. The candidate remains pending evaluation on reserved segments under frozen rules. No new run or official publication.

### Verification record

- Return commit [d1d0c5c](https://github.com/Lord-Valeska/GeneCoDy/commit/d1d0c5c857d4d2725dfe17863e3452de06b2f8d4) · 565,813 bytes · SHA-256 `7e2ab8e5ff8c375bdf1cb8aad1432179b7b5606698bbe034dccfb379838cbbf8`. Checked the ZIP, 41 manifest entries, all 24 execution files and the archived P3 aggregates. Candidate.2 SHA-256 `ee89e3f5cf51c2a9907205e1184e530f9ef05a39749a89a6fa63f5b866d87d54`.
- One fresh fit on GPU 7 in 24,299 seconds. Rebuilt the Local draws and history rotation. All 2,000 optimizer calls returned, with 12 histories used 57 times and two used 58 times. Verified objective arithmetic, parameter chain and identical P3 prefix through 1,200 including both evaluation grids. First divergence at 1,201. Training and held forecast cells were disjoint (553 and 66). The ledger records held reads after training.
- Checked 15 audits, maximum relative gradient discrepancy 0.239%. Matched both sampled-history audits on both grids within 0.001 pp. Verified the reported P3 replay checkpoint and parameter hashes against its archived snapshot and reproduced the fixed comparison from aggregate errors. Recomputed all paired directions and grid envelopes. Private weights and per-cell data stayed on the server. This review uses returned measurements and logs.

## G09F6R derivative and latent width

2026-12-24 · **Approved for execution.** [Execution](./functional/G09F6R/GeneCoDy_G09F6R_Execution_v1.zip) · [P3 control](./functional/G09F6P/GeneCoDy_G09F6P_P3_return_v1.zip) · [Candidate.2](https://github.com/Lord-Valeska/GeneCoDy/blob/8afe17358d46af2ccf81306fe3c520d3952e2bb2/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md). SHA-256 `d202222e14291bb46a7aa2674f83a7ac9c872226eeb5047225942f7b35f9cebd`.

P3 achieved 17.966% centered skill on the uninterrupted training path. Its detrended residual skill was 2.350%. This experiment tests whether a signed addition to the expression derivative, more latent attributes, or their combination improves time variation and held forecasts. Preserve the frozen single origin, early0 targets, graph, metadata, solver, 2,000 updates and P3 losses. No identity embedding, latent speed change, checkpoint initialization or new control fit.

| Arm | Latent attributes | Added rate | Parameters | Physical H100 |
|---|---:|---|---:|---:|
| Archived P3 | 4 | none | 12,076 | — |
| R1 | 4 | u X Wv(h − h0) | 12,102 | 5 |
| R2 | 8 | none | 12,936 | 6 |
| R3 | 8 | u X Wv(h − h0) | 12,962 | 7 |

Reserve GPU 4 for Chromocon. Run three fresh single-seed fits in parallel and wait for all optimizers to stop before held expression access. Compare each against P3, report both conditional contrasts and the interaction at the fixed endpoint. Require passing numerical checks, improved Global training centered and detrended skill, improved held Global centered skill and no resolved loss of raw Global or Local held MSESS for consideration. Report every tradeoff. The nine early0 forecasts remain a reused development region. No contract change, final evaluation or publication.

## G09F6R review

2026-12-24 · **G09F6R_FUNCTIONAL_FIT_PASS for all three arms. Retain P3 in [candidate.3](https://github.com/Lord-Valeska/GeneCoDy/blob/7ac5fd7966fc102ac79e72b97cd7cfac1436a907/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md).** [Contract checksum](https://github.com/Lord-Valeska/GeneCoDy/blob/7ac5fd7966fc102ac79e72b97cd7cfac1436a907/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md.sha256) · [Issued plan](#g09f6r-derivative-and-latent-width) · [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/b8294171ed6b1a7e609ba35233e52a1306919bc6).

**Original decision, superseded by the [owner’s R3 selection](#g09f6s-latent-time-scales).** Keep the shared node field, four latent attributes, original expression rate and fixed three-observation Global start. All three new arms reduced held Global centered skill relative to P3. R2 improved uninterrupted training fit but also lost raw held Global skill. R3 minimized both raw held errors. No arm passed every prespecified criterion. The original candidate remains the reference for continuous dynamics. Its held motion score is close to zero. No evidence of transfer across stages, no further training or official publication.

### Step 2,000 on the same panels

Every cell below gives MSESS / centered skill in percent, except the final two rows. Global uses one uninterrupted rollout from [0,5,7] through 189. Local uses the three observations of each row. B1 restarts inside training. These protocols use different persistence denominators.

| Panel | P3, 4 | R1, 4 + direct | R2, 8 | R3, 8 + direct |
|---|---:|---:|---:|---:|
| Global training, 131 targets | 34.908 / 17.966 | 30.208 / 14.395 | 36.949 / 19.099 | 32.532 / 16.632 |
| Global held, 9 targets | 18.601 / 0.638 | 19.157 / −0.278 | 18.329 / 0.466 | 22.854 / −0.163 |
| Local training, 3,060 slots | 9.331 / 0.742 | 9.092 / 0.628 | 10.343 / 0.436 | 10.444 / 1.802 |
| Local held, 9 slots | 4.141 / −2.471 | 8.033 / −3.180 | 4.185 / 1.936 | 9.469 / 1.418 |
| B1 all55 | 16.308 / 3.051 | 18.087 / 2.956 | 9.981 / 1.145 | 19.398 / 4.639 |
| B1 disjoint46 | 18.494 / 3.158 | 20.160 / 3.754 | 11.797 / 1.555 | 21.469 / 4.606 |
| Short92 centered only | 0.197 | 0.113 | 0.132 | 0.172 |
| Global training trend / detrended skill | 34.165 / 2.350 | 29.028 / 0.289 | 35.648 / 3.146 | 31.607 / 2.196 |

### Effects of rate and width

All differences below are percentage points. The final row is R3 − R2 − R1 + P3. All listed directions resolved on both grids by the prespecified solver rule. The test concerns numerical error only.

| Contrast | Train Global centered | Train detrended | Held Global MSESS | Held Global centered | Held Local MSESS | Held Local centered |
|---|---:|---:|---:|---:|---:|---:|
| Direct at 4, R1 − P3 | −3.571 | −2.061 | +0.557 | −0.916 | +3.892 | −0.709 |
| Direct at 8, R3 − R2 | −2.467 | −0.950 | +4.525 | −0.629 | +5.284 | −0.518 |
| Width alone, R2 − P3 | +1.133 | +0.796 | −0.271 | −0.172 | +0.044 | +4.407 |
| Width with direct, R3 − R1 | +2.237 | +1.908 | +3.697 | +0.115 | +1.436 | +4.599 |
| Combined, R3 − P3 | −1.334 | −0.153 | +4.254 | −0.801 | +5.328 | +3.890 |
| Interaction | +1.104 | +1.112 | +3.968 | +0.287 | +1.392 | +0.191 |

- Adding the signed rate at either width reduced train Global MSESS by 4.700 and 4.417 pp, respectively. It improved raw held forecasts at both widths but weakened held Global and Local time variation. This comparison is specific to the trained u X Wv(h − h0) term and budget.
- Widening improved train Global MSESS by 2.041 pp without the direct term and 2.324 pp with it. Held Local centered skill improved at both widths. Held Global centered skill depended on the direct term. The 0.115 pp improvement from R1 to R3 still left R3 below zero. R2 also lost B1 restart skill. The width change adds 860 parameters including the projections for the new coordinates.
- The positive interaction was strongest on raw held Global. R3 gained 4.443 pp from mean expression and lost 0.190 pp from motion compared with P3, using unrounded components. Its held Global mean and motion contributions were 22.893 and −0.039 pp. Held Local gains were 4.230 and 1.098 pp. Local third-horizon MSESS with no shared context cells rose from 9.924% to 16.043%. These same nine correlated windows have different histories across protocols. The three horizons differ in both overlap and lead time.
- At update 1,200 before any Global gradient, training Global centered scores were −14.084%, 1.108%, −63.593% and −11.684% in table order. Endpoint comparisons reflect the fixed training schedule. No snapshot selection.

### Percentage interpretation and held forecasts

MSESS is the percentage reduction in squared error against keeping the last observed expression constant. Subtracting it from 100 gives the remaining percentage of persistence error. Centered skill applies the same interpretation after removing per-gene time means. Its denominator is observed temporal variation. A negative score means residual error exceeds baseline. Temporal R² uses raw errors against the retrospective per-gene mean. Pearson Delta measures correlation and has no percentage accuracy interpretation.

| Global held | RMSE CPM | Persistence error remaining | Centered error remaining | Temporal R² × 100 | Mean Pearson Delta | Local held RMSE CPM |
|---|---:|---:|---:|---:|---:|---:|
| P3 | 79.534 | 81.399% | 99.362% | −243.72% | 0.455 | 77.291 |
| R1 | 79.262 | 80.843% | 100.278% | −241.37% | 0.459 | 75.706 |
| R2 | 79.667 | 81.671% | 99.534% | −244.86% | 0.477 | 77.273 |
| R3 | 77.428 | 77.146% | 100.163% | −225.76% | 0.489 | 75.112 |

R3 reduced raw Global and Local held MSE relative to P3 by 5.226% and 5.558%. The reference for those two reductions is P3 itself. On the held Global panel detrended skill was −0.005%, −0.019%, +0.091% and −0.004% respectively. These results do not establish reliable nonlinear forecasts.

### Independent checks

- Verified all ZIPs against the supplied checksums, unique filenames, CRCs, all 42 manifest entries per return, all 23 execution files against issuance and the archived P3 evaluation reference. Candidate.3 SHA-256 `b3c9ba3ca4c6da54b52f8b06fa5aeb04f3ec3e376532220d26c5fbbb29c96ca9`.
- Physical H100s 5, 6 and 7, 26,527 s cohort wall time. Rebuilt the sample schedule and checked starting digests, gradient access, 6,000 Adam start/return pairs, loss and learning rate arithmetic, snapshot chains, 39 diagnostic probes and 45 audits. The reported peak relative gradient differences were 0.1101%, 0.4197% and 0.8042%. Largest frozen state discrepancy was 0.000133. Global and short audit replay differed by less than 7e−14 pp.
- The barrier and ledgers record completion of optimization before held reads. The reconstructed training and forecast sets have 553 and 66 cells with no intersection. Recomputed scores from aggregate errors, mean/motion contributions, trend decomposition and 540 two-grid metric contrasts. R2's held Global centered loss of 0.17173 pp exceeds its 0.000171 pp solver envelope. No independent rerun on private RNA or checkpoints. One seed, one reused development fold.
- [R1](./functional/G09F6R/GeneCoDy_G09F6R_R1_return_v1.zip) · 578,825 bytes · `cd66855d8fed090324a7945a9fc6bdd5d551787518a5b7c372e7b3146c818bd3`
- [R2](./functional/G09F6R/GeneCoDy_G09F6R_R2_return_v1.zip) · 555,999 bytes · `f6668a904406f2493edb436270612e2bcd129788af831216d2f6d550e6fef145`
- [R3](./functional/G09F6R/GeneCoDy_G09F6R_R3_return_v1.zip) · 578,935 bytes · `8fc31fa9afdba0c5e4f1287f5517c89751e0f27bbd19766f09739b23cc9595ff`

## G09F6S latent time scales

2026-12-24 · **Owner decision.** [Candidate.4](https://github.com/Lord-Valeska/GeneCoDy/blob/ec889df0bff057e1f91b10e02e5d0b94f0431f99/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md) adopts **G09F6R R3**. Keep the fixed [0,5,7] early0 Global history, shared node update, eight latent attributes, signed expression correction u X Wv(h − h0), 12,962 parameters and existing losses. The standing R3 multiplier is one. Official v1.0 and main remain unchanged.

The owner revised the selection priorities after R. The historical review and its prespecified outcome remain available above. Relative to P3, R3 reduced held Global and Local MSE by 5.23% and 5.56%. Its Global training fit was weaker (32.532% versus 34.908%). On the nine held targets, 76.318% of persistence energy came from displacement to the regional mean. Shift skill rose from 24.175% to 29.997%, while centered skill fell from 0.638% to −0.163%. R3 is a development candidate. Confirmation on other time regions remains open.

**Two primary scores from S onward.** Report Global held-out and uninterrupted training MSESS separately, together with percentages of baseline error remaining. For [archived R3](./functional/G09F6R/GeneCoDy_G09F6R_R3_return_v1.zip) these are 22.854% and 32.532%, leaving 77.146% and 67.468%. Both must resolve upward to claim a joint gain. Report tradeoffs explicitly. Keep shift, centered, detrended, Local and B1 measures visible. Report the reconstructed history endpoint and actual integrated change after window 7 for the new arms only. Never fill unavailable historical scores.

| Arm | Multiplier on the full latent derivative | Parameters | Physical GPU |
|---|---|---:|---:|
| S1 | 6.25 uniformly | 12,962 | 5 |
| S2 | 1, 1, 4, 4, 4, 4, 16, 16 | 12,962 | 6 |
| S3 | S2 values times 2 raised to tanh(Wα h), zero-initialized bias-free gate | 13,170 | 7 |

GPU 4 stays available to Chromocon. Three parallel fresh fits use one matched seed, 2,000 updates, the same 198/396 step grids and gates. All optimization ends before held reads. Compare each arm with R3 and each pair within S. Report realized speed summaries. No automatic adoption or follow-up execution.

[Execution](./functional/G09F6S/GeneCoDy_G09F6S_Execution_v1.zip) SHA-256 `d4cf6441919800a57413a41b3f5c21ffb5a8d34282a6dd9f0bd4acd0ac72aab4`. Contract SHA-256 `9289693f8eaf956e3bcabf6cea6096dacd672cd00492ddc85f2602fc8b39f77b`.

## G09F6S review

2026-12-25 · [Review and full tables](./functional/G09F6S/G09F6S_Review_CN.md) · [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/a1c33e25c4f3c02005f01d8cca4ff6387d3ddc95). All three arms passed. Verified the package hashes, execution identity, schedules, 6,000 optimizer records, 45 audits, held-read barrier records, both snapshots and grids and 900 comparison entries. The return contains aggregates only. No raw-cell retraining or private checkpoint replay.

| Arm | Global held MSESS | Global train MSESS | Local held MSESS | Held shift | Held centered | Train centered |
|---|---:|---:|---:|---:|---:|---:|
| R3 | 22.854% | 32.532% | 9.469% | 29.997% | −0.163% | 16.632% |
| S1 | 19.912% | 36.178% | 12.553% | 26.099% | −0.025% | 18.956% |
| S2 | 19.137% | 39.699% | 11.065% | 25.196% | −0.388% | 23.631% |
| S3 | 22.208% | 39.538% | 14.557% | 29.144% | −0.143% | 22.114% |

All three are tradeoffs versus R3. Adopt S3 as the provisional time-scale choice. Its Global training gain of 7.006 pp and Local held gain of 5.088 pp accompany a numerically resolved Global held decline of 0.646 pp. Relative to S2, the gate restores 3.071 pp of Global held skill for a 0.162 pp training cost. The multiplier varies modestly within genes across time. Channel-level adjustments may account for part of the benefit. Reused single-seed early0 evidence only. Retain R3 as the stronger held reference. No independent validation or main change.

## G09F6T node capacity

2026-12-25 · [Execution](./functional/G09F6T/GeneCoDy_G09F6T_Execution_v1.zip) SHA-256 `1ddd18b973cb91a373ced8f8a6a1d9eda719eaa71456cbaae26961e34d2805e4`. Candidate.5 SHA-256 `e5fd645679123918fe546065f8b62f2ec0ede965c28649baae898658b579e0f5`. Prepared only. No training launched here.

| Arm | Shared node trunk | Parameters | H100 |
|---|---|---:|---:|
| T1 | 54 → 128 | 20,718 | 5 |
| T2 | 54 → 128 → 128 | 37,230 | 6 |
| T3 | 54 → 256 → 256 | 95,982 | 7 |

GPU 4 reserved for Chromocon. The widths include the corresponding four head input changes. S3 speeds, graph messages, state size, single-start schedule, gates and losses stay fixed. One fresh matched seed per arm. Both Global endpoints at update 2,000 determine the comparison to S3. Check each against R3 separately, especially the 22.854% held benchmark. Also compare all three T pairs on both grids and both snapshots. No global readout or coupling. Do not adopt on training gains alone.

## G09F6T review

2026-12-25 · [Full review](./functional/G09F6T/G09F6T_Review_CN.md) · [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/d4b960e563c7373e8f28c7e95a05a556b46cea62) · [Candidate.6](https://github.com/Lord-Valeska/GeneCoDy/blob/a640481e47ed4c0cbe035a4ed4b07829227480ca/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md) SHA-256 `a9e8c8aaba7d44f31fcde4b3e1b76d5628e7e2b452d07a62d28c76f54616e505`. No change to main. No retry or additional experiment started.

The cohort remains incomplete. T1 and T3 each passed 2,000 updates, both frozen evaluations and all 15 audits. T2 completed 1,487 updates and 11 audits. It stopped during the next forward solve at the aggregate RK4 admissibility check. No held read or score for T2. The returned ledger does not isolate the violation or path. T1 and T3 scored after the optimization barrier. Verified execution identity, all three returns, 5,487 optimizer steps and 750 score comparisons across two grids and snapshots.

| Arm | Global held MSESS | Global train MSESS | Held centered | Train centered | Local held MSESS | B1 disjoint46 |
|---|---:|---:|---:|---:|---:|---:|
| R3 | 22.854% | 32.532% | −0.163% | 16.632% | 9.469% | 21.469% |
| S3 | 22.208% | 39.538% | −0.143% | 22.114% | 14.557% | 21.583% |
| T1 | 21.911% | 39.886% | 0.106% | 22.512% | 14.222% | 22.195% |
| T3 | 25.107% | 58.211% | 1.225% | 41.466% | 11.303% | 15.440% |

Select T3 under the prespecified two Global endpoints. The 54→256→256 trunk and its heads total 95,982 parameters with the rest of the model. Relative to S3, squared error fell 30.88% on training and 3.73% on Global held targets. Held MSESS improved 2.253 pp over R3. Of the 2.899 pp gain over S3, 2.575 pp comes from displacement to the held mean and 0.324 pp from within-region variation. Held detrended skill is still only 0.026%. Local held and B1 reinitialization weakened. Keep S3 as a comparator. T2's missing endpoint prevents separate attribution to depth and width. One seed on reused early0 supports a development choice only. Confirm performance in other prespecified time regions before release.

## G09F6U random trajectories

2026-12-25 · [Execution](./functional/G09F6U/GeneCoDy_G09F6U_Execution_v1.zip) SHA-256 `71162f81fab269a32f082c8dee97d4410ddf7a87cb838efd5be01ba1b4f8fca3`. Prepared for one parallel launch on physical GPUs 5, 6 and 7. GPU 4 stays free for Chromocon. The scientific baseline remains [candidate.6](https://github.com/Lord-Valeska/GeneCoDy/blob/a640481e47ed4c0cbe035a4ed4b07829227480ca/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md).

The three fresh fits share 2,000 updates, two overlapping paths per update and the same sampled histories and spans. Every training window after each history through its endpoint is scored. Integrate across 27–58 with no training observations there. The 4,000 paths cover all 151 attainable target windows, including 615 very long rollouts ending at 189. Fixed Global and the six-window Local panels are evaluation only.

- U1 uses T3 and equal raw and time-centered trajectory terms.
- U2 adds a soft X and Y agreement penalty across shared forecasts, reaching weight 0.10 at update 400.
- U3 keeps U2 and widens the history encoder from 32 to 128. The 256-wide two-layer node field stays fixed in architecture and trains throughout.

Review step 2,000 on both grids after all optimizers stop. Check preservation of Global train and held against T3 and improvements to held Local and B1 disjoint46. Compare restart performance with S3 and inspect five training-range suffixes, centered variation and latent spread. The reused early0 panels support development comparisons only. No automatic adoption.

## G09F6U review

2026-12-26 · [Review](./functional/G09F6U/G09F6U_Review_CN.md) · [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/80ba4dbd873c4b69b6d736f7d91ccbcb2cce28cd) · [Candidate.6 decision record](https://github.com/Lord-Valeska/GeneCoDy/blob/f441157964480aba9c980a9aaa46c3277374c7c2/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md) SHA-256 `52b9f4fbf8883df6e516988845e9dcd0be958517daf2166e228e629368f662bf`.

All three arms passed execution. The ledger replay verified 6,000 Adam updates, 45 paired-grid audits, the joint evaluation barrier, both frozen snapshots and 1,350 comparison entries. This was an aggregate review of returned records. No weights were published. The single-seed early0 panels are reused development data.

| Step 2,000 MSESS (%) | Global train | Global held | Local train | Local held | B1 disjoint46 |
|---|---:|---:|---:|---:|---:|
| T3 | 58.211 | 25.107 | 10.234 | 11.303 | 15.440 |
| U1 | 47.491 | 16.691 | 17.010 | 8.324 | 9.448 |
| U2 | 50.963 | 14.010 | 18.395 | 3.950 | 12.857 |
| U3 | 44.937 | 21.690 | 20.449 | 8.760 | 6.272 |

No U arm met the joint criterion. The Local train improvement came from rows spanning the 125→126 interval, which account for 71.185% of Local persistence SSE. Pooling only rows within segments gave 17.507% for T3 and at most 11.541% for U. Soft overlap consistency improved all five restart scores over U1 but reduced both held scores. The wider encoder improved the last two restart scores to 18.25% and 10.86% and reduced the first two relative to U2. The four extra suffixes have no archived T3 counterpart.

**Decision.** Retain T3 with the fixed Global schedule, final 25% Local and 75% Global weights, and width-32 history encoder. S3 remains the restart comparator. Only decision evidence changed in candidate.6. No new experiment, main change or checkpoint promotion.

## G09F6V frozen trajectory evaluation

2026-12-26 · [Execution](./functional/G09F6V/GeneCoDy_G09F6V_Execution_v1.zip) SHA-256 `f5ee47be46f5835dd6910ead88eec91b7d7789ebc5b8c76c07315b8d588c1046`. Issued for GPU 7 only. Use the five original update-2,000 checkpoints in place. No optimization, checkpoint selection, model changes or public weight transfer. T3 remains the candidate pending review.

The common design uses all 885 legal training histories in random order and up to three random endpoints per feasible band per history. Score all legal windows on 7,064 paths per model. Report equal-history, equal-band overall MSESS and centered skill, plus the 57 matched histories spanning every band. The held panel evaluates those same 57 early histories on the nine shared early0 targets. Only short and medium leads have held support. Report the 56 nonfixed starts separately. These are reused development targets, not independent tests.

Use both numerical grids and all ten paired comparisons. Report exposure to the U schedule and crossing of 125→126. Verify the six original panels on both grids against the archived results. A numerical failure or failed replay prevents a joint verdict. Return a single aggregate archive with all five ledgers and the comparison.

## G09F6V review

2026-12-26 · [Review](./functional/G09F6V/G09F6V_Review_CN.md) · [Return](https://github.com/Lord-Valeska/GeneCoDy/commit/b86223bb7d17b0dc29d3c1d98fcf9bd202a8edf4). All legacy panels replayed. T3 failed X grid refinement at window 150 from [9,11,15]. Common support was 7,063 of 7,064 sampled paths, 56 of 57 full rollouts to 189 and all 57 held histories. Retain the incomplete verdict and no automatic promotion.

| MSESS (%) | Short | Medium | Long | Full | Equal bands | Held 57 |
|---|---:|---:|---:|---:|---:|---:|
| S3 | 2.42 | 8.71 | 9.70 | 19.95 | 10.20 | 12.38 |
| T3 | 4.55 | 8.79 | 3.75 | −107.14 | −22.51 | 11.42 |
| U1 | −1.96 | 15.35 | 30.77 | 40.32 | 21.12 | 11.63 |
| U2 | −1.14 | 16.63 | 31.37 | 41.10 | 21.99 | 10.22 |
| U3 | 0.43 | 19.13 | 32.56 | 32.53 | 21.16 | 13.80 |

U2 beats U3 on 57/57 very long training histories. U3 beats U2 on 54/57 held histories. All held centered scores are below 0.30%. The 57 histories reuse nine targets. S3 leads when every band uses the same early histories. T3 remains the historical fixed-start candidate pending broader evidence.

## G09F6X last observed expression

2026-12-26 · [Execution](./functional/G09F6X/GeneCoDy_G09F6X_Execution_v1.zip) SHA-256 `ba9c8e009c6531c52f4a52c2f1d832b3805f480c786f2c743067c94b8d59f44b`. Prepared for server execution. No change to the candidate contract. Start all three early0 fits from scratch. Set X(t_c) to the last observed expression and initialize eight latent attributes from the three history windows. Integrate continuously from c. X1 keeps the exact U3 initial parameters (encoder 128, trunk 256). X2 increases encoder width to 256. X3 keeps that encoder and increases both node layers to 512. The 2,000 paired updates use the original U schedule and overlap penalty. Physical GPUs 5–7 only, leaving GPU 4 available for Chromocon.

Compare X1 to archived U3, then X2 to X1 and X3 to X2. Use the 7,064 V training paths and 57 histories forecasting nine shared held targets. Break down short paths by lead and by whether the large 125→126 interval occurs in the history or forecast. The full U3 ledger gives 0.426% short MSESS, −11.360% for leads 6–10 and −37.375% for histories spanning that interval. Check all longer fits and the fixed trajectory alongside held displacement and centered skill. Only short and medium leads have held evidence here. Historical U3 references use every valid U3 path, independently of T3 coverage.

### G09F6X startup review and R1

2026-12-26 · [Return](https://github.com/Lord-Valeska/GeneCoDy/commit/49a4996797e13afb546ba2c8ceb0cf6abbb61c4c) verified. All three CPU tests passed. The controller created private.log in the job directory, conflicting with the two-file startup check. All three fits stopped before reading training RNA or running Adam. No held evaluation or scientific decision. [R1](./functional/G09F6X/GeneCoDy_G09F6X_R1_Execution_v1.zip) moves logs to results/private_logs and adds a launcher regression. The same three receipts reproduced the failure on the original launcher and passed handoff on R1 with simulated devices. No changes to the scientific protocol, gates or candidate. Use a fresh directory and preserve the initial return.

### G09F6X_R1 review

2026-12-27 · [Review](./functional/G09F6X/G09F6X_R1_Review_CN.md) · [Return](https://github.com/Lord-Valeska/GeneCoDy/commit/8e8af15072f763795ee459da747e9dd9803ca28d). Three fresh 2,000-update fits passed all audits and all 7,064 paths. The archived U3 reference uses its full valid support. MSESS in percent follows.

| Model | S | M | L | F | To 189 | Held, 57 histories | Held centered |
|---|---:|---:|---:|---:|---:|---:|---:|
| U3 | 0.43 | 19.13 | 32.56 | 32.62 | 41.60 | 13.80 | 0.26 |
| X1 | 13.04 | 22.96 | 32.70 | 45.18 | 51.96 | 6.39 | 1.30 |
| X2 | 12.73 | 23.75 | 34.44 | 45.87 | 53.38 | 7.01 | 0.44 |
| X3 | 13.47 | 25.73 | 38.91 | 52.85 | 59.04 | 8.86 | 0.18 |

Last-observation starts lifted S by 12.61 points. Widening the encoder lost 0.31 on S. Widening the node network added 0.74 on S and 6.98 on F. On the same 57 early histories, X3 beat U3 on every history in each training band and only 10 histories on the nine held targets. Most held loss came from the mean displacement. The 57 starts share nine targets, with no long-range held coverage. Retain Candidate.6. Next proposal is a matched-capacity test of history integration with and without a final observation correction. No new run issued.

## G09F6Y history calibration

2026-12-27 · [Execution](./functional/G09F6Y/GeneCoDy_G09F6Y_Execution_v1.zip) SHA-256 `c35d1d7e801ec5a5c320f0a9324d3985af08849302ebf42618731337893fda68`. Two fresh early0 runs, Y1 on idle physical GPU 6 and Y2 on idle physical GPU 7. Both initialize at the first observed expression with the same three-point encoder and X3 parameter digest (256-wide history encoder, two 512-wide node layers, eight latent attributes, 451,566 parameters). Y1 overwrites expression only at the second and third history windows, preserving latent values and their gradients. Y2 leaves the entire state untouched. Both forecast freely after the third window, with no further observations. The primary comparison measures both corrections jointly.

Reuse the 2,000 paired updates, original legal masks, overlap loss, numerical gates and 7,064 trajectories from X. Evaluate the fixed final snapshot only, with training and scoring using the same history rule. Compare held displacement and centered skill on all 57 histories and 56 nonfixed starts alongside short, 6–10, F and end189. Include archived X3 and U3 references. No long-range held targets on early0. Prepared for server execution. Candidate.6 remains unchanged.

## G09F6Y review

2026-12-27 · [Review](./functional/G09F6Y/G09F6Y_Review_CN.md) · [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/5f17fabf5da9db9aa036398d1f1d20bcbc7953e8) · SHA-256 `e78482850aece85360913b551cce0d2e0a1252141665cda58a0d762b8ca47413`. Both arms completed 2,000 updates and 15 numerical audits. Y1 applied 8,000 training expression corrections and Y2 applied none. Both passed all 7,064 paths. All 62 manifest entries reproduced from the returned records. MSESS and centered skill are in percent.

| Model | S | M | L | F | To 189 | Held, 57 histories | Held, 56 alternate histories | Held centered |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| U3 | 0.43 | 19.13 | 32.56 | 32.62 | 41.60 | 13.80 | 13.65 | 0.26 |
| X3 | 13.47 | 25.73 | 38.91 | 52.85 | 59.04 | 8.86 | 8.76 | 0.18 |
| Y1 | 13.08 | 25.65 | 40.06 | 52.46 | 58.39 | −4.83 | −4.93 | 0.35 |
| Y2 | −1.62 | 16.92 | 26.68 | 35.26 | 40.50 | 11.83 | 11.75 | 0.80 |

The joint objective was missed. Y1 beat Y2 on S, L and F for every one of the 57 shared early histories, yet lost to both Y2 and X3 on the nine held targets for all 57. Relative to X3, mean displacement cost 13.71 points while within-interval changes recovered 0.03 points. The two corrections were tested jointly. A single seed and nine shared targets provide no long-range held evidence on early0.

Retain Candidate.6 unchanged. Keep X3 as the fit reference and U3 as the held reference. Proposed next step pending approval is to compare the two complete models from scratch on middle0 and middle1 with matched starts and lead-specific held evaluation. No new run issued.

## G09F6Z history supervision

2026-12-27 · [Execution](./functional/G09F6Z/GeneCoDy_G09F6Z_Execution_v1.zip) SHA-256 `4255c534a60caeee150c32886780b48976159a345a99b1735f4d13dd9ee1e567`. Three matched fresh early0 fits on idle physical H100s 5, 6 and 7, leaving GPU 4 for Chromocon. Z1, Z2 and Z3 add the same history term with respective weights 0.1, 0.5 and 1.0 to the Y1 objective. All three start at t0, score each expression arrival before overwriting it at t1 and t2, retain the evolving latent attributes and forecast freely after t2. For each path divide the sum of both pre-correction expression SSEs by the sum of the two observed squared displacements plus 1e−12 in FP64. Average those path ratios over the pair. Keep the Y1 model, seed, 2,000 updates, masks, sampler and evaluation identical.

Each completed fit must account for 4,000 supervised arrivals at each boundary. Report frozen history consistency separately from post-t2 skill. Evaluate the final checkpoint on both grids across 7,064 paths and compare all and nonfixed held histories with Y1 and X3 alongside short and long fits. Reference summaries enter only at pack time. Candidate.6 and main unchanged.

## G09F6Z review and R1 numerical repair

2026-12-27 · [Review](./functional/G09F6Z/G09F6Z_Review_CN.md) · [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/28e41dfd75be8926f2176746922765771ca3be95). Z1, Z2 and Z3 completed 335, 242 and 244 updates. All failed on a negative expression component in the input to k4 before the first observation replacement of the failing path. The failed updates were 336, 243 and 245. No frozen scoring or scientific conclusion. The original return and checkpoints are retained.

[R1 execution](./functional/G09F6Z/GeneCoDy_G09F6Z_R1_Execution_v1.zip) SHA-256 `e9f5463ea2b2ac2ccaa6e0650ef408bbb13b2937a84a566f6296677ec93f107a`. Use the original seed, schedule, weights, GPUs 5–7 and all existing gates. Reject finite out-of-domain trial stages before evaluating the next derivative and subdivide only the affected nominal RK4 step. Keep the refined grid nested. Preserve all valid gradients without clipping states. Record rejected trial magnitudes. No new run started. Candidate.6 and main unchanged.

## G09F6Z_R1 review

2026-12-28 · [Review](./functional/G09F6Z/G09F6Z_R1_Review_CN.md) · [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/0d240b182ce359047f0620471257ed39ef72805d) · SHA-256 `2b1e78a7ccc9c55d157b717b35bd153448b62a0be00da8d68705b71ecf573481`. Only Z1 completed 2,000 updates, 15 audits and all 7,064 paths. Both Z2 and Z3 stopped at the step-750 state refinement check with maximum relative differences of 0.002023 and 0.001345 against 0.001. No frozen results for either arm. Z1 scores below were reconstructed from the per-history records since the cohort comparison is empty.

| Model | S | M | L | F | To 189 | Held, 57 histories | Held centered |
|---|---:|---:|---:|---:|---:|---:|---:|
| X3 | 13.47 | 25.73 | 38.91 | 52.85 | 59.04 | 8.86 | 0.18 |
| Y1 | 13.08 | 25.65 | 40.06 | 52.46 | 58.39 | −4.83 | 0.35 |
| Z1 | 13.45 | 24.79 | 35.65 | 45.14 | 49.27 | 11.51 | 0.62 |

With weight 0.1, Z1 outperformed Y1 on all 57 held histories, yet lost to Y1 and X3 on all 57 Full paths after averaging endpoints within history. The held gain mainly reflects improved mean displacement. The Full loss mainly reflects poorer temporal variation. Z1 beat X3 on 32/57 held histories. Archived references used fixed grids. The same nine held targets are reused and early0 provides no long-range held evidence.

Retain X3 as the fit reference and Z1 as a research candidate. Candidate.6 remains unchanged. Proposed next comparison pending approval is a fresh matched middle1 fit of Y1, Z1 and X3 with the same solver policy, emphasizing the 194 histories with nine L targets and the 56 with nine F targets. No further training started.

## G09F6Z_R2 continuation

2026-12-28 · [Execution](./functional/G09F6Z/GeneCoDy_G09F6Z_R2_Execution_v1.zip) SHA-256 `4066008f9db6a8709dafaf1a339737036f8b52321a914d05600ff4e738c27877`. [R1 source](./functional/G09F6Z/GeneCoDy_G09F6Z_R1_return_v1.zip) SHA-256 `2b1e78a7ccc9c55d157b717b35bd153448b62a0be00da8d68705b71ecf573481`. The owner approved restoring Z2 and Z3 from their respective step-750 model and Adam snapshots on idle GPUs 6 and 7. Z1 remains the frozen R1 reference with no new training or evaluation. Preserve the failed R1 audit and require the identical step-750 pair to pass all existing gates before update 751. Run exactly 1,250 new updates per arm through step 2,000 with the same weights, optimizer schedule, observation policy and random path pairs.

R2 adds a local RK4 step-doubling test for expression and latent state separately at 5e−6 relative error. All prior domain, state, loss and gradient thresholds stay unchanged. Evaluate only the final snapshot after both fits exit. Use matched histories and flag the difference in integration policy versus Z1. Do not promote partial runs. Candidate.6 and main remain unchanged.

## G09F6Z_R2 review

2026-12-28 · [Review in Chinese](./functional/G09F6Z/G09F6Z_R2_Review_CN.md) · [Archive](./functional/G09F6Z/GeneCoDy_G09F6Z_R2_return_v1.zip) SHA-256 `a6fb297f5c72d47a632c4f754fb1fe5b61a8754a4010de6df2cea8f8ec0085b1`. Regenerated the training and evaluation plans, rebuilt all 70 archive members byte for byte from the ledgers, and independently recomputed matched scores. Z2 and Z3 each resumed the recorded step-750 model and Adam state, passed the original audit pair under local error control and completed 1,250 further updates with all 15 audits and 7,064 evaluation paths per arm passing. Private snapshots stayed on the server. Z1 was read from the R1 archive only.

| Arm | History weight | Pre-correction t1 / t2 | S | L | F | Held | Held centered |
|---|---:|---:|---:|---:|---:|---:|---:|
| Z1 | 0.1 | 74.32 / 54.85 | 13.45 | 35.65 | 45.14 | 11.51 | 0.62 |
| Z2 | 0.5 | 91.08 / 86.64 | 9.34 | 32.21 | 42.86 | 8.62 | 0.89 |
| Z3 | 1.0 | 94.45 / 92.30 | 8.88 | 28.74 | 44.22 | 7.44 | −0.43 |

All scores in percent. The encoder sees the three observations, so history agreement is a reconstruction measure. Higher weights improved it while reducing future skill. Z1 won 40/57 and 47/57 held histories against Z2 and Z3. Relative to X3 it gained 2.66 points on held targets and lost 7.71 on F training trajectories. Most held skill came from displacement to the interval mean. The early0 held leads span only 17–43. All starts share nine targets. Training integration policies differ across archives.

Close the weight sweep. Keep Z1 as the supervised option and X3 as the fit reference. Proposed G09F7A pending approval would train X3, Y1 and Z1 from scratch on middle1 under identical R2 integration control, comparing 194 histories with all nine held targets in L and 56 with all nine in F. No new run, contract change or main update.

## G09F7A · matched initialization on middle1

2026-12-29 · [Execution](./functional/G09F7A/GeneCoDy_G09F7A_Execution_v1.zip) SHA-256 `f93adab788f57c66bc657c9350f81b5871b13548ecb655e873176608db37ab61`. The owner approved one fresh matched seed for A1 (X3, start at t2, GPU 5), A2 (Y1, start at t0 with expression corrections at t1 and t2, GPU 6) and A3 (Z1, same as A2 with a 0.1 pre-correction expression loss, GPU 7). Reserve GPU 4 for Chromocon. Use the same R2 local error control from step zero, 2,000 updates, 4,000 matched training paths and 8,245 random training evaluation paths per arm. Read held expression only after training stops. Only the final checkpoint is evaluated.

Among 848 eligible histories compare all nine targets for 194 L and 56 F histories separately. Recommend A2 or A3 only if it beats both peers on each of those two held MSESS panels under the paired numerical criterion and loses at most 1 percentage point on training S versus A1 on both grids. Otherwise retain A1 as the fit reference. No automatic promotion. The gap is internal, the held targets repeat across histories and this is a single-seed development comparison. Candidate.6 and main are unchanged.

## G09F7A review and initialization decision

2026-12-29 · [Review](./functional/G09F7A/G09F7A_Review_CN.md) · [Candidate.7](https://github.com/Lord-Valeska/GeneCoDy/blob/7e57d698529c477f548110e86a7e385cbb067860/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md) · [Return commit](https://github.com/Lord-Valeska/GeneCoDy/commit/dc6e40b756af44e11b72e4c747e7a59a0355994c). ZIP SHA-256 `1e992d3e46dc8ab731dcdd3cd76855e3ba75f69e4412bf6ad381e9c6c7bddd74`. All 76 archive members replayed byte for byte. Independently regenerated the training and evaluation plans and recomputed paired scores from path sums. Each fresh arm completed 2,000 updates, 15 numerical audits and 8,245 training evaluation paths. All models used identical training draws, capacity and R2 integration control. The 556 training cells and 65 held forecast cells were disjoint.

| Skill in percent | A1 (X3) | A2 (Y1) | A3 (Z1) |
|---|---:|---:|---:|
| Held L, all nine targets, 194 histories | 57.51 | 54.84 | 45.00 |
| Held F, all nine targets, 56 histories | 59.13 | 58.06 | 46.73 |
| Held, all 848 histories | 37.56 | 37.13 | 31.39 |
| Centered held L / F | 4.17 / 3.93 | 4.10 / 4.81 | 1.63 / 1.27 |
| Training S | 13.55 | 14.21 | 14.22 |

Select A1 under the approved rule. Initialize expression at the final observation and latent attributes with the full three-point encoder. Integrate freely from t2 with no history loss. A1 beat A2 on 193/194 L and 40/56 F histories and A3 on all 250. Both alternatives passed the short guard. Neither led on both held panels. The main advantage came from cumulative displacement. A2 had higher centered F skill on every F history. For the 86 histories ending at 126–130, A3 beat A1 on 83, with 85 histories spanning the large clock interval. Keep these limitations with the selection. This is a single-seed internal-gap development comparison with shared targets, no direct test of the previous T3 configuration. Initialization selection is closed. Official contracts, production weights and main remain unchanged.

## G09F7B · expression-stratified attribution of frozen A1 skill

2026-12-29 · [Execution](./functional/G09F7B/GeneCoDy_G09F7B_Execution_v1.zip) SHA-256 `35a0d8936b9a842e629696dd396f72269bdff0055bd1ceb22c3412f34592ea23`. The G09F7A archive retains four aggregate error sums per history and grid. Its 56 middle1 F histories individually scored 55.90% to 62.26% with mean 59.13418%. The archive cannot identify gene contributions. This evaluation reuses the private step-2,000 A1 checkpoint with zero training updates. Require exact history support and both grid checks before computing additive percentage points, numbers of improved genes, expression deciles, high-expression exclusion scores and gross positive concentration. No gene-level observations or weights may be published. Candidate.7 and main remain unchanged.

### G09F7B review · 2026-12-29

[Review](./functional/G09F7B/G09F7B_Review_CN.md) accepted. Both G09F7A grids reproduce the frozen result. Of 2,000 genes, 1,064 improved in pooled SSE, 957 won a strict majority of starts. The 100 highest training CPM genes contributed 57.1370 points of 59.1342. Excluding the top 200 gives −1.58% on the remaining genes. Displacement accounts for 58.9161 points and within-target changes 0.2181. This limits claims about gene coverage and temporal detail. Keep candidate.7.

## G09F7C · fixed-design middle0 validation

2026-12-29 · [Closeout matrix](./functional/G09F7C/Functional_v2_Closeout_CN.md) · [Execution](./functional/G09F7C/GeneCoDy_G09F7C_Execution_v1.zip) SHA-256 `19bf8c7b9649c83f061d346e791ce1664d94c9ccb1209d5f6d9bb5ec3287339c`. One fresh A1 fit on physical GPU 7, 2,000 updates, same solver and audits. Freeze before scoring. Report all 218 histories, 128 M/all9 and 19 L/all9, including expression attribution and complement scores. No all-nine F panel exists on middle0. Preserve unfavorable results and complete the development ledger after review. No new search or main changes.

### 2026-12-30 · G09F7C accepted and functional model selection closed

[Review](./functional/G09F7C/G09F7C_Review_CN.md) · [Final development matrix](./functional/G09F7C/Functional_v2_Closeout_CN.md) · [Both grids](./functional/G09F7C/Functional_v2_Metrics.csv). Verified returned files, 2,000 updates, 15 paired audits, all 6,387 train evaluations and 218 nine-target forecasts with no training cell overlap. Public per-history totals reproduce both grids. Private arrays and snapshots remain on the server.

| Split | Train S / M / L / F (%) | Held by target S / M / L / F (%) | All held (%) | Centered all held (%) |
|---|---|---|---:|---:|
| early0 X3, historical solver | 13.47 / 25.73 / 38.91 / 52.85 | 5.14 / 8.69 / — / — | 8.86 | 0.18 |
| middle0 A1 | 14.21 / 20.76 / 28.22 / 49.46 | 8.90 / 14.30 / −1.32 / — | 11.59 | −3.60 |
| middle1 A1 | 13.55 / 22.74 / 31.40 / 47.30 | 7.13 / 26.17 / 56.24 / 60.09 | 37.56 | 3.48 |

Train bands use endpoint distance and the legal path. Held slices use target distance. Full nine-target M/L on middle0 gave 17.57% / −3.82%. Its top 20 training-expression genes contributed +11.39 points overall, ranks 21–100 contributed −5.13. Across 2,000 genes, 1,417 improved in pooled SSE. Excluding the top 200 gave 11.88% overall and 4.07% on L/all9. High expression can drive losses too. Only middle1 has F/all9, with 59.13% and strong concentration. Evidence supports some displacement prediction, limited temporal detail and interval-dependent long-range performance.

Freeze candidate.7 as the functional comparator. Retain fold-specific checkpoint identities and negative results. No promotion, production weight selection, new search, structural or coupled training. Official v1.0 and main remain unchanged.

## Functional Dynamics v2.0 release · 2026-12-30

[Main commit](https://github.com/Lord-Valeska/GeneCoDy/commit/a364e1622864510d1600ba5cfe89d18f2dbeaf90) publishes the standalone X3 model, its training and frozen evaluation APIs, the contract, dependency pins and tests. Use the official v2 package for the functional baseline. Retain native v1 for structural and coupled v1 workflows. No private weights or observations were published. No new fit, alternative initialization comparison or structural run was launched.

The seven CPU tests passed, including the three official FCELL schedules. The synthetic regression matched G09F7C on three optimizer updates and the gap rollout. The release check used Git LFS pointers and no external RNA file. Full real-data scoring remains documented in the archived research returns. The standalone candidate document and checksum were removed from the live transfer tree. Historical links are pinned to their original revisions. Keep all execution and result archives immutable.

## Transfer procedure

- Use `transfer/research-state` for handoffs. Keep the scientific working tree on `main`. Keep packages under `transfer/<functional|structural|coupled>/<task ID>/` with original filenames, revision suffixes and adjacent `.sha256` files. Preserve earlier attempts.
- Update this file in place when issuing a package, receiving a result, recording a block or completing review. Include the package and status change in the same commit when possible. A received return awaits review until the evidence is checked.
- The legacy `transfer/g09f4a-v1` branch was retired after all six files were verified byte-for-byte in [G09F4A](./structural/G09F4A/). Future uploaders should write directly to the task directory on `transfer/research-state`. The archived R1 uploader retains its historical destination and must not be reused unchanged.
- Keep raw observations, cell identifiers, weights and private server artifacts out of public handoffs. Check hashes after uploading. The transfer branch does not change official contracts or authorize training.
