# M6-R52B Fast-Higashi 500 kb author-method recomputation

本轮先锁定计划，再计算。锁定区间在看图前写入，之后不改。

<!-- PLAN_LOCKED_BEGIN -->

0. 本轮目标、完成标准与科学边界

首要交付，按优先顺序：
(A) 使用本地真实 GAGE-seq CD34 原始单细胞 Hi-C pairs，严格追溯作者方法，在 500 kb、hg38 上运行官方 Fast-Higashi（包括其合法 preprocessing、tensor decomposition 和 whole-cell embedding），保存真实计算的 [cell, feature] 表示；
(B) 用该表示，对 R51 确认的 837 个作者发布六类 CD34 细胞重做 Figure 6a 的 Hi-C UMAP（六类），以及从中选择 HSC/MPP/MLP/B-NK 共 621 个细胞重做 Figure 6c 的 Hi-C-only diffusion map/pseudotime（四类），图必须是本机重算出来的；
(C) 复用 R52 已计算并核验的同一 837/621 细胞的 ARCH3D legacy、R48 signed sketch E15（两个 seed）与 combined，制作**第二组**方法比较图；主产物顺序是 Fast-Higashi 原方法复现图在前、我们模型的比较在后。绝不以对照图代替原论文算法复算。

本轮仅计算/复现，不改 HiC-JEPA/ARCH3D/Sketch/Fusion，不研究 RNA-JEPA、不改 GJEPA Design、不启动 R53 的架构研究。无监督 Fast-Higashi 因其算法需要在本轮的 837 个细胞上拟合 tensor factors，允许拟合**原论文 baseline**；这与禁止改动 HiC-JEPA 权重不冲突。作者六类标签**不能**用于 Fast-Higashi fitting、选择 tensor rank、筛参数或模型选择，只用于图例及事后诊断。

837 个细胞的身份来源是 R51 author-published six-class cohort；用户已明确允许全 837 包括以前划为 Validation75、Test90 的细胞参与推理、可视化和评价，不再设旧分割阻塞门槛。但应声明：本轮是公开数据的 transductive author-baseline reproduction + development comparison，不是独立未接触 blind test。与曾在 Train 中训练的 HiC-JEPA 不能声称训练暴露完全公平。不得私改历史 split membership。

不继续追查 phase-scanpy_CD.csv；本轮 837 名单固定为作者公开的六类 cohort，即使原作者 G1 phase membership 不能完全证实也不阻塞。报告注明这个边界即可。

1. 已验证的源与输入；以本地实际核验为准

论文：Zhou et al., Nature Genetics 2024, doi:10.1038/s41588-024-01745-3。
作者官方 GAGE-seq repo：https://github.com/ma-compbio/GAGE-seq
具体 notebook：https://github.com/ma-compbio/GAGE-seq/blob/main/scripts_analysis/analysis-CD.ipynb
原作者 Fast-Higashi 实现：https://github.com/ma-compbio/Fast-Higashi
Fast-Higashi 方法论文：Zhang, Zhou, Ma, Cell Systems 2022, doi:10.1016/j.cels.2022.09.004。
GEO：GSE238001。三组配对 RNA/Hi-C GSM 为 7657703/7704、7657705/7706、7657707/7708；实际 3 个 Hi-C 文件在本地 /data/projects/VirtualGenome/Virtual-Genome/data/CD34-1/hic、CD34-2/hic、CD34-3/hic 内有对应 GSM pairs.gz。作者文库代码 CD-0722-1、CD-0722-2、CD-0722-4 对应本地 CD34-1、CD34-2、CD34-3；第三个作者后缀是 4，不是 3。

作者 notebook 中的 Fig.6a Hi-C 路径：
  s = read_csv('PCA_DNA-FH-G1_CD_complete_hg38_filtered_500kb.csv', index_col=0)
  s = s.loc[adata_gage_g1_filtered.obs.index]
  adata = AnnData(s)
  sc.tl.pca(adata, n_comps=20, svd_solver='arpack')
  sc.pp.neighbors(adata, n_neighbors=30, n_pcs=8)
  sc.tl.umap(adata, min_dist=.05)
注：代码里还出现一次 sc.pp.pca(adata)；严格实现前须检查其作用及是否被 sc.tl.pca 覆盖，不能擅自声称可完全忽略。

