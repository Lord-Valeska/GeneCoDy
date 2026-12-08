#!/usr/bin/env python3
import sys, json, heapq, subprocess, re
from pathlib import Path
import numpy as np, pandas as pd, h5py
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import cdist
from io_reference import sha,decode,stable,read_csr_row,require
P=Path(__file__).resolve().parent
ROOT=Path('/data/projects/VirtualGenome/GeneCoDy')
RNA=Path('/data/data/rna_seq/human/normal/single_cell/blood/GSE238001_CD34/GSE238001_CD34_rnaseq_hg38.h5ad')
BASE=ROOT/'data/pseudotime'; GRAPH=ROOT/'data/functional/hwg_unified_v1/graph.h5'
PINS={RNA:'02a03a8a7bc5312531e2a7af48afde964dc0c90a2612dd2957afd85bd9af369a',GRAPH:'f80328a9fdafd43049c43d5cae5207e4e6e6371530b3cdb81f1953e5cc63d5e0',BASE/'official_v1/cells.tsv':'5ad861aedff575fb06eee5df4cf378e3598f09e71d5bb8e6f748a936349018d4',ROOT/'docs/GeneCoDy_Official_Pseudotime_Contract_v1.0.md':'dcdf43b5a870085f61cb2cdacc940a5bab53797c5c69c6a319c6c6595b543a10',BASE/'cd34_v1/cohort.tsv':'f8ab80158d3ff582d6472b604f2aa2850398275fd5f9a65aa2d8426ca339c07d'}
PINS.update({ROOT/'data/HWG.h5ad':'4b08a94d9fa49a659b0b947a4e188664e3c158795267603c84a39d8a26fe2cbd', Path('/data/data/pipelines/rna_h5ad_hg38/reference/genes_e113.tsv.gz'):'bc58d7aed9f89f7ebc08251237e04e8e860f1a12658100f0e413733e273f19fb'})
def verify_protected(pins, audit_path):
    records=[]
    for p,expected in pins.items():
        actual=None; error=None
        try:
            actual=sha(p)
        except OSError as exc:
            error=f'{type(exc).__name__}: {exc}'
        valid_pin=isinstance(expected,str) and re.fullmatch(r'[0-9a-f]{64}',expected) is not None
        status='PASS' if valid_pin and actual==expected and error is None else 'FAIL'
        records.append(dict(path=str(p),expected=expected,actual=actual,valid_pin=valid_pin,status=status,error=error))
    audit_path.write_text(json.dumps(records,indent=2)+'\n')
    failed=[r for r in records if r['status']!='PASS']
    if failed:
        raise ValueError('protected hashes: '+json.dumps(failed))
    return records

def tsv(p):return pd.read_csv(p,sep='\t',keep_default_na=False)
def tier(x):
    # equal-value observations share a tier, using average ranks; deterministic
    return np.minimum(2,(3*(pd.Series(x).rank(method='average').to_numpy()-1)/len(x)).astype(int))
