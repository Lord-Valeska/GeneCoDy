#!/usr/bin/env python3
"""G04D2: deterministic quota-preserving induced-graph refinement."""
import json, sys, subprocess, hashlib
from pathlib import Path
import numpy as np, pandas as pd, h5py
from scipy.sparse import csr_matrix
from scipy.spatial.distance import cdist
from selection import PINS, ROOT, verify_protected, graph_read, metrics, quotas, require
P=Path(__file__).resolve().parent
LAYERS=('union','ppi','tflink','trrust')
SIZES=(2000,); FLOORS=(.98,); MODES=('balanced',)

def coverage(S,chosen):
    return float(S[:,chosen].max(1).sum(dtype=np.float64)) if len(chosen) else 0.

def objective(E,scale,mode):
    E=np.asarray(E,dtype=np.float64)
    if mode=='union': return E[...,0]
    return np.log1p(E[...,1:]/scale[1:]).sum(axis=-1)

def symmetric(graphs):
    return [(graphs[k].astype(np.int32)+graphs[k].T.astype(np.int32)).tocsr() for k in LAYERS]

def counts(graphs,sel):
    return np.array([graphs[k][sel,:][:,sel].nnz for k in LAYERS],dtype=np.int64)

def deltas(B,incident,r,a):
    return np.stack([incident[k,a]-incident[k,r]-b[r,a].toarray().ravel() for k,b in enumerate(B)],axis=1)

def refine(graphs,B,groups,sim,initial,scale,alpha,mode,sweeps=8,short=8,adds=16):
    n=B[0].shape[0]; chosen=np.zeros(n,bool);chosen[initial]=True
    initial_E=counts(graphs,initial); E=initial_E.copy()
    inc=np.stack([np.asarray(b@chosen.astype(np.int32)).ravel() for b in B])
    cov={k:coverage(sim[k],np.flatnonzero(chosen[g])) for k,g in groups.items()}
    initial_F=sum(cov.values()); F=initial_F; floor=alpha*initial_F
    trace=[]
    for sweep in range(sweeps):
        swaps=0
        for k,g in groups.items():
            pick=np.flatnonzero(chosen[g]);cand=np.flatnonzero(~chosen[g]);S=sim[k]
            if not len(pick) or not len(cand):continue
            v=S[:,pick];winner=np.argmax(v,axis=1);best=v[np.arange(len(g)),winner];second=np.partition(v,-2,axis=1)[:,-2] if len(pick)>1 else np.zeros(len(g),dtype=v.dtype)
            losses=np.bincount(winner,weights=(best-second).astype(np.float64),minlength=len(pick))
            # Limit search explicitly; graph deletion utility and facility deletion loss independently shortlist removals.
            removal_E=E[None,:]-inc[:,g[pick]].T
            deletion_cost=objective(E,scale,mode)-objective(removal_E,scale,mode)
            removals=np.unique(np.r_[np.argsort(losses,kind='stable')[:short],np.argsort(deletion_cost,kind='stable')[:short]])
            best_swap=None; current_score=float(objective(E,scale,mode));best_score=current_score
            for t in removals:
                rloc=pick[t];r=int(g[rloc]);a=g[cand];newE=E[None,:]+deltas(B,inc,r,a)
                # No primary evidence layer is allowed below its starting profile set.
                valid=np.all(newE[:,1:]>=initial_E[None,1:],axis=1)
                scores=objective(newE,scale,mode);valid &= scores>current_score+1e-12
                order=np.flatnonzero(valid);order=order[np.argsort(-scores[order],kind='stable')[:adds]]
                if not len(order):continue
                remain=np.where(winner==t,second,best)
                vals=np.maximum(remain[:,None],S[:,cand[order]]).sum(axis=0,dtype=np.float64)
                for u,ff in zip(order,vals):
                    fnew=F-cov[k]+float(ff);score=float(scores[u]);aa=int(a[u])
                    if fnew+1e-10<floor:continue
                    # Equal objective: larger coverage, then smallest (remove,add) stable indices.
                    key=(score,fnew,-r,-aa)
                    if best_swap is None or key>best_swap[0]:best_swap=(key,r,aa,newE[u].copy(),float(ff),fnew)
            if best_swap is None:continue
            _,r,a,ee,ff,fnew=best_swap
            chosen[r]=False;chosen[a]=True
            for j,b in enumerate(B):inc[j]+=b[:,a].toarray().ravel()-b[:,r].toarray().ravel()
            E=ee;cov[k]=ff;F=fnew;swaps+=1
            trace.append(dict(sweep=sweep,stratum='/'.join(map(str,k)),removed=int(r),added=int(a),coverage=F/n,counts=E.tolist(),objective=float(objective(E,scale,mode))))
        sel=np.flatnonzero(chosen);require(np.array_equal(E,counts(graphs,sel)),'incremental graph regression')
        actual=sum(coverage(sim[k],np.flatnonzero(chosen[g])) for k,g in groups.items());require(abs(F-actual)<1e-6 and actual+1e-8>=floor,'facility regression');F=actual
        if not swaps:break
    sel=np.flatnonzero(chosen);require(len(sel)==len(initial),'size');require(all(chosen[g].sum()==np.isin(g,initial).sum() for g in groups.values()),'quotas');require(np.all(E[1:]>=initial_E[1:]),'layer guard')
    return sel,trace,dict(initial_coverage=initial_F/n,floor=floor/n,final_coverage=F/n,initial_counts=initial_E.tolist(),final_counts=E.tolist(),initial_objective=float(objective(initial_E,scale,mode)),final_objective=float(objective(E,scale,mode)),swaps=len(trace),sweeps_executed=sweep+1)