Figure 6c：原论文为 Hi-C-only Fast-Higashi 分化轨迹；已知使用 Fast-Higashi 表示前 2 PCs、20-neighbor graph、10 diffusion components 和 DPT；必须实际查论文 Methods/Supplementary Methods 以及本地作者脚本，恢复优先参数。公开 analysis-CD.ipynb 未提供 6c 完整 diffmap/DPT 执行脚本或准确 root cell ID，所以不能擅自宣称 root 已经像素级复现。若无法恢复原始 root，可使用**唯一一个预先固定的 HSC-root adaptation**（见 4），必须在文件名和图注写 'root-adapted author-method reproduction'。

严禁暗中改变核心输入：
 - 真实单细胞 contacts，而非 1Mb 聚合 D3 特征 / sketch、也非 mock high-resolution map。
 - hg38、500 kb genomic binning，整条 genome 的染色体处理符合官方 Fast-Higashi 输入合同。
 - 记录 raw pairs -> per-cell contact map -> Fast-Higashi inputs -> Fast-Higashi output -> (作者 PCA/Scanpy) -> 图的完整 lineage。

2. 固定 cohort、身份与图输出

R51：reports/gjepa_v34_m6r51_gage837_cohort_recovery_20261116/manifests/author_837_membership.tsv
R51：同目录 manifests/local_crosswalk.tsv
837 六类：HSC 180、MPP 183、LMPP 141、MEP 75、MLP 40、B-NK 218。
621 四类：HSC 180、MPP 183、MLP 40、B-NK 218。
历史 split：837 = Train672/Validation75/Test90；621 = Train499/Validation51/Test71。

必须与 R51 的 837 membership 按 (library, raw well/cell ID) **精确身份/已证明别名**结合；保留作者 cell order、ID、样本 ID。禁止按数组行序盲拼、按 cell-type 标签匹配、删掉重叠 well 的 library 前缀。若某个真实细胞无法在 Hi-C raw pairs 中恢复，报告实际缺失原因；禁止复制邻近细胞、填 0、替换成其他细胞或删后假称 n=837。模型 fitting 可按实际输入规模执行，但 figures 必须明确 n 与缺失；未达 837 则标 PARTIAL。

3. P0：先寻找作者原始 embedding 和 Fast-Higashi 实际配置（有界检索，不得以缺文件终止复算）

首选寻找原文件：
  PCA_DNA-FH-G1_CD_complete_hg38_filtered_500kb.csv
及可能的：
  Fast-Higashi config.JSON、input tensor/meta、bin maps、PC ranks、预处理脚本、weights/embeddings、Fast-Higashi release、Supplementary Methods、源 notebook history。

重点核对：训练/Fast-Higashi 分解是否在 837、所有 G1、2815 或更广细胞集上拟合，然后在图中取 837；这是区别“严格计算复现”和“837-cell author-method adaptation”的关键。必须如实标记，不能猜。若作者原 embedding 找到了，允许用它做数值 parity，但**仍应独立运行官方 Fast-Higashi 复算**。若没找到，不能像 R52 一样因为 CSV 不在就只复现后半段；继续步骤 P1-P3 真正计算 Fast-Higashi。

确定 preprocessing：cis/trans 处理；选择 chromosomes；mask diagonal/距离阈值；bin边界与 hg38 chromsizes；counts 权重、duplicates、filtering；linear convolution (conv)、partial RWR / RWR、column normalization；tensor rank、随机种子、学习迭代与容差；作者脚本实际采用值。逐项记录 AUTHOR_EXACT / CODE_DEFAULT / UNRECOVERABLE。禁止根据生成的 UMAP 视觉效果调参。

**遇到未知参数的处理顺序（在看图前预锁定）：**
 (i) 作者明确配置；
 (ii) 论文 / 原始代码明确公开的当时版本默认设置；
 (iii) 当前 Fast-Higashi 的固定默认设置，但标为 METHOD_ADAPTATION。
不得在多个 rank、随机种子、preprocessing、training cohort 之间试错后挑最像论文的一版。

如果作者原始 fitting cohort 不可恢复，本轮的**主单次计算**在 837 个作者标注细胞上拟合（不额外扩到 2815，也不重算 G1 phase）；标为 'Fast-Higashi 500kb, 837-cell author-method reimplementation'，不称 exact original pipeline。如果论文/源代码明确证明作者拟合的是更多细胞，先记录后再决定是否可对原始完整 cohort 等价复现；不可重建时不擅自引入未知细胞。

