# GeneCoDy Official Structural Within-Network Dynamics Contract v1.0

Decision: G09C final scientific baseline, following R2B4. This is the structural within-network component only; G09D coupling is not defined here. The contract fixes the architecture and loss, not the learned weights. No claim of recovered biological causality or adequate autonomous prediction is made.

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
G_C,i = recv_c(h_i) * (N/2) sum_{j != i} q_ij val_c(h_j)
G_B,i = recv_b(h_i) * sum_{j in backbone_neighbors(i)} val_b(h_j)/max(1,degree_i)
```

* is elementwise multiplication. intrinsic: Linear(156,64), tanh, Linear(64,128), tanh. Each recv/val map: Linear(156,128), tanh. Contact messages may be directional although q is symmetric. No learned identity table. No external RNA, explicit s forcing or cross-network term. dZ/ds=G(Z), s is normalized rank pseudotime, not physical time. By the chain rule dC_hat/ds=J_D G; its upper-domain sum is zero. Latent factorization is nonidentifiable; no claim that individual latent axes or within-term decompositions are uniquely determined by contacts. Gauge/coupling resolution remains a G09D responsibility.

## 4. M3 initial-state inference
Three ordered conditioning contacts and their times only. Shared sparse initializer E first constructs off-diagonal matrices P_ij=N p_ij/2 and Q_ij=log(1+P_count p_ij)/N where P_count=N(N+1)/2; zero diagonal in both. Diagonal feature d_i=log(1+M p_ii). Let B(v) be the backbone neighbor mean. Shared value v=tanh(Linear(28,64)(m)). First feature u=tanh(Linear(221,64)([m,Pv,Qv,B(v),d])). Second encoder output e=Linear(128,128)(tanh(Linear(285,128)([m,u,Pu,Qu,B(u),d]))). These input widths are 28+3*64+1 and 28+4*64+1. No contact imputation. Let e_j=E(p_j). Initial state is

```
Z0 = e0 + Linear(128,128)(tanh(Linear(388,128)(
      [e0,e1-e0,e2-e0,(s1-s0)/0.1,(s2-s0)/0.1,1,1])))
```

Both time features and two availability masks are broadcast per node. M3 always has both masks=1. No backward alignment, inner optimization, teacher forcing, latent resets or future contacts. The encoder is trainable end-to-end. Inference never runs an ODE before Z0 is produced. Integrate one forward path from s0 through s1..s5, using the same G. All six states are observation predictions, three latter states are forecasts. RK4 one substep per observation interval is the validated development setting; compare 1/2/4 substeps (state relative L2 <=1e-3 and contact L1 <=.005); stop on failure rather than silently altering solver. Gap integration is conceptually allowed by the dynamics contract, but the development paths used here do not cross a gap. No aggregation across gap.

## 5. Official objective: OBS only
For a trajectory with six observation targets p^target_j,

```
L_S = (1/6) sum_{j=0}^5 KL(p^target_j || q(Z(s_j)))
KL(p||q) = sum_{i<=j,p_ij>0} p_ij (log p_ij - S_ij + logsumexp S)
```

Exact full-domain denominator. Equal half weight to three conditioning times and three forecast times. No LOCAL, INTER, reliability weighting, displacement penalties, extra regularization, or auxiliary decoder target. All encoder, field and geometry weights jointly learn through the same forward path. The first observation supervises Z0; later conditioning and forecast observations supervise the dynamics. Target observations never enter the encoder unless separately supplied as a conditioning input. No use of prediction targets at inference.

## 6. Accepted development protocol and reference weights
Use R2B3-R2 OBS as the reference implementation. Fixed M3 spacing=4 windows, offsets 0,4,8,12,16,20, with actual normalized s coordinates (not uniform time). 20 mother trajectories, 30 windows, 197 training A cells; five globally disjoint within-partition A1/A2 splits and alternating direction, one side supplies 3 inputs, the other all 6 supervision targets. Overlap within a panel and across training trajectories allowed; input and target cell sets are disjoint per training example. Original B validation and temporal-isolated cells excluded from joint training. Historical static warm-up used complete training A; independent supervision is the accepted reference protocol, not an established causal improvement over same-panel training. In future coupled experiments RNA and Hi-C must use matching cells and weights; any changed sampling protocol requires a documented G09D/E design decision, not a silent change to this reference.

Rank64, seed0, 1,080 updates, Adam cosine LR 0.0005 to 0.0001, global clip 1. Static warm-up from R2A-R1, fresh near-persistence field (receiver/final intrinsic affine weight and bias scale .1, damping softplus=.1), final temporal fusion affine zero initialized. No permanently frozen parameters. Validation chooses one checkpoint among steps 360/720/1080 by minimum seen-time B future KL (earliest tie). Accepted step1080 reference included; it is development evidence, not a compulsory pretrained or frozen state for G09D. The official architecture is not a claim of optimal rank, spacing, or seed.

## 7. Decision evidence and limitations
R2B3-R2 temporal cross-cell future KL: OBS 1.31893770, LOCAL 1.32247353, INTER 1.32180403; same-model ODE KL gain OBS 0.1031%, LOCAL 0.0697%, INTER 0.0729%. Auxiliary losses primarily suppressed amplitude; all three failed zero-change comparison at individual and intermediate levels. No direction recovery claim. R2B3 synthetic LOCAL evidence did not transfer to real data. R2B4 future shared energy fraction for spacing 4/8/12/16: local 0.0576/0.1062/0.5916/0.7312 percent; intermediate 13.04/24.17/42.12/28.79 percent. OLS intermediate displacement relative squared error 2.370/2.284/1.590/0.957. Only spacing16 beats zero-change at intermediate scale, three overlapping starts in segment0, training-only descriptive evidence. Local OLS error >2 at every spacing. Secant corroborates. Neither longer spacing nor alternative loss at that spacing has been trained or validated. Retain spacing4 for the reference rather than freeze an untested new schedule. Five split repeats are not independent biological replicates. The weak autonomous result motivates testing RNA coupling, but does not establish coupling will improve prediction. One seed, reused development evaluations, no independent final test. Stop structural-only loss ablation.

## 8. Implementation and scope
`models/structural/official_v1/core.py` is the extracted accepted arithmetic; `api.py` fixes the M3 public interface and OBS loss. Research-only inherited helpers are not official alternatives. `reference/` contains the selected OBS weights and selection record; `provenance/` pins evidence and sampling. The contract becomes repository-effective after exact installation and owner-reviewed publication. G09D must expose G and K separately, retain independently evolving Z and the same contact operator unless explicitly amended. No G09D model or training authorized by this installation.
