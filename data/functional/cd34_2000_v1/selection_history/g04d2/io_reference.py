#!/usr/bin/env python3
"""G04B1 locked read-only reference, RNA and graph diagnostic; no selection."""
import argparse,csv,gzip,hashlib,json,re,subprocess,sys
from collections import defaultdict
from pathlib import Path
import h5py,numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
ROOT=Path('/data/projects/VirtualGenome/GeneCoDy'); PKG=Path(__file__).resolve().parent
REF=ROOT/'data/reference/GRCh38.p14/gencode_v48'
RNA=Path('/data/data/rna_seq/human/normal/single_cell/blood/GSE238001_CD34/GSE238001_CD34_rnaseq_hg38.h5ad')
E113=Path('/data/data/pipelines/rna_h5ad_hg38/reference/genes_e113.tsv.gz')
GRAPH=ROOT/'data/functional/hwg_unified_v1/graph.h5'
EXPECTED={RNA:'02a03a8a7bc5312531e2a7af48afde964dc0c90a2612dd2957afd85bd9af369a',E113:'bc58d7aed9f89f7ebc08251237e04e8e860f1a12658100f0e413733e273f19fb',GRAPH:'f80328a9fdafd43049c43d5cae5207e4e6e6371530b3cdb81f1953e5cc63d5e0',ROOT/'data/HWG.h5ad':'4b08a94d9fa49a659b0b947a4e188664e3c158795267603c84a39d8a26fe2cbd',REF/'genes_v48.tsv':'fd46f5ada2260c6c6cd7125ac7977482ca98f874f5edba2b3b936a4e2219bbec',REF/'chrom.sizes':'4dbf90ea764f59b59aea0ab218efe35df77431325dc2fae2a3f85fe92791a71f',PKG/'cohort.tsv':'f8ab80158d3ff582d6472b604f2aa2850398275fd5f9a65aa2d8426ca339c07d',PKG/'membership.tsv':'1199de9458cd55cf1eff6a7356b706ed61adb44a28f5371fb00ed1bd36217cc5'}
GENE=re.compile(r'^(ENSG\d{11})(?:\.\d+)?$')
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def s(v):return v.decode('utf-8') if isinstance(v,bytes) else str(v)
def decode(a):
    if isinstance(a,h5py.Dataset):return [s(x) for x in a[:]]
    if 'mask' in a and 'values' in a:
        v=decode(a['values']); m=a['mask'][:]
        if len(v)!=len(m):raise ValueError('nullable length mismatch')
        return [None if flag else x for x,flag in zip(v,m)]
    if 'categories' in a and 'codes' in a:
        c=decode(a['categories']);return [None if i==-1 else c[i] for i in a['codes'][:]]
    raise ValueError('unsupported encoding: '+a.name)
def table(p,delim='\t'):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter=delim))
def stable(v):
    m=GENE.fullmatch(v or '');return m[1] if m else None
def write(p,rows,fields):
    with open(p,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter='\t');w.writeheader();w.writerows(rows)
def unique_map(rows,key):
    d={}
    for r in rows:
        k=key(r)
        if k in d:raise ValueError(f'duplicate key {k!r}')
        d[k]=r
    return d
def require(ok,msg):
    if not ok:raise ValueError(msg)
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def normchr(x):
    x=x.removeprefix('chr');return 'chrM' if x in ('M','MT') else 'chr'+x
def overlap(ann):
    groups=defaultdict(list); pairs=[]; shared=defaultdict(list)
    for g,(ch,a,b,st,*_) in ann.items():groups[ch].append((a,b,g,st))
    for ch,items in sorted(groups.items()):
        active=[]
        for a,b,g,st in sorted(items):
            active=[x for x in active if x[1]>a]
            for c,d,h,ht in active:
                lo=max(a,c);hi=min(b,d);require(hi>lo,'overlap')
                pairs.append({'gene_i':h,'gene_j':g,'chrom':ch,'overlap_bp':hi-lo,'same_strand':int(st==ht),'nested':int((c<=a and b<=d) or (a<=c and d<=b))})
                shared[g].append((lo,hi));shared[h].append((lo,hi))
            active.append((a,b,g,st))
    def union_len(v):
        end=-1;t=0
        for a,b in sorted(v):t+=max(0,b-max(a,end));end=max(end,b)
        return t
    return pairs,{g:union_len(v) for g,v in shared.items()}