4. P1：真实输入预处理 + P2：完整 Fast-Higashi 实际执行

- 从本地 3 个原始 pairs.gz（已知 R52 流式读取）抽取完整 837 author cell 的 contact events；不得使用 split 去排除任何一个。
- 按 Fast-Higashi 官方 Higashi-compatible preprocessing 合同构建 500 kb hg38 每细胞/每染色体 sparse contact inputs；保证 bin index、chromosome ranges、cell IDs、counts、distance/diagonal filters 符合实现。禁用 label-conditioned preprocessing。
- 与原始 5kb pair 或 cached PairStore 的几个事先固定 cells 做 500kb mass/accounting 对照；记录 per-cell total、mapped/cis/trans/unmapped、bin counts 和至少 3 个独立染色体的手算像素对照，避免静默大规模丢数据或 double count。不得为了使分群漂亮调 Hi-C 权重。
- 将官方 Fast-Higashi 源码 pin 到可复现 commit，并在本轮子目录 sandbox 安装；记录 commit、Python/CUDA、torch/scanpy/numpy/fast-higashi 版本。若现有 /data/envs/gjepa 冲突，采用同目录隔离 venv/conda/pip --target 或其他不修改原环境的方法；禁止改生产 src/third_party 或覆盖用户的 conda env。记录 CPU/GPU/peak RAM、失败和修复。
- 按官方 preprocessing pipeline 完成所有必要步骤。不能只是 import 成功 / 跑几分钟 toy smoke 就停止；如真实数据完整可读且资源充足，必须实际进行 Fast-Higashi decomposition 并写出 **真实的 837×D cell embedding**（D=实际模型输出），不预先冒充“PCA_DNA-FH...”的原维度或值。
- 必须报告用于 fit 的 cell IDs（严格 837 或作者可核实的更广训练群），禁止把 label 或预期轨迹输入 decomposition。
- 做 E0 式对照并非本轮必要；不得扩大到新的多臂方法搜索。
- 若官方 Fast-Higashi 在明确资源限制下失败，必须在 final_report 保存最后一步成功的真实输入和全部 blocker、debug 证据；不得自行以 scHiCluster/PCA/count-hist 或我们已有 sketch 替代 Fast-Higashi 后仍称 author's figure reproduction。

5. P3：作者 Figure 6a 复现；P4：作者 Figure 6c 复现

Figure 6a (837, 六类)：
- **直接从本轮新算的 Fast-Higashi cell embedding** 开始，运行作者 notebook 对 `s` 后面的 PCA20/8PC neighbors30/UMAP min_dist .05 实现。对所有关键版本差异做记录。
- 采用作者六类标签固定颜色与坐标不被刻意旋转以“对齐”发表图。仅在作者原配色代码公开且可核实时复制；否则科学图例明确并沿用 R52 同色表。
- 主图必须是作者方法**本机计算结果**，单独输出六类 F-H UMAP；不是贴原始 Figure6 JPEG。
- 允许像素/整体拓扑不同（随机种子、计算版本、fit cohort）但要说明可重复性，保留原始数字坐标 CSV。

Figure 6c (621, 四类)：
- 从本轮的 Fast-Higashi 表示按同一个作者 cohort ID 取 HSC/MPP/MLP/B-NK；按论文/Methods 已证的 PCA2 → 20-neighbor → Diffusion Map 10 components → DPT 计算。
- 先在本轮计划锁定 root：如果作者 root ID / marker-based 实现能完全恢复，就采用作者 root；否则沿用 R52 已锁定的单一 HSC root ID `CD-0722-4_C2,F2`（仅当它确实在新 621 中，且仍标 HSC）作为 root-adapted 版本；不根据图形重选 root，不用 HSC、MPP 等标签参与 DPT，标签仅可用于 root 选择与展示。
- 在两张独立图中用相同 diffusion coordinates，分别按 4 类和 pseudotime 色标呈现。记录 graph connectivity、root component coverage、pseudotime finite、HSC/MPP/MLP/B-NK median 和 MPP<MLP 顺序。展示不是调优；不用 order score 回头调 rank/root/PC/k。
- 不加入 RNA-JEPA。不自动实现论文 6d（joint trajectory）。若论文确实需要 HSC marker expression 来选择 exact root，可清楚报告此次没有相同 root；不能以此为由拒绝输出 root-adapted 6c。

