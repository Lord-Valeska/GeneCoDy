"""Accepted structural-only OBS core; extracted from pinned R2 implementation."""
import math
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.checkpoint import checkpoint
M=1e6

def need(ok,msg):
    if not bool(ok): raise RuntimeError(msg)

class StructuralODE(nn.Module):
    def __init__(self, meta, chrom, midpoint_bp, backbone, d=64, rank=32,
                 score_kind='factorized', block=256, recompute=False):
        super().__init__()
        n, m = meta.shape
        assert n >= 2 and m == 28 and d > 0 and rank > 0 and block > 0
        assert score_kind in ('factorized', 'mlp')
        assert chrom.shape == midpoint_bp.shape == (n,)
        assert backbone.ndim == 2 and backbone.shape[0] == 2
        i,j = backbone.long()
        assert bool(((0 <= i) & (i < j) & (j < n)).all())
        ids = j*(j+1)//2+i
        assert ids.unique().numel() == ids.numel()
        assert bool((chrom[i] == chrom[j]).all())
        self.n, self.d, self.rank, self.block = n,d,rank,block
        self.score_kind, self.recompute = score_kind,recompute
        for k,v in [('meta',meta),('chrom',chrom.long()),('mid',midpoint_bp),('backbone',backbone.long()),('bb_ids',ids.sort().values)]:
            self.register_buffer(k,v.detach().clone())
        deg = torch.bincount(torch.cat((i,j)),minlength=n)
        self.register_buffer('bb_deg',deg.clamp_min(1).to(meta.dtype))
        h = m+d
        self.a = nn.Linear(h,rank)
        self.b = nn.Linear(h,rank) if score_kind=='factorized' else None
        self.pair_bias = nn.Sequential(nn.Linear(3,32),nn.Tanh(),nn.Linear(32,1)) if score_kind=='mlp' else nn.Linear(3,1,bias=False)
        self.pair_mlp = nn.Sequential(nn.Linear(2*rank,64),nn.Tanh(),nn.Linear(64,1)) if score_kind=='mlp' else None
        self.intrinsic = nn.Sequential(nn.Linear(h,64),nn.Tanh(),nn.Linear(64,d),nn.Tanh())
        self.val_c = nn.Sequential(nn.Linear(h,d),nn.Tanh())
        self.recv_c = nn.Sequential(nn.Linear(h,d),nn.Tanh())
        self.val_b = nn.Sequential(nn.Linear(h,d),nn.Tanh())
        self.recv_b = nn.Sequential(nn.Linear(h,d),nn.Tanh())
        self.raw_damping = nn.Parameter(torch.zeros(d))
        self.init_value = nn.Sequential(nn.Linear(m,d),nn.Tanh())
        self.init_head = nn.Sequential(nn.Linear(m+2*d+1,64),nn.Tanh(),nn.Linear(64,d))
        self.to(device=meta.device,dtype=meta.dtype)

    def _block_geometry(self, start, end):
        i=torch.arange(start,end,device=self.meta.device)[:,None]
        j=torch.arange(self.n,device=self.meta.device)[None,:]
        cis=self.chrom[i]==self.chrom[j]
        dist=torch.where(cis,(self.mid[i]-self.mid[j]).abs(),0.)
        lo=torch.minimum(i,j); hi=torch.maximum(i,j); p=hi*(hi+1)//2+lo
        if self.bb_ids.numel():
            k=torch.searchsorted(self.bb_ids,p.contiguous())
            bb=(k<self.bb_ids.numel()) & (self.bb_ids[k.clamp_max(self.bb_ids.numel()-1)]==p)
        else: bb=torch.zeros_like(cis)
        return cis.to(self.meta.dtype),torch.log1p(dist/1000),bb.to(self.meta.dtype),i,j

    def _scores(self,a,b,start,end):
        cis,dist,bb,_,_=self._block_geometry(start,end)
        if self.score_kind=='factorized':
            # No BxNxhidden pair tensor in primary candidate.
            score=(a[start:end]@b.T+b[start:end]@a.T)/(2*math.sqrt(self.rank))
            w=self.pair_bias.weight[0]
            return score+w[0]*cis+w[1]*dist+w[2]*bb
        # Nonlinear symmetric comparator for small n only; explicitly not scalable claim.
        ai=a[start:end,None,:]; aj=a[None,:,:]
        features=torch.cat((ai+aj,ai*aj),dim=-1)
        return self.pair_mlp(features).squeeze(-1)+self.pair_bias(torch.stack((cis,dist,bb),-1)).squeeze(-1)

    def _call(self, f, *args):
        return checkpoint(f,*args,use_reentrant=False) if self.recompute and torch.is_grad_enabled() else f(*args)

    def _projections(self,z):
        h=torch.cat((z,self.meta),-1)
        a=self.a(h); b=self.b(h) if self.b is not None else a
        return h,a,b

    def _lognorm(self,a,b):
        vals=[]
        for start in range(0,self.n,self.block):
            end=min(self.n,start+self.block)
            def f(a,b,start=start,end=end):
                i=torch.arange(start,end,device=a.device)[:,None];j=torch.arange(self.n,device=a.device)[None,:]
                return torch.logsumexp(self._scores(a,b,start,end).masked_fill(i>j,-torch.inf).flatten(),0)
            vals.append(self._call(f,a,b))
        return torch.logsumexp(torch.stack(vals),0)

    def contact_dense(self,z):
        """Diagnostic only; symmetric matrix. Sum only upper triangle for mass."""
        _,a,b=self._projections(z); norm=self._lognorm(a,b)
        return M*torch.cat([torch.exp(self._scores(a,b,k,min(self.n,k+self.block))-norm) for k in range(0,self.n,self.block)],0)

    def _backbone_aggregate(self,v):
        i,j=self.backbone
        return (torch.zeros_like(v).index_add(0,i,v[j]).index_add(0,j,v[i]))/self.bb_deg[:,None]

    def initial_from_contacts(self,C):
        """Small synthetic dense initializer only; production sparse adapter deferred.
        C is symmetric CPM, upper sum M; diagonal is separate observation feature.
        """
        v=self.init_value(self.meta)
        diag=C.diagonal(); off=C-torch.diag_embed(diag)
        agg=(self.n/(2*M))*(off@v)
        return self.init_head(torch.cat((self.meta,agg,self._backbone_aggregate(v),torch.log1p(diag)[:,None]),-1))

    def components(self,z):
        h,a,b=self._projections(z); norm=self._lognorm(a,b)
        v=self.val_c(h); blocks=[]
        for start in range(0,self.n,self.block):
            end=min(self.n,start+self.block)
            def f(a,b,norm,v,start=start,end=end):
                i=torch.arange(start,end,device=a.device)[:,None]; j=torch.arange(self.n,device=a.device)[None,:]
                w=torch.exp(self._scores(a,b,start,end)-norm).masked_fill(i==j,0.)
                return (self.n/2)*(w@v)
            blocks.append(self._call(f,a,b,norm,v))
        I=-F.softplus(self.raw_damping)*z+self.intrinsic(h)
        T=self.recv_c(h)*torch.cat(blocks,0)
        B=self.recv_b(h)*self._backbone_aggregate(self.val_b(h))
        return {'I':I,'contact':T,'backbone':B,'G':I+T+B}

    def forward(self,s,z):
        return self.components(z)['G']

