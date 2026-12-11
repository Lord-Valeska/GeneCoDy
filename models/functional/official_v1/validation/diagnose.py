"""Real graph integration/forward tests. No fitting, no state changes to repo."""
import json, time, resource, sys, platform
from pathlib import Path
import numpy as np
import torch
from scipy.integrate import solve_ivp
from models.functional.official_v1.api import load_functional,BoundFunctionalField
from models.functional.official_v1.model import FunctionalField,M_CPM,K_CPM
from models.functional.official_v1.inputs import need

def quant(x):return dict(zip(['min','p10','median','p90','p99','max'],map(float,np.quantile(np.asarray(x),[0,.1,.5,.9,.99,1]))))
def write(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def diag(repo,out):
    out=Path(out);out.mkdir(exist_ok=True,parents=True);torch.set_num_threads(1);torch.set_default_dtype(torch.float64);torch.use_deterministic_algorithms(True)
    torch.manual_seed(0); inp,gated=load_functional(repo,True); s=inp.progress(); src=inp.src.numpy(); dst=inp.dst.numpy(); loops=src==dst
    deg=np.bincount(dst[~loops],minlength=2000);raw=inp.raw
    summary={'environment':{'torch':torch.__version__,'python':sys.version,'platform':platform.platform(),'threads':torch.get_num_threads()},'shape':[len(src),inp.meta.shape[1]],'edge_counts':inp.counts,'in_degree':quant(deg),'out_degree':quant(np.bincount(src[~loops],minlength=2000)),'evidence_rank':int(np.linalg.matrix_rank(inp.e.numpy())),'trrust_present_zero_sign':int(((raw[:,6]==1)&(raw[:,7]==0)).sum()),'expression_all':quant(np.stack([inp.expression(k).numpy() for k in range(190)]).ravel()),'window_progress':s.tolist(),'gap_delta':float(s[126]-s[125]),'diagnostics':[],'ode':[]}
    write(out/'diagnostics.json',summary)
    for attention in (True,False):
        torch.manual_seed(0); model=BoundFunctionalField(inp,attention); ref=FunctionalField(29,attention);ref.load_state_dict(model.field.state_dict()); n=sum(p.numel() for p in model.parameters());need(n==(5572 if attention else 5507),'parameter count');need(all(p.requires_grad for p in model.parameters()),'frozen parameters')
        # Preserve untrained initialization only for repeatability, outside repo.
        np.savez(out/f'init_{attention}.npz',**{k:v.detach().numpy() for k,v in model.field.state_dict().items()})
        with torch.no_grad():
            for k in (0,63,125,126,189):
                x=model.validate_initial(inp.expression(k)); start=time.perf_counter();a=model.components(x); elapsed=time.perf_counter()-start;b=ref(x,inp.meta,inp.src,inp.dst,inp.e)
                for key in a:need(torch.isfinite(a[key]).all(),'nonfinite '+key);torch.testing.assert_close(a[key],b[key],rtol=1e-12,atol=1e-10)
                msg=a['msg'].numpy(); l=np.bincount(dst[loops],weights=msg[loops],minlength=2000);r=np.bincount(dst[~loops],weights=msg[~loops],minlength=2000)
                np.testing.assert_allclose(a['L'].numpy(),l,rtol=1e-12,atol=1e-9);np.testing.assert_allclose(a['R'].numpy(),r,rtol=1e-12,atol=1e-9)
                need((a['F'][x==0]>=-1e-9).all() and (a['msg'][x[inp.src]==0]==0).all(),'zero state condition')
                ratio=a['R'].abs().numpy()/np.maximum(a['I'].abs().numpy(),1e-12)
                bins={f'{lo}-{hi-1}':{'n':int(((deg>=lo)&(deg<hi)).sum()),'ratio':quant(ratio[(deg>=lo)&(deg<hi)]) if ((deg>=lo)&(deg<hi)).any() else None} for lo,hi in [(0,10),(10,30),(30,100),(100,300),(300,1000),(1000,2001)]}
                summary['diagnostics'].append({'attention':attention,'k':k,'params':n,'forward_s':elapsed,'F':quant(a['F'].numpy()),'I':quant(a['I'].numpy()),'L':quant(a['L'].numpy()),'R':quant(a['R'].numpy()),'effective_score':quant((a['a']*a['b']).numpy()),'known_sign_agreement':float(np.mean(np.sign(a['b'].numpy()[raw[:,7]!=0])==raw[raw[:,7]!=0,7])),'degree_bins':bins,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
                write(out/'diagnostics.json',summary)
            for x in (torch.zeros(2000), torch.cat((torch.tensor([M_CPM]),torch.zeros(1999))), torch.full((2000,),M_CPM/2000)):
                a=model.components(x);need(torch.isfinite(a['F']).all() and (a['F'][x==0]>=-1e-9).all(),'N1');
                if x.sum()==M_CPM:need(a['F'].sum()<=1e-7,'N2')
        x=inp.expression(95).requires_grad_(); start=time.perf_counter(); f=model(0.,x); f.square().mean().backward();elapsed=time.perf_counter()-start
        need(x.grad is not None and torch.isfinite(x.grad).all() and all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters()),'backward')
        summary['diagnostics'].append({'attention':attention,'backward_case':95,'forward_backward_s':elapsed,'parameter_grad_norm':float(torch.sqrt(sum(p.grad.square().sum() for p in model.parameters()))),'state_grad_norm':float(x.grad.norm()),'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss});write(out/'diagnostics.json',summary)
        # Single field, no restart within an interval, no observed endpoint matching. No claim of learned trajectory.
        for k in (0,125):
            x0=inp.expression(k).numpy(); ends=[]
            for rt,at in ((1e-7,1e-7),(1e-9,1e-9)):
                calls=0
                def fun(t,x):
                    nonlocal calls
                    calls+=1;need(calls<=768,'NFE budget exceeded; report BLOCKED, no retries')
                    with torch.no_grad():
                        z=model(t,torch.from_numpy(x));need(torch.isfinite(z).all(),'nonfinite solver field');return z.numpy()
                try:
                    sol=solve_ivp(fun,(s[k],s[k+1]),x0,method='DOP853',rtol=rt,atol=at,t_eval=np.linspace(s[k],s[k+1],9));need(sol.success and sol.y.shape==(2000,9),'solver failed');need(np.isfinite(sol.y).all() and sol.y.min()>=-1e-5 and sol.y.sum(axis=0).max()<=M_CPM+1e-5,'integration domain');ends.append(sol.y[:,-1]);summary['ode'].append({'attention':attention,'k':k,'rtol':rt,'atol':at,'nfe':calls,'min_x':float(sol.y.min()),'max_mass':float(sol.y.sum(axis=0).max()),'status':'PASS'});write(out/'diagnostics.json',summary)
                except Exception as err:
                    summary['ode'].append({'attention':attention,'k':k,'rtol':rt,'atol':at,'nfe':calls,'status':'BLOCKED','error':str(err)});write(out/'diagnostics.json',summary);raise
            error=float(np.linalg.norm(ends[0]-ends[1])/max(1.,np.linalg.norm(ends[1])));summary['ode'].append({'attention':attention,'k':k,'endpoint_relative_l2':error});write(out/'diagnostics.json',summary);need(error<=1e-5,'solver convergence')
    summary['status']='PASS';write(out/'diagnostics.json',summary)
if __name__=='__main__':diag(Path(sys.argv[1]),Path(sys.argv[2]))