6. P5：对照图（明确次于 Fast-Higashi 复现）

- 复用 R52 的同一 R51 837/621 全细胞真实 embedding：ARCH3D legacy、Sketch E15 两颗 seed、Concat E15。严格从 R52 保存的文件、cell IDs、hash 引入，不能为画图另造新模型。
- 与新 Fast-Higashi 共用同一 R51 细胞集合、标签色表、点大小、同一作者 PCA/Scanpy 作图配方；每种 embedding 单独从自己的空间构造 neighbors 和 UMAP/diffusion，**不尝试对齐绝对二维坐标**。
- 只有 Fast-Higashi 是“作者原方法重算”的 baseline；Legacy/Sketch/Concat 是“ours”同参数视觉对照。不要把这几个混成原论文作者的方法。
- 若资源紧张，优先保证两张作者方法重算图 + 数值坐标；不用为了对照重画而拖延 Fast-Higashi 真正执行。
- 比较时报告 6 类 kNN purity、LMPP/MLP/MEP per-type nearest-neighbor purity/recall（仅 descriptive）、Fig6c 三段 pairwise order 与 root connectedness，尤其 MPP<MLP；这些只是核对图的组织，不是选择超参数或更新模型的依据。

7. 锁定成功条件与真实性标签

`FAST_HIGASHI_ACTUALLY_EXECUTED=YES` 仅在官方方法从真实 500 kb scHi-C contacts 完成分解，并输出真正 837-cell embedding（或如实报告实际 n）时成立。
`FIG6A_AUTHOR_METHOD_RECOMPUTED=YES` 仅当本轮 Fast-Higashi embedding 生成的 837 六类 UMAP 成功保存。
`FIG6C_AUTHOR_METHOD_RECOMPUTED=YES` 仅当本轮 Fast-Higashi embedding 生成的 621 四类 diffusion/pseudotime 成功保存。
`R52B_AUTHOR_PAPER_REPRODUCTION_EXACTNESS` 分为：
  AUTHOR_PIPELINE_REPRODUCED（训练 cohort、参数、输入和 root 来源都可核实）；
  AUTHOR_METHOD_ADAPTED（确实运行 Fast-Higashi，但个别作者配置、fit cohort 或 root 不可恢复）；
  NOT_RECOMPUTED（Fast-Higashi 真实分解未执行完成）。
不得只靠“图看起来像”、把发表图放在边上、或者跑作者 notebook 的下游 PCA/UMAP 就给前两种标签。
`SCIENCE_PASS` 本轮不强制；本轮以真实 baseline 复算及全路径透明为完成目标。

8. 工程门、唯一报告、实施对照与产物

P0 — R51 837 ID、R52 全细胞缓存、原始 pairs 文件及 source hash 确认；锁定计划后再提取/作图。作者原 Fast-Higashi 配置、版本及默认项核验结果放 manifest。
P1 — 837 cell one-to-one、3 plates、500kb hg38 bin、pairs per-cell mass/count parity；无未说明丢失或填补。
P2 — 真实 Fast-Higashi pipeline、源码版本、input count、输出维度、每细胞有限值、cell ID 顺序；证明 fit 没有标签；如未成功明确 blocker。
P3 — Fig6a UMAP 完成且输入来源是本轮 Fast-Higashi 输出。
P4 — Fig6c DPT 完成且输入来源是本轮 Fast-Higashi 输出；root provenance 如实标记。
P5 — R52 对照 ID/数值来源全对齐；模型 optimizer steps=0；不改历史文件；final_report 的 implementation-vs-plan 审计完整。

