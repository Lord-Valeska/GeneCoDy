#!/usr/bin/env python3
"""G02 fixed read-only audit; only official reference downloads are installed."""
import argparse,csv,gzip,hashlib,json,os,re,subprocess,time,urllib.request,shutil
from pathlib import Path
from collections import Counter,defaultdict
import h5py
from g01_reference import load_hwg,sha
CHROMS=['chr'+str(i) for i in range(1,23)]+['chrX','chrY','chrM']
GTF='gencode.v48.annotation.gtf.gz'
ASM='GCF_000001405.40_GRCh38.p14_assembly_report.txt'
URLS={GTF:'https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_48/'+GTF,ASM:'https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/001/405/GCF_000001405.40_GRCh38.p14/'+ASM}
E113=Path('/data/data/pipelines/rna_h5ad_hg38/reference/genes_e113.tsv.gz')
E113_GTF=Path('/data/data/pipelines/hic_pipeline/references/GRCh38_ensembl113/Homo_sapiens.GRCh38.113.gtf.gz')
RNA=Path('/data/data/rna_seq/human/normal/single_cell/blood/GSE238001_CD34/GSE238001_CD34_rnaseq_hg38.h5ad')
ID=re.compile(r'^(ENSG\d{11})(?:\.(\d+))?$')
PAR=re.compile(r'^ENSG\d{11}(?:\.\d+)?_PAR_Y$')
def stable(s):
 m=ID.fullmatch(str(s)); return m.group(1) if m else None
def dec(x): return x.decode() if isinstance(x,bytes) else str(x)
def normchr(x):
 x=str(x); x=x if x.startswith('chr') else 'chr'+x
 return 'chrM' if x=='chrMT' else x
def dump(p,x): p.write_text(json.dumps(x,indent=2,ensure_ascii=False,default=str)+'\n')
def table(p,headers,rows):
 with p.open('w',newline='') as f:
  w=csv.writer(f,delimiter='\t'); w.writerow(headers);w.writerows(rows)
def textopen(p):return gzip.open(p,'rt',encoding='utf-8') if str(p).endswith('.gz') else open(p,encoding='utf-8')
def sizes(p):
 result={}; headers=[]
 with p.open() as f:
  for line in f:
   if line.startswith('#'):headers.append(line.rstrip());continue
   a=line.rstrip('\n').split('\t')
   if len(a)!=10:raise ValueError('assembly report field count')
   if a[1]=='assembled-molecule' and a[9] in CHROMS:
    if a[9] in result:raise ValueError('duplicate chromosome')
    result[a[9]]=int(a[8])
 if set(result)!=set(CHROMS) or not any('GRCh38.p14' in x for x in headers) or not any('GCF_000001405.40' in x for x in headers):raise ValueError('assembly identity/coverage')
 if result['chr1']!=248956422 or result['chrX']!=156040895 or result['chrY']!=57227415 or result['chrM']!=16569:raise ValueError('assembly sentinels')
 return result,headers
ATTR=re.compile(r'(?:^|;\s*)\s*([A-Za-z_][\w]*)\s+"([^"]*)"')
def gtf(p,cs,require_v48=False):
 data=defaultdict(set); headers=[]; stats=Counter(); par=[]; special=[]
 with textopen(p) as f:
  for line in f:
   if line.startswith('#'):
    if len(headers)<100:headers.append(line.rstrip())
    continue
   a=line.rstrip('\n').split('\t')
   if len(a)!=9:raise ValueError('GTF field count')
   if a[2]!='gene':continue
   stats['gene_rows']+=1; attr=dict(ATTR.findall(a[8])); raw=attr.get('gene_id',''); ch=normchr(a[0]); gid=stable(raw)
   if PAR.fullmatch(raw):par.append([raw,ch,a[3],a[4]]);continue
   if gid is None: special.append([raw,ch,a[3],a[4]]);continue
   if ch not in cs:stats['nonreference_rows']+=1;continue
   start,end=int(a[3])-1,int(a[4]); strand=a[6]
   if not (0<=start<end<=cs[ch] and strand in ['+','-']):raise ValueError('invalid interval '+raw)
   version=ID.fullmatch(raw).group(2) or attr.get('gene_version','')
   data[gid].add((ch,start,end,strand,attr.get('gene_name',''),attr.get('gene_type',attr.get('gene_biotype','')),version))
 if require_v48 and not any('version 48' in h and 'GRCh38' in h for h in headers):raise ValueError('GENCODE v48 header not verified')
 if not data:raise ValueError('empty gene records')
 return data,{'headers':headers,'counts':dict(stats),'PAR_Y_excluded':par,'other_id_excluded':special,'conflict_ids':sorted(k for k,v in data.items() if len(v)!=1)}
