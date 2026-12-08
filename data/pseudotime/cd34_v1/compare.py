#!/usr/bin/env python3
"""Fixed G04C2 candidate comparison. No data selection or coordinate approval."""
import sys,csv,json
from pathlib import Path
import numpy as np,h5py
from scipy.spatial.distance import cdist
from scipy.stats import rankdata
from previous_audit import RNA,PKG,EXPECTED,sha,table,require,decode,stable,read_csr_row,group_all_cells
from pilot import LIBS,TYPES,pca,diffusion,corr,summaries,depth_test,git,dump
FH_SHA='fde959bcec414f2145c9933d54abb8af60983a27c1b8276c049a49cf0ceffb9d'
ROOT_ID='CD-0722-1_B10,E4'

def get_fh(rows):
    require(sha(PKG/'fh.npz')==FH_SHA,'FH hash');m=table(PKG/'fh_manifest.tsv')
    with np.load(PKG/'fh.npz',allow_pickle=False) as f:
        x=f['embeddings'];ids=f['cell_ids'].tolist();require(x.shape==(837,64) and np.isfinite(x).all(),'FH shape/finite');require(len(set(ids))==837 and ids==[r['author_cell_id'] for r in m],'FH row order');require(set(ids)=={r['author_cell_id'] for r in rows},'FH cohort');require(str(f['embedding_key'])=='embed_l2_norm_correct_coverage_fh' and int(f['good_qc_num'])==837 and int(f['rank'])==64,'FH metadata');require(np.max(np.abs(np.linalg.norm(x,axis=1)-1))<1e-5,'FH norm'); d={k:i for i,k in enumerate(ids)}
    return x[[d[r['author_cell_id']] for r in rows]]

def fh_pc(x,p=2):
    z=x-x.mean(0);u,s,_=np.linalg.svd(z,full_matrices=False);require(s[p-1]>0,'FH rank');return u[:,:p]*s[:p]
def rna_pc(y,p=5):
    n=y.sum(1);require(np.all(n>0),'RNA zero depth');panel=(y>0).mean(0)>.1;return pca(np.log1p(y[:,panel]*1e4/n[:,None]),p),panel

def scale(x):
    return float(np.sqrt(np.mean(np.sum((x-x.mean(0))**2,axis=1))))
def joint(r,h,balanced):
    sr,sh=scale(r),scale(h);require(sr>0 and sh>0,'zero block scale');return np.column_stack((r/sr,h/sh)) if balanced else np.column_stack((r,h))

def gap_stats(t):
    a=np.sort(t);i=int(np.argmax(np.diff(a)));return {'max_gap':float(a[i+1]-a[i]),'gap_endpoints':[float(a[i]),float(a[i+1])],'equal_width_10_counts':np.histogram(t,bins=np.linspace(0,1,11))[0].tolist()}
def root_ix(pc,rows):
    h=np.flatnonzero([r['cell_type']=='HSC' for r in rows]);return int(h[np.argmin(cdist(pc[h],pc[h]).mean(1))])
def dpt(obj,i):
    import scanpy as sc
    obj.uns['iroot']=int(i);sc.tl.dpt(obj,n_dcs=10,n_branchings=0);t=np.asarray(obj.obs['dpt_pseudotime'],float).copy();require(np.isfinite(t).all() and np.isclose(t[i],0) and np.isclose(t.max(),1) and np.all(t>=0),'invalid DPT');return t

def mixing(mask,rows):
    labels=np.array([TYPES.index(r['cell_type']) for r in rows]);a,b=np.nonzero(mask);counts=np.zeros((6,6),int);np.add.at(counts,(labels[a],labels[b]),1);d=counts.sum(1);exp=np.outer(d,d)/max(1,d.sum());ratio=np.divide(counts,exp,out=np.zeros_like(exp),where=exp>0);return {'type_order':TYPES,'symmetric_arc_counts':counts.tolist(),'degree_product_ratio':ratio.tolist(),'note':'descriptive configuration-style mixing; not PAGA or branch proof'}

def build(y,h):
    r,_=rna_pc(y);s=fh_pc(h);return {'RNA':(r,30),'FH':(s,20),'JOINT_RAW':(joint(r,s,False),30),'JOINT_BALANCED':(joint(r,s,True),30)}, {'RNA_rms':scale(r),'FH_rms':scale(s),'raw_RNA_squared_distance_fraction':scale(r)**2/(scale(r)**2+scale(s)**2)}

def evaluate(y,h,rows,common=True):
    blocks,scales=build(y,h);ids=[r['author_cell_id'] for r in rows];rr=root_ix(blocks['RNA'][0],rows);res={};coords={};dc={}
    if common:require(ids[rr]==ROOT_ID,'RNA root regression')
    for name,(pc,k) in blocks.items():
        obj,mask,nc=diffusion(pc,k);d={'components':nc,'root_id':ids[rr],'eigenvalues':obj.uns['diffmap_evals'].tolist(),'mixing':mixing(mask,rows)};res[name]=d
        if nc!=1:continue
        t=dpt(obj,rr);coords[name]=t;dc[name]=np.asarray(obj.obsm['X_diffmap'][:,1:3],float).copy();d['strata']=summaries(t,rows);d['gaps']=gap_stats(t);d['root_alternatives']={}
        if common:
            candidates={'native_HSC_medoid':root_ix(pc,rows)}
            for l in LIBS:
                ix=np.flatnonzero([r['cell_type']=='HSC' and r['library']==l for r in rows]);candidates[l]=int(ix[np.argmin(cdist(pc[ix],pc[ix]).mean(1))])
            for key,j in candidates.items():
                u=dpt(obj,j);d['root_alternatives'][key]={'id':ids[j],**corr(t,u),'max_abs_displacement':float(np.max(np.abs(t-u))), 'strata':summaries(u,rows)}
            d['depth_RNA']=depth_test(t,y.sum(1),rows)
    return res,coords,dc,scales