必须在本轮报告目录写：
  final_report.md                  唯一完整中文叙事报告，包含原作者算法证据、源/数值/结果/判决/实施偏差；
  src/                            全部新只读/独立 FH preprocessing、fit、plot 代码；
  configs/author_pipeline.json    作者已核实参数与本轮 defaults/adaptations 区分，参数在查看产图前锁定；
  manifests/cohort837.tsv         作者 ID + 原始 well + 3 libraries/plate + 类别；
  manifests/contacts_500kb_qc.tsv per-cell mapped/input counts/cis/trans/mass；
  manifests/fast_higashi_fit_cells.tsv  实际进入 FH fit 的 IDs；
  results/fh_computed_embedding.npz [n,D] + cell_ids，明确来源为本轮 tensor fit；
  results/fh_fig6a_coords.tsv     六类 UMAP 坐标；
  results/fh_fig6c_coords.tsv     四类 diffusion + pseudotime；
  figures/fig6a_FASTHIGASHI_RECOMPUTED_837.png 和 .pdf；
  figures/fig6c_FASTHIGASHI_RECOMPUTED_621.png 和 .pdf；
  figures/fig6ac_same_cells_method_comparison.png  原作者 FH vs R52 legacy/Sketch/Concat（可分页）;
  results/fig6a_comparison_metrics.tsv;
  results/fig6c_comparison_metrics.tsv;
  results/gates.json; results/verdict.json;
  logs/commands.log; logs/fast_higashi.log; logs/errors.log; logs/git_before.txt; logs/git_after.txt。
若真实计算失败，不得创建假的 `fh_computed_embedding.npz` 或空图冒充完成；失败材料保留并明确 `NOT_RECOMPUTED`。

全流程 plan-vs-implementation 一一核对：作者哪些步骤直接复现、哪些用默认值、原始 embedding/根为何不可取、输入是否同数据、真实 FH 算法是否真的运行、与 R52 对照是不是同一批 837/621。不得因图形不好看而重复调 rank 或删不利面板。

9. 写入/环境纪律

只允许写 `reports/gjepa_v34_m6r52b_author_fasthigashi_fig6ac_20261116/`，不触碰已存在的 app/、仓库 src/、docs/、R21–R52 报告和 checkpoints；禁止 checkout/reset/clean/commit/push。启动前记录 git HEAD/dirty state，结束再次核验。实际使用 GPU 时记录显存、资源，不在另一进程后台跑完后声称已完成。
允许 Fast-Higashi 独立 sandbox 内无监督拟合这 837 个细胞，不允许用这些标签训练监督模型，不允许训练/改造我们自己的 HiC-JEPA/ARCH3D；EMA updates=0。

先锁定本计划，随后代码与真实数据复现，最后只写这一个 final_report.md。任务到此结束，不自动启动 R53/R54，不创建 Design v3.5。

<!-- PLAN_LOCKED_END -->

## 结果

锁定区间仍是 16936 字节，SHA256 `a6dc7194d58d8fc0196bdd932c0d51be14ed27bc68fb5e62470adb2bc79eb20c`。标记只出现一次。

这是在 837 个细胞上的 transductive author-baseline 复算，加上同一批细胞的开发对照。837 含 Train 672、Validation 75、Test 90；621 含 Train 499、Validation 51、Test 71。HiC-JEPA 的 sketch 只在 Train 上训练过，所以对照不是未读过的盲测。Fast-Higashi 本轮才在全部 837 上拟合。标签没有进入拟合、rank、预处理或模型选择。我们的模型没有 optimizer step，EMA 更新是 0。

精确性是 `AUTHOR_METHOD_ADAPTED`。补充材料给出了骨髓 Fast-Higashi 的设置，但原始 G1 全集和 `PCA_DNA-FH-G1_CD_complete_hg38_filtered_500kb.csv` 不在本地，所以没有把拟合扩到 2815，也没有把这 837 个结果叫成作者流水线的逐文件复现。Figure 6c 的 public notebook 没有 diffusion、DPT 或 root id。Root 使用 R52 锁定的 HSC `CD-0722-4_C2,F2`，它仍在这 621 个细胞里。图和坐标文件的标题是 “root-adapted author-method reproduction”。坐标没有旋转去贴近论文 JPEG。

