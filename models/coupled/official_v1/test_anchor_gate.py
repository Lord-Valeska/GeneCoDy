import pytest
import torch
from .anchor_gate import anchor_metrics

def need(ok,msg):
    if not bool(ok): raise RuntimeError(msg)

def fixture():
    x=torch.tensor([2.,0.]); d=torch.tensor([[2.3283064365386963e-10,0.],[0.,0.]])
    a=torch.tensor([50.,0.]); b=torch.tensor([1.,1.]); u=torch.tensor(.9)
    h=dict(delta=d,H=u*a*torch.expm1(d[:,0])-x*b*torch.expm1(d[:,1]),A=a,B=b,u=u)
    k=dict(K=torch.zeros(3,128))
    return x,h,k

def test_rounding_scale_accepted():
    x,h,k=fixture(); m=anchor_metrics(x,h,k,2,need)
    assert m['pass_delta'] and m['pass_H'] and m['pass_K'] and m['H_nonzero']==1

def test_nontrivial_delta_rejected():
    x,h,k=fixture(); h['delta'][0,0]=1e-5
    assert not anchor_metrics(x,h,k,2,need)['pass_delta']

def test_nontrivial_H_rejected():
    x,h,k=fixture(); h['H'][0]=.001
    assert not anchor_metrics(x,h,k,2,need)['pass_H']

def test_zero_gross_exact():
    x,h,k=fixture(); h['H'][1]=1e-20
    assert not anchor_metrics(x,h,k,2,need)['pass_H']

def test_K_exact():
    x,h,k=fixture(); k['K'][0,0]=1e-20
    assert not anchor_metrics(x,h,k,2,need)['pass_K']

def test_nan_rejected():
    x,h,k=fixture(); h['H'][0]=float('nan')
    with pytest.raises(RuntimeError,match='anchor finite'):anchor_metrics(x,h,k,2,need)
