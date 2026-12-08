#!/usr/bin/env python3
"""Read-only discovery and annotation audit. No network, no repository writes."""
import argparse, csv, gzip, hashlib, json, os, re, time
from pathlib import Path
from collections import Counter, defaultdict

EXPECTED_SHA='4b08a94d9fa49a659b0b947a4e188664e3c158795267603c84a39d8a26fe2cbd'
EXPECTED_N=19626
ID_RE=re.compile(r'^(ENSG\d{11})(?:\.(\d+))?$')
EXT_RE=re.compile(r'\.(gtf|gff3?|bed|tsv|csv|txt|parquet|feather|h5ad|h5|hdf5|xlsx|sqlite|db|rds|rda|json|pkl|pickle|npz)(?:\.gz)?$',re.I)
ANNOT_RE=re.compile(r'annot|gencode|ensembl|biomart|gene.?bod|gene.?coord|gene.?loc|gene.?position|gene.?info|gene.?map|gene.?id|gene.?symbol|gene.?name|gene.?meta|gene.?feature|gene.?list|hg19|hg38|grch37|grch38|refseq|refgene|genome.?build|chrom.?size|hard.?wired|(?:^|[/_.-])hwg(?:$|[/_.-])|(?:^|[/_.-])genes?(?:$|[/_.-])',re.I)
ID_NAMES={'gene_id','ensembl_gene_id','ensembl_gene_stable_id','gene_stable_id','ensembl_gene_id_version','gene_stable_id_version','ensembl_id','ensembl_gene','geneid'}
ALIASES={'chrom':{'chrom','chromosome','chromosome_name','seqname','seqnames','seqid','chr','chromosome_scaffold_name','chromosome_scaffold'},'start':{'start','gene_start','gene_start_bp','start_position','chromstart','txstart','gene_start_position'},'end':{'end','gene_end','gene_end_bp','end_position','chromend','txend','gene_end_position'},'strand':{'strand','gene_strand'},'name':{'gene_name','gene_symbol','external_gene_name','symbol','hgnc_symbol'},'biotype':{'gene_type','gene_biotype','biotype'}}
MAX_ENTRIES=1_000_000; MAX_SCAN_SECONDS=600; MAX_PARSE_BYTES=512*1024**2; MAX_ROWS=10_000_000; MAX_PARSE_SECONDS=180; MAX_AUTO=100

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024**2),b''): h.update(b)
 return h.hexdigest()
def norm(s): return re.sub(r'[^a-z0-9]+','_',s.strip().lower()).strip('_')
def decode(x): return x.decode() if isinstance(x,bytes) else str(x)
def stable(s):
 m=ID_RE.fullmatch(s.strip()); return m.group(1) if m else None
def op(p): return gzip.open(p,'rt',encoding='utf-8-sig',errors='strict') if str(p).lower().endswith('.gz') else open(p,encoding='utf-8-sig',errors='strict')
def dump(p,obj): p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def tsv(p,rows,fields):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',extrasaction='ignore'); w.writeheader(); w.writerows(rows)
def load_hwg(p):
 import h5py
 digest=sha(p)
 if digest!=EXPECTED_SHA: raise ValueError('HWG_SHA_MISMATCH '+digest)
 with h5py.File(p,'r') as f:
  ids=[decode(x) for x in f['obs/gene_id'][:]]; var=[decode(x) for x in f['var/gene_id'][:]]
  if len(ids)!=EXPECTED_N or len(set(ids))!=EXPECTED_N or ids!=var or any(stable(x)!=x for x in ids): raise ValueError('HWG_IDENTITY_MISMATCH')
  if int(f['uns/canonical_string_threshold'][()])!=300 or decode(f['uns/canonical_string_operator'][()])!='>': raise ValueError('HWG_THRESHOLD_MISMATCH')
  return set(ids), {'path':str(p),'sha256':digest,'nodes':len(ids),'string_threshold':300,'string_operator':'>','historical_tf_source':decode(f['uns/human_tf_source_file'][()]),'historical_tf_database':decode(f['uns/human_tf_database_file'][()])}