class DirectODE(StructuralODE):
    def __init__(self, meta, chrom, midpoint_bp, backbone, rank=32, block=256,recompute=False):
        super().__init__(meta,chrom,midpoint_bp,backbone,d=2*rank,rank=rank,block=block,recompute=recompute)
        del self.a,self.b
    def _projections(self,z):
        a,b=z.split(self.rank,dim=-1)
        return torch.cat((z,self.meta),-1),a,b

    # G09E4: the direct state uses fixed A3 saturation. The base StructuralODE
    # remains a historical/synthetic comparator, not an official M3 alternative.
    def components(self,z):
        h,a,b=self._projections(z)
        I=-F.softplus(self.raw_damping)*z+self.intrinsic(h)
        # Match accepted G09E4C/D arithmetic, including block checkpointing.
        h,a,b=self._projections(z); v=self.val_c(h); recv=self.recv_c(h)
        norm=self._lognorm(a,b); blocks=[]
        for st in range(0,self.n,self.block):
            en=min(self.n,st+self.block)
            def calc(a,b,norm,v,st=st,en=en):
                s=self._scores(a,b,st,en)
                i=torch.arange(st,en,device=s.device)[:,None]
                j=torch.arange(self.n,device=s.device)[None,:]
                s=s.masked_fill(i==j,-torch.inf)
                alpha=(self.n/2)*(s-norm).exp().sum(1)
                pi=torch.softmax(s,dim=1)
                return (4*torch.tanh(alpha/4))[:,None]*(pi@v)
            blocks.append(self._call(calc,a,b,norm,v))
        C=recv*torch.cat(blocks,0)
        B=self.recv_b(h)*self._backbone_aggregate(self.val_b(h))
        return {'I':I,'contact':C,'backbone':B,'G':I+C+B}

