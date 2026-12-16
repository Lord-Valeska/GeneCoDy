# GeneCoDy research state

Updated 2026-12-16 · [Published baseline](https://github.com/Lord-Valeska/GeneCoDy/commit/f62e2c87eeee6e051d21537c336b4f1a77d76d8c) · [Transfer directory](./)

**G09F4A R1 is running** according to the project owner. [R1 execution package](./G09F4A/GeneCoDy_G09F4A_R1_Execution_v1.zip) · [SHA-256](./G09F4A/GeneCoDy_G09F4A_R1_Execution_v1.zip.sha256). The return and scientific review are pending. The earlier G09F4A run stopped before the first optimizer update. No G09F objective has been adopted.

**Current question.** Does supervising changes in 33 contact groups improve structural forecasts over the original observation loss? A lower average Hi-C KL can come from a better fit to the initial state, even when the predicted changes are wrong. The experiment therefore evaluates forecast displacement and absolute fit separately.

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
| G09F4A R1 | [Execution](./G09F4A/GeneCoDy_G09F4A_R1_Execution_v1.zip). Promote inputs to FP64 before grouped score arithmetic in both implementations and compare independent reductions. | Same thresholds, official KL, FP32 model, solver, data, schedule and objectives. Full-scale preflight and both arms remain to be verified from the return. |

## What to verify when R1 returns

1. **Execution.** Match the package, baseline, fresh initialization and schedule. Check the original preflight tolerances, both 300-update ledgers, solver audits and both arm receipts before interpreting validation. A blocked run has no scientific verdict.
2. **Training objective.** Native structural M3 uses three conditioning observations and three forecasts. C0 averages the six full-domain KL terms. D33 adds λ times the mean squared residual of the five grouped displacements from s0. Each displacement compares predicted and observed changes. Cross-gap terms are zeroed with denominator fixed at five. All six KL terms and continuous integration remain active. The s1 and s2 terms supervise reconstruction. Only s3–s5 are forecasts.
3. **Calibration.** Check 1,331 active and 169 masked contrasts. The first run measured P_eff = 0.15096105164144294 and λ = 1/(8 P_eff) = 0.8280281479284824. Compare the fresh calibration without manually replacing it.
4. **Decision.** At step 300 compare same-segment forecasts relative to s2 across nine correlated validation occurrences. Zero predicted change gives normalized displacement error E_D = 1. D33 must reach E_D ≤ 0.95 and improve on C0 by ≥ 0.05, with improvement ≥ 10 times the larger numerical uncertainty. Check positive alignment, horizon limits, full and class-specific KL safeguards, cross-gap development checks and anchor sensitivity against the packaged specification. Report execution status separately from SCIENTIFIC_PASS, SCIENTIFIC_NEGATIVE, INCONCLUSIVE or NO_GO_FOR_OBJECTIVE. No automatic F4B or publication.

## Transfer procedure

- Use `transfer/research-state` for handoffs. Keep the scientific working tree on `main`. Keep packages under `transfer/<task ID>/` with original filenames, revision suffixes and adjacent `.sha256` files. Preserve earlier attempts.
- Update this file in place when issuing a package, receiving a result, recording a block or completing review. Include the package and status change in the same commit when possible. A received return awaits review until the evidence is checked.
- **One transitional exception.** The active R1 uploader targets `transfer/g09f4a-v1` at the repository root. Preserve that branch and the exact execution ZIP. On receipt, verify `GeneCoDy_G09F4A_R1_return_v1.zip` and its checksum there, then copy both unchanged into [G09F4A](./G09F4A/) and update this page. Future uploaders should target the task directory on the shared transfer branch directly.
- Keep raw observations, cell identifiers, weights and private server artifacts out of public handoffs. Check hashes after uploading. The transfer branch does not change official contracts or authorize training.
