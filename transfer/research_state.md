# GeneCoDy research state

Updated 2026-12-16 · [Published baseline](https://github.com/Lord-Valeska/GeneCoDy/commit/f62e2c87eeee6e051d21537c336b4f1a77d76d8c) · [Transfer directory](./)

<!-- G09F4B awaiting return -->
**G09F4B issued · awaiting server return.** [Execution](./G09F4B/GeneCoDy_G09F4B_Execution_v1.zip) · [SHA-256](./G09F4B/GeneCoDy_G09F4B_Execution_v1.zip.sha256). Read-only replay of the eight retained R1 checkpoints. No retraining or change to main.

**G09F4A R1 reviewed · G09F4A_MATCHED_TRAINING_PASS · SCIENTIFIC_NEGATIVE.** [Execution](./G09F4A/GeneCoDy_G09F4A_R1_Execution_v1.zip) · [Return](./G09F4A/GeneCoDy_G09F4A_R1_return_v1.zip) · [Return SHA-256](./G09F4A/GeneCoDy_G09F4A_R1_return_v1.zip.sha256). Keep the original KL as the control. D33 is not adopted.

**Finding.** D33 reduced forecast displacement error relative to C0, but both models lost to predicting zero change. The two arms predicted nearly the same direction. The next question is why the structural model places so little probability on short-range region–region contacts and whether its forecasts respond to the conditioning observations.

## Published starting point

The last publication on main, `f62e2c87eeee6e051d21537c336b4f1a77d76d8c`, consolidated documentation and [G09E4D step-300 checkpoints](https://github.com/Lord-Valeska/GeneCoDy/tree/f62e2c87eeee6e051d21537c336b4f1a77d76d8c/models/checkpoints/G09E4D). Model code and ten contracts remain at [36f2c26](https://github.com/Lord-Valeska/GeneCoDy/commit/36f2c26943cd388f67a34ab0ad6f48209018b004). Structural dynamics use A3 tanh saturation with b = 4 and RK4_MAX020. REF16 and REF32 are numerical references. The F, S-A3 and C-A3 checkpoints support fixed-parameter diagnostics. G09F4A starts from fresh parameters.

## Progress since publication

| Task | Evidence | Interpretation |
| --- | --- | --- |
| [G09F1](./G09F1/GeneCoDy_G09F1_return_v1.zip) | Reanalysis of early0 at step 300. Disabling structure-to-function coupling H raised RNA forecast KL by 2.55%. Disabling function-to-structure coupling K raised Hi-C forecast KL by about 0.0000152 nats. | The two directions have different effect sizes. These are interventions on one fitted model, with one seed and three overlapping validation trajectories. They do not identify biological causality. |
| [G09F2A](./G09F2A/GeneCoDy_G09F2A_return_v1.zip) | DIAGNOSTIC_PASS. Fixed weights, 14 M3 development rows, 266 runs. Of 42 forecasts, H-off raised RNA KL in 37 and K-off raised structural KL in 15. | The structural contribution changed sign across forecasts. Comparisons to separately trained models also include training-path differences. |
| [G09F2B](./G09F2B/GeneCoDy_G09F2B_return_v1.zip) | DIAGNOSTIC_PASS. Reproduced 140 records. In the coupled model, the structural baseline-fit term was positive in 39/42 forecasts while the target-change term was negative in 33/42. | Static fit explained much of the apparent gain. F2A and F2B used zero optimizer updates and no validation observation reads. |
| [G09F3A](./G09F3A/GeneCoDy_G09F3A_return_v1.zip) | Research review of measurement noise and objectives. Shared cells cancel in linear differences of equally weighted windows. | Check how much variation survives changes in cell membership before choosing a displacement loss. Keep cross-gap evidence separate. |
| G09F3B | [First run](./G09F3B/GeneCoDy_G09F3B_return_v1.zip) blocked on group reconstruction. [R1](./G09F3B/GeneCoDy_G09F3B_R1_return_v1.zip) RELIABILITY_PASS. Four maps, 60 windows, 490 cells, 181 within-segment and 18 cross-gap pairs. All 84 anchor comparisons reproduced. | At rank separation 60, estimated reliability for class × distance was 0.697 under a linear fit and 0.281 under a quadratic fit. Full-pair values were 0.031 and 0.014. These dependent, model-sensitive estimates support testing aggregation. Predictability remains open. |
| [G09F3C](./G09F3C/GeneCoDy_G09F3C_return_v1.zip) | Proposed adding squared displacement in 33 class × distance groups to the original KL. The proposal used s2 as its anchor. | The approved F4A training design moved the anchor to s0 and included s1 and s2. The primary forecast evaluation still uses s2. |
| G09F4A | [Original execution](./G09F4A/GeneCoDy_G09F4A_Execution_v1.zip) · [Blocked return](./G09F4A/GeneCoDy_G09F4A_return_v1.zip). C0 failed the G_score gradient check. Relative error 4.6341 × 10⁻⁴ exceeded 10⁻⁴ and absolute error 3.2020 × 10⁻¹⁰ exceeded 10⁻¹². | Zero updates. D33 did not start. No scientific verdict. |
| G09F4A R1 | [Matched training return](./G09F4A/GeneCoDy_G09F4A_R1_return_v1.zip). FP64 arithmetic before grouped scoring resolved preflight at the original tolerances. Both arms completed 300 updates and 104 evaluation records each. | Execution passed. The step-300 displacement and direction criteria failed. No change to the published model or contracts. |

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

**Archive-only result.** On the nine correlated step-300 validation forecasts, D33 reduced 33-group KL by 0.006541 nats relative to holding the prediction at s2. Evaluating the same prediction change on the old s2 target gives 0.006511 nats. The target-change contribution is 0.000030 nats. Full KL improved by 0.001727 nats, leaving a within-group residual of about −0.004814 nats including rounding. This decomposition uses the returned R1 aggregates. The full pair-level decomposition, diagonal split and controlled interventions require server evidence.

**Review boundary.** Keep both earlier server runs and all weights. Verify source and parameter hashes, native parity, numerical controls and coverage before interpretation. No λ sweep, new objective, model promotion or next stage is authorized.

## Transfer procedure

- Use `transfer/research-state` for handoffs. Keep the scientific working tree on `main`. Keep packages under `transfer/<task ID>/` with original filenames, revision suffixes and adjacent `.sha256` files. Preserve earlier attempts.
- Update this file in place when issuing a package, receiving a result, recording a block or completing review. Include the package and status change in the same commit when possible. A received return awaits review until the evidence is checked.
- The legacy `transfer/g09f4a-v1` branch was retired after all six files were verified byte-for-byte in [G09F4A](./G09F4A/). Future uploaders should write directly to the task directory on `transfer/research-state`. The archived R1 uploader retains its historical destination and must not be reused unchanged.
- Keep raw observations, cell identifiers, weights and private server artifacts out of public handoffs. Check hashes after uploading. The transfer branch does not change official contracts or authorize training.
