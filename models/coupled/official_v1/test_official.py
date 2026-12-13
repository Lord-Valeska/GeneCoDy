import torch, pytest
from types import SimpleNamespace
from models.functional.official_v1.api import BoundFunctionalField
from models.structural.official_v1.api import build
from .core import Coupled,M

def fixture(active=True):
    torch.manual_seed(107); m=torch.rand(5,28,dtype=torch.float64);fm=torch.rand(3,29,dtype=m.dtype)
    f=BoundFunctionalField(SimpleNamespace(meta=fm,src=torch.tensor([0,1,1]),dst=torch.tensor([1,1,2]),e=torch.rand(3,8,dtype=m.dtype)))
    s=build((m,torch.tensor([1,1,1,1,2]),torch.arange(5,dtype=m.dtype)*500000,torch.tensor([[0,1,2],[1,2,3]])),block=3,recompute=False)
    c=Coupled(f,s,100.,100.)
    if active:
        with torch.no_grad():
            for l in (c.h[-1],c.k[-1]): l.weight.normal_(0,.01)
    x=torch.tensor([80.,120.,40.],dtype=m.dtype);z=torch.randn(5,128,dtype=m.dtype)*.2
    i,j=torch.triu_indices(5,5); p=torch.rand(len(i),dtype=m.dtype);p/=p.sum()
    return c,x,z,[(i,j,p)]*3,[0.,.01,.025,.04,.055,.075]

def test_anchor_and_masks():
    c,x,z,_,_=fixture();ref=c.reference();d=c.components(x,z,ref)
    assert sum(p.numel() for m in (c.h,c.k) for p in m.parameters())==45250
    assert torch.count_nonzero(c.components(x,z*0,ref)['H'])==0
    assert torch.count_nonzero(c.components(x*0,z,ref)['K'])==0
    assert torch.count_nonzero(d['K'][3:])==0
    assert torch.equal(c.components(x,z,ref,False,False)['dx'],d['F'])
    assert torch.equal(c.components(x,z,ref,False,False)['dz'],d['G'])
    assert torch.count_nonzero(d['H']) and torch.count_nonzero(d['K'])
    assert torch.allclose(d['F'],d['u']*d['A']-x*d['B'],rtol=1e-12,atol=1e-10)

def test_faces():
    c,x,z,_,_=fixture();ref=c.reference()
    for xx in [x*0,torch.tensor([0.,80.,100.],dtype=x.dtype),*torch.eye(3,dtype=x.dtype)*M]:
        d=c.components(xx,z,ref)['dx'];assert (d[xx==0]>=0).all()
        if xx.sum()==M:assert d.sum()<=0

def test_zero_init():
    c,x,z,_,_=fixture(False);d=c.components(x,z,c.reference());assert torch.count_nonzero(d['H'])==torch.count_nonzero(d['K'])==0
    grads=torch.autograd.grad(d['H'].sum()+d['K'].sum(),[c.h[-1].weight,c.k[-1].weight]);assert all(g.norm()>0 for g in grads)

def test_cross_grad_and_mass():
    c,x,z,_,_=fixture();x.requires_grad_();z.requires_grad_();d=c.components(x,z,c.reference())
    assert torch.autograd.grad(d['H'].sum(),z,retain_graph=True)[0].norm()>0
    assert torch.autograd.grad(d['K'].sum(),x,retain_graph=True)[0].norm()>0
    for key in ['G','K']:
        _,v=torch.autograd.functional.jvp(lambda zz:c.structural.field.contact_dense(zz)/M,z,d[key]);assert abs(v.triu().sum())<1e-10

def test_reference_gradient():
    c,x,z,_,_=fixture();pp=list(c.parameters())
    def calc(hoist):
        ref=c.reference() if hoist else None
        ds=[c.components(x+i,z+i*.001,ref if hoist else c.reference()) for i in (0,1)]
        l=sum(d['H'].square().mean()+d['K'].square().mean() for d in ds)
        return torch.autograd.grad(l,pp,allow_unused=True)
    for a,b in zip(calc(True),calc(False)):
        if a is None:assert b is None
        else:assert torch.allclose(a,b,rtol=1e-9,atol=1e-10)

def test_m3_and_backward():
    c,x,z,ctx,t=fixture();a=c.rollout([x]*3,ctx,t); b=c.rollout([x,x+1,x+2],ctx,t)
    assert all(torch.equal(y,v) and torch.equal(w,u) for (y,w),(v,u) in zip(a,b))
    with pytest.raises(RuntimeError):c.rollout([x]*2,ctx,t)
    with pytest.raises(RuntimeError):c.rollout([x]*3,ctx[:2],t)
    with pytest.raises(RuntimeError):c.rollout([x]*3,ctx,t[::-1])
    (a[-1][0].square().mean()+a[-1][1].square().mean()).backward()
    for mod in (c.h,c.k,c.functional,c.structural.encoder,c.structural.field):
        assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in mod.parameters())
        assert sum(p.grad.norm() for p in mod.parameters())>0
    with torch.no_grad():
        b=c.rollout([x]*3,ctx,t,2);d=c.rollout([x]*3,ctx,t,4)
        for p in (a,b):
            assert (p[-1][0]-d[-1][0]).norm()/d[-1][0].norm()<=1e-3
            assert (p[-1][1]-d[-1][1]).norm()/d[-1][1].norm()<=1e-3
            assert (c.structural.field.contact_dense(p[-1][1])-c.structural.field.contact_dense(d[-1][1])).abs().triu().sum()/M<=.005
