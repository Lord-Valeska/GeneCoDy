# GeneCoDy Official Structural Within-Network Dynamics Contract v1.0

Scope: normative definition of the structural state, contact observation operator, within-network vector field, M3 initializer and structural objective. For all dynamical training, the sole sampling and partition specification is `docs/GeneCoDy_Official_Training_Data_Contract_v1.0.md`. The coupled contract defines the cross-network terms. Training weights, initialization of parameters, optimizer, and training schedule are governed by the approved training configuration, not by this contract.

## 1. Domain and observations
Use the unchanged G05/G07 official C1 structural observation and node contracts. N=9,756 nodes (2,000 selected genes followed by 7,756 noncoding regions); 9,732 unordered genomic backbone edges. The domain is all 47,594,646 upper-triangle pairs, including diagonal, with pair_id=j(j+1)/2+i for i<=j. Observed contact CPM C sums to M=10^6 over this domain; p=C/M is a probability mass distribution of captured records, not a physical binding probability. Equal-cell population weighting; no balancing, O/E, pruning, rebinning, floor or renormalization on a selected subset. A missing sparse pair is observed zero, not biological absence. The sparse API uses unique upper-triangle (i,j,p) with positive float64 p summing to one. Static metadata m_i: gene/region one-hot (2), chromosome one-hot (24), canonical relative midpoint and log-length (2); total 28. Chromosomes 1..24. Cis genomic distance is the absolute canonical midpoint difference in bp; trans distance is undefined in data and its score feature is zero. Backbone is static, not an observed contact or a self-loop.

## 2. State and symmetric contact operator
Z(s) is the integrated, unconstrained real N x 128 state, each z_i=[a_i,b_i], a_i,b_i in R^64. No independent edge ODE or projection from a larger latent state. Set h_i=[z_i,m_i]. For all i<=j,

```
S_ij = (a_i^T b_j + b_i^T a_j)/(2 sqrt(64))
       + w_c 1_cis + w_d log(1 + d_ij/1000) 1_cis + w_b 1_backbone
q_ij = exp(S_ij - logsumexp_{u<=v} S_uv)
C_hat_ij = M q_ij
```

Extend symmetrically for message passing. All 3 geometry coefficients are trainable. q is mathematically strictly positive and upper-domain mass is one; floating-point underflow is a numerical limitation, not permission for clipping. Diagonal counts once in normalization and supervision, is excluded from off-diagonal contact messages, and is an initializer feature. Exact blockwise logsumexp, no pair sampling. Observation operator D(Z) has no RNA or explicit time input.

## 3. Within-network vector field

```
G_i(Z) = G_I,i + G_C,i + G_B,i
G_I,i = -softplus(damping_raw) * z_i + intrinsic(h_i)
alpha_i = (N/2) sum_{j != i} q_ij
pi_ij = q_ij / sum_{k != i} q_ik (j != i); pi_ii = 0
G_C,i = recv_c(h_i) * 4 tanh(alpha_i/4) * sum_{j != i} pi_ij val_c(h_j)
G_B,i = recv_b(h_i) * sum_{j in backbone_neighbors(i)} val_b(h_j)/max(1,degree_i)
```

* is elementwise multiplication. intrinsic: Linear(156,64), tanh, Linear(64,128), tanh. Each recv/val map: Linear(156,128), tanh. Contact messages may be directional although q is symmetric. G09E4 fixes A3 tanh saturation with b=4, not a learned parameter. The off-diagonal conditional allocation is evaluated by row softmax of the same scores with diagonal masked to negative infinity, independently of potentially underflowed alpha. The full upper-domain observation normalizer and decoder are unchanged. The amplitude bound 4 and max alpha f'(alpha) approximately 1.791 are not a full-Jacobian or global stability proof. Original and A2 rational operators are historical research controls only. No learned identity table. No external RNA, explicit s forcing or cross-network term. dZ/ds=G(Z), s is normalized rank pseudotime, not physical time. By the chain rule dC_hat/ds=J_D G; its upper-domain sum is zero. Latent factorization is nonidentifiable; no claim that individual latent axes or within-term decompositions are uniquely determined by contacts. Gauge/coupling resolution remains a G09D responsibility.

## 4. M3 initial-state inference
Three ordered conditioning contacts and their times only. Shared sparse initializer E first constructs off-diagonal matrices P_ij=N p_ij/2 and Q_ij=log(1+P_count p_ij)/N where P_count=N(N+1)/2; zero diagonal in both. Diagonal feature d_i=log(1+M p_ii). Let B(v) be the backbone neighbor mean. Shared value v=tanh(Linear(28,64)(m)). First feature u=tanh(Linear(221,64)([m,Pv,Qv,B(v),d])). Second encoder output e=Linear(128,128)(tanh(Linear(285,128)([m,u,Pu,Qu,B(u),d]))). These input widths are 28+3*64+1 and 28+4*64+1. No contact imputation. Let e_j=E(p_j). Initial state is

```
Z0 = e0 + Linear(128,128)(tanh(Linear(388,128)(
      [e0,e1-e0,e2-e0,(s1-s0)/0.1,(s2-s0)/0.1,1,1])))
```

