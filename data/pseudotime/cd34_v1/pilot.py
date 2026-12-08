#!/usr/bin/env python3
"""Closed Scanpy RNA DPT pilot and targeted FH inventory. No Hi-C computation."""
import csv,json,os,re,sys,hashlib,subprocess,traceback
from pathlib import Path
import numpy as np,h5py,scipy
from scipy.linalg import eigh
from scipy.spatial.distance import cdist
from scipy.sparse.csgraph import connected_components
from scipy.stats import rankdata,spearmanr,kendalltau
from previous_audit import RNA,ROOT,PKG,EXPECTED,sha,decode,stable,table,require,read_csr_row,group_all_cells
LIBS=['CD-0722-1','CD-0722-2','CD-0722-4']; TYPES=['HSC','MPP','MLP','B-NK','LMPP','MEP']
OUT=Path(sys.argv[1]) if __name__=='__main__' and len(sys.argv)>1 else None

def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def git():return [subprocess.check_output(['git','-C',str(ROOT),*a],text=True) for a in [['rev-parse','HEAD'],['status','--porcelain=v1','--untracked-files=all']]]
def pca(x,p):
    z=x-x.mean(0); sd=z.std(0); z=z[:,sd>0]/sd[sd>0]; require(z.shape[1]>=p,'PCA panel too small');np.clip(z,-10,10,out=z);z-=z.mean(0)
    v,u=eigh(z@z.T,subset_by_index=[len(z)-p,len(z)-1]);require(np.all(v>0),'PCA rank');return u[:,::-1]*np.sqrt(v[::-1])
def diffusion(pc,k):
    import scanpy as sc
    import anndata as ad
    require(sc.__version__=='1.10.2','required Scanpy 1.10.2; no automatic substitution')
    require(len(pc)>k,'k')
    obj=ad.AnnData(X=np.asarray(pc,dtype=np.float64))
    obj.obsm['X_pilot_pca']=np.asarray(pc,dtype=np.float64)
    sc.pp.neighbors(obj,n_neighbors=k,use_rep='X_pilot_pca',metric='euclidean',method='umap',random_state=0)
    mask=obj.obsp['connectivities'].toarray()>0
    nc,_=connected_components(obj.obsp['connectivities'],directed=False)
    sc.tl.diffmap(obj,n_comps=10,random_state=0)
    return obj,mask,int(nc)
def normalize_root(dist):
    mx=dist.max();require(mx>0 and np.isfinite(mx),'zero/invalid DPT');return dist/mx

def fit(raw,rows,p=5,k=30):
    import scanpy as sc
    n=raw.sum(1);require(np.all(n>0),'RNA zero depth');panel=(raw>0).mean(0)>.1;pc=pca(np.log1p(raw[:,panel]*1e4/n[:,None]),p)
    obj,mask,nc=diffusion(pc,k);labels=np.array([r['cell_type'] for r in rows]);lib=np.array([r['library'] for r in rows]);h=np.flatnonzero(labels=='HSC');require(len(h)>0,'no HSC');result={'cells':len(rows),'panel_size':int(panel.sum()),'pcs':p,'k':k,'components':nc,'eigenvalues':obj.uns['diffmap_evals'].tolist(),'root_rule':'HSC medoid in input PC space'}
    if nc!=1:return result,None,panel,mask,{}
    def medoid(ix):return int(ix[np.argmin(cdist(pc[ix],pc[ix]).mean(1))])
    r=medoid(h);roots={'pooled_HSC_medoid':r}
    for l in LIBS:
        hl=h[lib[h]==l]
        if len(hl):roots[l]=medoid(hl)
    rt={}
    for key,i in roots.items():
        obj.uns['iroot']=i;sc.tl.dpt(obj,n_dcs=10,n_branchings=0)
        t=np.asarray(obj.obs['dpt_pseudotime'],dtype=float).copy()
        require(np.all(np.isfinite(t)) and np.all(t>=0) and np.isclose(t[i],0) and np.isclose(t.max(),1),'invalid Scanpy DPT')
        rt[key]=t
    tau=rt['pooled_HSC_medoid'];result['root_ids']={key:rows[i]['author_cell_id'] for key,i in roots.items()};result['orientation_ok']=bool(np.median(tau[labels=='B-NK'])>np.median(tau[h]));return result,tau,panel,mask,rt
