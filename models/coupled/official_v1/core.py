"""G09D2 candidate: explicit M3 state/within-derivative coupling, no training policy."""
import math
import torch
from torch import nn
from models.functional.official_v1.model import M_CPM as M

def need(ok, msg):
    if not bool(ok): raise RuntimeError(msg)

class Coupled(nn.Module):
    def __init__(self, functional, structural, cx, cf):
        super().__init__(); self.functional=functional; self.structural=structural
        self.n=len(functional.meta); sf=structural.field; self.N=len(sf.meta)
        need(sf.d==128 and functional.meta.shape==(self.n,29) and sf.meta.shape==(self.N,28) and self.n<=self.N,'axes')
        need(math.isfinite(cx) and cx>0 and math.isfinite(cf) and cf>0,'positive scales')
        need(functional.meta.dtype==sf.meta.dtype and functional.meta.device==sf.meta.device,'native dtype/device')
        self.register_buffer('scales',sf.meta.new_tensor([cx,cf]))
        self.h=nn.Sequential(nn.Linear(287,64),nn.Tanh(),nn.Linear(64,2)).to(sf.meta)
        self.k=nn.Sequential(nn.Linear(286,64),nn.Tanh(),nn.Linear(64,128)).to(sf.meta)
        for layer in (self.h[-1],self.k[-1]): nn.init.zeros_(layer.weight); nn.init.zeros_(layer.bias)
    def ffeatures(self,x,F): return torch.stack((x/self.scales[0],F/self.scales[1]),dim=-1)
    def sfeatures(self,z,G): return torch.cat((z[:self.n],G[:self.n]),-1)
    def reference(self):
        # Current weights, no detach; recomputed at each rollout. Same native operators.
        x=self.functional.meta.new_zeros(self.n); z=self.structural.field.meta.new_zeros((self.N,128))
        return (self.ffeatures(x,self.functional.components(x)['F']),self.sfeatures(z,self.structural.field.components(z)['G']))
    def components(self,x,z,ref,enable_h=True,enable_k=True):
        f=self.functional.components(x); F=f['F']; G=self.structural.field.components(z)['G']
        vf=self.ffeatures(x,F); vs=self.sfeatures(z,G); vf0,vs0=ref
        A=f['beta']+torch.zeros_like(x).index_add(0,self.functional.dst,f['P'])
        B=f['gamma']+torch.zeros_like(x).index_add(0,self.functional.dst,f['D'])
        def h(s):return self.h(torch.cat((vf,s,self.functional.meta),-1)).tanh()
        def k(v):return self.k(torch.cat((vs,v,self.structural.field.meta[:self.n]),-1)).tanh()
        delta=h(vs)-h(vs0) if enable_h else x.new_zeros((self.n,2))
        H=f['u']*A*torch.expm1(delta[:,0])-x*B*torch.expm1(delta[:,1])
        kg=k(vf)-k(vf0) if enable_k else z.new_zeros((self.n,128))
        K=torch.cat((kg,z.new_zeros((self.N-self.n,128))),0)
        return dict(F=F,G=G,H=H,K=K,dx=F+H,dz=G+K,A=A,B=B,u=f['u'],delta=delta)
    def initial(self, RNA_context, contact_context,times):
        need(len(RNA_context)==len(contact_context)==3 and len(times)==6 and all(math.isfinite(t) for t in times) and all(b>a for a,b in zip(times,times[1:])),'strict M3')
        for x in RNA_context: self.functional.validate_initial(x)
        # RNA observations 1 and 2 are supervision only, never initializer inputs.
        return RNA_context[0],self.structural.encoder(contact_context,list(times[:3]))
    def rollout(self,RNA_context,contact_context,times,substeps=None,enable_h=True,enable_k=True,*,stats=None):
        need(substeps is None or (type(substeps)==int and substeps>0),'substeps')
        x,z=self.initial(RNA_context,contact_context,times); ref=self.reference(); states=[(x,z)]
        def domain(x,z):
            need(torch.isfinite(x).all() and torch.isfinite(z).all() and (x>=0).all() and x.sum()<=M,'RK4 stage outside domain')
        def rhs(x,z,h):
            domain(x,z); d=self.components(x,z,ref,enable_h,enable_k)
            need(torch.isfinite(d['dx']).all() and torch.isfinite(d['dz']).all(),'nonfinite RHS')
            if stats is not None:
                with torch.no_grad():
                    stats['max_rate_step']=max(stats.get('max_rate_step',0.),float(h*(d['B']*d['delta'][:,1].exp()).max()))
                    stats['rhs_calls']=stats.get('rhs_calls',0)+1
            return d['dx'],d['dz']
        domain(x,z)
        for t,u in zip(times,times[1:]):
            n=math.ceil((u-t)/.02) if substeps is None else substeps
            h=(u-t)/n
            for _ in range(n):
                a,p=rhs(x,z,h); b,q=rhs(x+h*a/2,z+h*p/2,h); c,r=rhs(x+h*b/2,z+h*q/2,h); d,w=rhs(x+h*c,z+h*r,h)
                x=x+h*(a+2*b+2*c+d)/6; z=z+h*(p+2*q+2*r+w)/6; domain(x,z)
            states.append((x,z))
        return states
