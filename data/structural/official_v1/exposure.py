"""Geometry-only exposure functions from accepted G05C2A (no executable entrypoint)."""
import csv,json,hashlib,re
import numpy as np
from pathlib import Path
D=143543810; NG=2000
BANDS=np.array([1000,10000,100000,1000000,10000000,1000000001],dtype=np.int64)
COUNTS=np.array([25556941,20461190,22935494,22519568,19564901],dtype=np.int64)
TRANS=32505716
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
def verify(p,h):
    need(bool(re.fullmatch('[0-9a-f]{64}',h)),'invalid hash '+str(p)); need(p.is_file() and not p.is_symlink(),'missing/unsafe '+str(p)); actual=sha(p);need(actual==h,f'{p}: expected {h}, got {actual}')
def rows(p):
    with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def tri(x):
    x=np.maximum(x,0);return x*(x+1)//2
def ge(a,b,c,d,s):
    # number of integer x in [a,b), y in [c,d) with y-x >= s
    return tri(d-s-a)-tri(d-s-b)-tri(c-s-a)+tri(c-s-b)
def pair(u,v):
    i=np.minimum(u,v);j=np.maximum(u,v);return j*(j+1)//2+i
def unpair(p):
    j=((np.sqrt(8*p+1)-1)//2).astype(np.int64);i=p-j*(j+1)//2;need(np.all((i>=0)&(i<=j)),'pair decode');return i,j
def quant(x):
    if not len(x):return None
    return dict(zip(['min','q25','median','q75','q95','q99','max'],map(float,np.quantile(x,[0,.25,.5,.75,.95,.99,1]))))
def geometry(obs,chromfile,counts=COUNTS,trans=TRANS):
    chroms=rows(chromfile); names=[r['chrom'] for r in chroms if r['chrom']!='chrM']; lens=np.array([int(r['length_bp']) for r in chroms if r['chrom']!='chrM'],np.int64);nchr=len(names)
    nodes=[rows(obs/'nodes_500k.tsv')]; ns=[len(n) for n in nodes];ng=sum(r['kind']=='gene' for r in nodes[0]);need(all([r['kind'] for r in n]==['gene']*ng+['region']*(len(n)-ng) for n in nodes),'node ordering');ch=[np.array([names.index(r['chrom']) for r in n]) for n in nodes]
    sigrows=rows(obs/'signatures.tsv');need([int(r['signature_id']) for r in sigrows]==list(range(len(sigrows))),'signature axis');members=[list(map(int,r['members'].split(','))) for r in sigrows];need(all(1<=len(m)<=2 for m in members),'membership max');m=np.full((len(members),2),-1,np.int64);w=np.zeros((len(members),2));
    for i,mm in enumerate(members):m[i,:len(mm)]=mm;w[i,:len(mm)]=1/len(mm)
    atomrows=rows(obs/'atoms.tsv');ac=np.array([names.index(r['chrom']) for r in atomrows]);a=np.array([int(r['start0']) for r in atomrows],np.int64);b=np.array([int(r['end0']) for r in atomrows],np.int64);s=np.array([int(r['signature_id']) for r in atomrows]);need(np.all(b>a),'positive atom lengths');
    # Full reference opportunities, with the observed 1 kb cis floor. Uniform base visibility.
    op=np.array([sum(int(ge(0,L,0,L,lo)-ge(0,L,0,L,hi)) for L in lens) for lo,hi in zip(BANDS[:-1],BANDS[1:])],np.float64);need(np.all(op>0),'empty band');total=int(np.sum(counts))+int(trans);coef=np.asarray(counts,dtype=float)/total/op;top=sum(int(x)*int(y) for k,x in enumerate(lens) for y in lens[k+1:]);tc=trans/total/top
    E=[np.zeros(n*(n+1)//2,np.float64) for n in ns];L0=np.zeros(ns[0]);
    for k,L in enumerate(lens):
        q=np.flatnonzero(ac==k);need(len(q)>0 and a[q[0]]==0 and b[q[-1]]==L and np.array_equal(b[q[:-1]],a[q[1:]]),'atom coverage '+names[k]);
        for z in range(2):
            v=m[s[q],z];valid=v>=0;np.add.at(L0,v[valid],(b[q]-a[q])[valid]*w[s[q],z][valid])
        # each unordered base pair belongs to exactly one atom pair; same atom uses positive separation once.
        for start in range(0,len(q),32):
            ii,jj=np.meshgrid(np.arange(start,min(start+32,len(q))),np.arange(len(q)),indexing='ij');ok=ii<=jj;x=q[ii[ok]];y=q[jj[ok]];e=np.zeros(len(x));
            for lo,hi,kappa in zip(BANDS[:-1],BANDS[1:],coef):e+=kappa*(ge(a[x],b[x],a[y],b[y],lo)-ge(a[x],b[x],a[y],b[y],hi))
            for r in range(2):
                for t in range(2):
                    u=m[s[x],r];v=m[s[y],t];valid=(u>=0)&(v>=0)&(e>0);u=u[valid];v=v[valid];val=e[valid]*w[s[x],r][valid]*w[s[y],t][valid];np.add.at(E[0],pair(u,v),val)
    LL=[L0];need(abs(L0.sum()-sum(lens))<1e-4,'effective length closure');need(all(abs(e.sum()-sum(counts)/total)<1e-10 for e in E),'cis opportunity closure')
    return {'nodes':nodes,'ch':ch,'L':LL,'cis':E,'trans_coef':tc,'opportunities':op,'trans_opportunity':top,'coef':coef,'ng':ng,'nchr':nchr}

def expected(g,ix,p):
    u,v=unpair(p);same=g['ch'][ix][u]==g['ch'][ix][v];e=g['cis'][ix][p].copy();e[~same]=g['trans_coef']*g['L'][ix][u[~same]]*g['L'][ix][v[~same]];return e,same,(u>=g['ng']).astype(int)+(v>=g['ng']).astype(int)
def domain(g,ix):
    E=g['cis'][ix];out=np.zeros((2,3));
    for start in range(0,len(E),1000000):
        p=np.flatnonzero(E[start:start+1000000])+start;u,v=unpair(p);t=(u>=g['ng']).astype(int)+(v>=g['ng']).astype(int);out[0]+=np.bincount(t,weights=E[p],minlength=3)
    l=g['L'][ix];c=g['ch'][ix];x=np.array([np.bincount(c[:g['ng']],weights=l[:g['ng']],minlength=g['nchr']),np.bincount(c[g['ng']:],weights=l[g['ng']:],minlength=g['nchr'])]);
    for i in range(g['nchr']):
        for j in range(i+1,g['nchr']):out[1]+=g['trans_coef']*np.array([x[0,i]*x[0,j],x[0,i]*x[1,j]+x[1,i]*x[0,j],x[1,i]*x[1,j]])
    need(abs(out.sum()-1)<1e-10,'all domain closure');return out

