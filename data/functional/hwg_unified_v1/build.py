#!/usr/bin/env python3
"""G03 locked, lossless HWG union; no RNA/Hi-C input, no training."""
import argparse, hashlib, json, shutil
from pathlib import Path
import h5py
import numpy as np

SOURCE_SHA='4b08a94d9fa49a659b0b947a4e188664e3c158795267603c84a39d8a26fe2cbd'
N=19626
FEATURES=['canonical_ppi','HI-Union','HuRI','Lit-BM','STRING_raw','TFLink','TRRUST_present','TRRUST_sign']
KEYS=['X','layers/HI-Union','layers/HuRI','layers/Lit-BM','layers/STRING','layers/TFLink','layers/TRRUST']
EXPECTED={'nodes':19626,'edges':7013088,'ppi_edges':3491199,'regulatory_edges':3604044,'overlap':82155,'self_loops':1632,'trrust_edges':3468,'string_positive_on_union':3599459,'string_le300_positive_on_union':224993}

def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def decode(x):return x.decode('utf-8') if isinstance(x,bytes) else str(x)
def categorical(g):
    c=g['codes'][:]; require(np.all(c>=0),'missing categorical symbol');return g['categories'][:][c]
def load(source):
    require(sha(source)==SOURCE_SHA,'HWG SHA256 mismatch')
    with h5py.File(source,'r') as f:
        require(int(f['uns/canonical_string_threshold'][()])==300 and decode(f['uns/canonical_string_operator'][()])=='>','unexpected STRING rule')
        require(decode(f['uns/matrix_orientation'][()])=='row/source influences column/target','orientation')
        ids=f['obs/gene_id'][:];require(len(ids)==N and len(set(ids))==N and np.array_equal(ids,f['var/gene_id'][:]),'gene axes')
        symbols=categorical(f['obs/gene_name']); require(np.array_equal(symbols,categorical(f['var/gene_name'])),'gene symbol axes')
        tf=f['obs/is_human_tf'][:];require(np.array_equal(tf,f['var/is_human_tf'][:]),'TF axes')
        matrices=[]
        for k in KEYS:
            g=f[k];p=g['indptr'][:];j=g['indices'][:];v=g['data'][:]
            require(tuple(g.attrs['shape'])==(N,N) and len(p)==N+1 and p[0]==0 and p[-1]==len(j)==len(v) and np.all(np.diff(p)>=0),'CSR shape '+k)
            require(np.all((j>=0)&(j<N)),'index bounds '+k)
            require(np.all((v>=1)&(v<=1000)) if k.endswith('/STRING') else np.all(np.isin(v,[-1,1]) if k.endswith('/TRRUST') else v==1),'values '+k)
            matrices.append((p,j,v))
    return ids,symbols,tf,matrices

def getrow(m,i):
    p,j,v=m;start,end=p[i:i+2];a=j[start:end];b=v[start:end]
    require(np.all(np.diff(a)>0),'noncanonical CSR row');return a,b

def lookup(u,j,v):
    # Return source evidence at exactly the union coordinates, never at transposed coordinates.
    out=np.zeros(len(u),dtype=np.int16)
    if len(j):
        k=np.searchsorted(j,u);valid=k<len(j);ix=np.flatnonzero(valid);ix=ix[j[k[ix]]==u[ix]];out[ix]=v[k[ix]]
    return out

def merge_row(rows):
    (ppi, pv), (hi,hv), (hu,uv), (lit,lv), (st,sv), (reg,rv), (tr,tv)=rows
    canonical=np.union1d(np.union1d(hi,lit),st[sv>300]);require(np.array_equal(ppi,canonical),'canonical PPI mismatch')
    require(np.all(np.isin(hu,hi)),'HuRI not subset of HI-Union')
    require(np.all(np.isin(tr,reg)),'TRRUST not subset of TFLink')
    u=np.union1d(ppi,reg).astype(np.int32)
    e=np.empty((len(u),8),dtype=np.int16)
    for col,(j,v) in enumerate(rows[:6]):e[:,col]=lookup(u,j,v)
    e[:,7]=lookup(u,tr,tv);e[:,6]=(e[:,7]!=0)
    return u,e