def quotas(groups,n):
    keys=sorted(groups); m=sum(len(groups[k]) for k in keys);require(0<n<=m,'quota N')
    q={k:n*len(groups[k])//m for k in keys}; remain=n-sum(q.values())
    for k in sorted(keys,key=lambda k:(-(n*len(groups[k])%m),k))[:remain]:q[k]+=1
    require(sum(q.values())==n and all(q[k]<=len(groups[k]) for k in keys),'quota')
    return q
def profile_greedy(S,q):
    best=np.zeros(len(S)); chosen=[]
    for _ in range(q):
        gains=np.maximum(S-best[:,None],0).sum(0);gains[chosen]=-np.inf
        j=int(np.argmax(gains));chosen.append(j);best=np.maximum(best,S[:,j])
    return np.array(chosen,dtype=int)
def graph_greedy(A,keys,q):
    # PPI-only coverage of eligible vertices incl. self; lazy exact integer gains
    nbr=[np.unique(np.r_[i,A.indices[A.indptr[i]:A.indptr[i+1]]]) for i in range(A.shape[0])]
    covered=np.zeros(A.shape[0],bool);left=q.copy();heap=[(-len(v),i) for i,v in enumerate(nbr)];heapq.heapify(heap);ans=[]
    while len(ans)<sum(q.values()):
        require(bool(heap),'heap exhausted');neg,i=heapq.heappop(heap);k=keys[i]
        if left[k]==0:continue
        gain=int((~covered[nbr[i]]).sum())
        if gain!=-neg:heapq.heappush(heap,(-gain,i));continue
        covered[nbr[i]]=True;left[k]-=1;ans.append(i)
    return np.array(ans,dtype=int)
def profiles(raw,depth,groups):
    return np.stack([np.log1p(1e6*raw[g].sum(0)/depth[g].sum()) for g in groups],axis=1)
def graph_read(ids):
    with h5py.File(GRAPH,'r') as f:
        axis=decode(f['gene_id']); ptr=f['indptr'][:];j=f['indices'][:];e=f['edge_features'][:];tf=f['is_human_tf'][:]
        require(decode(f['feature_names'])==['canonical_ppi','HI-Union','HuRI','Lit-BM','STRING_raw','TFLink','TRRUST_present','TRRUST_sign'] and len(axis)==19626 and len(j)==7013088,'graph schema')
    lookup={g:i for i,g in enumerate(axis)};idx=np.array([lookup[g] for g in ids]);src=np.repeat(np.arange(len(axis)),np.diff(ptr));use=np.zeros(len(axis),bool);use[idx]=True;keep=use[src]&use[j]&(src!=j)
    src,j,e=src[keep],j[keep],e[keep]; back=np.full(len(axis),-1);back[idx]=np.arange(len(idx));a,b=back[src],back[j]
    masks={'union':np.ones(len(a),bool),'ppi':e[:,0]>0,'hi_union':e[:,1]>0,'huri':e[:,2]>0,'lit_bm':e[:,3]>0,'string_gt300':e[:,4]>300,'tflink':e[:,5]>0,'trrust':e[:,6]>0,'activation':e[:,7]==1,'repression':e[:,7]==-1}
    return {k:csr_matrix((np.ones(int(m.sum()),np.int8),(a[m],b[m])),shape=(len(idx),len(idx))) for k,m in masks.items()},tf[idx]
def quant(v):return np.quantile(v,[0,.25,.5,.75,1]).tolist()
def metrics(sel,graphs,groups,sim,df,prof):
    chosen=np.zeros(len(df),bool);chosen[sel]=True;rep=0.
    for k,g in groups.items():
        picked=chosen[g];rep+=sim[k][:,picked].max(1).sum() if picked.any() else 0.
    out={'profile_coverage':float(rep/len(df)),'tf_count':int(df.tf.iloc[sel].sum()),'rna_total_quantiles':quant(df.rna_total.iloc[sel]),'hic_min_quantiles':quant(df.hic_min.iloc[sel]),'length_quantiles':quant(df.length_bp.iloc[sel]),'amplitude_quantiles':quant(df.amplitude.iloc[sel]),'degree_quantiles':quant(df.degree.iloc[sel]),'chrom_counts':df.chrom.iloc[sel].value_counts().to_dict(),'stratum_counts':df.stratum.iloc[sel].value_counts().to_dict(),'relations':{}}
    for k,A in graphs.items():
        sub=A[sel,:][:,sel];o=np.diff(sub.indptr);i=np.asarray(sub.sum(0)).ravel();n,lab=connected_components(sub,directed=True,connection='weak');s,sl=connected_components(sub,directed=True,connection='strong');out['relations'][k]={'arcs':int(sub.nnz),'universe_arcs':int(A.nnz),'isolates':int(((i+o)==0).sum()),'largest_weak':int(np.bincount(lab).max()),'largest_strong':int(np.bincount(sl).max()),'outreach_fraction':float(np.mean(chosen|(np.asarray(A[sel,:].sum(0)).ravel()>0))),'inreach_fraction':float(np.mean(chosen|(np.asarray(A[:,sel].sum(1)).ravel()>0)))}
    overlaps=0;shared=0;nested=0
    for _,a in df.iloc[sel].groupby('chrom'):
        active=[]
        for l,r in sorted(zip(a.start0,a.end0)):
            active=[(x,y) for x,y in active if y>l]
            for x,y in active:overlaps+=1;shared+=min(r,y)-l;nested+=int(r<=y or x==l)
            active.append((l,r))
    out.update(overlap_pairs=overlaps,pairwise_overlap_bp=shared,nested_pairs=nested);return out
def main(out):
    out.mkdir(parents=True,exist_ok=False)
    git=lambda: [subprocess.check_output(['git','-C',str(ROOT),*x],text=True) for x in [['rev-parse','HEAD'],['status','--porcelain=v1','--untracked-files=all']]]
    before=git();verify_protected(PINS,out/'protected_before.json')
    df=tsv(P/'eligibility.tsv').merge(tsv(P/'graph_degrees.tsv'),on='gene_id',validate='one_to_one').merge(tsv(P/'trajectory_Y.tsv')[['gene_id','C1_Y','C2_Y']],on='gene_id',validate='one_to_one');df=df.sort_values('gene_id').reset_index(drop=True);require(len(df)==15992,'universe')
    cells=tsv(BASE/'official_v1/cells.tsv');cohort=tsv(BASE/'cd34_v1/cohort.tsv');cohort=cohort[cohort.candidate_trajectory==1];rows=cells.merge(cohort[['author_cell_id','rna_row0','rna_gsm','well_pair','library','cell_type']],on=['author_cell_id','library','cell_type'],validate='one_to_one').sort_values(['tau','author_cell_id']).reset_index(drop=True);require(len(rows)==621 and rows.author_cell_id.nunique()==621,'cohort')
    with h5py.File(RNA,'r') as f:
        X=f['X'];axis=decode(f['var']['gene_id']);bars=decode(f['obs']['barcode']);gsms=decode(f['obs']['gsm']);pos={stable(g):i for i,g in enumerate(axis)};require(tuple(X.attrs['shape'])==(27619,27565) and len(pos)==27565 and None not in pos,'RNA axis');ix=[pos[g] for g in df.gene_id];raw=[];depth=[]
        for r in rows.itertuples():
            i=int(r.rna_row0);require(bars[i]==r.well_pair and gsms[i]==r.rna_gsm,'RNA row identity');v=read_csr_row(X,i,len(axis));raw.append(v[ix]);depth.append(v.sum())
    raw=np.stack(raw);depth=np.array(depth);require(np.all(depth>0),'RNA depth')
    reg=tsv(P/'rna_pooled_regression.tsv').set_index('gene_id').loc[df.gene_id];require(np.array_equal(raw.sum(0),reg.Y) and np.array_equal((raw>0).sum(0),reg.nnz),'RNA regression')
    df['rna_total']=raw.sum(0);df['rna_detected']=(raw>0).sum(0);df['hic_min']=np.minimum(pd.to_numeric(df.C1_Y,errors='coerce'),pd.to_numeric(df.C2_Y,errors='coerce'));nuclear=df.chrom.isin(['chr'+str(i) for i in range(1,23)]+['chrX','chrY']);require(nuclear.sum()==15979,'nuclear count');require(df.loc[nuclear,'hic_min'].notna().all(),'nuclear Hi-C values')
    eligible=nuclear&(df.rna_total>=20)&(df.rna_detected>=10)&(df.hic_min>=100)
    df['eligible']=eligible;df[['gene_id','chrom','rna_total','rna_detected','hic_min','eligible']].to_csv(out/'eligibility_all.tsv',sep='\t',index=False)
    threshold_counts={str((a,b,c)):int((nuclear&(df.rna_total>=a)&(df.rna_detected>=b)&(df.hic_min>=c)).sum()) for a,b,c in [(10,5,50),(20,10,100),(40,20,200),(20,10,50),(20,10,200)]}
    require(int(eligible.sum())==8170,'eligible regression');raw=raw[:,eligible.to_numpy()];df=df[eligible].reset_index(drop=True);bins=np.array_split(np.arange(621),10);prof=profiles(raw,depth,bins);df['amplitude']=prof.std(1);df['degree']=df.union_eligible_out+df.union_eligible_in;df['tf']=df.is_human_tf.astype(int)
    keys=[tuple(map(int,v)) for v in zip(tier(df.amplitude),tier(df.length_bp),tier(df.degree),df.tf)];df['stratum']=['/'.join(map(str,k)) for k in keys];groups={k:np.flatnonzero([v==k for v in keys]) for k in sorted(set(keys))};sim={k:np.exp(-cdist(prof[g],prof[g],metric='sqeuclidean')/20).astype(np.float32) for k,g in groups.items()}
    graphs,tf=graph_read(df.gene_id.tolist());require(np.array_equal(tf,df.tf),'TF flags');df.to_csv(out/'gene_features.tsv',sep='\t',index=False);np.savez_compressed(out/'rna_profiles.npz',gene_id=df.gene_id.to_numpy(dtype='U'),profile=prof,block_id=np.concatenate([np.full(len(g),i) for i,g in enumerate(bins)]),cell_id=rows.author_cell_id.to_numpy(dtype='U'),tau=rows.tau.to_numpy(),rho=rows.rho.to_numpy());rows.assign(block=np.concatenate([np.full(len(g),i) for i,g in enumerate(bins)])).to_csv(out/'diagnostic_blocks.tsv',sep='\t',index=False)
    # Per-block library/type counts and depth, no data split.
    blockrows=[]
    for k,g in enumerate(bins):
        for (lib,typ), r in rows.iloc[g].groupby(['library','cell_type']):
            blockrows.append(dict(block=k,library=lib,cell_type=typ,cells=len(r),total_depth=int(depth[r.index].sum()),tau_min=float(r.tau.min()),tau_max=float(r.tau.max())))
    pd.DataFrame(blockrows).to_csv(out/'block_composition.tsv',sep='\t',index=False)
    summaries=[]
    for n in [500,1000,2000]:
        q=quotas(groups,n);sets={'profile':np.concatenate([g[profile_greedy(sim[k],q[k])] for k,g in groups.items()]),'ppi_cover':graph_greedy(graphs['ppi'],keys,q),'top_amplitude':np.argsort(-df.amplitude.to_numpy(),kind='stable')[:n]}
        for seed in range(10):
            rng=np.random.default_rng(41000+seed);sets[f'random_{seed}']=np.concatenate([rng.choice(g,q[k],replace=False) for k,g in groups.items()])
        for method,sel in sets.items():
            require(len(sel)==len(set(sel))==n,'set size');sel=np.sort(sel)
            if method!='top_amplitude':require(all(sum(keys[i]==k for i in sel)==v for k,v in q.items()),'quota mismatch')
            df.iloc[sel][['gene_id','chrom','start0','end0','strand','symbol','tf','stratum']].to_csv(out/f'{method}_{n}.tsv',sep='\t',index=False);summaries.append(dict(n=n,method=method,**metrics(sel,graphs,groups,sim,df,prof)))
        print('completed',n,flush=True)
    verify_protected(PINS,out/'protected_after.json');require(git()==before,'Git state changed');(out/'summary.json').write_text(json.dumps({'status':'G04D1_CANDIDATES_PASS','pool':len(df),'threshold_sensitivity':threshold_counts,'results':summaries,'git':before},indent=2,allow_nan=False,default=lambda x:x.item())+'\n');print('G04D1_CANDIDATES_PASS',len(df),len(summaries))
if __name__=='__main__':main(Path(sys.argv[1]))
