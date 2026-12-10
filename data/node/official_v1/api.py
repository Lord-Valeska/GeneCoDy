"""Official read-only G07C node observations, not a model or loss definition."""
from pathlib import Path
import json
import numpy as np
from .metadata import need
class NodeObservations:
    def __init__(self,repo):
        repo=Path(repo).resolve(); self.assets=Path(__file__).resolve().parent
        need(self.assets==(repo/'data/node/official_v1').resolve(),'node API repository identity')
        self.schema=json.loads((self.assets/'schema.json').read_text()); self.gene_id=tuple(self.schema['gene_id'])
        self._M=np.load(self.assets/'genomic.npy',allow_pickle=False); self._B=np.load(self.assets/'functional_extra.npy',allow_pickle=False); self._X=np.load(self.assets/'expression_cpm.npy',allow_pickle=False)
        need(self._M.shape==(9756,4) and self._B.shape==(2000,2) and self._M.dtype==np.float64 and self._B.dtype==np.int64 and self._X.shape==(190,2000) and len(self.gene_id)==2000,'node array axes')
        need(self.schema['genomic_feature_names']==['node_type_id','chromosome_id','relative_midpoint','log1p_length_kb'] and self.schema['functional_extra_feature_names']==['biotype_id','is_human_tf'],'metadata field order')
        need(np.array_equal(self._M[:,0],np.r_[np.zeros(2000),np.ones(7756)]) and np.all((self._M[:,1]>=1)&(self._M[:,1]<=24)&(self._M[:,1]==np.floor(self._M[:,1]))) and np.all((self._B[:,0]>=0)&(self._B[:,0]<len(self.schema['biotype_vocabulary']))) and np.all(np.isin(self._B[:,1],[0,1])),'metadata categorical domains')
        self._precision=None
    def _k(self,k):
        need(isinstance(k,(int,np.integer)) and not isinstance(k,(bool,np.bool_)) and 0<=k<190,'population index'); return int(k)
    def structural_static(self): return self._M.copy()
    def structural_categorical(self): return self._M[:,:2].astype(np.int64)
    def structural_continuous(self): return self._M[:,2:].copy()
    def functional_categorical(self): return np.column_stack((self.structural_categorical()[:2000],self._B))
    def functional_continuous(self): return self._M[:2000,2:].copy()
    def functional_static(self): return np.concatenate((self._M[:2000],self._B),axis=1)
    def expression(self,k): return self._X[self._k(k)].copy()
    def functional(self,k): return np.column_stack((self.expression(k),self.functional_static()))
    def precision(self,k):
        k=self._k(k)
        if self._precision is None:
            with np.load(self.assets/'observation_precision.npz',allow_pickle=False) as z: self._precision={n:z[n] for n in z.files}
        p=self._precision; ix=p['membership'][k]; return {**{n:p[n][k].copy() for n in ('count','detect','cell_se','conditional_se')},'zero_hom_CPM':float(p['zero_hom'][k]),'zero_het_CPM':float(p['zero_het'][k]),'cell_indices':ix.copy(),'cell_depth':p['cell_depth'][ix].copy(),'cell_conditional_var':p['cell_conditional_var'][ix].copy()}
    def measurement_covariance_inputs(self):
        if self._precision is None: self.precision(0)
        return {n:self._precision[n].copy() for n in ('membership','cell_depth','cell_conditional_var','overlap')}