def group_all_cells(rows):
    """Aggregate all frozen author-labelled cells; no held-out or half allocation."""
    libs={'CD-0722-1','CD-0722-2','CD-0722-4'}
    types={'HSC','MPP','LMPP','MEP','MLP','B-NK'}
    trajectory={'HSC','MPP','MLP','B-NK'}
    require(len(rows)==837 and len({r['author_cell_id'] for r in rows})==837 and len({int(r['rna_row0']) for r in rows})==837 and all(r['candidate_join_ok']=='1' for r in rows),'cohort')
    groups=defaultdict(list)
    for r in rows:
        require(r['library'] in libs and r['cell_type'] in types and r['candidate_trajectory']==str(int(r['cell_type'] in trajectory)),'cohort stratum or trajectory flag')
        require(0<=int(r['rna_row0'])<27619,'RNA row bounds')
        groups[(r['library'],r['cell_type'])].append(r)
    require(set(groups)=={(l,t) for l in libs for t in types},'18 full-cohort strata')
    require(sum(len(rs) for (_,ct),rs in groups.items() if ct in trajectory)==621,'trajectory count')
    return {k:sorted(rs,key=lambda r:r['author_cell_id']) for k,rs in sorted(groups.items())}
def suff(y,n):
    require(np.all(n>0),'zero RNA library total'); require(y.shape[0]==len(n),'RNA shape')
    y=y.astype(np.float64); n=n.astype(np.float64); logy=np.zeros_like(y); np.log(y,out=logy,where=y>0)
    return np.stack([y.sum(0),(y*y).sum(0),((y*y)/n[:,None]).sum(0),(y*logy).sum(0),(y*np.log(n)[:,None]).sum(0),(y>0).sum(0)],axis=1)
