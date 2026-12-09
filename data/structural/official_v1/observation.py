"""Exact accepted signature decoding, plus sparse weighted observation API."""
import numpy as np
from .exposure import need
def pair_id(a,b):
    a,b=np.minimum(a,b).astype(np.int64),np.maximum(a,b).astype(np.int64);return b*(b+1)//2+a

def unpair(k):
    k=np.asarray(k,np.int64);b=np.floor((np.sqrt(8.0*k+1)-1)/2).astype(np.int64);a=k-b*(b+1)//2
    need(np.all((a>=0)&(a<=b)),'pair decode');return a,b

def grouped(k,*vals):
    k=np.asarray(k);order=np.argsort(k,kind='stable');k=k[order]
    if not len(k):return (k,*[np.asarray(v)[:0] for v in vals])
    st=np.r_[0,np.flatnonzero(k[1:]!=k[:-1])+1];return (k[st],*[np.add.reduceat(np.asarray(v)[order],st,dtype=np.int64) for v in vals])

def add_delta(k,c,dk,dv):
    a,b=grouped(np.r_[k,dk],np.r_[c,dv]);need(np.all(b>=0),'negative reconstructed signature count');return a[b>0],b[b>0]

def fractional(k,c,members):
    """Return banded node pair keys, 4*S1, 16*S2. Coalesce within-row before squaring."""
    si,sj=unpair(k//7);band=k%7;A=members[si];B=members[sj]
    ma=1+(A[:,1]>=0);mb=1+(B[:,1]>=0);w=4//(ma*mb)
    kk=np.full((len(k),4),-1,np.int64);ww=np.zeros((len(k),4),np.int64)
    for v,(i,j) in enumerate([(0,0),(0,1),(1,0),(1,1)]):
        valid=(A[:,i]>=0)&(B[:,j]>=0);kk[valid,v]=7*pair_id(A[valid,i],B[valid,j])+band[valid];ww[valid,v]=w[valid]
        for prev in range(v):
            same=(kk[:,v]>=0)&(kk[:,v]==kk[:,prev]);ww[same,prev]+=ww[same,v];ww[same,v]=0;kk[same,v]=-1
    need(np.all(ww.sum(1)==4),'per-row mass');valid=kk>=0
    return grouped(kk[valid],(ww*c[:,None])[valid],(ww*ww*c[:,None])[valid])

def unband(k,m,s):return grouped(k//7,m,s)

def decode_cell(g, members, convention='C1'):
    """Return sorted upper-triangle pair IDs, exact quarter-row counts. No pruning."""
    k=g['keys_C1'][:].astype(np.int64); c=g['counts_C1'][:].astype(np.int64)
    need(convention in ('C1','C2'),'unknown convention')
    if convention=='C2': k,c=add_delta(k,c,g['delta_keys_C2_minus_C1'][:].astype(np.int64),g['delta_counts_C2_minus_C1'][:].astype(np.int64))
    need(np.all(c>0) and np.all(k>=0),'invalid signature counts')
    bk,bm,bs=fractional(k,c,members); pk,m,_=unband(bk,bm,bs)
    need(np.all(m>0) and m.sum()==4*c.sum(),'decoded mass closure')
    return pk,m

def aggregate(records):
    """records: iterable (sorted pair IDs, exact mass4, D_c, nonnegative weight).
    Return pair IDs, weighted mass4, p_pool, p_equal, weighted depth and weight sum.
    Zero weights mean cell excluded from this call, never filter positive pairs.
    p_equal is weighted average of per-cell row proportions, a diagnostic alternative.
    """
    ps=[]; ms=[]; es=[]; ds=0.; ws=0.
    for p,m,d,w in records:
        p=np.asarray(p,dtype=np.int64);m=np.asarray(m,dtype=np.int64)
        need(np.isfinite(w) and w>=0 and d>0,'invalid weight/depth');need(len(p)==len(m) and np.all(p>=0) and np.all(p[1:]>p[:-1]) and np.all(m>0) and m.sum()==4*d,'invalid cell records')
        if w==0:continue
        ps.append(p);ms.append(m.astype(float)*w);es.append(m.astype(float)*(w/(4*d)));ds+=w*d;ws+=w
    need(ws>0 and np.isfinite(ds),'empty/nonfinite aggregate')
    p=np.concatenate(ps); m=np.concatenate(ms);e=np.concatenate(es); order=np.argsort(p,kind='stable');p=p[order];st=np.r_[0,np.flatnonzero(p[1:]!=p[:-1])+1];m=np.add.reduceat(m[order],st);e=np.add.reduceat(e[order],st);p=p[st]; rate=m/(4*ds);eq=e/ws
    need(np.all(np.isfinite(rate)) and np.all(rate>0) and np.all(eq>0) and abs(rate.sum()-1)<1e-10 and abs(eq.sum()-1)<1e-10,'aggregation closure')
    return p,m,rate,eq,ds,ws

