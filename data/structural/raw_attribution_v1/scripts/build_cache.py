#!/usr/bin/env python3
"""Contiguous geometry and replay from accepted endpoint spool; no normalization or model topology."""
import argparse,csv,gzip,hashlib,json,math,re,shutil,subprocess,sys,traceback,zipfile
from pathlib import Path
from collections import defaultdict
import numpy as np
import h5py
P=Path(__file__).resolve().parent
ROOT=Path('/data/projects/VirtualGenome/GeneCoDy')
CHRS=['chr'+str(i) for i in range(1,23)]+['chrX','chrY']
LIBS=['CD-0722-1','CD-0722-2','CD-0722-4']
TYPES=['HSC','MPP','MLP','B-NK']
BANDS=np.array([1000,10000,100000,1000000,10000000],np.int64)
EXPECTED=[32505716,0,25556941,20461190,22935494,22519568,19564901]
UINT=re.compile(rb'[0-9]+\Z')
def need(ok,msg):
    if not ok: raise ValueError(msg)
def rows(p):
    with open(p,newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def write_tsv(p,rr):
    need(len(rr)>0,'empty table '+str(p))
    with open(p,'w',newline='') as f:
        w=csv.DictWriter(f,list(rr[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rr)
def verify_hashes(mapping,base=None):
    result=[]
    for k,v in mapping.items():
        q=Path(k) if base is None else base/k
        actual=sha(q) if q.is_file() else None
        result.append({'path':str(q),'expected':v,'actual':actual,'pass':actual==v and bool(re.fullmatch('[0-9a-f]{64}',v)) and not q.is_symlink()})
    return result
def git():
    return {k:subprocess.check_output(['git','-C',str(ROOT),*a],text=True).strip() for k,a in {'head':['rev-parse','HEAD'],'branch':['rev-parse','--abbrev-ref','HEAD'],'status':['status','--porcelain=v1','--untracked-files=all']}.items()}
def merge_intervals(v):
    out=[]
    for a,b in sorted(v):
        if out and a<=out[-1][1]:out[-1]=(out[-1][0],max(b,out[-1][1]))
        else:out.append((a,b))
    return out
def interlen(a,b,iv):return sum(max(0,min(b,y)-max(a,x)) for x,y in iv)
def read_masks():
    sets={k:defaultdict(list) for k in ['gap','centromere','blacklist']}
    for typ,fn in [('gap','gap.txt.gz'),('centromere','centromeres.txt.gz'),('blacklist','hg38-blacklist.v2.bed.gz')]:
        with gzip.open(P/fn,'rt') as f:
            for line in f:
                a=line.rstrip('\n').split('\t');c,s,e=(a[:3] if typ=='blacklist' else a[1:4]);s,e=int(s),int(e)
                if c in CHRS:sets[typ][c].append((s,e))
        sets[typ]={c:merge_intervals(sets[typ][c]) for c in CHRS}
    return sets
class Geometry:
    def __init__(self,genes,lengths,step=500000):
        self.genes=genes;self.chrs=list(lengths);self.lengths=lengths;self.step=step;self.ng=len(genes)
        self.offset=np.r_[0,np.cumsum(list(lengths.values()),dtype=np.int64)];self.total=int(self.offset[-1]);need(self.total<2**32,'global coordinate capacity')
        self.nodes=[{'node_idx':i,'kind':'gene','gene_id':r['gene_id'],'chrom':r['chrom'],'grid_index':-1,'fragments':[(int(r['start0']),int(r['end0']))]} for i,r in enumerate(genes)]
        self.regions={};self.left=[];self.atom_members=[];self.atom_rows=[]
        self.cover=defaultdict(int)
        for ci,c in enumerate(self.chrs):
            L=lengths[c];gg=[(i,int(r['start0']),int(r['end0'])) for i,r in enumerate(genes) if r['chrom']==c]
            need(all(0<=a<b<=L for _,a,b in gg),'gene bounds '+c)
            edges=sorted(set([0,L,*range(0,L,step),*[x for _,a,b in gg for x in (a,b)]]))
            for a,b in zip(edges,edges[1:]):
                mem=tuple(i for i,x,y in gg if x<=a and b<=y);self.cover[len(mem)]+=b-a
                need(len(mem)<=2,'overlap multiplicity >2')
                if not mem:
                    k=a//step;need((b-1)//step==k,'grid split')
                    n=len(self.nodes);self.regions[c,a,b]=n;self.nodes.append({'node_idx':n,'kind':'region','gene_id':'','chrom':c,'grid_index':k,'fragments':[(a,b)]});mem=(n,)
                self.left.append(int(self.offset[ci])+a);self.atom_members.append(mem);self.atom_rows.append((c,a,b))
        self.n=len(self.nodes)
        self.signatures=[(i,) for i in range(self.n)]+sorted(set(m for m in self.atom_members if len(m)==2));self.s=len(self.signatures)
        lookup={m:i for i,m in enumerate(self.signatures)};self.left=np.array(self.left,np.int64);self.atom_sig=np.array([lookup[m] for m in self.atom_members],np.int32)
        self.members=np.array([[m[0],m[1] if len(m)>1 else -1] for m in self.signatures],np.int32)
        self.coarse=[dict(r,fragments=list(r['fragments'])) for r in self.nodes[:self.ng]];self.parent=np.empty(self.n,np.int32);self.parent[:self.ng]=np.arange(self.ng)
        for r in self.nodes[self.ng:]:
            c=r['chrom'];k=r['grid_index']//2;a,b=r['fragments'][0]
            prev=self.coarse[-1] if len(self.coarse)>self.ng else None
            if prev is not None and prev['chrom']==c and prev['grid_index']==k and prev['fragments'][-1][1]==a:
                q=prev['node_idx'];prev['fragments'].append((a,b))
            else:
                q=len(self.coarse);self.coarse.append({'node_idx':q,'kind':'region','gene_id':'','chrom':c,'grid_index':k,'fragments':[(a,b)]})
            self.parent[r['node_idx']]=q
        for r in self.nodes+self.coarse:r['fragments']=merge_intervals(r['fragments'])
        need(self.cover[0]+self.cover[1]+self.cover[2]==self.total,'support coverage')
        need(7*self.s*(self.s+1)//2<2**32,'signature key capacity')
    def lookup(self,g):
        need(np.all((g>=0)&(g<self.total)),'endpoint outside reference');return self.atom_sig[np.searchsorted(self.left,g,side='right')-1]
    def chrpos(self,g):
        ch=np.searchsorted(self.offset[1:],g,side='right');return ch,g-self.offset[ch]
    def node_table(self,coarse,masks):
        out=[]
        for r in (self.coarse if coarse else self.nodes):
            a=r['fragments'];c=r['chrom'];n=sum(y-x for x,y in a)
            d={typ:sum(interlen(x,y,sets[c]) for x,y in a) for typ,sets in masks.items()}
            out.append(dict(node_idx=r['node_idx'],kind=r['kind'],gene_id=r['gene_id'],chrom=c,grid_index=r['grid_index'],fragments_json=json.dumps(a,separators=(',',':')),support_bp=n,n_fragments=len(a),gap_bp=d['gap'],centromere_bp=d['centromere'],blacklist_bp=d['blacklist'],all_gap=int(d['gap']==n),chrY=int(c=='chrY')))
        return out

def pair_id(a,b):
    a,b=np.minimum(a,b).astype(np.int64),np.maximum(a,b).astype(np.int64);return b*(b+1)//2+a
def unpair(k):
    k=np.asarray(k,np.int64);b=np.floor((np.sqrt(8.0*k+1)-1)/2).astype(np.int64);a=k-b*(b+1)//2
    need(np.all((a>=0)&(a<=b)),'pair decode');return a,b
def grouped(k,*vals):
    k=np.asarray(k);order=np.argsort(k,kind='stable');k=k[order]
    if not len(k):return (k,*[np.asarray(v)[:0] for v in vals])
    st=np.r_[0,np.flatnonzero(k[1:]!=k[:-1])+1];return (k[st],*[np.add.reduceat(np.asarray(v)[order],st,dtype=np.int64) for v in vals])
def signature_counts(a,b,band):
    k=7*pair_id(a,b)+band;return np.unique(k,return_counts=True)
def delta_counts(k1,k2):
    k,v=grouped(np.r_[k1,k2],np.r_[-np.ones(len(k1),np.int64),np.ones(len(k2),np.int64)]);nz=v!=0;return k[nz],v[nz]
def add_delta(k,c,dk,dv):
    a,b=grouped(np.r_[k,dk],np.r_[c,dv]);need(np.all(b>=0),'negative reconstructed signature count');return a[b>0],b[b>0]
def fractional(k,c,members,parent=None):
    """Return banded node pair keys, 4*S1, 16*S2. Coalesce within-row before squaring."""
    si,sj=unpair(k//7);band=k%7;A=members[si];B=members[sj]
    ma=1+(A[:,1]>=0);mb=1+(B[:,1]>=0);w=4//(ma*mb)
    if parent is not None:
        A=np.where(A>=0,parent[np.maximum(A,0)],-1);B=np.where(B>=0,parent[np.maximum(B,0)],-1)
    kk=np.full((len(k),4),-1,np.int64);ww=np.zeros((len(k),4),np.int64)
    for v,(i,j) in enumerate([(0,0),(0,1),(1,0),(1,1)]):
        valid=(A[:,i]>=0)&(B[:,j]>=0);kk[valid,v]=7*pair_id(A[valid,i],B[valid,j])+band[valid];ww[valid,v]=w[valid]
        for prev in range(v):
            same=(kk[:,v]>=0)&(kk[:,v]==kk[:,prev]);ww[same,prev]+=ww[same,v];ww[same,v]=0;kk[same,v]=-1
    need(np.all(ww.sum(1)==4),'per-row mass');valid=kk>=0
    return grouped(kk[valid],(ww*c[:,None])[valid],(ww*ww*c[:,None])[valid])
def unband(k,m,s):return grouped(k//7,m,s)
def inclusive(a,b,geo):
    q=np.bincount(np.r_[a,b],minlength=geo.s).astype(np.int64);out=np.zeros(geo.n,np.int64);frac=np.zeros(geo.n,np.int64)
    for j in (0,1):
        v=geo.members[:,j];ok=v>=0;np.add.at(out,v[ok],q[ok]);np.add.at(frac,v[ok],q[ok]*(4//(1+(geo.members[ok,1]>=0))))
    need(frac.sum()==4*(len(a)+len(b)),'endpoint mass');return out,frac

def ds(g,name,a):
    a=np.asarray(a);g.create_dataset(name,data=a,compression='gzip',compression_opts=1,shuffle=True) if a.size else g.create_dataset(name,data=a)
def check_uint32(a):
    need(np.all((a>=0)&(a<2**32)),'uint32 overflow');return a.astype(np.uint32)
def quant(x):
    return dict(zip(['min','q25','median','q75','max'],map(float,np.quantile(x,[0,.25,.5,.75,1])))) if len(x) else None

def build(geo,official,acc,work,spool,old=None,oldmap=None):
    n=len(official);ng=geo.ng;sp=spool;fine=np.unique(np.r_[0,1000,10000,100000,1000000,10000000,np.floor(np.geomspace(1000,1e9,193)).astype(np.int64),1000000001]);nF=len(fine)-1
    bins10=np.r_[0,np.cumsum([(L+9999)//10000 for L in geo.lengths.values()])];fine_marg=np.zeros((2,12,2,int(bins10[-1])),np.int64)
    pooled={};node_chrs={}
    for width,nodes in [(500000,geo.nodes),(1000000,geo.coarse)]:
        nn=len(nodes);size=nn*(nn+1)//2;pooled[width]=(np.zeros(size,np.int64),np.zeros(size,np.int64),np.zeros(size,np.uint16));node_chrs[width]=np.array([geo.chrs.index(r['chrom']) for r in nodes],np.int16)
    all_inc=np.zeros((2,ng),np.int64);allbands=np.zeros(7,np.int64);records=[];overlap_records=[]
    with h5py.File(work/'observations.h5','x') as h:
        h.attrs['schema']='GeneCoDy_G05C1_R1_contiguous_signature_counts_v1';h.attrs['coordinate']='C1 nominal; C2 exact delta C2-C1';h.attrs['key']='7*(j*(j+1)//2+i)+band, i<=j; band 0 trans then cis [0,1kb),[1kb,10kb),[10kb,100kb),[100kb,1Mb),[1Mb,10Mb),[10Mb,infinity)';h.attrs['global_endpoint']='offset(chr)+raw_pos-1; C2 lookup adds 1';h.attrs['exception_columns']='x,y,a_C1,b_C1,a_C2,b_C2,band';h.attrs['row_unit']='deposited row, not proven independent molecule'
        h.create_dataset('cell_ids',data=np.asarray([r['author_cell_id'].encode() for r in official]));ds(h,'signature_members',geo.members);ds(h,'parent500_to1000',geo.parent);ds(h,'chrom_offsets',geo.offset);ds(h,'distance_hist_edges_bp',fine);ds(h,'accounting',acc)
        cells=h.create_group('cells')
        for i,r in enumerate(official):
            raw=np.fromfile(sp/f'{i:04d}.bin',dtype='<u4').reshape(-1,2).astype(np.int64);D=len(raw);need(D==acc[i,1],'spool count');x,y=raw.T;cx,px=geo.chrpos(x);cy,py=geo.chrpos(y);cis=cx==cy;dist=np.abs(px-py);band=np.where(cis,1+np.searchsorted(BANDS,dist,side='right'),0).astype(np.int64);bc=np.bincount(band,minlength=7);allbands+=bc
            ex={e['author_cell_id']:e for e in rows(P/(r['library']+'_cells.tsv'))}[r['author_cell_id']];need(int(bc[0])==int(ex['nuclear_trans']) and int(bc[1:].sum())==int(ex['nuclear_cis']),'per cell cis/trans')
            a,b=geo.lookup(x),geo.lookup(y);a2,b2=geo.lookup(x+1),geo.lookup(y+1);chg=(a!=a2)|(b!=b2);amb1=(a>=geo.n)|(b>=geo.n);amb2=(a2>=geo.n)|(b2>=geo.n);exc=amb1|amb2|chg
            k,c=signature_counts(a,b,band);k2,c2=signature_counts(a2,b2,band);dk,dv=delta_counts(7*pair_id(a[chg],b[chg])+band[chg],7*pair_id(a2[chg],b2[chg])+band[chg]);kr,cr=add_delta(k,c,dk,dv)
            need(np.array_equal(kr,k2) and np.array_equal(cr,c2) and dv.sum()==0,'C2 reconstruction');need(c.sum()==c2.sum()==D,'signature mass')
            if old is not None:
                prev=old[f'cells/{i:04d}']; ok=prev['keys_C1'][:]; oc=prev['counts_C1'][:]; ok2,oc2=add_delta(ok,oc,prev['delta_keys_C2_minus_C1'][:],prev['delta_counts_C2_minus_C1'][:]);
                for nk,nc,ek,ec in ((k,c,ok,oc),(k2,c2,ok2,oc2)):
                    u0,v0=unpair(nk//7); pp,cc=grouped(7*pair_id(oldmap[u0],oldmap[v0])+nk%7,nc);need(np.array_equal(pp,ek) and np.array_equal(cc,ec),'old partition exact signature regression '+str(i))
            g=cells.create_group(f'{i:04d}');ds(g,'keys_C1',check_uint32(k));ds(g,'counts_C1',check_uint32(c));ds(g,'delta_keys_C2_minus_C1',check_uint32(dk));ds(g,'delta_counts_C2_minus_C1',dv.astype(np.int64));ds(g,'exceptions',check_uint32(np.column_stack([x[exc],y[exc],a[exc],b[exc],a2[exc],b2[exc],band[exc]])))
            rec={'author_cell_id':r['author_cell_id'],'library':r['library'],'cell_type':r['cell_type'],'D':D,'cis':int(cis.sum()),'trans':int((~cis).sum()),'C1_ambiguous_rows':int(amb1.sum()),'C2_ambiguous_rows':int(amb2.sum()),'changed_rows':int(chg.sum()),'changed_endpoints':int((a!=a2).sum()+(b!=b2).sum()),'exact_ordered_duplicate_rows':int(D-len(np.unique((x.astype(np.uint64)<<32)|y.astype(np.uint64)))),'reverse_numeric_mate_order_rows':int((x>y).sum()),'cis_lt1000':int((cis&(dist<1000)).sum())}
            for conv,(aa,bb,keys,cnt) in enumerate([(a,b,k,c),(a2,b2,k2,c2)]):
                inc,frac=inclusive(aa,bb,geo);all_inc[conv]+=inc[:ng];
                if old is not None:need(np.array_equal(inc[:ng],prev[f'gene_inclusive_C{conv+1}'][:]),'old gene marginal '+str(i))
                ds(g,f'endpoint_mass4_C{conv+1}',frac);ds(g,f'gene_inclusive_C{conv+1}',inc[:ng]);
                # all endpoints and trans endpoints at 10 kb, exact C1/C2 positions
                sidx=LIBS.index(r['library'])*4+TYPES.index(r['cell_type']);mx=bins10[cx]+(px+conv)//10000;my=bins10[cy]+(py+conv)//10000
                for z,mask in enumerate([np.ones(D,bool),~cis]):
                    fine_marg[conv,sidx,z]+=np.bincount(np.r_[mx[mask],my[mask]],minlength=int(bins10[-1]))
                # ambiguous signatures comprise genes only, hence type is unambiguous.
                tt=(geo.members[aa,0]>=ng).astype(np.int64)+(geo.members[bb,0]>=ng).astype(np.int64);q=np.searchsorted(fine,dist[cis],side='right')-1;need(np.all((q>=0)&(q<nF)),'hist bounds');hist=np.bincount((cx[cis]*3+tt[cis])*nF+q,minlength=len(geo.chrs)*3*nF).reshape(len(geo.chrs),3,nF);need(hist.sum()==cis.sum(),'hist mass');ds(g,f'cis_hist_C{conv+1}',hist)
                ds(g,f'chrom_endpoint_counts_C{conv+1}',np.bincount(np.r_[cx,cy],minlength=len(geo.chrs)))
                for width,par in [(500000,None),(1000000,geo.parent)]:
                    bk,bm,bs=fractional(keys,cnt,geo.members,par);pk,m,s=unband(bk,bm,bs);need(m.sum()==4*D and np.all(s>0),'mass4 closure');u,v=unpair(pk);nn=len(geo.nodes) if par is None else len(geo.coarse);need(np.all(v<nn),'pair bounds')
                    # marginal identity, including diagonal twice
                    marg=np.zeros(nn,np.int64);np.add.at(marg,u,m);np.add.at(marg,v,m);expect=frac if par is None else np.bincount(par,weights=frac,minlength=nn).astype(np.int64);need(np.array_equal(marg,expect),'endpoint identity')
                    tag=f'C{conv+1}_{width}';rec[tag+'_nnz']=len(pk);rec[tag+'_diagonal_mass4']=int(m[u==v].sum());rec[tag+'_GG_mass4']=int(m[v<ng].sum());rec[tag+'_GR_mass4']=int(m[(u<ng)&(v>=ng)].sum());rec[tag+'_RR_mass4']=int(m[u>=ng].sum());rec[tag+'_GG_nnz']=int((v<ng).sum());rec[tag+'_GR_nnz']=int(((u<ng)&(v>=ng)).sum());rec[tag+'_RR_nnz']=int((u>=ng).sum())
                    need(rec[tag+'_GG_mass4']+rec[tag+'_GR_mass4']+rec[tag+'_RR_mass4']==4*D,'class mass')
                    if conv==0:
                        pm,ps,pf=pooled[width];pm[pk]+=m;ps[pk]+=s;pf[pk]+=1
                        if width==500000:base_pk,base_m=pk,m
                        else:
                            u0,v0=unpair(base_pk);aggp,aggm=grouped(pair_id(geo.parent[u0],geo.parent[v0]),base_m);need(np.array_equal(aggp,pk) and np.array_equal(aggm,m),'exact grid nesting')
                        # Keep derived node-pair moments, so next stage need not expand signature pairs repeatedly.
                        # Only signature cache is authoritative; the banded moments are reproducible from it.
                    else:
                        if width==500000:base2_pk,base2_m=pk,m
                        else:
                            u0,v0=unpair(base2_pk);ap,am=grouped(pair_id(geo.parent[u0],geo.parent[v0]),base2_m);need(np.array_equal(ap,pk) and np.array_equal(am,m),'C2 grid nesting')
                        if width==500000:
                            z,diff=grouped(np.r_[base_pk,pk],np.r_[-base_m,m]);need(diff.sum()==0,'C2 mass delta');rec['C2_minus_C1_500k_pair_l1_mass4']=int(np.abs(diff).sum())
                if conv==0:
                    # Compute bounds on each overlap pair from integer signature-pair counts.
                    sk,sc=grouped(k//7,c)
                    def count_signature(u,v):
                        q=max(u,v)*(max(u,v)+1)//2+min(u,v);j=np.searchsorted(sk,q)
                        return int(sc[j]) if j<len(sk) and sk[j]==q else 0
                    for si in range(geo.n,geo.s):
                        u,v=map(int,geo.members[si]);sid=max(u,v)*(max(u,v)+1)//2+min(u,v)
                        certain=count_signature(u,v);shared=count_signature(si,si)
                        possible=certain+count_signature(u,si)+count_signature(v,si)+shared
                        pos=np.searchsorted(base_pk,sid);mass=int(base_m[pos]) if pos<len(base_pk) and base_pk[pos]==sid else 0
                        need(4*certain<=mass<=4*possible,'overlap mass bounds')
                        overlap_records.append({'cell_idx':i,'gene_i':u,'gene_j':v,'mass4':mass,'certain_rows_lower':certain,'possible_rows_upper':possible,'both_endpoints_in_shared_support_rows':shared})
            records.append(rec)
            if (i+1)%25==0:print('G05B_ATTRIBUTED',i+1,'of',n,flush=True)
        ds(h,'marginal10kb_offsets',bins10);ds(h,'marginal10kb_counts',fine_marg)
        need(np.array_equal(allbands,EXPECTED),'pooled distance bands')
        need(np.array_equal(fine_marg[:,:,0,:].sum(axis=(1,2)),np.repeat(2*acc[:,1].sum(),2)),'fine marginal closure')
        ref={r['gene_id']:r for r in rows(P/'selected_gene_marginals.tsv')};need(set(ref)=={r['gene_id'] for r in geo.genes},'marginal reference IDs');old=np.array([[int(ref[r['gene_id']][f'C{v+1}_Y']) for r in geo.genes] for v in range(2)]);need(np.array_equal(all_inc,old),'G04B2 inclusive gene marginal mismatch')
        write_tsv(work/'gene_marginal_regression.tsv',[{'gene_id':r['gene_id'],'C1_Y':int(all_inc[0,i]),'C2_Y':int(all_inc[1,i]),'C1_expected':int(old[0,i]),'C2_expected':int(old[1,i])} for i,r in enumerate(geo.genes)])
        summaries=[]
        for width,(m,s,f) in pooled.items():
            grp=h.create_group(f'pooled_C1_{width}');p=np.flatnonzero(m);ds(grp,'pair_id',check_uint32(p));ds(grp,'mass4',m[p]);ds(grp,'moment16',s[p]);ds(grp,'positive_cells',f[p]);u,v=unpair(p);typ=(u>=ng).astype(np.int64)+(v>=ng).astype(np.int64);cc=node_chrs[width];cs=cc[u]==cc[v];nnode=len(cc)
            for t,lab in enumerate(['GG','GR','RR']):
                for same,lab2 in [(True,'cis'),(False,'trans')]:
                    mask=(typ==t)&(cs==same);q=p[mask];# geometry pair universe incl diag
                    if t==0:total=ng*(ng+1)//2;cis_n=sum(int(z)*(int(z)+1)//2 for z in np.bincount(cc[:ng],minlength=24))
                    elif t==1:total=ng*(nnode-ng);cis_n=int(np.dot(np.bincount(cc[:ng],minlength=24),np.bincount(cc[ng:],minlength=24)))
                    else:total=(nnode-ng)*(nnode-ng+1)//2;cis_n=sum(int(z)*(int(z)+1)//2 for z in np.bincount(cc[ng:],minlength=24))
                    possible=cis_n if same else total-cis_n;eff=m[q].astype(float)**2/s[q] if len(q) else np.array([])
                    summaries.append({'width':width,'relation':lab,'contact_class':lab2,'geometry_pairs':int(possible),'positive_pairs':len(q),'zero_count_pairs':int(possible-len(q)),'mass':float(m[q].sum()/4),'positive_mass_quantiles':quant(m[q]/4),'positive_effective_row_count_quantiles':quant(eff),'positive_cells_quantiles':quant(f[q])})
        dump(work/'pooled_summary.json',summaries)
    write_tsv(work/'cell_diagnostics.tsv',records);write_tsv(work/'overlap_pair_bounds_C1.tsv',overlap_records)
    return {'distance_band_counts':allbands.tolist(),'cells':n,'gene_marginals_exact':True,'ambiguous_C1_rows':sum(r['C1_ambiguous_rows'] for r in records),'ambiguous_C2_rows':sum(r['C2_ambiguous_rows'] for r in records),'changed_rows':sum(r['changed_rows'] for r in records),'changed_endpoints':sum(r['changed_endpoints'] for r in records),'C2_minus_C1_500k_pair_l1_mass4':sum(r['C2_minus_C1_500k_pair_l1_mass4'] for r in records),'exact_ordered_duplicate_rows':sum(r['exact_ordered_duplicate_rows'] for r in records),'cis_lt1000':sum(r['cis_lt1000'] for r in records)}
