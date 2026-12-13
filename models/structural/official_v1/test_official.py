import torch
from .api import build, trajectory, observation_loss
from pathlib import Path

def fixture():
    torch.manual_seed(19); n=8; m=torch.rand(n,28,dtype=torch.float64);ch=torch.tensor([1]*4+[2]*4);mid=torch.arange(n,dtype=m.dtype)*500000;bb=torch.tensor([[0,1,2,4,5,6],[1,2,3,5,6,7]]); i,j=torch.triu_indices(n,n);ts=[]
    for k in range(6):
        p=torch.rand(len(i),dtype=m.dtype);p=p/p.sum();ts.append((i,j,p))
    return (m,ch,mid,bb),ts,[0.,.01,.02,.04,.06,.08]

def test_obs():
    meta,targets,t=fixture(); sys=build(meta,block=4,recompute=False);z=trajectory(sys,targets[:3],t);assert len(z)==6
    ls,l=observation_loss(sys,targets[:3],t,targets); assert torch.equal(ls.mean(),l);assert torch.isfinite(l)
    l.backward();assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in sys.parameters())
    assert sum(p.grad.norm() for p in sys.encoder.parameters())>0
    assert sum(p.grad.norm() for p in sys.field.parameters())>0
    q=sys.field.contact_dense(z[-1])/1e6;assert torch.allclose(q,q.T);assert torch.allclose(q.triu().sum(),q.new_tensor(1.))
    a=trajectory(sys,targets[:3],t); b=trajectory(sys,targets[:3],t);assert all(torch.equal(x,y) for x,y in zip(a,b))

def test_reference_schema():
    p=Path(__file__).parent/'reference/OBS_M3_step1080.pt'; sd=torch.load(p,map_location='cpu',weights_only=True);assert len(sd)==35
    m=sd['field.meta'];c=sd['field.chrom'];d=sd['field.mid'];b=sd['field.backbone'];assert m.shape==(9756,28) and b.shape==(2,9732)
    sys=build((m,c,d,b));sys.load_state_dict(sd,strict=True);assert all(torch.isfinite(x).all() for x in sd.values());assert all(p.requires_grad for p in sys.parameters())

def test_fixed_m3():
    import pytest
    meta,targets,t=fixture();sys=build(meta,block=4,recompute=False)
    with pytest.raises(RuntimeError):trajectory(sys,targets[:2],t)
    with pytest.raises(RuntimeError):trajectory(sys,targets[:3],list(reversed(t)))
