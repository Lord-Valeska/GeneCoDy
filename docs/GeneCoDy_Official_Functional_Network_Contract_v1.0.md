# GeneCoDy Official Functional Network Contract v1.0

Effective upon authorized G04D4 installation and verification. This contract freezes the accepted static functional network, shared gene axis and reference annotation. The Official Pseudotime Contract remains binding. Coding Agent must read relevant contracts before execution; stop and report contradictions or failed gates. No independent scientific changes, relaxed pins, manual repair, overwrite, alternative selection or retry. Changes require explicit user approval and revision of the active contract before execution. Historical task specifications are provenance, not authorization to reopen experiments.

## 1. Reference and gene identity
Ensembl Release 113, GRCh38.p14 (GCA_000001405.29), stable Ensembl gene IDs as keys. Primary annotation: 78,724 unique genes, chr1–22, chrX, chrY, chrM; 208 nonreference GTF gene rows excluded. Whole-gene GTF features, 1-based closed source coordinates converted to 0-based half-open [start-1,end) bp; preserve strand, symbol, biotype, version. No transcript/CDS substitution, alternate contigs, PAR_Y collapse or GENCODE v48 gene annotation mixing. The GENCODE-derived chromosome size table is assembly metadata only; header chrom<TAB>length_bp, 25 unique primary chromosomes, positive lengths.

Use local `data/reference/GRCh38.p14/ensembl_113/` including raw GTF, raw TSV, normalized `genes_e113_primary_0based.tsv`, `chrom.sizes`, parser scripts and manifests. Original GTF and TSV were reconciled over all 78,724 primary IDs and seven annotation fields; selected coordinates, strand and symbol match. Raw GTF SHA256 `62f1709b40e083ce9d4cdc64a86b5ffec2c5d5371434bb7095c74dc89079c466`; raw TSV `bc58d7aed9f89f7ebc08251237e04e8e860f1a12658100f0e413733e273f19fb`; normalized table `eaa4bc00939fb92db7b22ccb5bb9ae1e47d4371bfc007ffd22834810390cf105`; sizes `4dbf90ea764f59b59aea0ab218efe35df77431325dc2fae2a3f85fe92791a71f`.

Exactly 2,000 nuclear genes in `data/functional/cd34_2000_v1/genes.tsv` SHA256 `498946a670ad4d7363e81c64fcd7bfa5f61c5f0b9e3d8cb20b7bd824c6b68bbc`; 177 human TFs. Ascending stable ID, zero-based data-row index (excluding header) is the permanent shared gene-node order for RNA, functional and structural graphs. Do not join by symbol, sort by genomic position or reselect genes. No alternative 1,000-gene set. Preserve whole-gene overlap; contact attribution is deferred.

## 2. Accepted selection and reproducibility
G04D2-R1 independently verified balanced_98_2000 against G03; G04D3-R1 installed it. All 621 official trajectory cells used, no permanent holdout. Compatible HWG/RNA/E113 universe 15,992; exclude 13 mitochondrial genes ->15,979. Pilot floors R>=20 pooled RNA counts, D>=10 positive-count cells, H=min(C1_Y,C2_Y)>=100 pooled inclusive gene-body marginal Hi-C endpoints under the two audited coordinate interpretations ->8,170 eligible. These historical floors do not imply edge reliability or settle coordinate interpretation. No Hi-C dynamics or cross-modal correlation selection.

Sort by official tau then author_cell_id; numpy.array_split into ten adjacent blocks (63, then nine 62). p_ib=log(1+10^6 sum_c y_ic / sum_c n_c), where n_c counts all 27,565 RNA genes; v_i is population SD of the ten p_ib values. These diagnostic blocks are not production pseudobulks or ODE steps; counts not proven UMIs. Strata are amplitude, gene length, eligible-universe unified in+out degree and human TF flag. Continuous tiers=min(2,floor(3*(average tied rank-1)/8170)); proportional quotas floor(2000*m_h/8170), allocate remainder by descending exact integer remainder, lexicographic stratum ties. Preserve accepted strata/quotas. K_ij=exp(-sum_b(p_ib-p_jb)^2/20) within stratum; float32 storage. F(S)=sum_h sum_i max_{j in S intersect h} K_ij /8170, empty stratum contributes zero. Initial profile_2000 from deterministic greedy maximum marginal facility gain, stable-ID ties.