def tsv113(p,cs):
 data=defaultdict(set)
 with textopen(p) as f:
  r=csv.DictReader(f,delimiter='\t'); required={'gene_id','gene_version','gene_name','gene_biotype','chrom','start','end','strand'}
  if not required.issubset(r.fieldnames or []):raise ValueError('unexpected E113 columns')
  for a in r:
   gid=stable(a['gene_id']); ch=normchr(a['chrom'])
   if not gid or ch not in cs:continue
   s,e=int(a['start'])-1,int(a['end']); strand={'1':'+','-1':'-'}.get(a['strand'],a['strand'])
   if not (0<=s<e<=cs[ch] and strand in ('+','-')):raise ValueError('invalid E113 interval '+gid)
   data[gid].add((ch,s,e,strand,a['gene_name'],a['gene_biotype'],a['gene_version']))
 return data
def unique(d):return {k:next(iter(v)) for k,v in d.items() if len(v)==1}
def compare(a,b,scope):
 both=sorted(set(a)&set(b)&set(scope)); fields=['chrom','start0','end0','strand','symbol','biotype','version']; rows=[]; count=Counter()
 for g in both:
  dif=[f for f,x,y in zip(fields,a[g],b[g]) if x!=y]
  count.update(dif)
  if dif:rows.append([g,','.join(dif),*a[g],*b[g]])
 return {'common_unique':len(both),'identical_all':len(both)-len(rows),'identical_coordinates_strand':sum(a[g][:4]==b[g][:4] for g in both),'field_differences':dict(count),'only_left':len((set(a)-set(b))&set(scope)),'only_right':len((set(b)-set(a))&set(scope))},rows

def series(obj):
 if isinstance(obj,h5py.Dataset):
  if obj.ndim!=1 or obj.size>2000000:return None
  return [dec(x) for x in obj[:]]
 if isinstance(obj,h5py.Group) and {'codes','categories'}<=set(obj):
  cat=series(obj['categories']);codes=obj['codes'][:]
  if cat is None or codes.ndim!=1 or len(codes)>2000000:return None
  return [cat[int(x)] if 0<=int(x)<len(cat) else '' for x in codes]
 return None