def corr(a,b):
    x=float(spearmanr(a,b).statistic);y=float(kendalltau(a,b).statistic);return {'spearman':x if np.isfinite(x) else None,'kendall':y if np.isfinite(y) else None}
def summaries(t,rows):
    ret=[]
    for l in ['ALL']+LIBS:
        for y in TYPES:
            a=np.array([t[i] for i,r in enumerate(rows) if r['cell_type']==y and (l=='ALL' or r['library']==l)])
            if len(a):ret.append({'library':l,'type':y,'n':len(a),'q25':float(np.quantile(a,.25)),'median':float(np.median(a)),'q75':float(np.quantile(a,.75))})
    return ret
def depth_test(t,depth,rows):
    x=np.log(depth.astype(float));y=t.copy();groups=[]
    for l in LIBS:
        for typ in TYPES[:4]:
            ids=np.array([i for i,r in enumerate(rows) if r['library']==l and r['cell_type']==typ],int)
            if len(ids):x[ids]-=x[ids].mean();y[ids]-=y[ids].mean();groups.append(ids)
    den=np.dot(x,x)
    if den==0:return {'slope':None,'permutation_p':None}
    val=float(np.dot(x,y)/den);rng=np.random.default_rng(42061);extreme=0
    for _ in range(999):
        a=y.copy()
        for g in groups:a[g]=rng.permutation(y[g])
        extreme+=abs(np.dot(x,a)/den)>=abs(val)
    return {'slope_per_log_depth':val,'permutation_p_descriptive':(1+extreme)/1000}
def inventory(roots,cohort,max_entries=300000):
    """Filename discovery, bounded; no binary loading, no symlink traversal, no adoption."""
    hits=[]; dirs=[];errors=[];seen=0;trunc=False;keys={r['author_cell_id'] for r in cohort};exact='pca_dna-fh-g1_cd_complete_hg38_filtered_500kb.csv'
    for root in roots:
        if not root.is_dir():errors.append('ABSENT_ROOT '+str(root));continue
        for base,ds,fs in os.walk(root,followlinks=False,onerror=lambda e:errors.append(str(e))):
            ds[:]=sorted(d for d in ds if d not in {'.git','__pycache__','node_modules','.cache'} and not Path(base,d).is_symlink());seen+=len(ds)+len(fs)
            if seen>max_entries:trunc=True;break
            for n in ds:
                if re.search(r'fast[-_ ]?higashi|^fh$',n,re.I):dirs.append(str(Path(base,n)))
            for name in sorted(fs):
                p=Path(base,name);lo=name.lower();ctx=str(p).lower();is_fh=lo==exact or bool(re.search(r'fast[-_ ]?higashi|dna[-_]fh|embed_l2_norm_correct_coverage_fh|(^|[_-])fh([_.-]|$)',lo)) or (bool(re.search(r'fast[-_ ]?higashi|(?:^|/)fh(?:/|[_-])',ctx)) and bool(re.search(r'embed|pca|config|manifest|cell|readme|log|run|train|index|barcode|metadata|result|report',lo)))
                if not is_fh or p.is_symlink():continue
                if len(hits)>=1000:trunc=True;break
                try:
                    size=p.stat().st_size;row={'path':str(p),'bytes':size,'sha256':None,'verdict':'PROVENANCE_UNVERIFIED','explicit_author_filename':lo==exact,'mmg_path_flag':bool(re.search(r'mmg|gjepa|jepa',ctx))}
                    if size<=256*1024**2 and p.suffix.lower() in {'.csv','.tsv','.npy','.npz','.pkl','.h5','.h5ad','.json','.yaml','.yml','.txt','.md','.pt','.py','.sh','.log','.ipynb'}:row['sha256']=sha(p)
                    if size<=64*1024**2 and p.suffix.lower() in {'.csv','.tsv'}:
                        with p.open(encoding='utf-8-sig',newline='') as f:
                            reader=csv.reader(f,delimiter=',' if p.suffix.lower()=='.csv' else '\t');head=next(reader,[]);counts=0;match=set();dups=0
                            for rr in reader:
                                counts+=1
                                for key in set(rr)&keys:
                                    dups+=key in match;match.add(key)
                            row.update(header=head[:200],rows=counts,exact_author_key_matches=len(match),duplicate_key_matches=dups)
                    if len(hits)<200 and size<=128*1024 and p.suffix.lower() in {'.json','.yaml','.yml','.md','.txt','.log','.py','.sh'} and re.search(r'config|manifest|readme|run|train|report|fast[-_ ]?higashi',lo):
                        lines=p.read_text(encoding='utf-8',errors='replace').splitlines()
                        row['provenance_lines']=[{'line':i+1,'text':line[:500]} for i,line in enumerate(lines) if re.search(r'fast[-_ ]?higashi|embed|resolution|rank|cell|barcode|500kb|500000|coverage|imput|chromosome|cd34|cd-0722',line,re.I)][:30]
                    hits.append(row)
                except Exception as e:errors.append(str(p)+': '+str(e))
            if trunc:break
        if trunc:break
    return {'roots':[str(r) for r in roots],'entries_seen':seen,'truncated':trunc,'errors':errors[:1000],'matching_dirs':dirs[:1000],'hits':hits,'status':'HITS_REQUIRE_REVIEW' if hits else 'NO_HITS_IN_SCANNED_SCOPE'}
