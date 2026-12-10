"""Deterministic static metadata encoding; no fitted scales or identity embeddings."""
import csv,json
from pathlib import Path
import numpy as np
CHROMS=tuple([f'chr{i}' for i in range(1,23)]+['chrX','chrY'])
BASE_NAMES=('node_type_id','chromosome_id','relative_midpoint','log1p_length_kb')
EXTRA_NAMES=('biotype_id','is_human_tf')
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def rows(p):
    with Path(p).open(newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def encode(nodes,genes,annotation,sizes):
    ng=len(genes); need(len(nodes)>=ng and ng>0,'node counts')
    ann={r['gene_id']:r for r in annotation}; need(len(ann)==len(annotation),'annotation IDs')
    need(set(CHROMS)<=set(sizes) and all(sizes[c]>0 for c in CHROMS),'chromosome sizes')
    ids=[r['gene_id'] for r in genes]; need(len(ids)==len(set(ids)) and ids==sorted(ids),'gene axis')
    btypes=tuple(sorted({ann[g]['biotype'] for g in ids})); need(all(btypes),'empty biotype')
    M=np.zeros((len(nodes),len(BASE_NAMES)),np.float64); B=np.zeros((ng,2),np.int64); records=[]
    for i,r in enumerate(nodes):
        need(int(r['node_idx'])==i,'node order'); kind=r['kind']; chrom=r['chrom']; frag=json.loads(r['fragments_json']); need(kind==('gene' if i<ng else 'region') and chrom in CHROMS and len(frag)==1 and int(r['n_fragments'])==1,'node kind/support')
        s,e=frag[0]; need(type(s) is int and type(e) is int and 0<=s<e<=sizes[chrom] and int(r['support_bp'])==e-s,'support coordinates')
        M[i,0]=0 if kind=='gene' else 1; M[i,1]=CHROMS.index(chrom)+1; M[i,-2]=(s+e)/(2*sizes[chrom]); M[i,-1]=np.log1p((e-s)/1000.)
        gid=bt=tf=''
        if i<ng:
            g=genes[i]; gid=g['gene_id']; a=ann[gid]; need(r['gene_id']==gid and g['chrom']==a['chrom']==chrom and int(g['start0'])==int(a['start0'])==s and int(g['end0'])==int(a['end0'])==e and g['strand']==a['strand'],'gene annotation reconciliation'); bt=a['biotype']; tf=g['tf']; need(tf in ('0','1'),'TF flag'); B[i,0]=btypes.index(bt); B[i,1]=int(tf)
        else: need(r['gene_id'] in ('','NA','None','.'),'region gene field')
        records.append((i,kind,gid,chrom,s,e,e-s,bt,tf))
    need(np.isfinite(M).all() and np.isfinite(B).all(),'nonfinite metadata'); need(np.array_equal(M[:,0],np.r_[np.zeros(ng),np.ones(len(nodes)-ng)]) and np.all((M[:,1]>=1)&(M[:,1]<=24)&(M[:,1]==np.floor(M[:,1]))) and np.all((B[:,0]>=0)&(B[:,0]<len(btypes))) and np.all(np.isin(B[:,1],[0,1])),'categorical closure')
    return M,B,records,{'genomic_feature_names':list(BASE_NAMES),'functional_extra_feature_names':list(EXTRA_NAMES),'node_type_vocabulary':{'gene':0,'region':1},'chromosome_vocabulary':{c:i+1 for i,c in enumerate(CHROMS)},'biotype_id_base':0,'genomic_categorical_columns':[0,1],'functional_static_categorical_columns':[0,1,4,5],'functional_observed_categorical_columns':[1,2,5,6],'categorical_semantics':'IDs and binary flags, not continuous/ordinal inputs; model encoding deferred to G09','biotype_vocabulary':list(btypes),'gene_id':ids,'genomic_dtype':'float64','functional_extra_dtype':'int64','functional_static_order':'genomic features then functional extra features'}