def load_evidence():
    df=pd.read_csv(P/'evidence/gene_features.tsv',sep='\t',keep_default_na=False);z=np.load(P/'evidence/rna_profiles.npz',allow_pickle=False)
    ids=df.gene_id.to_numpy(); prof=z['profile'];require(len(df)==8170 and len(set(ids))==8170 and list(ids)==sorted(ids) and np.array_equal(ids,z['gene_id']) and prof.shape==(8170,10) and np.isfinite(prof).all(),'evidence alignment')
    require(len(z['cell_id'])==621 and len(set(z['cell_id']))==621,'cohort evidence');require(np.allclose(prof.std(1),df.amplitude,atol=1e-12,rtol=1e-12),'amplitude')
    keys=[tuple(map(int,s.split('/'))) for s in df.stratum];groups={k:np.flatnonzero([v==k for v in keys]) for k in sorted(set(keys))};sim={k:np.exp(-cdist(prof[g],prof[g],metric='sqeuclidean')/20).astype(np.float32) for k,g in groups.items()}
    prev=json.loads((P/'evidence/summary.json').read_text());require(prev['status']=='G04D1_CANDIDATES_PASS' and len(prev['results'])==39,'old summary');by={(r['n'],r['method']):r for r in prev['results']};lookup={v:i for i,v in enumerate(ids)}
    sels={}
    for (n,m),r in by.items():
        x=pd.read_csv(P/f'evidence/{m}_{n}.tsv',sep='\t');s=np.array(sorted(lookup[i] for i in x.gene_id));require(len(s)==len(set(s))==n,'old set size');sels[n,m]=s
        if m!='top_amplitude':require(all(np.isin(g,s).sum()==q for k,g in groups.items() for q in [quotas(groups,n)[k]]),'old quota')
    return df,prof,groups,sim,by,sels