Fast-Higashi commit `71182a9bdee2b96cd1676e1448285c5705a354e7` 放在本目录 `sandbox/Fast-Higashi`。`opt_einsum` 3.4.0 装在 `sandbox/pydeps`，没有装进 `/data/envs/gjepa`。常染色体 chr1–chr22，分辨率 500000，`off_diag=100`，`filter=False`，`do_conv=False`，`do_rwr=True`，`do_col=False`，`no_col=False`，rank 64，`tol=1e-5`。`dim1=0.6`、`n_iter_parafac=1` 和 `prep_dataset(batch_norm=True)` 是该 commit 的 tutorial 默认值；没有 `batch_id`，所以没有按 batch 归一化。`label_info.pickle` 只有 placeholder 和 cell id。输出键是 `embed_l2_norm_correct_coverage_fh`，`restore_order=True`。`n_iter_max` 用代码默认 `int(837/15)=55`，迭代 0 到 54 都跑完。GPU 选择器选了物理 GPU 4。第一次把 `CUDA_VISIBLE_DEVICES=0` 和 nvidia-smi 的物理编号一起用，`set_device` 报了 invalid device ordinal，那次没有写 embedding。成功的一次从 2026-11-16 22:31:00 到 22:32:08，分解 54.67 秒，进程 68.3 秒，`torch.cuda.max_memory_allocated` 是 616060416 字节。837 个细胞全部通过 QC。稀疏度 0.04113344076449022，高于 0.03，所以自动列移位保持关闭，`final_do_col=False`。Embedding 是 837×64，有限，行向量是 L2 单位向量，有效秩 44.198264155115695，第一主成分能量 0.13626499739932357。

Pairs 去掉 `hg38_` 前缀后按官方 `floor(pos/500000)` 分箱，只保留同染色体且距离为 0 或至少 2500 bp 的接触，再做 `csr+transpose`。837 个细胞共 201533635 行：常染色体 cis 149231238，常染色体 trans 40819658，非常染色体 11482739。进入模型的 cis 行是 135565238。没有零接触细胞。三个事先指定的 Train 细胞是 `CD-0722-1_A1,E3`、`CD-0722-2_A1,F2`、`CD-0722-4_A1,C1`。它们的 chr1、chr7、chr19 与官方 `data2mtx` 的最大绝对差都是 0。`CD-0722-1_A1,E3` 的 chr1 预注册像素 (10,10)、(10,11)、(20,40) 分别是 6、0、0。这三个细胞的原始常染色体接触总数与 M5-R3 PairStore 的 contact sum 相同，分别是 140762、86401、279330。PairStore 的 unique pair 数更小，因为它把 5 kb 重复对合并了。

Figure 6a 按 notebook 先 `sc.pp.pca`，再 `sc.tl.pca(n_comps=20, svd_solver='arpack')`，然后 `neighbors(n_neighbors=30, n_pcs=8)` 和 `umap(min_dist=0.05)`。Notebook 没有 random_state，这里用 Scanpy 1.10.2 的默认 0。六类 kNN purity，k=30，在 8 个 PCA 坐标上：Fast-Higashi 0.7574671445639187，ARCH3D legacy 0.5925925925925926，sketch E15 seed 20261171 0.5483870967741935，seed 20261172 0.5555555555555556，combined E15 分别是 0.6021505376344086 和 0.5878136200716846。LMPP / MLP / MEP 的 neighbor purity 在 Fast-Higashi 上是 0.5678486997635934 / 0.35333333333333333 / 0.5742222222222222，nearest-neighbor recall 是 0.5957446808510638 / 0.475 / 0.6266666666666667。B-NK 在重算 UMAP 上单独成团，其余五类沿另一团分布。

Figure 6c 在 621 个细胞上做 PCA 2、20 邻居、10 个 diffusion components 和 DPT，画的是非平凡 DC1/DC2。四个类在一个连通分量里，root 分量比例是 1。DPT 成对顺序：Fast-Higashi 的 HSC<MPP 是 0.6093503339404979，MPP<MLP 是 0.9113387978142077，MLP<B-NK 是 0.984059633027523。Legacy 的 MPP<MLP 是 0.38729508196721313。两个 sketch 是 0.3569672131147541 和 0.24672131147540985。两个 combined 是 0.2908469945355191 和 0.32226775956284154。这些是 root-adapted DPT 的描述统计，不是新的阈值，也没有回头改图。重算的 diffusion 图是一条 V 形，HSC 和 B-NK 分在两臂，MLP 靠近转折处。对照图里的 legacy、sketch 和 combined 仍然是环或拱。

`SCIENCE_PASS=false`。这一轮交付的是作者方法的 500 kb embedding 和两张由它画出的图，不是我们模型的科学通过。没有启动 R53 或 R54，没有写 Design v3.5。
