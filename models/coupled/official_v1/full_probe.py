"""One pinned full-scale M3 diagnostic; no optimizer or checkpoint output."""
import argparse, json, time, hashlib, math
from pathlib import Path
import numpy as np
import torch
from models.functional.official_v1.api import load_functional
from models.structural.official_v1.api import build
from models.structural.official_v1.core import objective
from data.node.official_v1.api import NodeObservations
from data.edge.official_v1.api import EdgeObservations
from data.population.official_v1.api import load_rna, RNA, rna_aggregate
from models.coupled.official_v1.core import Coupled, need, M
from .anchor_gate import anchor_metrics

N=9756; NG=2000; P=N*(N+1)//2

def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def decode(p):
    p=np.asarray(p,dtype=np.int64); j=((np.sqrt(8*p+1)-1)/2).astype(np.int64);i=p-j*(j+1)//2
    need(np.all((0<=i)&(i<=j)&(j<N)) and np.array_equal(j*(j+1)//2+i,p),'pair decode');return i,j

def metadata(repo,device):
    node=NodeObservations(repo);edge=EdgeObservations(repo);cat=node.structural_categorical();con=node.structural_continuous();rows=edge.A.nodes
    need(cat.shape==(N,2) and con.shape==(N,2) and len(rows)==N,'node metadata shape')
    need(np.array_equal(cat[:,0],np.r_[np.zeros(NG),np.ones(N-NG)]) and np.all((cat[:,1]>=1)&(cat[:,1]<=24)),'node type/chromosome')
    need([r['gene_id'] for r in rows[:NG]]==list(node.gene_id),'gene identity map')
    chrom=np.array([int(r['chrom'][3:]) if r['chrom'][3:].isdigit() else {'X':23,'Y':24}[r['chrom'][3:]] for r in rows]);need(np.array_equal(chrom,cat[:,1]),'chromosome mismatch')
    mid=np.array([sum(json.loads(r['fragments_json'])[0])/2 for r in rows],dtype=np.float64)
    bb=np.sort(np.asarray(edge.A.backbone,dtype=np.int64));need(bb.shape==(9732,) and np.all(np.diff(bb)>0),'backbone axes');i,j=decode(bb);need(np.all(i<j) and np.all(chrom[i]==chrom[j]),'backbone')
    probe=np.unique(np.r_[0,P-1,bb[:8],bb[-8:],np.linspace(0,P-1,101,dtype=np.int64)])
    pi,pj=decode(probe);attr=edge.structural_static(probe);cis=chrom[pi]==chrom[pj]
    need(np.array_equal(attr['pair_id'],probe) and np.array_equal(attr['cis'],cis) and np.array_equal(attr['backbone'],np.isin(probe,bb)),'canonical pair metadata')
    need(np.array_equal(attr['genomic_distance_bp'][cis],np.abs(mid[pi[cis]]-mid[pj[cis]])) and np.isnan(attr['genomic_distance_bp'][~cis]).all(),'canonical distance metadata')
    meta=np.column_stack((np.eye(2)[cat[:,0]],np.eye(24)[cat[:,1]-1],con))
    t=lambda a,d:torch.as_tensor(a,dtype=d,device=device)
    return (t(meta,torch.float32),t(chrom,torch.long),t(mid,torch.float32),t(np.stack((i,j)),torch.long)),edge,node

@torch.no_grad()
def contact_stats(field,z,velocities=(),other=None):
    # Exact upper domain, blockwise, no dense matrix. Double accumulation of mass/derivative.
    _,a,b=field._projections(z);norm=field._lognorm(a,b)
    if other is not None:_,ao,bo=field._projections(other);no=field._lognorm(ao,bo)
    sums=[0.,0.]; moments=[[0.,0.] for _ in velocities]
    for st in range(0,field.n,field.block):
        en=min(field.n,st+field.block); i=torch.arange(st,en,device=z.device)[:,None];j=torch.arange(field.n,device=z.device)[None,:];mask=i<=j
        q=(field._scores(a,b,st,en)-norm).exp().masked_fill(~mask,0).double();sums[0]+=float(q.sum())
        if other is not None:
            qo=(field._scores(ao,bo,st,en)-no).exp().masked_fill(~mask,0).double();sums[1]+=float((q-qo).abs().sum())
        for k,v in enumerate(velocities):
            da,db=v.split(field.rank,-1)
            ds=(da[st:en]@b.T+a[st:en]@db.T+db[st:en]@a.T+b[st:en]@da.T)/(2*math.sqrt(field.rank)); ds=ds.double();moments[k][0]+=float((q*ds).sum());moments[k][1]+=float((q*ds.square()).sum())
    result={'mass':sums[0],'contact_L1':sums[1],'velocity':[]};need(abs(sums[0]-1)<=2e-5,'contact mass')
    for mean,second in moments:
        # Independent second pass below is used to measure sum of J_D v directly.
        result['velocity'].append({'mean_dscore':mean,'fisher_variance':max(0.,second-mean*mean),'sum_dq':0.})
    if velocities:
        for st in range(0,field.n,field.block):
            en=min(field.n,st+field.block);i=torch.arange(st,en,device=z.device)[:,None];j=torch.arange(field.n,device=z.device)[None,:]
            q=(field._scores(a,b,st,en)-norm).exp().masked_fill(i>j,0).double()
            for k,v in enumerate(velocities):
                da,db=v.split(field.rank,-1);ds=(da[st:en]@b.T+a[st:en]@db.T+db[st:en]@a.T+b[st:en]@da.T)/(2*math.sqrt(field.rank));result['velocity'][k]['sum_dq']+=float((q*(ds.double()-moments[k][0])).sum())
        for k,v in enumerate(result['velocity']):need(abs(v['sum_dq'])<=2e-5*max(1.,abs(moments[k][0])),'contact tangent mass')
    return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args();repo=args.repo.resolve();out=args.out;log=out/'full_probe.jsonl'
    def emit(stage,**kw):
        with log.open('a') as f:f.write(json.dumps({'stage':stage,**kw},allow_nan=False)+'\n')
        print(stage,flush=True)
    torch.manual_seed(0);torch.set_num_threads(2);torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    need(torch.cuda.is_available() and torch.cuda.device_count()==1,'GPU UUID isolation');device=torch.device('cuda:0');need('H100' in torch.cuda.get_device_name(0),'expected H100')
    emit('gpu',name=torch.cuda.get_device_name(0),torch=torch.__version__,device=str(device))
    rna_hash=sha(RNA);emit('RNA_source_before',sha256=rna_hash,path=str(RNA))
    fi,f=load_functional(repo,attention=True);f=f.to(device=device,dtype=torch.float32)
    meta,e,node=metadata(repo,device);need(tuple(fi.gene_id)==tuple(node.gene_id),'functional structural correspondence')
    s=build(meta,block=256,recompute=True);base=repo/'models/structural/official_v1';sd=torch.load(base/'reference/OBS_M3_step1080.pt',map_location='cpu',weights_only=True)
    for key,value in s.state_dict().items():
        # Exact reconciliation of all static checkpoint buffers before loading.
        if key not in dict(s.named_parameters()):need(torch.equal(value.cpu(),sd[key]),'reference static mismatch '+key)
    s.load_state_dict(sd,strict=True);need(all(p.requires_grad for p in list(f.parameters())+list(s.parameters())),'frozen native weights')
    prov=base/'provenance';plan=json.loads((prov/'R2_plan.json').read_text());splits=json.loads((prov/'R1_calibration_splits.json').read_text());need(plan['offsets']==[0,4,8,12,16,20] and splits[0]['seed']==31200,'pinned plan')
    ks=[0,4,8,12,16,20];need(0 in plan['train'],'probe start')
    cells=e.P.cells;need([x['author_cell_id'] for x in cells]==[x['author_cell_id'] for x in e.A.cells],'paired cell identity')
    windows=splits[0]['windows'];allowed={i for k in plan['train'] for j in plan['offsets'] for i in plan['windows'][str(k+j)]['A']};need(len(allowed)==197,'training cells')
    forbid=set(plan['test_temporal_cells'])|{i for w in plan['windows'].values() for i in w['B']};need(not allowed&forbid,'train leakage')
    members=[]
    for k in ks:
        a,b=windows[str(k)]['A1'],windows[str(k)]['A2'];full=e.P.membership(k)[0];need(not set(a)&set(b) and set(a)|set(b)==set(plan['windows'][str(k)]['A']) and set(a+b)<=set(full) and set(a+b)<=allowed,'panel membership');members.append((a,b))
    inp=set(i for a,b in members[:3] for i in a);tar=set(i for a,b in members for i in b);need(not inp&tar,'input target cell leakage')
    ids=sorted(inp|tar);_,genes,selected,Y,depth=load_rna(repo,[cells[i] for i in ids]);need(tuple(genes)==tuple(fi.gene_id),'RNA axis');row={v:i for i,v in enumerate(ids)}
    def pair(ids):
        a=np.full(len(ids),1/len(ids));ii=[row[i] for i in ids];_,_,_,r=rna_aggregate(Y[ii],depth[ii],a);x=torch.tensor(M*r[selected],device=device,dtype=torch.float32)
        pp,_,_,eq,_,ws=e.A.population(ids,a,'C1');need(abs(ws-1)<1e-12 and abs(eq.sum()-1)<1e-10 and np.all(eq>0) and np.all(np.diff(pp)>0),'contact observation');i,j=decode(pp)
        return x,(torch.tensor(i,device=device),torch.tensor(j,device=device),torch.tensor(eq,device=device,dtype=torch.float64))
    ins=[pair(a) for a,b in members[:3]];targets=[pair(b) for a,b in members];xs=[x for x,c in ins];ctx=[c for x,c in ins];xt=[x for x,c in targets];ct=[c for x,c in targets];times=[float(fi.progress()[k]) for k in ks]
    need(all(abs(t-plan['windows'][str(k)]['s'])<1e-12 for k,t in zip(ks,times)),'clock mismatch')
    emit('paired_M3',windows=ks,times=times,cell_panels=[{'window':k,'A1':a,'A2':b} for k,(a,b) in zip(ks,members)],input_nnz=[len(p[0]) for p in ctx],target_nnz=[len(p[0]) for p in ct],RNA_source_sha256=rna_hash)
    # Diagnostic-only scales: RMS of precisely these three training-side observations and their native derivatives.
    with torch.no_grad():
        cx=float(torch.stack(xs).double().square().mean().sqrt());cf=float(torch.stack([f.components(x)['F'] for x in xs]).double().square().mean().sqrt())
    need(cx>0 and cf>0 and math.isfinite(cx) and math.isfinite(cf),'degenerate input scale');c=Coupled(f,s,cx,cf);emit('scales',cx=cx,cf=cf,cz=1.,cg=1.,scope='probe only; not G09E calibration',coupling_parameters=sum(p.numel() for m in (c.h,c.k) for p in m.parameters()))
    with torch.no_grad():
        x,z=c.initial(xs,ctx,times);ref=c.reference();d=c.components(x,z,ref);need(not d['H'].count_nonzero() and not d['K'].count_nonzero(),'zero init');
        # Deterministic nonzero diagnostic only; never saved as a trainable checkpoint.
        gen=torch.Generator(device=device).manual_seed(107)
        for l in (c.h[-1],c.k[-1]):l.weight.normal_(0,.001,generator=gen)
        ref=c.reference();d=c.components(x,z,ref);need(d['H'].norm()>0 and d['K'].norm()>0 and not d['K'][NG:].count_nonzero(),'active coupling')
        for rep in range(3):
            ha=c.components(x,z*0,ref); ka=c.components(x*0,z,ref)
            m=anchor_metrics(x,ha,ka,NG,need)
            emit('anchor_revalidation',rep=rep,**m)
            need(m['pass_delta'] and m['pass_H'] and m['pass_K'],'zero anchor FP32 bound')
        del ha,ka
        off=c.components(x,z,ref,False,False);need(torch.equal(off['dx'],off['F']) and torch.equal(off['dz'],off['G']) and torch.allclose(off['F'],d['F'],rtol=1e-5,atol=.01) and torch.allclose(off['G'],d['G'],rtol=1e-5,atol=1e-6),'mask decomposition')
        need(torch.allclose(d['F'],d['u']*d['A']-x*d['B'],rtol=1e-4,atol=0.02),'gross rate closure')
        for xx in (x*0,torch.nn.functional.one_hot(torch.tensor(0,device=device),NG).to(x)*M):
            dd=c.components(xx,z,ref)['dx'];need((dd[xx==0]>=0).all(),'zero face');need(xx.sum()!=M or dd.sum()<=0,'mass face')
        sv=torch.linalg.svdvals(z[NG:].double());emit('active_RHS',H_norm=float(d['H'].norm()),K_norm=float(d['K'].norm()),region_sigma_min=float(sv[-1]),region_sigma_max=float(sv[0]),contact=contact_stats(s.field,z,(d['G'],d['K'])))
        torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats();paths={}
        for sub in (1,2,4):
            st=time.perf_counter();stats={};paths[sub]=c.rollout(xs,ctx,times,sub,stats=stats);torch.cuda.synchronize();emit('rollout',substeps=sub,elapsed_s=time.perf_counter()-st,peak_bytes=torch.cuda.max_memory_allocated(),**stats)
        for sub in (1,2):
            for j,((xx,zz),(xr,zr)) in enumerate(zip(paths[sub],paths[4])):
                ex=float((xx-xr).norm()/xr.norm().clamp_min(1e-12));ez=float((zz-zr).norm()/zr.norm().clamp_min(1e-12));l1=contact_stats(s.field,zz,other=zr)['contact_L1'];emit('refinement',substeps=sub,index=j,x_rel=ex,z_rel=ez,contact_L1=l1);need(ex<=1e-3 and ez<=1e-3 and l1<=.005,'RK4 refinement')
    del paths,d,ref,off
    # One full M3 differentiable path. RNA normalized squared probe is NOT a proposed training objective.
    torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats();st=time.perf_counter();stats={};states=c.rollout(xs,ctx,times,1,stats=stats)
    probe=torch.stack([((x-y)/cx).square().mean() for (x,z),y in zip(states,xt)]).mean();kl=torch.stack([objective(s.field,z,t) for (x,z),t in zip(states,ct)]);loss=probe+kl.mean();need(torch.isfinite(loss),'finite probe');loss.backward();torch.cuda.synchronize()
    groups={}
    for name,mod in [('F',f),('G',s.field),('encoder',s.encoder),('H',c.h),('K',c.k)]:
        params=list(mod.parameters());need(all(p.requires_grad and p.grad is not None and torch.isfinite(p.grad).all() for p in params),'missing/nonfinite gradient '+name);groups[name]=float(torch.sqrt(sum(p.grad.detach().double().square().sum() for p in params)));need(groups[name]>0,'zero group gradient '+name)
    emit('backward',elapsed_s=time.perf_counter()-st,peak_bytes=torch.cuda.max_memory_allocated(),RNA_probe=float(probe.detach()),structural_KL=kl.detach().cpu().tolist(),grad_norm=groups,**stats)
    need(sha(RNA)==rna_hash,'RNA source changed');emit('RNA_source_after',sha256=rna_hash)
    emit('G09D2_FULL_PROBE_PASS',optimizer_updates=0,checkpoint_written=False)
if __name__=='__main__':main()
