# GeneCoDy

GeneCoDy studies coupled gene-expression and chromatin-contact dynamics in the CD34 M3 cohort. The functional network carries gene state. The structural network carries contact state. Coupling terms connect the two networks; each network also has its own within-network derivative.

The published structural contact operator is A3 tanh saturation with fixed b=4. Structural and coupled v1 integration for M3 uses classical RK4_MAX020: each observed interval is split into `ceil(Δs / 0.02)` steps. Fixed 16-step and 32-step RK4 rollouts are diagnostic references, not alternate training solvers.

Training and evaluation data follow the M3 FCELL protocol. The installed fold manifests are `data/training/official_v1/m3_fcell_early0.json`, `m3_fcell_middle0.json`, and `m3_fcell_middle1.json`.

## Functional Dynamics v2.0

Use [X3 / A1](models/functional/official_v2/) for standalone functional dynamics. It encodes three observations, starts at the last observed expression and jointly evolves expression and eight latent attributes per gene. Its guarded RK4 solver uses the rank clock. The [v2 contract](docs/GeneCoDy_Official_Functional_Dynamics_Contract_v2.0.md) defines this interface. The existing coupled implementation still imports functional v1. No trained v2 weights are installed.

## Official contracts

The binding contracts are in `docs/`:

- `GeneCoDy_Official_Functional_Network_Contract_v1.0.md`
- `GeneCoDy_Official_Functional_Dynamics_Contract_v1.0.md` (native field and coupled v1)
- `GeneCoDy_Official_Functional_Dynamics_Contract_v2.0.md` (standalone X3)
- `GeneCoDy_Official_Structural_Network_Contract_v1.0.md`
- `GeneCoDy_Official_Structural_Dynamics_Contract_v1.0.md`
- `GeneCoDy_Official_Coupled_Dynamics_Contract_v1.0.md`
- `GeneCoDy_Official_Population_Observation_Contract_v1.0.md`
- `GeneCoDy_Official_Pseudotime_Contract_v1.0.md`
- `GeneCoDy_Official_Node_State_and_Metadata_Contract_v1.0.md`
- `GeneCoDy_Official_Edge_State_and_Attributes_Contract_v1.0.md`
- `GeneCoDy_Official_Training_Data_Contract_v1.0.md`

## Repository layout

- `data/` holds the installed observations, graphs, references, and FCELL manifests.
- `models/functional/official_v2/` contains X3, the training and scoring APIs, dependency hashes and tests.
- `models/functional/official_v1/`, `models/structural/official_v1/`, and `models/coupled/official_v1/` are the published model code.
- `models/checkpoints/` is the long-term store for retained training weights. Each retained training version has its own subdirectory, with that version's configuration, schedule, and manifest.

## Checkpoints

`models/checkpoints/G09E4D/` contains the F, S-A3, and C-A3 weights from the completed 300-update early0 retraining, including their Adam states. They are fixed-parameter development diagnostics. They are not the default initialization of the official model, and they are not an independent biological validation. See `models/checkpoints/G09E4D/manifest.json`.