def compute(out,graphs,df,prof,groups,sim,by,sels):
    # Exact induced arc regression on all old sets; profile accumulation in float64 (old implementation used float32 per stratum).
    for key,s in sels.items():
        r=by[key];require(all(graphs[k][s,:][:,s].nnz==r['relations'][k]['arcs'] for k in graphs),'baseline arc mismatch '+str(key));F=sum(coverage(sim[k],np.flatnonzero(np.isin(g,s))) for k,g in groups.items())/len(df);require(abs(F-r['profile_coverage'])<1e-6,'baseline profile mismatch '+str(key))
    B=symmetric(graphs); summaries=[]
    for n in SIZES:
        scale=np.maximum(1.,np.mean([counts(graphs,sels[n,f'random_{j}']) for j in range(10)],axis=0));initial=sels[n,'profile']
        for mode in MODES:
            for alpha in FLOORS:
                name=f'{mode}_{round(100*alpha)}_{n}';sel,tr,diag=refine(graphs,B,groups,sim,initial,scale,alpha,mode)
                df.iloc[sel][['gene_id','chrom','start0','end0','strand','symbol','tf','stratum']].to_csv(out/f'{name}.tsv',sep='\t',index=False)
                for row in tr:row['removed_gene_id']=df.gene_id.iloc[row['removed']];row['added_gene_id']=df.gene_id.iloc[row['added']]
                (out/f'{name}_trace.json').write_text(json.dumps(tr,indent=2)+'\n')
                m=metrics(sel,graphs,groups,sim,df,prof);require(abs(m['profile_coverage']-diag['final_coverage'])<1e-6,'metric mismatch')
                summaries.append(dict(name=name,n=n,mode=mode,alpha=alpha,scale=scale.tolist(),**diag,**m));print(name,diag,flush=True)
    return summaries

def verify_selected_reference(out,summaries):
    require(len(summaries)==1 and summaries[0]['name']=='balanced_98_2000','fixed configuration')
    r=summaries[0]; ref=json.loads((P/'local_reference_summary.json').read_text())[0]
    actual=pd.read_csv(out/'balanced_98_2000.tsv',sep='\t').gene_id.tolist()
    expected=pd.read_csv(P/'reference/balanced_98_2000.tsv',sep='\t').gene_id.tolist()
    checks=dict(exact_ordered_gene_ids=actual==expected, unique_2000=len(actual)==len(set(actual))==2000,
        final_counts=r['final_counts']==ref['final_counts'],
        all_relation_counts={k:v['arcs'] for k,v in r['relations'].items()}=={k:v['arcs'] for k,v in ref['relations'].items()},
        final_coverage=abs(r['final_coverage']-ref['final_coverage'])<=1e-6,
        coverage_floor=r['final_coverage']+1e-10>=r['floor'],
        objective=abs(r['final_objective']-ref['final_objective'])<=1e-9,
        scale=r['scale']==ref['scale'])
    report=dict(checks=checks,only_actual=sorted(set(actual)-set(expected)),only_reference=sorted(set(expected)-set(actual)),actual_counts=r['final_counts'],expected_counts=ref['final_counts'],actual_coverage=r['final_coverage'],expected_coverage=ref['final_coverage'])
    (out/'reference_check.json').write_text(json.dumps(report,indent=2)+'\n')
    require(all(checks.values()),'selected reference mismatch; see reference_check.json')

def git():return [subprocess.check_output(['git','-C',str(ROOT),*x],text=True) for x in [['rev-parse','HEAD'],['status','--porcelain=v1','--untracked-files=all']]]
def main(out):
    out.mkdir(parents=True,exist_ok=False);before=git();verify_protected(PINS,out/'protected_before.json');df,prof,groups,sim,by,sels=load_evidence();graphs,tf=graph_read(df.gene_id.tolist());require(np.array_equal(tf,df.tf),'TF flags')
    summaries=compute(out,graphs,df,prof,groups,sim,by,sels);verify_protected(PINS,out/'protected_after.json');require(git()==before,'Git changed');require(len(summaries)==1,'candidate count');verify_selected_reference(out,summaries)
    (out/'summary.json').write_text(json.dumps(dict(status='G04D2_R1_SELECTED_PASS',pool=len(df),results=summaries,git=before),indent=2,allow_nan=False,default=lambda x:x.item())+'\n');print('G04D2_R1_SELECTED_PASS 8170 2000')
if __name__=='__main__':main(Path(sys.argv[1]))
