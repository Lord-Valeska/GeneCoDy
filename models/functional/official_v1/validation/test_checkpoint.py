"""Archived fitted toy weights are verification-only; never load into production model."""
import io, zipfile, unittest
from pathlib import Path
import numpy as np
import torch
from teacher import fixture
from models.functional.official_v1.model import FunctionalField
class CheckpointTest(unittest.TestCase):
    def test_fitted_r1_against_independent_numpy(self):
        base=Path(__file__).resolve().parents[1]; d=base/'evidence' if (base/'evidence').exists() else base/'provenance'
        archive=d/'GeneCoDy_G09B_R1_results_v1.zip';prefix='GeneCoDy_G09B_R1_results_v1/results/recovery/weights/'
        m,s,t,e,ic,_=fixture(0);x=ic[0];M=120.;K=4.
        for attention,kind in [(True,'gated'),(False,'plain')]:
            with zipfile.ZipFile(archive) as z,np.load(io.BytesIO(z.read(prefix+f'derivative_T2_s0_{kind}_six_IC.npz')),allow_pickle=False) as a:
                w={k:a[k].copy() for k in a.files}
            f=FunctionalField(30,attention);f.load_state_dict({k:torch.from_numpy(v) for k,v in w.items()},strict=True)
            with torch.no_grad():o=f(x,m,s,t,e,M,K)
            v,m,s,t,e=x.numpy(),m.numpy(),s.numpy(),t.numpy(),e.numpy()
            lin=lambda a,n:a@w[n+'.weight'].T+w[n+'.bias']
            u=1-v.sum()/M;h=np.column_stack((v/(v+K),m));psi=v*v/(v*v+K*K)
            rates=np.logaddexp(0,lin(np.tanh(lin(m,'intrinsic.0')),'intrinsic.2'));beta=K*rates[:,0];gamma=rates[:,1]
            z=np.tanh(lin(np.concatenate((h[s],h[t],e),axis=1),'edge.0'));b=lin(z,'signed').ravel();a=1/(1+np.exp(-lin(z,'gate').ravel())) if attention else np.ones_like(b)
            P=K*np.maximum(b,0)*psi[s]*a;D=np.maximum(-b,0)*psi[s]*a;msg=u*P-v[t]*D;L=np.zeros(len(v));R=L.copy();mask=s==t;np.add.at(L,t[mask],msg[mask]);np.add.at(R,t[~mask],msg[~mask]);I=u*beta-v*gamma
            for k,y in dict(F=I+L+R,I=I,L=L,R=R,b=b,a=a,P=P,D=D,msg=msg,beta=beta,gamma=gamma,u=u).items():np.testing.assert_allclose(o[k].numpy(),y,rtol=1e-11,atol=1e-11)
            # restore torch fixture for next candidate
            m,s,t,e,ic,_=fixture(0)
if __name__=='__main__':unittest.main()
