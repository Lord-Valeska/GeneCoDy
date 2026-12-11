"""Fixed independent mechanistic teacher T2 and synthetic graph/IC fixture, not a fitted model."""
import numpy as np
import torch
from model import metadata, evidence

def fixture(seed):
    rng=np.random.default_rng(seed); n=12
    arcs=sorted({(i,(i+1)%11) for i in range(11)}|{(i,(i+3)%11) for i in range(11)}|{(0,0),(3,3),(7,7)})
    # lawful evidence patterns: PPI/TFLink with overlapping signed relations
    patterns=np.array([[0,0,0,0,0,1,0,0],[1,1,1,0,0,0,0,0],[1,0,0,1,0,0,0,0],[1,0,0,0,600,0,0,0],[0,0,0,0,0,1,1,1],[0,0,0,0,0,1,1,-1],[1,1,0,0,250,1,0,0]],dtype=np.int16)
    raw=patterns[np.arange(len(arcs))%len(patterns)].copy()
    for a in [(2,3),(0,3),(5,6),(3,6)]: raw[arcs.index(a)]=patterns[0]
    chrom=rng.integers(1,25,n); bio=rng.integers(0,3,n); tf=rng.integers(0,2,n).astype(float)
    tf[[0,3]]=1; tf[[2,5]]=0; bio[[0,3]]=2; bio[[2,5]]=0
    mid=rng.uniform(0,1,n); length=rng.uniform(.3,4,n)
    t=lambda v:torch.tensor(v,dtype=torch.float64)
    m=metadata(torch.tensor(chrom),torch.tensor(bio),t(tf),t(mid),t(length),3)
    src,dst=map(torch.tensor,zip(*arcs)); e=evidence(torch.tensor(raw))
    ic=t(rng.uniform(.5,7,(9,n))); off=t(np.random.default_rng(seed+1000).uniform(0,9,(256,n)))
    return m,src,dst,e,ic,off

def teacher_t2(x,m,src,dst,e,M=120.,K=4.):
    """Analytic family: non-MLP, fixed coefficients, source-specific sign via metadata."""
    u=1-x.sum()/M; r=x/(x+K); psi=x.square()/(x.square()+K*K)
    beta=K*(.16+.10*m[:,0]+.06*m[:,1]+.03*m[:,2]); gamma=.18+.07*m[:,0]+.035*m[:,2]
    # Strong opposite signs for TFLink-only sources with different TF/biotype;
    # nonlinear joint state terms and signed evidence retain contextual modulation.
    b=.95*(2*m[src,0]-1)+.2*(r[src]-.5)-.18*r[dst]+.32*torch.sin(3*r[src]*r[dst])+.35*e[:,7]+.08*e[:,0]
    a=.35+.55*(.5+.5*torch.cos(2*r[src]-3*r[dst]+m[src,1]))
    q=psi[src]*a; P=K*torch.relu(b)*q; D=torch.relu(-b)*q
    msg=u*P-x[dst]*D; loop=src==dst
    L=torch.zeros_like(x).index_add(0,dst[loop],msg[loop]); R=torch.zeros_like(x).index_add(0,dst[~loop],msg[~loop]); I=u*beta-x*gamma
    return dict(F=I+L+R,I=I,L=L,R=R,msg=msg,a=a,b=b)
