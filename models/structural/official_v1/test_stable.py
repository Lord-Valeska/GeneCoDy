"""Official CPU regression of A3, dense formula and differentiated default solver."""
import unittest, math
import torch
from .core import DirectODE, StructuralODE
from .numerics import rk4, summarize, decision, diag
class StableTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(71)
        self.f=DirectODE(torch.randn(5,28,dtype=torch.float64),torch.tensor([1,1,1,2,2]),torch.arange(5,dtype=torch.float64)*1e6,torch.tensor([[0,1,3],[1,2,4]]),rank=64,block=2,recompute=True)
    def test_dense_rhs_gradient(self):
        f=self.f;z=torch.randn(5,128,dtype=torch.float64,requires_grad=True);p=[z]+[x for n,x in f.named_parameters() if not n.startswith('init_')]
        h,a,b=f._projections(z);score=f._scores(a,b,0,5);norm=torch.logsumexp(score.triu().masked_fill(torch.tril(torch.ones_like(score,dtype=torch.bool),-1),-torch.inf).flatten(),0)
        s=score.masked_fill(torch.eye(5,dtype=torch.bool),-torch.inf);alpha=2.5*(s-norm).exp().sum(1)
        expected=f.recv_c(h)*(4*torch.tanh(alpha/4))[:,None]*(s.softmax(1)@f.val_c(h));got=f.components(z)['contact']
        self.assertTrue(torch.allclose(expected,got,rtol=1e-10,atol=1e-10));self.assertLessEqual(float(got.abs().max()),4.)
        g=torch.autograd.grad(got.square().sum(),p,allow_unused=True);r=torch.autograd.grad(expected.square().sum(),p,allow_unused=True)
        for a,b in zip(g,r):self.assertTrue((a is None and b is None) or torch.allclose(a,b,rtol=1e-9,atol=1e-10))
        self.assertAlmostEqual(float(diag(f,z)['mass']),1.,places=12)
    def test_guard_and_monitor(self):
        class A:
            def __init__(self):self.p=torch.tensor(.3,requires_grad=True)
            def initial(self,x,c,t):return torch.tensor([2.]),torch.tensor([1.])
            def reference(self):return torch.tensor(0.),torch.tensor(0.)
            def components(self,x,z,r):return {'dx':-self.p*x,'dz':self.p*z}
        a=A();t=[0,.01,.03,.041,.05,.08];rows=[];stats={};monitor=lambda i,j,k,t,x,z:rows.append(dict(stage=k,qmax=.001,effective_pairs=1e6,alpha_max=3))
        x=rk4(a,[],[],t,stats=stats,monitor=monitor);g=torch.autograd.grad(x[-1][1].sum(),a.p)[0];y=rk4(a,[],[],t);h=torch.autograd.grad(y[-1][1].sum(),a.p)[0]
        self.assertTrue(torch.equal(g,h));self.assertEqual(len(rows),1+5*sum(math.ceil((b-a)/.02) for a,b in zip(t,t[1:])))
        self.assertEqual(decision(summarize(rows),1,{'S':[1]})[0],'UPDATE');self.assertEqual(decision(summarize(rows),11,{'S':[1]})[0],'AUDIT');rows[2]['qmax']=.9;self.assertEqual(decision(summarize(rows),1,{'S':[1]})[0],'STOP');self.assertEqual(decision(None,float('nan'),{})[0],'STOP')