def main(out):
    import scanpy as sc
    require(sc.__version__=='1.10.2','Scanpy version');out.mkdir(exist_ok=False);before=git();require(all(sha(p)==v for p,v in EXPECTED.items()),'protected hash');rows=sorted(table(PKG/'cohort.tsv'),key=lambda r:r['author_cell_id']);group_all_cells(rows);h=get_fh(rows)
    with h5py.File(RNA,'r') as f:
        X=f['X'];ids=decode(f['var']['gene_id']);bars=decode(f['obs']['barcode']);gsms=decode(f['obs']['gsm']);require(tuple(X.attrs['shape'])==(27619,27565) and len(ids)==len(set(ids))==27565 and all(stable(g) for g in ids) and len(set(map(stable,ids)))==27565,'RNA schema');a=[]
        for r in rows:
            i=int(r['rna_row0']);require(bars[i]==r['well_pair'] and gsms[i]==r['rna_gsm'],'RNA join');a.append(read_csr_row(X,i,len(ids)))
        y=np.stack(a)
    sel=np.array([r['candidate_trajectory']=='1' for r in rows]);tar=[r for r,m in zip(rows,sel) if m];Y=y[sel];H=h[sel];require(len(tar)==621,'target');p,pan=rna_pc(Y);require([stable(g) for g,m in zip(ids,pan) if m]==(PKG/'rna_r2_panel.txt').read_text().splitlines(),'RNA panel regression')
    res,t,dc,scales=evaluate(Y,H,tar);old={r['author_cell_id']:float(r['tau']) for r in table(PKG/'rna_r2.tsv')};require(set(old)=={r['author_cell_id'] for r in tar},'RNA coordinate IDs');old=np.array([old[r['author_cell_id']] for r in tar]);require('RNA' in t,'RNA disconnected');delta=float(np.max(np.abs(t['RNA']-old)));require(delta<=1e-4,'RNA R2 DPT regression');
    hd={r['author_cell_id']:r for l in LIBS for r in table(PKG/(l+'_cells.tsv'))};require(len(hd)==837 and sum(int(r['nuclear_pairs']) for r in hd.values())==201220533,'Hi-C depth');depth=np.array([int(hd[r['author_cell_id']]['nuclear_pairs']) for r in tar]);
    for name,v in t.items():res[name]['depth_HiC']=depth_test(v,depth,tar)
    dump(out/'primary.json',{'results':res,'block_scales':scales,'RNA_R2_max_abs':delta,'pairwise':{a+'__'+b:corr(t[a],t[b]) for i,a in enumerate(t) for b in list(t)[i+1:]}})
    with (out/'coordinates.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t');names=list(t);ranks={k:(rankdata(v)-1)/(len(v)-1) for k,v in t.items()};w.writerow(['author_cell_id','library','cell_type']+[f'{k}_{s}' for k in names for s in ['tau','rho','DC1','DC2']]);w.writerows([r['author_cell_id'],r['library'],r['cell_type']]+[x for k in names for x in [t[k][i],ranks[k][i],*dc[k][i]]] for i,r in enumerate(tar))
    # Full cohort descriptive topology; no 837-cell target pseudotime.
    b,_=build(y,h);top={}
    for name,(pc,k) in b.items():
        obj,m,nc=diffusion(pc,k);top[name]={'components':nc,'eigenvalues':obj.uns['diffmap_evals'].tolist(),'mixing':mixing(m,rows)}
    dump(out/'topology_837.json',top)
    # Temporary LOLO sensitivity: refit preprocessing/PCs on retained rows; FH embedding fixed.
    refs=[]
    for l in LIBS:
        ix=np.flatnonzero([r['library']!=l for r in tar]);s,v,_,_=evaluate(Y[ix],H[ix],[tar[i] for i in ix],False);refs.append({'left_out':l,'n':len(ix),'comparison':{k:corr(t[k][ix],v[k]) for k in t.keys()&v.keys()},'components':{k:d['components'] for k,d in s.items()}})
    dump(out/'refits.json',refs);require(git()==before and all(sha(p)==v for p,v in EXPECTED.items()),'protected state changed');dump(out/'summary.json',{'status':'G04C2_EVIDENCE_RETURNED','cells':621,'complete_coordinates':list(t),'no_permanent_partition':True,'scientific_coordinate_approved':False});print('G04C2_EVIDENCE_RETURNED',len(tar),len(t))
if __name__=='__main__':main(Path(sys.argv[1]))
