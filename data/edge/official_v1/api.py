"""Read-only G08 state and observation precision; no model topology."""
from pathlib import Path
import csv,sys,json
import numpy as np
import h5py
N=9756; DOMAIN=N*(N+1)//2; NC=621

def need(x,msg):
    if not x: raise RuntimeError(msg)

def pair_ids(p):
    a=np.asarray(p);need(a.ndim==1 and a.dtype.kind in 'iu','1D integer pair IDs required')
    need(np.all(a<DOMAIN) and np.all(a>=0),'pair ID range');a=a.astype(np.int64,copy=True)
    need(np.all(np.diff(a)>0),'pair IDs must be strictly increasing');return a

def endpoints(p):
    p=pair_ids(p);j=np.floor((np.sqrt(8.*p+1)-1)/2).astype(np.int64);i=p-j*(j+1)//2
    need(np.all((i>=0)&(i<=j)&(j<N)),'pair decoding');return i,j

def lookup(p,keys,values):
    j=np.searchsorted(keys,p);mask=j<len(keys);mask[mask]=keys[j[mask]]==p[mask];out=np.zeros(len(p),dtype=values.dtype);out[mask]=values[j[mask]];return out

def moments(m4,s16,d):
    a=np.asarray(m4,dtype=np.float64)/4;b=np.asarray(s16,dtype=np.float64)/16
    need(d>1 and np.all(a>=0) and np.all(b<=a+1e-12) and np.all(b>=a*a/d-1e-12),'fractional moment bounds')
    return 1e6*a/d,1e12*np.maximum(0,b-a*a/d)/(d*(d-1))

def zero_bounds(d):
    d=np.asarray(d,float);return -1e6*np.expm1(np.log(.05)/d.sum()),1e6*min(1,-np.log(.05)/(len(d)*d.min()))

def geometry(p,chrom,mid,bb):
    i,j=endpoints(p);cis=chrom[i]==chrom[j]
    return {'pair_id':p.copy(),'backbone':np.isin(p,bb),'cis':cis,'genomic_distance_bp':np.where(cis,np.abs(mid[i]-mid[j]),np.nan)}

def summarize(p,m,s,d,w):
    need(m.shape==s.shape==(len(d),len(p)) and len(d)==30 and np.all(w==1/30),'precision axes')
    x=[];v=[]
    for a,b,depth in zip(m,s,d):
        xx,vv=moments(a,b,int(depth));x.append(xx);v.append(vv)
    x=np.asarray(x);v=np.asarray(v);h,z=zero_bounds(d)
    return {'pair_id':p.copy(),'contact_CPM':w@x,'pooled_CPM':1e6*m.sum(0,dtype=np.int64)/(4*d.sum()),'prevalence':(m>0).sum(0),'conditional_var_CPM2':(w*w)@v,'cell_SE2_CPM2':x.var(0,ddof=1)/30,'zero_hom_CPM':float(h),'zero_het_CPM':float(z),'cell_depth':d.copy()}

class EdgeObservations:
    def __init__(self,repo):
        self.repo=Path(repo).resolve();need(Path(__file__).resolve().parent==self.repo/'data/edge/official_v1','edge API repository identity')
        sys.path.insert(0,str(self.repo));sys.path.insert(0,str(self.repo/'data/structural'))
        from data.population.official_v1.api import PopulationObservations
        from official_v1.api import StructuralObservations
        from official_v1.observation import fractional,unband
        for mod,rel in [(PopulationObservations.__module__,'data/population/official_v1/api.py'),(StructuralObservations.__module__,'data/structural/official_v1/api.py'),(fractional.__module__,'data/structural/official_v1/observation.py')]:
            need(Path(sys.modules[mod].__file__).resolve()==self.repo/rel,'canonical import '+mod)
        self.P=PopulationObservations(self.repo);self.A=StructuralObservations(self.repo);self._fractional=fractional;self._unband=unband
        need(len(self.A.nodes)==N and len(self.A.cells)==NC and [r['author_cell_id'] for r in self.P.cells]==[r['author_cell_id'] for r in self.A.cells],'axis')
        self._chrom=[];self._mid=[]
        for j,r in enumerate(self.A.nodes):
            f=json.loads(r['fragments_json']);need(int(r['node_idx'])==j and len(f)==1 and f[0][1]>f[0][0],'node support');self._chrom.append(r['chrom']);self._mid.append((f[0][0]+f[0][1])/2)
        self._chrom=np.asarray(self._chrom);self._mid=np.asarray(self._mid);self._bb=np.sort(np.asarray(self.A.backbone,dtype=np.int64));need(len(self._bb)==9732,'backbone count');pair_ids(self._bb)
        self._obs=self.repo/'data/structural/raw_attribution_v1/observations_v1/observations.h5'
    def functional_prior_path(self):
        return self.repo/'data/functional/cd34_2000_v1/graph.h5'
    def structural_static(self,p):return geometry(pair_ids(p),self._chrom,self._mid,self._bb)
    def structural(self,k):
        h=self.P.hic(k,convention='C1');p=pair_ids(h['pair_id']);x=1e6*h['p_equal'];need(np.isfinite(x).all() and np.all(x>0) and abs(x.sum()-1e6)<=1e-4,'CPM closure')
        return {'pair_id':p,'contact_CPM':x,'pooled_CPM':1e6*h['p_pool'],'weighted_mass4':h['weighted_mass4'].copy(),'weighted_depth':float(h['weighted_depth'])}
    def precision(self,k,p):
        p=pair_ids(p);ids,w=self.P.membership(k);need(len(ids)==30 and np.all(w==1/30),'membership')
        m=np.zeros((30,len(p)),np.int64);s=np.zeros_like(m)
        with h5py.File(self._obs,'r') as f:
            self.A._check(f);mem=f['signature_members'][:].astype(np.int64);all_depth=f['accounting'][:,1].astype(np.int64);need(all_depth.shape==(NC,) and all_depth.sum()==143543810 and np.all(all_depth>1),'depth axis');d=all_depth[ids]
            for a,c in enumerate(ids):
                g=f[f'cells/{c:04d}'];keys=g['keys_C1'][:].astype(np.int64);counts=g['counts_C1'][:].astype(np.int64);need(np.all(counts>0) and np.all(keys>=0) and counts.sum()==d[a],'signature counts')
                q,mm,ss=self._unband(*self._fractional(keys,counts,mem));need(np.all(np.diff(q)>0) and np.all((q>=0)&(q<DOMAIN)) and np.all(mm>0) and mm.sum()==4*d[a] and np.all(ss>=mm) and np.all(ss<=4*mm),'moment closure');m[a]=lookup(p,q,mm);s[a]=lookup(p,q,ss)
        r=summarize(p,m,s,d,w);r['cell_indices']=ids.copy();return r