def discover(root,priority,excluded):
 rows=[]; issues=[]; visited=set(); count=0; started=time.monotonic(); stop=None
 def err(e): issues.append({'kind':'walk_error','path':str(e.filename),'detail':str(e)})
 for base in [*priority,root]:
  if not base.is_dir(): continue
  for d,dirs,files in os.walk(base,topdown=True,followlinks=False,onerror=err):
   dp=Path(d); key=str(dp)
   if key in visited or any(dp==x or x in dp.parents for x in excluded): dirs[:]=[]; continue
   visited.add(key); dirs.sort(); files.sort(); count+=len(dirs)+len(files)
   dirs[:]=[x for x in dirs if x not in {'.git','__pycache__','node_modules','.cache','.venv','venv','site-packages'} and not (dp/x).is_symlink()]
   if count>MAX_ENTRIES or time.monotonic()-started>MAX_SCAN_SECONDS: stop='entry_or_time_limit'; break
   for n in files:
    p=dp/n; s=str(p); lower=n.lower(); in_hwg=bool(re.search(r'(?:^|/)hwg(?:/|$)',str(dp),re.I)); ext=EXT_RE.search(n)
    direct=n.lower()=='hwg.h5ad'; annotation=bool(re.search(r'\.(gtf|gff3?)(?:\.gz)?$',n,re.I)); docs=bool(re.search(r'^(readme|manifest|metadata|config|provenance|reference|assembly|dataset)',n,re.I))
    if not (direct or annotation or (ext and ANNOT_RE.search(s)) or (in_hwg and (ext or docs))): continue
    try:
     if p.is_symlink() or not p.is_file(): continue
     st=p.stat(); rows.append({'path':s,'bytes':st.st_size,'priority_hwg':in_hwg,'kind':'hwg' if direct else 'gene_annotation' if annotation else 'table_or_other','suffix':ext.group(0).lower() if ext else '', 'mtime_ns':st.st_mtime_ns})
    except OSError as e: issues.append({'kind':'stat_error','path':s,'detail':str(e)})
  if stop: break
 return rows,issues,{'entries_seen':count,'directories_seen':len(visited),'elapsed_seconds':round(time.monotonic()-started,2),'stop':stop,'walk_errors':len(issues),'skips':'symlinks; .git, caches, virtualenvs, node_modules; designated output directory'}

