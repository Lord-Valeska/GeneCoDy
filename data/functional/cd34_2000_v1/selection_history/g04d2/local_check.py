"""Local verification only: read original HWG, reconstruct eligible layers independently."""
from joint import *
from selection import sha

def local_graphs(ids,source):
    require(sha(source)==PINS[ROOT/'data/HWG.h5ad'],'raw HWG hash')
    with h5py.File(source,'r') as f:
        axis=[v.decode() if isinstance(v,bytes) else str(v) for v in f['obs/gene_id'][:]];lookup={g:i for i,g in enumerate(axis)};ii=[lookup[g] for g in ids]
        def read(k):
            a=f[k];m=csr_matrix((a['data'][:],a['indices'][:],a['indptr'][:]),shape=(len(axis),len(axis)))[ii,:][:,ii].tocsr();m.setdiag(0);m.eliminate_zeros();return m
        raw={k:read(v) for k,v in [('ppi','X'),('hi_union','layers/HI-Union'),('huri','layers/HuRI'),('lit_bm','layers/Lit-BM'),('string_gt300','layers/STRING'),('tflink','layers/TFLink'),('trrust','layers/TRRUST')]}
    for k in ['activation','repression']:
        a=raw['trrust'].copy();a.data=(a.data==(1 if k=='activation' else -1)).astype(np.int8);a.eliminate_zeros();raw[k]=a
    a=raw['string_gt300'];a.data=(a.data>300).astype(np.int8);a.eliminate_zeros()
    for a in raw.values():a.data=np.ones(a.nnz,np.int8)
    raw['union']=raw['ppi'].maximum(raw['tflink']);return raw
if __name__=='__main__':
    df,prof,groups,sim,by,sels=load_evidence();graphs=local_graphs(df.gene_id,Path(sys.argv[1]));out=Path(sys.argv[2]);out.mkdir(exist_ok=False)
    summaries=compute(out,graphs,df,prof,groups,sim,by,sels);verify_selected_reference(out,summaries);(out/'summary.json').write_text(json.dumps(summaries,indent=2,allow_nan=False,default=lambda x:x.item())+'\n')