def h5audit(p,hwg,ann):
 out={'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
 with h5py.File(p,'r') as f:
  out['root_keys']=list(f);out['axis']={}; out['matrices']={}
  for axis in ['obs','var']:
   if axis not in f:continue
   g=f[axis]; idx=dec(g.attrs.get('_index','_index')); info={'index':idx,'columns':list(g),'fields':{}}
   for key in g:
    if key!=idx and not re.search(r'gene|ensembl|cell|barcode|type|label|phase|pseudotime|lineage|batch|sample|donor|cluster|time|symbol',key,re.I):continue
    v=series(g[key]);
    if v is None:continue
    ids=[stable(x) for x in v]; valid=[x for x in ids if x]; cnt=Counter(v)
    item={'length':len(v),'unique':len(cnt),'empty':cnt.get('',0),'ensembl_valid_rows':len(valid),'unique_stable_ids':len(set(valid)),'hwg_intersection':len(set(valid)&hwg),'v48_intersection':len(set(valid)&ann),'triple_intersection':len(set(valid)&hwg&ann),'sample':v[:5]}
    if len(cnt)<=100:item['value_counts']=dict(cnt)
    if 'pseudotime' in key.lower():
     import math
     nums=[]
     for x in v:
      try:
       a=float(x)
       if math.isfinite(a):nums.append(a)
      except ValueError:pass
     item['finite_numeric']=len(nums);item['range']=[min(nums),max(nums)] if nums else None
    info['fields'][key]=item
   out['axis'][axis]=info
  for key in ['X','raw/X','layers','obsm','uns']:
   if key not in f:continue
   o=f[key];out['matrices'][key]={'keys':list(o) if isinstance(o,h5py.Group) else None,'shape':list(o.shape) if isinstance(o,h5py.Dataset) else list(o.attrs.get('shape',[])),'encoding':dec(o.attrs.get('encoding-type',''))}
 return out
PAT=re.compile(r'gage.?seq|gse238001|cd34|cd[-_]hic[-_]0722|gsm76577',re.I)
META=re.compile(r'\.(?:pairs(?:\.gz)?|tsv(?:\.gz)?|csv(?:\.gz)?|txt(?:\.gz)?|json|ya?ml|md|h5ad|h5|cool|mcool|npz|parquet|rds|pkl|tar(?:\.gz)?|zip|py|sh)$',re.I)
def inventory(root,excluded):
 rows=[];errors=[];n=0;start=time.monotonic();stop=None
 for d,dirs,files in os.walk(root,followlinks=False,onerror=lambda e:errors.append(str(e))):
  p=Path(d); dirs[:]=sorted(x for x in dirs if x not in {'.git','node_modules','.cache','__pycache__','venv','.venv','site-packages'} and not (p/x).is_symlink() and (p/x)!=excluded)
  n+=len(dirs)+len(files)
  if n>1500000 or time.monotonic()-start>900:stop='limit';break
  for x in sorted(files):
   q=p/x
   if not PAT.search(str(q)) or not META.search(x) or q.is_symlink():continue
   try:rows.append([str(q),q.stat().st_size])
   except OSError as e:errors.append(str(e))
 return rows,{'entries':n,'stop':stop,'errors':errors,'seconds':time.monotonic()-start}
def download(url,dst,tmp,maxbytes):
 if dst.exists() or dst.is_symlink():raise ValueError('refusing existing destination '+str(dst))
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'GeneCoDy-G02/1.0'}),timeout=90) as r, tmp.open('xb') as f:
  if not r.geturl().startswith('https://'):raise ValueError('non-HTTPS redirect')
  n=0
  while True:
   b=r.read(1024*1024)
   if not b:break
   n+=len(b)
   if n>maxbytes:raise ValueError('download size limit')
   f.write(b)
  if n==0:raise ValueError('empty download')
  return {'url':url,'resolved_url':r.geturl(),'bytes':n,'sha256':sha(tmp),'last_modified':r.headers.get('Last-Modified'),'etag':r.headers.get('ETag')}