Both time features and two availability masks are broadcast per node. M3 always has both masks=1. No backward alignment, inner optimization, teacher forcing, latent resets or future contacts. The encoder is trainable end-to-end. Inference never runs an ODE before Z0 is produced. Integrate one forward path from s0 through s1..s5, using the same G. All six states are observation predictions, three latter states are forecasts. Use the canonical rank clock and actual observation intervals. For a cross-gap path integrate the same G continuously across the gap, without resets or fabricated targets. No aggregation across gap. The training data contract governs eligible trajectories; the approved numerical protocol governs solver and substeps. Use the G09E4 approved numerical protocol in Section 7; historical 1/2/4 probes are not the current training gate.

## 5. Structural observation objective
For a trajectory with six observation targets p^target_j,

```
L_S = (1/6) sum_{j=0}^5 KL(p^target_j || q(Z(s_j)))
KL(p||q) = sum_{i<=j,p_ij>0} p_ij (log p_ij - S_ij + logsumexp S)
```

Exact full-domain denominator. Equal half weight to three conditioning times and three forecast times. No auxiliary loss, reliability weighting, displacement penalty, or extra decoder target. All encoder, field and geometry weights jointly learn through the same forward path. The first observation supervises Z0; later conditioning and forecast observations supervise the dynamics. The three conditioning observations also supply the first three supervision targets. The remaining three observations are forecast targets only and never enter the encoder or RHS.

## 6. Official implementation and invariants

`models/structural/official_v1/core.py` implements the state, decoder, vector field and encoder. `models/structural/official_v1/api.py` exposes `build(meta, block=256, recompute=True)`, `trajectory(system, context, times, substeps=None)`, and `observation_loss(system, context, times, targets)`. The latter accepts six supervision targets and returns the six KL values and their mean. The M3 API default is RK4_MAX020; explicit positive integer substeps are diagnostic reference overrides only, not approved alternative training solvers. The production solver configuration must pass the approved numerical gates, including cross-gap intervals. All trainable parameters remain trainable; no permanently frozen weights. No alternate graph, normalization, initializer, or structural objective is permitted without an explicit contract amendment. In the coupled system retain independently integrated Z, expose G and K separately and apply the same contact decoder. All trajectories and data partitions follow the training data contract; there is no alternate reference sampling protocol.

## 7. G09E4 stable numerical protocol (amended; no new training authorization)

For all future approved M3 dynamical training use classical simultaneous RK4_MAX020, n=ceil((s_{j+1}-s_j)/0.02), h=(s_{j+1}-s_j)/n, actual global rank clock. FP32 states/field, TF32 off, FP64 KL accumulation, discrete autograd, block 256, recompute=True; cache only static geometry. REF16 and REF32 are fixed per-interval diagnostic references (checkpoint permitted). The official reusable primitives are `models.structural.official_v1.numerics` (rk4, diag, summarize, decision, grad_compare). Native F/S adapters may omit the inactive modality as an empty tensor; no new biological state. For production use actual differentiated MAX020 forward, not a separate surrogate monitor rollout. Default public M3 rollout uses MAX020; fixed explicit substeps and old System/structural probe functions are historical diagnostics only. No optimizer or schedule is authorized by this contract.

Every attempted optimizer update: monitor initial and every accepted state and four RK trial stages on the actual MAX020 path, exact upper-domain q/entropy and raw alpha (no clipping); record counts, times, qmax, effective pairs=exp(entropy), alpha_max, and domain/finite checks. All arms stop before update on nonfinite/illegal states, loss or gradients; S/C also stop on qmax>=0.9 or effective pairs<=10 at any trial/accepted state. Warnings: qmax>=0.01 OR effective pairs<=100000, raw alpha_max>=100, global preclip gradient norm>10, any structural point KL>10. F uses the gradient/domain rules only. A warning requires same-parameter, same-trajectory REF16 and REF32 before update. Compare both MAX020 and REF16 to REF32 at all six states: X/Z relative L2<=1e-3, full-domain contact L1<=0.005, each modality point/mean KL and joint mean loss difference <=max(1e-6,0.001*abs(reference)), each active module and global full gradient vector difference <=max(1e-8,0.02*||g_ref||). Check raw training gradients and parameters unchanged by diagnostic. If both comparisons pass use original MAX020 gradient and previously approved clipping/optimizer; otherwise stop arm, retain pre-update parameters/Adam state and complete failure evidence. Never replace gradients, skip trajectories, change steps, retry, adjust learning rate or relax gates automatically. An optimizer exception after START is a possible partial update; stop/report, do not restore or continue automatically. Fixed scheduled audits and validation remain required under each separately approved training plan. These thresholds are numerical diagnostics, not biological limits; E4D had no triggered real training warnings, and no claim of global stability or verified recovery under all parameters is made.

G09E4D matched retraining completed five arms, 300 updates each, early0 single seed. A3 chosen on stability and fidelity, not proof of statistically superior prediction or bidirectional causality. Original/A2 and G09C reference weight OBS_M3_step1080 are historical, retain byte-for-byte; no checkpoint is a default or sanctioned fold initialization. G09E4D weights also remain development artifacts, not published weights. Functional loss, coupling, FCELL protocol and future training approvals remain unchanged.