def inspect(p,hwg):
 """Only explicit gene features or unambiguous named columns. Preserve coordinates."""
 suffix=str(p).lower(); fmt='gtf' if re.search(r'\.gtf(?:\.gz)?$',suffix) else 'gff' if re.search(r'\.gff3?(?:\.gz)?$',suffix) else 'table'
 res={'path':str(p),'format':fmt,'status':'OK','coordinate_convention':'1-based-inclusive' if fmt!='table' else 'UNKNOWN','assembly':'UNKNOWN','assembly_evidence':[], 'headers':[], 'columns':{},'rows_scanned':0}
 values=defaultdict(set); rawids=defaultdict(set); valid_ids=set(); invalid_coord_ids=set(); invalid_strand_ids=set(); missing_strand_ids=set(); gene_ids=set(); observed=0; started=time.monotonic(); bytes_read=0
 def account(line):
  nonlocal bytes_read
  bytes_read+=len(line.encode('utf-8'))
  if bytes_read>MAX_PARSE_BYTES or time.monotonic()-started>MAX_PARSE_SECONDS: raise RuntimeError('parse_byte_or_time_limit')
 def lines(f):
  for line in f:
   account(line); yield line
 def add(raw,ch='',a='',b='',strand=''):
  nonlocal observed
  gid=stable(raw)
  if not gid:return
  gene_ids.add(gid); observed+=1
  if gid not in hwg:return
  rawids[gid].add(raw)
  try:
   if not ch or ch in {'.','NA','nan'}: raise ValueError()
   aa=int(a); bb=int(b)
   if aa<(1 if fmt!='table' else 0) or bb<aa:raise ValueError()
  except (ValueError,TypeError): invalid_coord_ids.add(gid); return
  ss=str(strand).strip(); ss={'1':'+','-1':'-'}.get(ss,ss)
  if not ss or ss in {'.','?','NA','nan'}: missing_strand_ids.add(gid)
  elif ss not in {'+','-'}: invalid_strand_ids.add(gid)
  values[gid].add((ch,aa,bb,ss)); valid_ids.add(gid)
 try:
  with op(p) as f:
   it=lines(f)
   if fmt!='table':
    for line in it:
     if line.startswith('#'):
      if len(res['headers'])<40:res['headers'].append(line.rstrip()[:1000])
      if re.search(r'genome.build|genome.version|assembly|genome-build|GRCh3[78]|hg19|hg38',line,re.I) and len(res['assembly_evidence'])<30:res['assembly_evidence'].append(line.rstrip()[:1000])
      continue
     if not line.strip():continue
     res['rows_scanned']+=1
     if res['rows_scanned']>MAX_ROWS:raise RuntimeError('row_limit')
     fields=line.rstrip('\n').split('\t')
     if len(fields)!=9 or fields[2]!='gene':continue
     attr=fields[8]; gid=''
     if fmt=='gtf':
      m=re.search(r'(?:^|;\s*)gene_id\s+"([^"]+)"',attr); gid=m.group(1) if m else ''
     else:
      attrs=dict(x.split('=',1) for x in attr.split(';') if '=' in x)
      gid=attrs.get('gene_id',attrs.get('ID','')); gid=gid.removeprefix('gene:')
     add(gid,fields[0],fields[3],fields[4],fields[6])
   else:
    header=None
    for line in it:
     if not line.strip():continue
     if line.startswith('#'):
      if len(res['headers'])<40:res['headers'].append(line.rstrip()[:1000])
      continue
     header=line;break
    if header is None:raise ValueError('empty_file')
    delimiter='\t' if '\t' in header else ',' if ',' in header else None
    if delimiter is None:raise ValueError('not_explicit_delimited_table')
    cols=next(csv.reader([header],delimiter=delimiter)); nn=[norm(c) for c in cols]; res['headers'].append(header.rstrip()[:2000])
    def pick(names):
     found=[i for i,x in enumerate(nn) if x in names]; return found[0] if len(found)==1 else None
    ids=pick(ID_NAMES); mapping={k:pick(v) for k,v in ALIASES.items()}; res['columns']={k:cols[v] if v is not None else None for k,v in {'gene_id':ids,**mapping}.items()}
    if ids is None:raise ValueError('no_unique_explicit_ensembl_gene_id_column')
    for row in csv.reader(it,delimiter=delimiter):
     res['rows_scanned']+=1
     if res['rows_scanned']>MAX_ROWS:raise RuntimeError('row_limit')
     if len(row)!=len(cols):continue
     def get(k):return row[mapping[k]] if mapping[k] is not None else ''
     add(row[ids],get('chrom'),get('start'),get('end'),get('strand'))
 except (OSError,UnicodeError,ValueError,RuntimeError,csv.Error) as e:res['status']='PARTIAL_OR_UNSUPPORTED';res['reason']=str(e)
 # Only declare assembly when the actual header states it explicitly, never from path alone.
 # Raw evidence remains available for human review; no final coordinate table is produced.
 evidence='\n'.join(res['assembly_evidence']+res['headers']); builds=set(re.findall(r'\b(?:GRCh37|GRCh38|hg19|hg38)(?:\.p\d+)?\b',evidence,re.I)); res['assembly_tokens']=sorted(builds)
 matched=gene_ids & hwg; conflicts={x for x,v in values.items() if len(v)>1}; unique={x for x,v in values.items() if len(v)==1 and x not in invalid_coord_ids}; strict={x for x in unique if next(iter(values[x]))[3] in {'+','-'} and x not in invalid_strand_ids and x not in missing_strand_ids}
 res.update({'bytes_decoded':bytes_read,'gene_id_rows':observed,'distinct_ensembl_ids':len(gene_ids),'hwg_ids_matched':len(matched),'hwg_match_fraction':len(matched)/len(hwg),'hwg_ids_unique_coordinate':len(unique),'hwg_ids_unique_coordinate_and_strand':len(strict),'hwg_coordinate_conflicts':len(conflicts),'hwg_invalid_coordinate_ids':len(invalid_coord_ids),'hwg_missing_strand_ids':len(missing_strand_ids),'hwg_invalid_strand_ids':len(invalid_strand_ids),'hwg_version_collisions':sum(len(v)>1 for v in rawids.values()),'unmatched_hwg_examples':sorted(hwg-matched)[:20],'conflict_examples':[{ 'gene_id':x,'raw_coordinates':sorted(values[x])[:10]} for x in sorted(conflicts)[:20]],'chromosome_counts_unique':dict(Counter(next(iter(values[x]))[0] for x in unique))})
 return res

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',default='/data');ap.add_argument('--hwg',required=True);ap.add_argument('--out',required=True);args=ap.parse_args()
 root=Path(args.root).resolve(); hwgpath=Path(args.hwg).resolve(); out=Path(args.out).resolve()
 if out.exists():raise SystemExit('Output path already exists; use a fresh directory')
 if not root.is_dir():raise SystemExit('Root is not a directory')
 out.mkdir(parents=True); ids,meta=load_hwg(hwgpath); dump(out/'hwg_identity.json',meta)
 rows,issues,scan=discover(root,[root/'data/HWG',root/'HWG'],[out]); rows.sort(key=lambda x:(not x['priority_hwg'],x['kind']!='gene_annotation',x['path']))
 tsv(out/'inventory.tsv',rows,['path','bytes','priority_hwg','kind','suffix','mtime_ns']);dump(out/'scan.json',scan);dump(out/'scan_issues.json',issues)
 eligible=[]; skipped=[]
 for x in rows:
  if x['kind']=='hwg':continue
  name=Path(x['path']).name
  explicit_annotation=x['kind']=='gene_annotation' or bool(ANNOT_RE.search(name))
  known_metadata=name in {'DatabaseExtract_v_1.01.csv','TFs_Ensembl_v_1.01.txt'}
  matrix_like=bool(re.search(r'contact|expression|count.?matrix|(?:^|[_.-])pairs?(?:[_.-]|$)|fast.?higashi|(?:^|[_.-])hic(?:[_.-]|$)',name,re.I))
  if re.search(r'\.(gtf|gff3?|tsv|csv|txt)(?:\.gz)?$',name,re.I) and (explicit_annotation or known_metadata) and not matrix_like:eligible.append(x)
  else:skipped.append({'path':x['path'],'reason':'inventory_only_nonannotation_name_or_unsupported_format'})
 audits=[]; budget_start=time.monotonic()
 for i,x in enumerate(eligible):
  if i>=MAX_AUTO or time.monotonic()-budget_start>1800 or x['bytes']>MAX_PARSE_BYTES:skipped.append({'path':x['path'],'reason':'candidate_count_or_total_time_or_file_size_limit'});continue
  r=inspect(Path(x['path']),ids);audits.append(r)
  print('AUDIT',r['hwg_ids_matched'],r['hwg_ids_unique_coordinate'],r['status'],r['path'],flush=True)
 dump(out/'candidate_details.json',audits);dump(out/'unparsed_candidates.json',skipped)
 cols=['path','format','status','reason','coordinate_convention','hwg_ids_matched','hwg_match_fraction','hwg_ids_unique_coordinate','hwg_ids_unique_coordinate_and_strand','hwg_coordinate_conflicts','hwg_invalid_coordinate_ids','hwg_missing_strand_ids','hwg_version_collisions','assembly_tokens']
 audits.sort(key=lambda r:(r['status']!='OK',-r['hwg_ids_unique_coordinate_and_strand'],-r['hwg_ids_matched'],r['path']))
 tsv(out/'candidate_summary.tsv',audits,cols)
 summary={'status':'G01_DISCOVERY_COMPLETE' if not scan['stop'] and not scan['walk_errors'] and not any(x['reason']!='inventory_only_nonannotation_name_or_unsupported_format' for x in skipped) and all(r['status']=='OK' for r in audits) else 'G01_DISCOVERY_PARTIAL','inventory_candidates':len(rows),'audited_candidates':len(audits),'inventory_only_or_skipped':len(skipped),'best_coordinate_candidates':[{'path':r['path'],'matched':r['hwg_ids_matched'],'unique_coordinate':r['hwg_ids_unique_coordinate'],'unique_coordinate_and_strand':r['hwg_ids_unique_coordinate_and_strand'],'status':r['status']} for r in audits[:10]],'annotation_approved':False,'note':'Discovery only. No assembly or final coordinates selected. Non-text candidates remain inventory-only.'}
 dump(out/'summary.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
