import unittest, torch
from model import FunctionalField, metadata
class ModelTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(0); self.n=5; self.d=29; self.M=100.; self.K=3.
        self.m=metadata(torch.tensor([1,2,1,3,4]),torch.tensor([0,1,0,1,0]),torch.tensor([1.,0.,1.,0.,0.],dtype=torch.float64),torch.linspace(0,1,5,dtype=torch.float64),torch.ones(5,dtype=torch.float64),2)
        self.src=torch.tensor([0,0,1,2,3]); self.dst=torch.tensor([0,2,2,3,1]); self.e=torch.zeros((5,8),dtype=torch.float64); self.e[:,5]=1
    def eval(self,model,x): return model(torch.tensor(x,dtype=torch.float64),self.m,self.src,self.dst,self.e,self.M,self.K)
    def test_counts(self):
        for a in [False,True]:
            model=FunctionalField(self.d,a); self.assertEqual(sum(p.numel() for p in model.parameters()),160*self.d+932-(0 if a else 65))
    def test_domain(self):
        for a in [False,True]:
            m=FunctionalField(self.d,a)
            for x in [[0]*5,[0,10,20,0,70],[100,0,0,0,0],[1,2,3,4,5]]:
                o=self.eval(m,x); f=o['F']; self.assertTrue(torch.isfinite(f).all()); self.assertTrue((f[torch.tensor(x)==0]>=-1e-12).all()); self.assertTrue(torch.allclose(f,o['I']+o['L']+o['R'])); self.assertEqual(o['L'][1:].abs().sum().item(),0.)
                if sum(x)==100: self.assertLessEqual(f.sum().item(),1e-12)
                self.assertEqual(o['msg'][torch.tensor(x)[self.src]==0].abs().sum().item(),0.)
    def test_gradients(self):
        m=FunctionalField(self.d); o=self.eval(m,[1,2,3,4,5]); o['F'].square().sum().backward(); self.assertTrue(all(p.grad is not None and torch.isfinite(p.grad).all() for p in m.parameters()))
    def test_permutation(self):
        m=FunctionalField(self.d); x=torch.arange(5,dtype=torch.float64); p=torch.tensor([2,4,0,1,3]); inv=torch.argsort(p); a=m(x,self.m,self.src,self.dst,self.e,self.M,self.K)['F']; b=m(x[p],self.m[p],inv[self.src],inv[self.dst],self.e,self.M,self.K)['F']; self.assertTrue(torch.allclose(a[p],b))
    def test_opposite_sign_and_rank_switch(self):
        # Explicit constructive witness, same receiver/evidence, distinct source metadata.
        m=FunctionalField(self.d); x=torch.tensor([5.,5.,5.,1.,1.],dtype=torch.float64)
        with torch.no_grad():
            for p in m.parameters(): p.zero_()
            # source TF at index 1; receiver r at d+1; source r at 0
            m.edge[0].weight[0,1]=2; m.edge[0].bias[0]=-1; m.signed.weight[0,0]=1
        o=m(x,self.m,self.src,self.dst,self.e,self.M,self.K); self.assertGreater(o['msg'][1].item(),0); self.assertLess(o['msg'][2].item(),0)
        # A pair of nonlinear hidden units allows receiver-dependent ranking; witness via r and TF.
        with torch.no_grad():
            for p in m.parameters(): p.zero_()
            m.edge[0].weight[0,1]=4; m.edge[0].weight[0,self.d+1]=8; m.edge[0].bias[0]=-4
            m.edge[0].weight[1,1]=4; m.edge[0].weight[1,self.d+1]=8; m.edge[0].bias[1]=-8
            m.gate.weight[0,0]=1; m.gate.weight[0,1]=-1
        lo=x.clone(); hi=x.clone(); lo[2]=0.; hi[2]=30.
        a=m(lo,self.m,self.src,self.dst,self.e,self.M,self.K)['a']; b=m(hi,self.m,self.src,self.dst,self.e,self.M,self.K)['a']
        self.assertGreater(a[1].item(),a[2].item()); self.assertLess(b[1].item(),b[2].item())
if __name__=='__main__': unittest.main()