Refinement N=2000, alpha=0.98. J(S)=sum_r log(1+E_r(S)/b_r), r=PPI, TFLink, TRRUST, E_r directed nonloop induced counts; b_r=max(1,mean of ten accepted quota-matched random baseline counts at N=2000, seeds 41000..41009). Intentional extra emphasis on signed regulatory evidence, not a likelihood or independent evidence model. Require F>=0.98 F(initial), exact quotas and each relation count >= initial at every accepted swap. Deterministic bounded local search: lexicographic strata, up to 8 sweeps, stop on sweep without swap, one swap per stratum per sweep; removal shortlist union of up to 8 lowest facility-removal-loss and 8 lowest objective-removal-loss genes, stable-ID ties; top 16 strictly improving guard-passing additions per removal by objective; choose feasible best J then F then lexicographic removed/added IDs. Exact archived scripts govern numerical rules and ties. Final F=0.8064577515212881, floor=0.8042062283293406. Local heuristic, not global optimum. Preserve accepted list, trace, 39 historical candidates and fixed source/evidence in selection_history, accepted and provenance; no new selection authorized.

## 3. Static functional graph
Source `data/functional/hwg_unified_v1/graph.h5` (G03; 19,626 nodes, 7,013,088 arcs; SHA256 `f80328a9fdafd43049c43d5cae5207e4e6e6371530b3cdb81f1953e5cc63d5e0`). Exact induced directed subgraph: edge i->j iff source G03 edge exists between corresponding stable IDs. Copy all attributes unchanged. Undirected PPI evidence represented by both directions, native self-loops once; TFLink/TRRUST retain source direction/sign, not causal inference. No synthetic loops, symmetrization of regulatory arcs, transitive edges, new thresholds, dropped evidence, graph normalization or learned weights in stored graph.

Eight features in fixed order:

| Index | Feature | Definition |
|---:|---|---|
|0|canonical_ppi|HI-Union OR Lit-BM OR STRING_raw>300|
|1|HI-Union|binary evidence|
|2|HuRI|binary, subset of HI-Union|
|3|Lit-BM|binary evidence|
|4|STRING_raw|raw integer score; retain <=300 on independently existing edges|
|5|TFLink|directed binary evidence|
|6|TRRUST_present|directed binary evidence, subset of TFLink|
|7|TRRUST_sign|+1 activation, -1 repression, 0 unknown/absent (distinguish with presence)|

Unified topology canonical PPI OR TFLink; TRRUST already subset. STRING inclusion strictly >300, not >=300. If later model uses scaled STRING, encoding STRING_raw/1000; never change stored scores. Attributes are evidence, not calibrated dynamical weights. Preserve native self-loops; usage in model remains undecided.

## 4. Production interface and validation
Directory `data/functional/cd34_2000_v1/`; `graph.h5` SHA256 `2051b20580972ad6904e0b8e56c7a7df6ead73603ca20c22099c06d0a865b3c7`. HDF5 schema GeneCoDy.HWG.induced.cd34.v1; row/source -> column/target. CSR indptr int64 (2001), indices int32 (233632), edge_features int16 (233632 x 8), sorted unique local destinations per row. gene_id, gene_symbol (HWG), is_human_tf, source_node_index (zero-based G03 row), feature_names. genes.tsv columns gene_id, chrom, start0, end0, strand, symbol (E113), tf, stratum. Symbols may differ; use stable IDs. Preserve build_subgraph.py, expected_counts.json, manifest.json, archive_manifest.json, accepted/, selection_history/, provenance/. A rebuild requires separate authorization, explicit local source graph/list/fresh output/expected-count JSON and full row-feature comparison to G03; never overwrite official file.

| Relation | All arcs | Nonloop | Native loops |
|---|---:|---:|---:|
|Unified|233632|233367|265|
|PPI|98499|98296|203|
|HI-Union|1855|1758|97|
|HuRI|1363|1304|59|
|Lit-BM|1884|1756|128|
|STRING >300|96800|96800|0|
|TFLink|145157|145074|83|
|TRRUST|688|681|7|
|Activation|455|451|4|
|Repression|233|230|3|

Relations overlap; do not sum as union. Selection counts exclude loops, storage includes loops. G04D3-R1 accepted installation: 7/7 tests, full annotation reconciliation and source-row graph verification, ten protected pins unchanged, Git HEAD unchanged. Verify both complete archive inventories, SHA256 and sizes before finalization. Keep physical local copies; no cross-project symlink or runtime dependency. Shared raw experiment data and environments allowed; historical source paths are provenance. No automatic Git commit/push.

## 5. Deferred decisions
This finalizes static functional topology and common gene axis only. RNA dynamic node-state definition, normalization, observation likelihood; production overlapping pseudobulk and uncertainty; structural region partition, overlapping gene attribution, Hi-C coordinate interpretation, structural edge estimation/normalization; ODE time parameterization (tau/rho not approved ODE time), message-passing/self-loop policy, model architecture and losses require later module decisions/contracts. No permanent evaluation partition, no MMG dependency. Do not interpret selection enrichment, RNA pseudotime or prior evidence as causal structure-function coupling. Every downstream task must obey this contract.
