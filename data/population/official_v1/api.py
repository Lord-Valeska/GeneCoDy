"""GeneCoDy G06C frozen population observations; no model feature decisions."""
from pathlib import Path
import csv,sys
from collections import Counter
import numpy as np
import h5py
from .rna_decode import decode,stable,need
RNA=Path('/data/data/rna_seq/human/normal/single_cell/blood/GSE238001_CD34/GSE238001_CD34_rnaseq_hg38.h5ad')
CELL='data/pseudotime/official_v1/cells.tsv'; COHORT='data/pseudotime/cd34_v1/cohort.tsv'; GENE='data/functional/cd34_2000_v1/genes.tsv'
GAP=(0.4079642593860626,0.7032271027565002)
def rows(path):
    with open(path,newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def validate_axis(cells,windows,weights):
    need(len(cells)==len({x['author_cell_id'] for x in cells})==621,'cell axis')
    order=sorted(range(621),key=lambda i:(float(cells[i]['tau']),cells[i]['author_cell_id']))
    tau=np.array([float(cells[i]['tau']) for i in order]);rho=np.array([float(cells[i]['rho']) for i in order]);need(np.all(np.diff(tau)>0) and np.argmax(np.diff(tau))==402 and tuple(tau[[402,403]])==GAP,'gap');need(np.max(abs(rho-np.arange(621)/620))<=1e-12,'rho')
    need(len(windows)==190 and len(weights)==5700,'population count');need(Counter(int(w['segment']) for w in windows)=={0:126,1:64},'segments')
    members=[]; covered=set();starts=[];centers=[]
    for k,w in enumerate(windows):
        key=f'U30D_{k:03d}'; seg=int(w['segment']); need(w['window']==key and w['config']=='U30D' and seg==int(k>=126) and int(w['size'])==30,'window identity')
        rr=weights[k*30:(k+1)*30];rank=np.array([int(x['rank0']) for x in rr]);idx=np.array([int(x['API_index']) for x in rr]);a=np.array([float(x['weight']) for x in rr]);start=int(w['start']);end=int(w['end'])
        need(np.array_equal(rank,np.arange(start,end+1)) and len(rank)==30 and np.all((rank>=0)&(rank<621)) and np.array_equal(idx,np.array(order)[rank]),'rank membership')
        need(all(x['window']==key and x['config']=='U30D' and int(x['segment'])==seg and x['author_cell_id']==cells[i]['author_cell_id'] for x,i in zip(rr,idx)),'membership identity')
        need(np.all(a==1/30) and abs(a.sum()-1)<1e-12,'uniform weights');need((end<=402 if seg==0 else start>=403),'cross-gap membership')
        for col,value in [('tau_center',a@tau[rank]),('rho_center',a@rho[rank]),('rank_center',a@rank),('tau_min',tau[rank].min()),('tau_max',tau[rank].max()),('tau_median',np.median(tau[rank])),('tau_span',np.ptp(tau[rank])),('ESS',1/(a@a))]:need(abs(float(w[col])-value)<1e-12,'metadata '+col)
        covered.update(idx.tolist());starts.append(start);centers.append(float(w['tau_center']));members.append((idx,a))
    need(len(covered)==621 and np.all(np.diff(centers)>0),'coverage/order');need(Counter(np.r_[np.diff(starts[:126]),np.diff(starts[126:])].tolist())=={3:185,2:3},'realized strides');need(starts[0]==0 and starts[125]==373 and starts[126]==403 and starts[-1]==591,'endpoints')
    return members

def load_rna(repo,cells):
    cohort=rows(repo/COHORT);co={x['author_cell_id']:x for x in cohort};need(len(co)==len(cohort),'crosswalk duplicate');genes=[g['gene_id'] for g in rows(repo/GENE)];need(len(genes)==len(set(genes))==2000,'gene axis')
    with h5py.File(RNA,'r') as f:
        X=f['X'];need(tuple(X.attrs['shape'])==(27619,27565),'RNA shape');ids=[stable(x) for x in decode(f['var/gene_id'])];need(len(ids)==len(set(ids))==27565,'RNA IDs');ix={s:i for i,s in enumerate(ids)};selected=np.array([ix[g] for g in genes]);bars=decode(f['obs/barcode']);gsms=decode(f['obs/gsm']);need(len(bars)==len(gsms)==27619,'RNA observation axis');Y=[];seen=set()
        for c in cells:
            z=co[c['author_cell_id']];i=int(z['rna_row0']);need(0<=i<27619 and i not in seen and z['library']==c['library'] and z['cell_type']==c['cell_type'] and bars[i]==z['well_pair'] and gsms[i]==z['rna_gsm'],'RNA identity');seen.add(i);lo,hi=map(int,X['indptr'][i:i+2]);j=X['indices'][lo:hi];v=X['data'][lo:hi];need(np.all(np.isfinite(v)) and np.all(v>=0) and np.all(v==np.floor(v)) and np.all((j>=0)&(j<27565)),'RNA counts');y=np.zeros(27565);np.add.at(y,j,v);Y.append(y)
    Y=np.stack(Y);n=Y.sum(1);need(np.all(n>0),'zero RNA depth');return ids,genes,selected,Y,n

def rna_aggregate(Y,n,a):
    need(Y.ndim==2 and n.shape==a.shape==(len(Y),) and np.all(n>0) and np.all(a>=0) and abs(a.sum()-1)<1e-12,'RNA aggregation inputs')
    m=a@Y;d=float(a@n);p=m/d;e=a@(Y/n[:,None]);need(abs(p.sum()-1)<1e-10 and abs(e.sum()-1)<1e-10,'RNA normalization');return m,d,p,e

class PopulationObservations:
    def __init__(self,repo):
        self._initialize(Path(repo).resolve(),Path(__file__).resolve().parent)
    def _initialize(self,repo,assets):
        self.repo=repo;self.cells=rows(repo/CELL);self.windows=rows(assets/'windows.tsv');self._members=validate_axis(self.cells,self.windows,rows(assets/'weights.tsv'));self._rna=None;self._hic=None
    def _index(self,k):
        need(isinstance(k,(int,np.integer)) and not isinstance(k,(bool,np.bool_)) and 0<=k<190,'population index');return int(k)
    def membership(self,k):
        i,a=self._members[self._index(k)];return i.copy(),a.copy()
    def rna(self,k,selected_only=False):
        i,a=self.membership(k);need(isinstance(selected_only,bool),'selected_only flag')
        if self._rna is None:self._rna=load_rna(self.repo,self.cells)
        ids,genes,j,Y,n=self._rna;m,d,p,e=rna_aggregate(Y[i],n[i],a);sel=j if selected_only else slice(None)
        return {'gene_id':tuple(genes if selected_only else ids),'weighted_counts':m[sel],'weighted_depth':d,'raw_depth':float(n[i].sum()),'p_pool':p[sel],'p_equal':e[sel]}
    def hic(self,k,convention='C1'):
        i,a=self.membership(k);need(convention in ('C1','C2'),'coordinate convention')
        if self._hic is None:
            sys.path.insert(0,str(self.repo/'data/structural'));from official_v1.api import StructuralObservations
            need(Path(sys.modules['official_v1.api'].__file__).resolve()==(self.repo/'data/structural/official_v1/api.py').resolve(),'structural import identity')
            self._hic=StructuralObservations(self.repo);need([x['author_cell_id'] for x in self._hic.cells]==[x['author_cell_id'] for x in self.cells],'structural cell axis')
        p,m,pp,e,d,ws=self._hic.population(i.tolist(),a,convention);need(abs(ws-1)<1e-12 and abs(pp.sum()-1)<1e-10 and abs(e.sum()-1)<1e-10,'Hi-C closure')
        return {'pair_id':p,'weighted_mass4':m,'weighted_depth':d,'weight_sum':ws,'p_pool':pp,'p_equal':e,'convention':convention}
