"""Only active 500 kb structural observation interface. No 1 Mb model option."""
from pathlib import Path
import numpy as np
import h5py
from .exposure import geometry, expected, need, rows
from .observation import decode_cell, aggregate, pair_id, unpair
N=9756; NG=2000; NC=621; D=143543810
class StructuralObservations:
    def __init__(self,repo):
        self.repo=Path(repo);self.obs=self.repo/'data/structural/raw_attribution_v1/observations_v1'
        self.nodes=rows(self.obs/'nodes_500k.tsv');self.cells=rows(self.obs/'cell_axis.tsv')
        need(len(self.nodes)==N and len(self.cells)==NC,'official axes')
        need([int(r['node_idx']) for r in self.nodes]==list(range(N)),'node order')
        b=rows(self.obs/'backbone/edges_500k.tsv');u=np.array([int(r['node_i']) for r in b]);v=np.array([int(r['node_j']) for r in b]);self.backbone=pair_id(u,v)
        need(len(self.backbone)==9732 and np.all(u<v) and len(np.unique(self.backbone))==9732 and np.all(v<N),'backbone axis')
        self._g=None
    def _check(self,h):
        need(h.attrs['schema']=='GeneCoDy_G05C1_R1_contiguous_signature_counts_v1','schema')
        need([x.decode() for x in h['cell_ids'][:]]==[r['author_cell_id'] for r in self.cells],'cell IDs')
        need(h['signature_members'].shape==(9807,2) and int(h['accounting'][:,1].sum())==D,'signature/depth axis')
    def cell(self,i,convention='C1'):
        need(isinstance(i,(int,np.integer)) and 0<=i<NC,'cell index')
        with h5py.File(self.obs/'observations.h5','r') as h:
            self._check(h);p,m=decode_cell(h[f'cells/{i:04d}'],h['signature_members'][:].astype(np.int64),convention=convention);d=int(h['accounting'][i,1]);need(m.sum()==4*d and np.all(unpair(p)[1]<N),'cell closure');return p,m,d
    def population(self,indices,weights,convention='C1'):
        ids=list(indices);w=np.asarray(weights,dtype=float);need(w.ndim==1 and len(ids)==len(w) and len(set(ids))==len(ids),'weights/cell axis')
        need(np.all(np.isfinite(w)) and np.all(w>=0) and np.any(w>0),'weights')
        def rec():
            with h5py.File(self.obs/'observations.h5','r') as h:
                self._check(h);members=h['signature_members'][:].astype(np.int64)
                for i,wi in zip(ids,w):
                    need(isinstance(i,(int,np.integer)) and 0<=i<NC,'cell index')
                    if wi==0:continue
                    p,m=decode_cell(h[f'cells/{i:04d}'],members,convention=convention);d=int(h['accounting'][i,1]);need(np.all(unpair(p)[1]<N),'pair bounds');yield p,m,d,wi
        return aggregate(rec())
    def pooled_C1(self):
        with h5py.File(self.obs/'observations.h5','r') as h:
            self._check(h);g=h['pooled_C1_500000'];p=g['pair_id'][:];m=g['mass4'][:];need(len(p)==14631056 and np.all(p[1:]>p[:-1]) and np.all(m>0) and int(m.sum())==4*D and np.all(unpair(p)[1]<N),'pooled regression');return p,m
    def reference_exposure(self,p):
        p=np.asarray(p);need(p.ndim==1 and np.issubdtype(p.dtype,np.integer) and np.all(p>=0) and np.all(p<N*(N+1)//2),'pair axis')
        if self._g is None:self._g=geometry(self.obs,self.repo/'data/reference/GRCh38.p14/ensembl_113/chrom.sizes')
        return expected(self._g,0,p)[0]
    def backbone_indicator(self,p):return np.isin(p,self.backbone)
