import unittest, types, torch, numpy as np
from models.functional.official_v1.api import BoundFunctionalField
from models.functional.official_v1.model import FunctionalField,M_CPM,K_CPM
from teacher import fixture

class BindingTests(unittest.TestCase):
    def test_reference(self):
        m,src,dst,e,ic,off=fixture(0); inputs=types.SimpleNamespace(meta=m,src=src,dst=dst,e=e)
        for attention in (True,False):
            torch.manual_seed(0); field=BoundFunctionalField(inputs,attention)
            ref=FunctionalField(m.shape[1],attention);ref.load_state_dict(field.field.state_dict())
            x=ic[0].clone().requires_grad_(); y=x.detach().clone().requires_grad_()
            a=field.components(x); b=ref(y,m,src,dst,e,M_CPM,K_CPM)
            for k in a:torch.testing.assert_close(a[k],b[k],rtol=0,atol=0)
            a['F'].square().sum().backward(); b['F'].square().sum().backward()
            torch.testing.assert_close(x.grad,y.grad,rtol=0,atol=0)
            for p,q in zip(field.field.parameters(),ref.parameters()):torch.testing.assert_close(p.grad,q.grad,rtol=0,atol=0)
            self.assertTrue(all(p.requires_grad for p in field.parameters()))
            self.assertFalse(any(k in field.state_dict() for k in ('meta','src','dst','e')))
            torch.testing.assert_close(field(0.,x),field(1.,x),rtol=0,atol=0)
    def test_initial(self):
        m,src,dst,e,ic,off=fixture(0); f=BoundFunctionalField(types.SimpleNamespace(meta=m,src=src,dst=dst,e=e))
        f.validate_initial(ic[0]);
        for x in [torch.full_like(ic[0],-1),torch.full_like(ic[0],M_CPM),torch.full_like(ic[0],float('nan'))]:
            with self.assertRaises(RuntimeError):f.validate_initial(x)
    def test_ode_multihop(self):
        # analytic chain, independent test of integration not a fitted graph claim
        from scipy.integrate import solve_ivp
        sol=solve_ivp(lambda t,x:[0,x[0]-x[1],x[1]-x[2],x[2]-x[3]],(0,.5),[1,0,0,0],rtol=1e-10,atol=1e-12,method='DOP853')
        self.assertTrue(sol.success);self.assertGreater(sol.y[3,-1],0)
        self.assertAlmostEqual(sol.y[3,-1],1-np.exp(-.5)*(1+.5+.5**2/2),places=10)
if __name__=='__main__':unittest.main()
