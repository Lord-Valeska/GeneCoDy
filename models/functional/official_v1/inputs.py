"""Read-only binding to the accepted G04/G06/G07/G08 assets. No data reconstruction."""
from pathlib import Path
import csv, hashlib, json
import h5py
import numpy as np
import torch
from .model import metadata, evidence, M_CPM
N,E,B=2000,233632,2
GRAPH='data/functional/cd34_2000_v1/graph.h5'
GRAPH_SHA='2051b20580972ad6904e0b8e56c7a7df6ead73603ca20c22099c06d0a865b3c7'
FEATURES=['canonical_ppi','HI-Union','HuRI','Lit-BM','STRING_raw','TFLink','TRRUST_present','TRRUST_sign']
def need(ok,msg):
    if not bool(ok): raise RuntimeError(msg)
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(p):
    with open(p,newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def strings(a):return [s.decode('utf8') if isinstance(s,bytes) else str(s) for s in a]
def decode_graph(path,ids,tf):
    with h5py.File(path,'r') as f:
        need(f.attrs['schema']=='GeneCoDy.HWG.induced.cd34.v1' and f.attrs['orientation']=='row/source -> column/target','graph schema/orientation')
        need(strings(f['gene_id'][:])==list(ids) and strings(f['feature_names'][:])==FEATURES,'graph axis/features')
        need(np.array_equal(f['is_human_tf'][:],tf),'graph TF flag')
        p,j,e=f['indptr'][:],f['indices'][:],f['edge_features'][:]
    need(p.dtype==np.int64 and j.dtype==np.int32 and e.dtype==np.int16,'CSR dtypes')
    need(p.shape==(N+1,) and j.shape==(E,) and e.shape==(E,8) and p[0]==0 and p[-1]==E and np.all(np.diff(p)>=0),'CSR axes')
    need(np.all((j>=0)&(j<N)),'destination range')
    for i in range(N):need(np.all(np.diff(j[p[i]:p[i+1]])>0),'CSR sorted unique')
    s=np.repeat(np.arange(N,dtype=np.int64),np.diff(p)); loop=s==j
    need(np.isin(e[:,[0,1,2,3,5,6]],[0,1]).all() and np.all((e[:,4]>=0)&(e[:,4]<=1000)) and np.isin(e[:,7],[-1,0,1]).all(),'feature domains')
    need(np.all(e[:,2]<=e[:,1]) and np.array_equal(e[:,0].astype(bool),(e[:,1]>0)|(e[:,3]>0)|(e[:,4]>300)) and np.all((e[:,0]>0)|(e[:,5]>0)) and np.all(e[:,6]<=e[:,5]) and np.all((e[:,7]!=0)<=(e[:,6]>0)),'feature semantics')
    masks=[np.ones(E,bool),e[:,0]>0,e[:,1]>0,e[:,2]>0,e[:,3]>0,e[:,4]>300,e[:,5]>0,e[:,6]>0,e[:,7]==1,e[:,7]==-1]
    keys=['union','ppi','hi_union','huri','lit_bm','string_gt300','tflink','trrust','activation','repression']
    counts={name:{k:int((v&sel).sum()) for k,v in zip(keys,masks)} for name,sel in [('all',np.ones(E,bool)),('nonloop',~loop),('native_loops',loop)]}
    return s,j.astype(np.int64),e,counts

class FunctionalInputs:
    def __init__(self,repo):
        repo=Path(repo).resolve()
        from data.node.official_v1.api import NodeObservations
        from data.edge.official_v1.api import EdgeObservations
        import inspect
        need(Path(inspect.getfile(NodeObservations)).resolve()==repo/'data/node/official_v1/api.py','node import identity')
        need(Path(inspect.getfile(EdgeObservations)).resolve()==repo/'data/edge/official_v1/api.py','edge import identity')
        node=NodeObservations(repo)
        # Avoid constructing EdgeObservations, which initializes unrelated structural data.
        # Its contract pins this exact original G04 graph path; no duplicate graph is created.
        path=repo/GRAPH; need(sha(path)==GRAPH_SHA,'graph SHA256')
        ids=tuple(node.gene_id); g=rows(repo/'data/functional/cd34_2000_v1/genes.tsv')
        need(len(ids)==N and list(ids)==sorted(set(ids)) and [r['gene_id'] for r in g]==list(ids),'gene order')
        cat=node.functional_categorical(); con=node.functional_continuous()
        need(cat.dtype==np.int64 and cat.shape==(N,4) and con.dtype==np.float64 and con.shape==(N,2),'metadata axes')
        need(node.schema['biotype_vocabulary']==['lncRNA','protein_coding'],'frozen vocabulary')
        need(np.all(cat[:,0]==0) and np.all((cat[:,1]>=1)&(cat[:,1]<=24)) and np.all((cat[:,2]>=0)&(cat[:,2]<B)) and np.isin(cat[:,3],[0,1]).all() and cat[:,3].sum()==177,'categorical values')
        need(np.isfinite(con).all() and np.all((con[:,0]>=0)&(con[:,0]<=1)) and np.all(con[:,1]>0),'continuous values')
        need(np.array_equal(cat[:,3],[int(r['tf']) for r in g]),'TF reconciliation')
        s,j,raw,counts=decode_graph(path,ids,cat[:,3]); need(counts==json.loads((repo/'data/functional/cd34_2000_v1/expected_counts.json').read_text()),'relation counts')
        X=np.stack([node.expression(k) for k in range(190)])
        need(X.dtype==np.float64 and X.shape==(190,N) and np.isfinite(X).all() and np.all(X>=0) and np.all(X.sum(1)<=M_CPM+1e-8),'expression domain')
        w=rows(repo/'data/population/official_v1/windows.tsv'); need(len(w)==190 and [r['window'] for r in w]==[f'U30D_{k:03d}' for k in range(190)],'window axis')
        need([int(r['segment']) for r in w]==[0]*126+[1]*64 and all(int(r['size'])==30 for r in w),'segments')
        rho=np.array([float(r['rho_center']) for r in w]); tau=np.array([float(r['tau_center']) for r in w]); prog=(rho-rho[0])/(rho[-1]-rho[0]); need(np.isfinite(prog).all() and np.all(np.diff(prog)>0),'progress')
        t=lambda a:torch.tensor(a,dtype=torch.float64)
        self.meta=metadata(torch.tensor(cat[:,1]),torch.tensor(cat[:,2]),t(cat[:,3]),t(con[:,0]),t(con[:,1]),B)
        self.src=torch.tensor(s);self.dst=torch.tensor(j);self.e=evidence(torch.tensor(raw));self.raw=raw; self.counts=counts; self.gene_id=ids
        self._X=X; self._s=prog; self._tau=tau
    def expression(self,k):
        need(isinstance(k,(int,np.integer)) and not isinstance(k,(bool,np.bool_)) and 0<=k<190,'population index')
        return torch.from_numpy(self._X[int(k)].copy())
    def progress(self):return self._s.copy()
    def tau(self):return self._tau.copy()