def build(source,out):
    ids,symbols,tf,matrices=load(source)
    require(not out.exists(),'output exists');out.mkdir(parents=True)
    graph=out/'graph.h5'
    ptr=np.zeros(N+1,dtype=np.int64);edges=EXPECTED['edges'];stats=dict.fromkeys(EXPECTED,0);stats['nodes']=N
    with h5py.File(graph,'x') as f:
        f.attrs.update(schema='GeneCoDy.HWG.unified.v1',orientation='row/source -> column/target',source_sha256=SOURCE_SHA,string_operator='>',string_threshold=300,string_feature_scale=1000)
        f.create_dataset('gene_id',data=ids,dtype=h5py.string_dtype('utf-8'));f.create_dataset('gene_symbol',data=symbols,dtype=h5py.string_dtype('utf-8'));f.create_dataset('is_human_tf',data=tf)
        f.create_dataset('feature_names',data=np.array(FEATURES,dtype=object),dtype=h5py.string_dtype('utf-8'))
        jds=f.create_dataset('indices',(edges,),dtype='i4',compression='gzip',compression_opts=4,chunks=(65536,));eds=f.create_dataset('edge_features',(edges,8),dtype='i2',compression='gzip',compression_opts=4,chunks=(65536,8))
        # Buffered contiguous writes; all rows in source order.
        jj=[];ee=[];written=0;buffer_n=0
        for i in range(N):
            u,e=merge_row([getrow(m,i) for m in matrices]);ptr[i+1]=ptr[i]+len(u);jj.append(u);ee.append(e);buffer_n+=len(u)
            stats['edges']+=len(u);stats['ppi_edges']+=int(e[:,0].sum());stats['regulatory_edges']+=int(e[:,5].sum());stats['overlap']+=int(np.count_nonzero(e[:,0]&e[:,5]));stats['self_loops']+=int(np.count_nonzero(u==i));stats['trrust_edges']+=int(e[:,6].sum());stats['string_positive_on_union']+=int(np.count_nonzero(e[:,4]>0));stats['string_le300_positive_on_union']+=int(np.count_nonzero((e[:,4]>0)&(e[:,4]<=300)))
            if buffer_n>=65536 or i==N-1:
                jds[written:written+buffer_n]=np.concatenate(jj);eds[written:written+buffer_n]=np.concatenate(ee);written+=buffer_n;jj=[];ee=[];buffer_n=0
        require(stats==EXPECTED and written==edges,'count regression: '+str(stats));f.create_dataset('indptr',data=ptr)
    # Full reload and exact verification of every coordinate and feature (block reads).
    with h5py.File(graph,'r') as f:
        require(np.array_equal(f['gene_id'][:],ids) and np.array_equal(f['gene_symbol'][:],symbols) and np.array_equal(f['is_human_tf'][:],tf),'reload node mismatch');require(np.array_equal(f['indptr'][:],ptr),'reload indptr mismatch')
        for lo in range(0,N,256):
            hi=min(lo+256,N);a=int(ptr[lo]);b=int(ptr[hi]);j=f['indices'][a:b];e=f['edge_features'][a:b]
            for i in range(lo,hi):
                u,v=merge_row([getrow(m,i) for m in matrices]);sl=slice(ptr[i]-a,ptr[i+1]-a);require(np.array_equal(j[sl],u) and np.array_equal(e[sl],v),'reload row mismatch '+str(i))
    shutil.copyfile(__file__,out/'build.py')
    manifest={'status':'G03_UNIFIED_HWG_PASS','source_sha256':SOURCE_SHA,'statistics':stats,'feature_names':FEATURES,'string_feature_encoding':'raw integer, 0 absent; divide by 1000 for model input','self_loops':'source-native only, retained for provenance; no synthetic loops','graph_sha256':sha(graph),'build_sha256':sha(out/'build.py'),'graph_bytes':graph.stat().st_size,'verification':'all rows and features exactly reloaded and compared to HWG','numpy':np.__version__,'h5py':h5py.__version__}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args();build(a.source,a.output)