def read_csr_row(g,i,n):
    a,b=map(int,g['indptr'][i:i+2]); j=g['indices'][a:b];v=g['data'][a:b]; require(np.all((j>=0)&(j<n)) and np.all(np.isfinite(v)) and np.all(v>=0) and np.all(v==np.floor(v)), 'invalid counts');return np.bincount(j,weights=v,minlength=n)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);args=ap.parse_args();o=args.out;o.mkdir(exist_ok=False,parents=True)
    inputs={str(p):sha(p) for p in EXPECTED};require(all(inputs[str(p)]==h for p,h in EXPECTED.items()),'input SHA mismatch')
    def git():return {k:subprocess.check_output(['git','-C',str(ROOT),*v],text=True) for k,v in {'head':['rev-parse','HEAD'],'status':['status','--porcelain=v1','--untracked-files=all']}.items()}
    before=git();dump(o/'git_before.json',before)
    members=table(PKG/'membership.tsv'); U=sorted(r['gene_id'] for r in members if all(r[x]=='1' for x in ('in_HWG','in_E113')));require(len(U)==len(set(U))==15992,'compatible count'); us=set(U)
    sizes={r['chrom']:int(r['length_bp']) for r in table(REF/'chrom.sizes')};ann=defaultdict(set)
    with gzip.open(E113,'rt') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            g=stable(r['gene_id']);ch=normchr(r['chrom'])
            if g not in us or ch not in sizes:continue
            a,b=int(r['start'])-1,int(r['end']);st={'1':'+','-1':'-'}.get(r['strand'],r['strand']);require(0<=a<b<=sizes[ch] and st in ('+','-'),'invalid E113');ann[g].add((ch,a,b,st,r['gene_biotype'],r['gene_name']))
    require(set(ann)==us and all(len(v)==1 for v in ann.values()),'E113 membership/ambiguity');ann={g:next(iter(v)) for g,v in ann.items()}
    v48=unique_map(table(REF/'genes_v48.tsv'),lambda r:r['gene_id']); pairs,shared=overlap(ann)
    write(o/'overlaps.tsv',pairs,['gene_i','gene_j','chrom','overlap_bp','same_strand','nested'])
    led=[]
    for g in U:
        ch,a,b,st,bt,sym=ann[g];v=v48.get(g); vv=(v['chrom'],int(v['start0']),int(v['end0']),v['strand']) if v else None
        led.append(dict(gene_id=g,chrom=ch,start0=a,end0=b,strand=st,biotype=bt,symbol=sym,length_bp=b-a,overlap_union_bp=shared.get(g,0),v48_status='absent' if vv is None else 'identical' if vv==(ch,a,b,st) else 'different',v48_chrom=vv[0] if vv else '',v48_start0=vv[1] if vv else '',v48_end0=vv[2] if vv else '',v48_strand=vv[3] if vv else '',autosome=int(ch in {'chr'+str(i) for i in range(1,23)})))
    write(o/'eligibility.tsv',led,list(led[0]));require(sum(r['v48_status']!='absent' for r in led)==15991,'v48 membership')
    with h5py.File(GRAPH,'r') as f:
        ids=decode(f['gene_id']); tf=f['is_human_tf'][:];ptr=f['indptr'][:];j=f['indices'][:];e=f['edge_features'][:];names=decode(f['feature_names']);require(names==['canonical_ppi','HI-Union','HuRI','Lit-BM','STRING_raw','TFLink','TRRUST_present','TRRUST_sign'],'features');require(len(ids)==19626 and len(j)==7013088 and us.issubset(ids),'graph axes');src=np.repeat(np.arange(len(ids)),np.diff(ptr));node_index={g:i for i,g in enumerate(ids)};idx=np.array([node_index[g] for g in U]);eligible=np.zeros(len(ids),bool);eligible[idx]=True
    no_loop=src!=j; incl=eligible[src]&eligible[j]&no_loop;graphstats={};gd=[{'gene_id':g,'is_human_tf':int(tf[i])} for g,i in zip(U,idx)]
    for name,mask in [('union',np.ones(len(j),bool)),('ppi',e[:,0]>0),('hi_union',e[:,1]>0),('huri',e[:,2]>0),('lit_bm',e[:,3]>0),('string_gt300',e[:,4]>300),('string_301_400',(e[:,4]>300)&(e[:,4]<=400)),('tflink',e[:,5]>0),('trrust',e[:,6]>0),('activation',e[:,7]==1),('repression',e[:,7]==-1)]:
        m=incl&mask
        for universe,mm in [('full',no_loop&mask),('eligible',m)]:
            for direction,axis in [('out',src),('in',j)]:
                counts=np.bincount(axis[mm],minlength=len(ids))[idx]
                for r,v in zip(gd,counts):r[f'{name}_{universe}_{direction}']=int(v)
        adj=csr_matrix((np.ones(int(m.sum()),dtype=np.int8),(src[m],j[m])),shape=(len(ids),len(ids)))[idx,:][:,idx]
        graphstats[name]={'arcs':int(m.sum())}
        for connection in ('weak','strong'):
            n,labels=connected_components(adj,directed=True,connection=connection);graphstats[name][connection]={'components':int(n),'largest':int(np.bincount(labels).max())}
    write(o/'graph_degrees.tsv',gd,list(gd[0]));dump(o/'graph_summary.json',graphstats)
    rows=table(PKG/'cohort.tsv');groups=group_all_cells(rows);totals=[];maxv=0;rna_rows=0;cells_read=0
    with h5py.File(RNA,'r') as f, open(o/'rna_stats.tsv','w',newline='') as out:
        obs=f['obs'];var=f['var'];axis=decode(var['gene_id']);bars=decode(obs['barcode']);gsms=decode(obs['gsm']); X=f['X'];require(tuple(X.attrs['shape'])==(27619,27565) and len(axis)==len(set(axis))==27565 and s(X.attrs['encoding-type'])=='csr_matrix','RNA schema');pos={stable(g):i for i,g in enumerate(axis)};require(None not in pos and len(pos)==27565,'stable RNA IDs');ix=[pos[g] for g in U]
        w=csv.writer(out,delimiter='\t');w.writerow(['gene_id','library','cell_type','candidate_trajectory','C','N','Y','sum_y2','S','T','U_log_n','nnz'])
        for (lib,ct),rs in groups.items():
            trajectory=int(ct in {'HSC','MPP','MLP','B-NK'})
            mat=[]
            for r in rs:
                i=int(r['rna_row0']);require(bars[i]==r['well_pair'] and gsms[i]==r['rna_gsm'],'RNA row join');mat.append(read_csr_row(X,i,len(axis)))
            y=np.stack(mat); n=y.sum(1);maxv=max(maxv,float(y.max())); vals=suff(y[:,ix],n);N=int(n.sum());C=len(n)
            for g,v in zip(U,vals):w.writerow([g,lib,ct,trajectory,C,N,*v.tolist()])
            rna_rows+=len(U);cells_read+=C
            totals.append(dict(library=lib,cell_type=ct,candidate_trajectory=trajectory,C=C,N=N,min=int(n.min()),median=float(np.median(n)),max=int(n.max())))
    require(cells_read==837 and len(totals)==18 and rna_rows==287856 and sum(r['C'] for r in totals if r['candidate_trajectory'])==621,'RNA full cohort acceptance')
    write(o/'rna_strata.tsv',totals,list(totals[0])); require(git()==before,'git state changed');require(all(sha(p)==h for p,h in EXPECTED.items()),'input changed')
    summary={'status':'G04B1_DIAGNOSTICS_PASS','pool':len(U),'overlap_pairs':len(pairs),'genes_with_overlap':len(shared),'autosomal_pool':sum(r['autosome'] for r in led),'RNA_cells_read':cells_read,'trajectory_cells_read':621,'RNA_strata':len(totals),'RNA_gene_stratum_rows':rna_rows,'RNA_max_value':maxv,'RNA_nonnegative_integer':True,'RNA_UMI_provenance':'UNKNOWN','permanent_cell_holdout':False,'inputs':inputs,'versions':{'python':sys.version,'numpy':np.__version__,'h5py':h5py.__version__,'scipy':__import__('scipy').__version__},'annotation':'E113 GRCh38 0-based half-open','git':before};dump(o/'summary.json',summary);print(summary['status'],len(U),summary['RNA_cells_read'],summary['trajectory_cells_read'])
if __name__=='__main__':main()