def main():
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--root',type=Path,default=Path('/data'));a=p.parse_args();repo=a.repo.resolve();out=a.out.resolve()
 if repo==out or repo in out.parents or out.exists():raise ValueError('output must be new outside repo')
 out.mkdir(parents=True);ref=repo/'data/reference/GRCh38.p14/gencode_v48'; hwg,ident=load_hwg(repo/'data/HWG.h5ad');dump(out/'hwg.json',ident)
 if ref.exists() or any(x.is_symlink() for x in [repo/'data',repo/'data/reference',repo/'data/reference/GRCh38.p14',ref]):raise ValueError('existing or symlinked reference destination; stop')
 assets={};stage=out/'download_stage';stage.mkdir()
 for name,url in URLS.items():assets[name]=download(url,ref/name,stage/name,256*1024**2 if name==GTF else 4*1024**2)
 cs,headers=sizes(stage/ASM);v,vm=gtf(stage/GTF,cs,True);vu=unique(v)
 if len(vu)<50000:raise ValueError('unexpectedly few unique annotation genes')
 table(stage/'chrom.sizes',['chrom','length_bp'],[(c,cs[c]) for c in CHROMS]); # headered TSV by design
 table(stage/'genes_v48.tsv',['gene_id','chrom','start0','end0','strand','gene_name','gene_biotype','gene_version'],[[g,*vu[g]] for g in sorted(vu)])
 for name in ['chrom.sizes','genes_v48.tsv']:assets[name]={'derived':True,'bytes':(stage/name).stat().st_size,'sha256':sha(stage/name)}
 dump(stage/'manifest.json',{'reference':'GRCh38.p14','annotation':'GENCODE v48 CHR comprehensive','coord':'0-based half-open','assets':assets,'PAR_Y_policy':'excluded from stable ID matching, not collapsed','conflicting_stable_ids':vm['conflict_ids'],'assembly_headers':headers})
 dump(out/'v48_details.json',vm);table(out/'hwg_v48.tsv',['gene_id','status','chrom','start0','end0','strand','gene_name','biotype','version'],[[g,'unique',*vu[g]] if g in vu else [g,'conflict' if g in v else 'absent',*(['']*7)] for g in sorted(hwg)])
 result={'v48_unique':len(vu),'hwg_v48_unique':len(hwg&set(vu)),'hwg_v48_coverage':len(hwg&set(vu))/len(hwg),'reference_installed':False,'e113':None,'rna':None}
 # only install validated official references; no overwrite, no Git writes
 ref.parent.mkdir(parents=True,exist_ok=True);ref.mkdir();
 for name in [*assets,'manifest.json']:shutil.copy2(stage/name,ref/name)
 for name,meta in assets.items():
  if sha(ref/name)!=meta['sha256']:raise ValueError('install hash mismatch')
 result['reference_installed']=True;dump(out/'summary.json',result)
 try:
  t=unique(tsv113(E113,cs)); e,em=gtf(E113_GTF,cs);eu=unique(e);dump(out/'e113_gtf_details.json',em)
  metrics,rows=compare(t,eu,set(t)|set(eu));table(out/'e113_tsv_vs_gtf_diffs.tsv',['gene_id','fields',*['tsv_'+x for x in ['chrom','start0','end0','strand','symbol','biotype','version']],*['gtf_'+x for x in ['chrom','start0','end0','strand','symbol','biotype','version']]],rows)
  cross,rows=compare(eu,vu,hwg);table(out/'e113_vs_v48_hwg_diffs.tsv',['gene_id','fields',*['e113_'+x for x in ['chrom','start0','end0','strand','symbol','biotype','version']],*['v48_'+x for x in ['chrom','start0','end0','strand','symbol','biotype','version']]],rows)
  result['e113']={'tsv_sha256':sha(E113),'gtf_sha256':sha(E113_GTF),'tsv_vs_gtf':metrics,'gtf_v48_hwg':cross,'hwg_e113_unique':len(hwg&set(eu)),'tsv_coordinate_validation':metrics['identical_coordinates_strand']==len(set(t)|set(eu))}
 except Exception as ex:result['e113']={'error':str(ex)}
 dump(out/'summary.json',result)
 try:result['rna']=h5audit(RNA,hwg,set(vu));dump(out/'rna_schema.json',result['rna'])
 except Exception as ex:result['rna']={'error':str(ex)}
 rows,scan=inventory(a.root,out);table(out/'cd34_inventory.tsv',['path','bytes'],rows);dump(out/'scan.json',scan);result['inventory_rows']=len(rows);result['inventory_partial']=bool(scan['stop'] or scan['errors']);dump(out/'summary.json',result)
 print('G02_REFERENCE_AUDIT_COMPLETE',result['hwg_v48_unique'],len(rows),'scientific acceptance pending')
if __name__=='__main__':main()