class ProfileInitializer(nn.Module):
    """Contact-only inference; input transforms are features, not new targets.
    Two aggregation rounds; no identity table, future contacts, time or RNA.
    Small dense research reference; sparse/chunked real implementation deferred.
    """
    def __init__(self,meta,backbone,d):
        super().__init__(); self.d=d; n=len(meta); self.n=n
        self.register_buffer('meta',meta.detach().clone()); self.register_buffer('bb',backbone.long().clone())
        deg=torch.bincount(backbone.flatten(),minlength=n).clamp_min(1).to(meta.dtype); self.register_buffer('deg',deg)
        self.value=nn.Sequential(nn.Linear(meta.shape[1],64),nn.Tanh())
        self.first=nn.Sequential(nn.Linear(meta.shape[1]+3*64+1,64),nn.Tanh())
        self.second=nn.Sequential(nn.Linear(meta.shape[1]+4*64+1,128),nn.Tanh(),nn.Linear(128,d))
        self.to(meta)
    def backbone(self,v):
        i,j=self.bb
        return (torch.zeros_like(v).index_add(0,i,v[j]).index_add(0,j,v[i]))/self.deg[:,None]
    def forward(self,C):
        # exact zero observed inputs allowed; no epsilon or imputation
        diag=C.diagonal(); off=C-torch.diag_embed(diag)
        P=(self.n/(2*M))*off
        Q=torch.log1p(off*(self.n*(self.n+1)/(2*M)))/self.n
        v=self.value(self.meta); dd=torch.log1p(diag)[:,None]
        h=self.first(torch.cat((self.meta,P@v,Q@v,self.backbone(v),dd),-1))
        return self.second(torch.cat((self.meta,h,P@h,Q@h,self.backbone(h),dd),-1))

class SparseInitializer(ProfileInitializer):
    """Exactly R1B rich initializer, using sparse observed contacts; no smoothing."""
    def forward(self,target):
        i,j,p=target; p=p.to(self.meta.dtype); diagmask=i==j
        diag=torch.zeros(self.n,device=p.device,dtype=p.dtype).index_add(0,i[diagmask],M*p[diagmask]); dd=torch.log1p(diag)[:,None]
        i,j,p=i[~diagmask],j[~diagmask],p[~diagmask]
        ix=torch.stack((torch.cat((i,j)),torch.cat((j,i))))
        vals=torch.cat((p,p)); shape=(self.n,self.n)
        P=torch.sparse_coo_tensor(ix,(self.n/2)*vals,shape).coalesce()
        Q=torch.sparse_coo_tensor(ix,torch.log1p(vals*(self.n*(self.n+1)/2))/self.n,shape).coalesce()
        v=self.value(self.meta)
        h=self.first(torch.cat((self.meta,torch.sparse.mm(P,v),torch.sparse.mm(Q,v),self.backbone(v),dd),-1))
        return self.second(torch.cat((self.meta,h,torch.sparse.mm(P,h),torch.sparse.mm(Q,h),self.backbone(h),dd),-1))

class System(nn.Module):
    def __init__(self,meta,rank,dynamic,block=256,recompute=True):
        super().__init__();self.dynamic=dynamic
        self.field=DirectODE(*meta,rank=rank,block=block,recompute=recompute)
        del self.field.init_value,self.field.init_head
        self.encoder=SparseInitializer(meta[0],meta[3],2*rank)
        if not dynamic:
            for key in ('intrinsic','val_c','recv_c','val_b','recv_b','raw_damping'):delattr(self.field,key)
    def rollout(self,target,times,substeps=1):
        z=self.encoder(target);zs=[z]
        for t,u in zip(times,times[1:]):
            if self.dynamic:
                h=(u-t)/substeps
                for l in range(substeps):
                    s=t+l*h;f=self.field
                    a=f(s,z);b=f(s+h/2,z+h*a/2);c=f(s+h/2,z+h*b/2);d=f(s+h,z+h*c)
                    z=z+h*(a+2*b+2*c+d)/6
            zs.append(z)
        return zs
    def losses(self,targets,times,substeps=1):
        z=self.rollout(targets[0],times,substeps)
        return torch.stack([objective(self.field,x,y) for x,y in zip(z,targets)])