def main(o):
    o.mkdir(parents=True,exist_ok=False);before=git();dump(o/'git_before.json',before)
    for p,h in EXPECTED.items():require(sha(p)==h,'input SHA '+str(p))
    rows=sorted(table(PKG/'cohort.tsv'),key=lambda r:r['author_cell_id']);group_all_cells(rows)
    import scanpy as sc, anndata as ad
    require(sc.__version__=='1.10.2','required Scanpy 1.10.2; no automatic substitution')
    dump(o/'scanpy_environment.json',{'executable':sys.executable,'python':sys.version,'scanpy':sc.__version__,'anndata':ad.__version__,'numpy':np.__version__,'scipy':scipy.__version__})
    with h5py.File(RNA,'r') as f:
        X=f['X'];obs=f['obs'];ids=decode(f['var']['gene_id']);bars=decode(obs['barcode']);gsms=decode(obs['gsm']);require(tuple(X.attrs['shape'])==(27619,27565) and len(ids)==len(set(ids))==27565 and all(stable(g) for g in ids),'RNA schema');require(len(set(map(stable,ids)))==27565,'stable RNA IDs')
        arr=[]
        for r in rows:
            i=int(r['rna_row0']);require(bars[i]==r['well_pair'] and gsms[i]==r['rna_gsm'],'RNA join');arr.append(read_csr_row(X,i,len(ids)))
        raw=np.stack(arr);dump(o/'rna_schema.json',{'root_keys':list(f),'obs_keys':list(obs),'var_keys':list(f['var']),'uns_keys':list(f['uns']) if 'uns' in f else [],'layers':list(f['layers']) if 'layers' in f else [],'dtype':str(X['data'].dtype),'UMI_provenance':'UNKNOWN pending source review'})
    sel=np.array([r['candidate_trajectory']=='1' for r in rows]);target=[r for r,m in zip(rows,sel) if m];Y=raw[sel];require(len(target)==621,'target');require(np.all(raw.sum(1)>0),'zero depth');ds=[]
    for l in LIBS:
        for typ in TYPES:
            a=raw[[i for i,r in enumerate(rows) if r['library']==l and r['cell_type']==typ]];depth=a.sum(1);nz=a[a>0];ds.append({'library':l,'type':typ,'n':len(a),'depth_quantiles':np.quantile(depth,[0,.25,.5,.75,1]).tolist(),'detected_genes_median':float(np.median((a>0).sum(1))),'nonzero_fraction_1':float((nz==1).mean()),'nonzero_fraction_2':float((nz==2).mean()),'max_count':float(nz.max())})
    dump(o/'rna_depth.json',ds);base,t,panel,_,rt=fit(Y,target);dump(o/'baseline.json',base);(o/'rna_panel.txt').write_text('\n'.join(stable(g) for g,m in zip(ids,panel) if m)+'\n'); diag={'baseline_valid':t is not None,'settings':[],'roots':{},'refits':[]}
    if t is not None:
        dump(o/'baseline_strata.json',summaries(t,target));diag['RNA_depth']=depth_test(t,Y.sum(1),target)
        hd=[r for l in LIBS for r in table(PKG/(l+'_cells.tsv'))]; hmap={r['author_cell_id']:r for r in hd}; require(len(hd)==len(hmap)==837 and sum(int(r['nuclear_pairs']) for r in hd)==201220533,'Hi-C depth evidence'); require(all(hmap[r['author_cell_id']]['library']==r['library'] and hmap[r['author_cell_id']]['well_pair']==r['well_pair'] for r in rows),'Hi-C depth join'); diag['HiC_depth']=depth_test(t,np.array([int(hmap[r['author_cell_id']]['nuclear_pairs']) for r in target]),target)
        for name,tt in rt.items():diag['roots'][name]={**corr(t,tt),'max_displacement':float(np.max(np.abs(t-tt))),'orientation_ok':bool(np.median(tt[[r['cell_type']=='B-NK' for r in target]])>np.median(tt[[r['cell_type']=='HSC' for r in target]]))}
        # Private candidate output is returned for reproducible downstream review; never external/public.
        with (o/'candidate_coordinate.tsv').open('w') as f:
            w=csv.writer(f,delimiter='\t');w.writerow(['author_cell_id','tau','rho']);rho=(rankdata(t)-1)/(len(t)-1);w.writerows((r['author_cell_id'],float(a),float(b)) for r,a,b in zip(target,t,rho))
        for p,k in [(5,20),(10,30),(10,20)]:
            v,tt,_,_,_=fit(Y,target,p,k);diag['settings'].append({**v,'comparison':corr(t,tt) if tt is not None else None})
        rng=np.random.default_rng(42061);strata=[[i for i,r in enumerate(target) if r['library']==l and r['cell_type']==typ] for l in LIBS for typ in TYPES[:4]]
        refits=[('LOLO_'+l,np.array([i for i,r in enumerate(target) if r['library']!=l])) for l in LIBS]
        for b in range(6):refits.append((f'SUB_{b}',np.sort(np.concatenate([rng.choice(g,int(np.floor(.9*len(g))),replace=False) for g in strata]))))
        for name,ix in refits:
            v,tt,_,_,_=fit(Y[ix],[target[i] for i in ix]);diag['refits'].append({'name':name,**v,'comparison':corr(t[ix],tt) if tt is not None else None})
    v,_,_,mask,_=fit(raw,rows);type_idx=np.array([TYPES.index(r['cell_type']) for r in rows]);mix=np.zeros((6,6),int)
    a,b=np.nonzero(mask);np.add.at(mix,(type_idx[a],type_idx[b]),1);dump(o/'topology_837.json',{'type_order':TYPES,'symmetric_neighbor_arc_counts':mix.tolist(),'fit':v,'note':'Descriptive adjacency mixing, not PAGA or branch evidence.'});dump(o/'diagnostics.json',diag)
    require(git()==before,'git changed');require(all(sha(p)==h for p,h in EXPECTED.items()),'input changed');dump(o/'summary.json',{'status':'G04C1_R2_RNA_EVIDENCE_RETURNED','candidate_scalar_connected':t is not None,'orientation_ok':base.get('orientation_ok'),'cells':837,'target':621,'versions':{'python':sys.version,'numpy':np.__version__,'h5py':h5py.__version__,'scipy':scipy.__version__},'no_permanent_partition':True});print('G04C1_R2_RNA_EVIDENCE_RETURNED 837 621')
if __name__=='__main__':main(OUT)
