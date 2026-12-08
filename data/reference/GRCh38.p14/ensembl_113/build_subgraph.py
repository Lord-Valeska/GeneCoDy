#!/usr/bin/env python3
"""Lossless CSR induced subgraph, sorted stable-ID order, native loops retained."""
import argparse, hashlib, json
from pathlib import Path
import h5py
import numpy as np
import pandas as pd
FEATURES=['canonical_ppi','HI-Union','HuRI','Lit-BM','STRING_raw','TFLink','TRRUST_present','TRRUST_sign']
def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def strings(a):return [v.decode() if isinstance(v,bytes) else str(v) for v in a]
def counts(ptr,j,e):
    src=np.repeat(np.arange(len(ptr)-1),np.diff(ptr)); non=src!=j
    masks={'union':np.ones(len(j),bool),'ppi':e[:,0]>0,'hi_union':e[:,1]>0,'huri':e[:,2]>0,'lit_bm':e[:,3]>0,'string_gt300':e[:,4]>300,'tflink':e[:,5]>0,'trrust':e[:,6]>0,'activation':e[:,7]==1,'repression':e[:,7]==-1}
    return {'all':{k:int(v.sum()) for k,v in masks.items()},'nonloop':{k:int((v&non).sum()) for k,v in masks.items()},'native_loops':{k:int((v&~non).sum()) for k,v in masks.items()}}
def induce(axis,ptr,j,e,ids):
    require(len(set(axis))==len(axis) and len(set(ids))==len(ids),'duplicate IDs')
    lookup={g:i for i,g in enumerate(axis)}; old=np.array([lookup[g] for g in ids]); remap=np.full(len(axis),-1,dtype=np.int32); remap[old]=np.arange(len(old))
    pp=[0]; jj=[];ee=[]
    for i in old:
        sl=slice(ptr[i],ptr[i+1]); dest=remap[j[sl]]; keep=dest>=0; dest=dest[keep]; order=np.argsort(dest,kind='stable'); jj.append(dest[order]);ee.append(e[sl][keep][order]);pp.append(pp[-1]+len(dest))
    return old,np.array(pp,dtype=np.int64),np.concatenate(jj).astype(np.int32),np.concatenate(ee).astype(np.int16)
def build(source,genes,out,expected):
    df=pd.read_csv(genes,sep='\t',keep_default_na=False);ids=df.gene_id.tolist();require(len(ids)==2000 and ids==sorted(set(ids)),'official sorted gene axis')
    with h5py.File(source,'r') as f:
        axis=strings(f['gene_id'][:]); syms=np.array(strings(f['gene_symbol'][:]));tf=f['is_human_tf'][:];ptr=f['indptr'][:]; j=f['indices'][:];e=f['edge_features'][:]
        require(len(axis)==19626 and len(j)==7013088 and strings(f['feature_names'][:])==FEATURES,'G03 graph schema');require(e.shape==(len(j),8),'edge feature shape')
    old,p,d,a=induce(axis,ptr,j,e,ids);require(np.array_equal(tf[old].astype(int),df.tf.to_numpy()),'TF flags');c=counts(p,d,a);require(c==expected,'relation count regression '+json.dumps(c))
    out=Path(out);require(not out.exists(),'output exists');
    with h5py.File(out,'x') as f:
        f.attrs.update(schema='GeneCoDy.HWG.induced.cd34.v1',orientation='row/source -> column/target',source_sha256=sha(source),gene_list_sha256=sha(genes),string_operator='>',string_threshold=300,string_feature_scale=1000)
        for k,v in [('gene_id',ids),('gene_symbol',syms[old]),('feature_names',FEATURES)]:f.create_dataset(k,data=np.asarray(v,dtype=object),dtype=h5py.string_dtype('utf-8'))
        for k,v in [('is_human_tf',tf[old]),('source_node_index',old.astype(np.int32)),('indptr',p),('indices',d),('edge_features',a)]:f.create_dataset(k,data=v,compression='gzip')
    # Independent row comparison to G03 source; maps each local row back to original axis.
    with h5py.File(out,'r') as f:
        require(strings(f['gene_id'][:])==ids and strings(f['gene_symbol'][:])==syms[old].tolist() and strings(f['feature_names'][:])==FEATURES,'reload identity');require(np.array_equal(f['is_human_tf'][:],tf[old]) and np.array_equal(f['source_node_index'][:],old),'reload metadata'); q=f['indptr'][:];v=f['indices'][:];w=f['edge_features'][:];require(q[0]==0 and q[-1]==len(v)==len(w),'reload shape')
        chosen=set(old.tolist())
        for row,i in enumerate(old):
            orig={int(t):tuple(x) for t,x in zip(j[ptr[i]:ptr[i+1]],e[ptr[i]:ptr[i+1]]) if int(t) in chosen}
            local=v[q[row]:q[row+1]];require(np.all(np.diff(local)>0) and np.all((local>=0)&(local<len(old))),'sorted unique targets'); got={int(old[t]):tuple(x) for t,x in zip(local,w[q[row]:q[row+1]])};require(orig==got,'lossless row '+str(row))
        require(counts(q,v,w)==expected,'reload counts')
    return c
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('genes',type=Path);p.add_argument('output',type=Path);p.add_argument('expected',type=Path);a=p.parse_args();print(json.dumps(build(a.source,a.genes,a.output,json.loads(a.expected.read_text())),indent=2))