class TemporalEncoder(nn.Module):
    """Shared sparse contact encoder plus one node-wise, masked residual MLP.
    The first observed state is a warm start, later observations are ordered
    inputs, not independent dynamical states. No temporal integration here.
    """
    def __init__(self,base):
        super().__init__();self.base=base;d=base.d
        self.fusion=nn.Sequential(nn.Linear(3*d+4,128),nn.Tanh(),nn.Linear(128,d)).to(base.meta)
        # Exact warm-start reproduction; no permanent freezing.
        nn.init.zeros_(self.fusion[-1].weight);nn.init.zeros_(self.fusion[-1].bias)
    def forward(self,context,times):
        need(len(context)==len(times) and 1<=len(context)<=3 and all(b>a for a,b in zip(times,times[1:])),'encoder inputs')
        z=self.base(context[0]);features=[z];lags=[];masks=[]
        for j in (1,2):
            present=j<len(context)
            features.append(self.base(context[j])-z if present else torch.zeros_like(z))
            lags.append((times[j]-times[0])/.1 if present else 0.)
            masks.append(float(present))
        features.append(z.new_tensor(lags+masks).expand(z.shape[0],-1))
        return z+self.fusion(torch.cat(features,-1))

def flow(system,z,times,substeps=None):
    """Differentiable forward-only RK4."""
    states=[z]
    for t,u in zip(times,times[1:]):
        need(u>t and math.isfinite(u-t),'nonpositive/nonfinite time interval')
        need(substeps is None or (type(substeps)==int and substeps>0),'substeps')
        n=math.ceil((u-t)/.02) if substeps is None else substeps;h=(u-t)/n
        for l in range(n):
            s=t+l*h;f=system.field;a=f(s,z);b=f(s+h/2,z+h*a/2);c=f(s+h/2,z+h*b/2);d=f(s+h,z+h*c);z=z+h*(a+2*b+2*c+d)/6
        need(torch.isfinite(z).all(),'nonfinite RK4 state');states.append(z)
    return states

def attach_encoder(system):
    system.encoder=TemporalEncoder(system.encoder);return system

def infer(system,context,times):
    need(len(context)==len(times) and 1<=len(context)<=3 and all(b>a for a,b in zip(times,times[1:])),'context shape/time')
    return system.encoder(context,times)

def predict(system,context,ctimes,ftimes,substeps=None):
    need(len(ftimes)>0 and ftimes[0]>ctimes[-1] and all(b>a for a,b in zip(ftimes,ftimes[1:])),'future time order')
    z=infer(system,context,ctimes);return flow(system,z,list(ctimes)+list(ftimes),substeps)

def sparse_scores(model,a,b,i,j):
    cis=model.chrom[i]==model.chrom[j];dist=torch.where(cis,(model.mid[i]-model.mid[j]).abs(),0.)
    p=j*(j+1)//2+i
    if model.bb_ids.numel():
        k=torch.searchsorted(model.bb_ids,p); bb=(k<model.bb_ids.numel()) & (model.bb_ids[k.clamp_max(model.bb_ids.numel()-1)]==p)
    else: bb=torch.zeros_like(cis)
    w=model.pair_bias.weight[0]
    return ((a[i]*b[j]+b[i]*a[j]).sum(-1)/(2*math.sqrt(model.rank)) +w[0]*cis+w[1]*torch.log1p(dist/1000)+w[2]*bb)

def objective(model,z,target,chunk=65536):
    i,j,p=target; _,a,b=model._projections(z); norm=model._lognorm(a,b)
    # KL(p||q) = sum p log p - sum p S + logsumexp(S) sum p.
    # All zero pairs still in exact full-domain denominator. No floor or sampling.
    val=norm.double()*p.sum()+(p*p.log()).sum()
    for start in range(0,len(p),chunk):
        stop=min(len(p),start+chunk)
        def f(a,b,start=start,stop=stop):
            return (p[start:stop]*sparse_scores(model,a,b,i[start:stop],j[start:stop]).double()).sum()
        val=val-checkpoint(f,a,b,use_reentrant=False) if torch.is_grad_enabled() else val-f(a,b)
    return val
