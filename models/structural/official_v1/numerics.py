"""G09E4 approved M3 integration/monitoring primitives. No optimizer or training entrypoint.
Explicit fixed reference substeps are diagnostic only; actual training requires maxstep=.02.
"""
import math
import torch
from torch.utils.checkpoint import checkpoint
M=1e6

def need(x,msg):
    if not bool(x): raise RuntimeError(msg)

def check_domain(x,z):
    need(torch.isfinite(x).all() and torch.isfinite(z).all() and (x>=0).all() and x.sum()<=M,'stage outside domain')

def rk4(model, xs, cs, times, *, maxstep=.02, fixed=None, step_checkpoint=False, stats=None, trace=False, monitor=None):
    need(len(times)==6 and all(math.isfinite(t) for t in times) and all(a<b for a,b in zip(times,times[1:])),'M3 times')
    x,z=model.initial(xs,cs,times); ref=model.reference();check_domain(x,z); states=[(x,z)]
    if monitor is not None:
        need(not step_checkpoint,'monitor cannot run during checkpoint replay');monitor(-1,-1,0,times[0],x,z)
    if stats is not None:stats.update(steps=[],rhs_calls=0,min_stage_x=None,max_stage_mass=None,max_rate_step=None)
    if trace:need(stats is not None,'trace requires stats');stats['accepted_states']=[]
    for interval,(a,b) in enumerate(zip(times,times[1:])):
        n=fixed if fixed is not None else math.ceil((b-a)/maxstep); h=(b-a)/n
        if stats is not None: stats['steps'].append(n)
        for sub in range(n):
            def step(x,z,r0,r1,h=h,t=a,interval=interval,sub=sub):
                def rhs(x,z,stage):
                    check_domain(x,z);d=model.components(x,z,(r0,r1));dx,dz=d['dx'],d['dz']
                    need(torch.isfinite(dx).all() and torch.isfinite(dz).all(),'nonfinite RHS')
                    if stats is not None and not step_checkpoint and x.numel():
                        with torch.no_grad():
                            lo=float(x.min());mass=float(x.sum());stats['min_stage_x']=lo if stats['min_stage_x'] is None else min(lo,stats['min_stage_x']);stats['max_stage_mass']=mass if stats['max_stage_mass'] is None else max(mass,stats['max_stage_mass'])
                            if 'B' in d and 'delta' in d:
                                rate=float(h*(d['B']*d['delta'][:,1].exp()).max());stats['max_rate_step']=rate if stats['max_rate_step'] is None else max(rate,stats['max_rate_step'])
                    if monitor is not None:monitor(interval,sub,stage,t+(sub+[0,.5,.5,1][stage-1])*h,x,z)
                    return dx,dz
                a,p=rhs(x,z,1);b,q=rhs(x+h*a/2,z+h*p/2,2);c,r=rhs(x+h*b/2,z+h*q/2,3);d,w=rhs(x+h*c,z+h*r,4)
                xx=x+h*(a+2*b+2*c+d)/6;zz=z+h*(p+2*q+2*r+w)/6;check_domain(xx,zz);return xx,zz
            if step_checkpoint and torch.is_grad_enabled():x,z=checkpoint(step,x,z,*ref,use_reentrant=False)
            else:x,z=step(x,z,*ref)
            if monitor is not None:monitor(interval,sub,5,a+(sub+1)*h,x,z)
            if stats is not None:stats['rhs_calls']+=4
            if trace:
                with torch.no_grad():stats['accepted_states'].append({'time':a+(sub+1)*h,'z_rms':float(z.double().square().mean().sqrt()),'z_absmax':float(z.abs().max()),'x_min':float(x.min()) if x.numel() else None})
        states.append((x,z))
    return states

def blocks(field):
    for a in range(0,field.n,field.block):yield a,min(a+field.block,field.n)

@torch.no_grad()
def diag(field,z):
    _,a,b=field._projections(z);norm=field._lognorm(a,b);alpha=[];mass=dm=entropy=0.;mx=-1.;mxpair=None;dmax=-1.;di=None
    for st,en in blocks(field):
        s=field._scores(a,b,st,en);i=torch.arange(st,en,device=z.device)[:,None];j=torch.arange(field.n,device=z.device)[None,:]
        lq=s-norm;q=lq.exp();upper=q.masked_fill(i>j,0);off=q.masked_fill(i==j,0)
        alpha.append((field.n/2)*off.sum(1));mass+=float(upper.sum(dtype=torch.float64));entropy-=float((upper.double()*lq.double()).sum());d=q[torch.arange(en-st,device=z.device),torch.arange(st,en,device=z.device)];dm+=float(d.sum(dtype=torch.float64))
        v,idx=upper.flatten().max(0);v=float(v)
        if v>mx:mx=v;ii=int(idx);mxpair=[st+ii//field.n,ii%field.n]
        v,idx=d.max(0);v=float(v)
        if v>dmax:dmax=v;di=st+int(idx)
    al=torch.cat(alpha);k=int(al.argmax());need(abs(mass-1)<=2e-5,'contact mass');return {'mass':mass,'entropy':entropy,'effective_pairs':math.exp(entropy),'qmax':mx,'pair':mxpair,'diag_mass':dm,'diag_max':dmax,'diag_node':di,'alpha_max':float(al[k]),'alpha_node':k,'alpha_mean':float(al.mean()),'z_absmax':float(z.abs().max()),'z_rowmax':float(z.norm(dim=1).max())}

def watch(d):
    # Provisional training audit alerts, not selection thresholds or proven stability bounds.
    return {'collapse':d['qmax']>=.9 or d['effective_pairs']<=10,
            'concentration_warning':d['qmax']>=.01 or d['effective_pairs']<=100000,
            'strength_warning':d['alpha_max']>=100}
def summarize(rows):
    result={}
    for kind in ('accepted','trial'):
        seq=[r for r in rows if (r['stage'] in (0,5))==(kind=='accepted')]
        if not seq:raise RuntimeError('missing trace category')
        result[kind]={'count':len(seq),'qmax':max(r['qmax'] for r in seq),'min_effective_pairs':min(r['effective_pairs'] for r in seq),'max_alpha':max(r['alpha_max'] for r in seq),'alerts':{k:sum(watch(r)[k] for r in seq) for k in watch(seq[0])}}
    return result

def decision(summary,grad,points):
    values=[grad]+[v for seq in points.values() for v in seq]
    if not all(math.isfinite(v) for v in values):return 'STOP',['nonfinite']
    if summary and any(s['alerts']['collapse'] for s in summary.values()):return 'STOP',['collapse']
    flags=[]
    if summary:
        flags.extend(k for k in ('concentration_warning','strength_warning') if any(s['alerts'][k] for s in summary.values()))
    if grad>10:flags.append('gradient_warning')
    if any(v>10 for v in points.get('S',[])):flags.append('structural_KL_warning')
    return ('AUDIT' if flags else 'UPDATE'),flags
def rel(a,b,floor):return float((a-b).double().norm()/max(float(b.double().norm()),floor))

def group_metrics(grads,groups):
    return {k:float(torch.cat([grads[i].detach().double().reshape(-1) for i in ids]).norm()) for k,ids in groups.items()}

def grad_compare(a,b,groups,floor):
    out={}
    for k,ids in groups.items():
        x=torch.cat([a[i].double().reshape(-1) for i in ids]);y=torch.cat([b[i].double().reshape(-1) for i in ids]);out[k]={'relative':rel(x,y,floor),'reference_norm':float(y.norm()),'abs':float((x-y).norm())}
    return out
