#!/usr/bin/env python3
"""One-time archival migration. No training or source repository writes."""
import csv, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
PKG=Path(__file__).resolve().parent
ROOT=Path('/data/projects/VirtualGenome/GeneCoDy')
VG=Path('/data/projects/VirtualGenome/Virtual-Genome')
SOURCE=VG/'reports/gjepa_v34_m6r52b_author_fasthigashi_fig6ac_20261116'
DEST=ROOT/'data/pseudotime/cd34_v1'
STAGE=ROOT/'data/pseudotime/.cd34_v1_G04C2_R1_staging'
PIN='71182a9bdee2b96cd1676e1448285c5705a354e7'
CORE=['compare.py','pilot.py','previous_audit.py','snapshot.py','test_compare.py','cohort.tsv','membership.tsv','CD-0722-1_cells.tsv','CD-0722-2_cells.tsv','CD-0722-4_cells.tsv','fh.npz','fh_manifest.tsv','rna_r2.tsv','rna_r2_panel.txt','shared_data_sources.json','G04C2_original_TASK.md','TASK.md','replay_fh.py','run_fh_local.py','archive.py','run.sh','package_return.py','test_archive.py','publish_candidates.py']
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(b,msg):
 if not b:raise RuntimeError(msg)
def git(root):
 return {k:subprocess.check_output(['git','-C',str(root),*a],text=True) for k,a in [('head',['rev-parse','HEAD']),('status',['status','--porcelain=v1','--untracked-files=all'])]}
def regular(p):
 check(p.is_file() and not p.is_symlink(),f'not regular: {p}');return p
def files_under(p):
 check(p.is_dir() and not p.is_symlink(),f'missing directory: {p}')
 for d,ds,fs in os.walk(p,followlinks=False):
  ds[:]=sorted(x for x in ds if x not in ('.git','__pycache__','.pytest_cache'))
  for x in ds:check(not (Path(d)/x).is_symlink(),f'directory symlink: {Path(d)/x}')
  for x in sorted(fs):
   if x.endswith(('.pyc','.pyo')) or x=='.git':continue
   yield regular(Path(d)/x)
def copy_verified(s,d,expected=None):
 regular(s);h=sha(s);check(expected is None or h==expected,f'source hash mismatch: {s}');check(not d.exists() and not d.is_symlink(),f'destination exists: {d}')
 d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(s,d);check(not d.is_symlink() and sha(d)==h,f'copy mismatch: {d}');return {'source':str(s),'bytes':d.stat().st_size,'sha256':h}
def table(p):
 with p.open(newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def plan():
 records=[]
 def add(s,d,expected=None):records.append((regular(s),Path(d),expected))
 for n in CORE:add(PKG/n,n)
 for q in files_under(PKG/'fh_evidence'):add(q,Path('fast_higashi/history')/q.relative_to(PKG/'fh_evidence'))
 # Complete code package, not entire unrelated sandbox. Preserve available distribution metadata/notices.
 vendor=SOURCE/'sandbox/Fast-Higashi'; pydeps=SOURCE/'sandbox/pydeps'
 prov=json.loads((PKG/'fh_evidence/fh_provenance.json').read_text())
 approved={Path(x['path']).relative_to(SOURCE).as_posix():x['sha256'] for x in prov['source_records'] if x.get('sha256')}
 for name,src in [('Fast-Higashi',vendor),('pydeps/opt_einsum',pydeps/'opt_einsum')]:
  folder=src/'fasthigashi' if name=='Fast-Higashi' else src
  for q in files_under(folder):add(q,Path('fast_higashi/sandbox')/name/q.relative_to(src),approved.get(q.relative_to(SOURCE).as_posix()))
 for q in sorted(vendor.iterdir()):
  if q.is_file() and (q.name.lower().startswith(('license','copying','notice','readme','requirements')) or q.name in ('setup.py','pyproject.toml','setup.cfg')):
   add(q,Path('fast_higashi/sandbox/Fast-Higashi')/q.name,approved.get(q.relative_to(SOURCE).as_posix()))
 for d in sorted(pydeps.glob('opt_einsum-*.dist-info')):
  for q in files_under(d):add(q,Path('fast_higashi/sandbox/pydeps')/q.relative_to(pydeps))
 active_rel={s.relative_to(SOURCE).as_posix() for s,d,_ in records if s.is_relative_to(SOURCE)}
 for rel,h in approved.items():
  if rel.startswith(('sandbox/Fast-Higashi/fasthigashi/','sandbox/pydeps/opt_einsum/')):
   check(rel in active_rel,f'previously verified vendor file missing: {rel}')
 check(any(str(d).endswith('FastHigashi_Wrapper.py') for _,d,_ in records),'FH wrapper missing')
 check(any(str(d).endswith('opt_einsum/__init__.py') for _,d,_ in records),'opt_einsum missing')
 # Required cache for independent FH refit: original 22 packed input arrays; never unpickle during migration.
 for i in range(1,23):
  n=f'chr{i}_sparse_adj.npy';add(SOURCE/'cache/fh_raw'/n,'fast_higashi/cache/fh_raw/'+n)
 add(SOURCE/'cache/hg38.chrom.sizes','fast_higashi/cache/hg38.chrom.sizes')
 add(SOURCE/'manifests/cohort837.tsv','fast_higashi/manifests/cohort837.tsv')
 optional=['manifests/contacts_500kb_qc.tsv','cache/fh_work/qc.npy','cache/fh_work/reorder.npy','cache/fh_meta/label_info.pickle','results/fh_fit/results_alldim1_0.6_rank_64_niterp_1_r52b837.pkl']
 absent=[]
 for rel in optional:
  q=SOURCE/rel
  if q.exists():
   if rel.endswith('.pkl'):check(q.stat().st_size==300989539,'historical checkpoint size mismatch')
   add(q,Path('fast_higashi')/rel)
  else:absent.append(rel)
 # Historical driver adapted only to remove fallback to another repo.
 add(PKG/'run_fh_local.py','fast_higashi/src/run_fh.py')
 check(len({d for _,d,_ in records})==len(records),'duplicate archive destinations')
 return records,absent

def verify(dest):
 m=json.loads((dest/'archive_manifest.json').read_text());seen=set()
 for rel,rec in m['files'].items():
  q=Path(rel);check(not q.is_absolute() and '..' not in q.parts,'invalid manifest path');f=regular(dest/q);check(f.stat().st_size==rec['bytes'] and sha(f)==rec['sha256'],f'archive mismatch: {rel}');seen.add(rel)
 check(seen=={q.relative_to(dest).as_posix() for q in files_under(dest) if q!=dest/'archive_manifest.json'},'archive file set mismatch')
 return m

def install(out):
 out.mkdir(parents=True,exist_ok=True);check(ROOT.is_dir() and ROOT.resolve()==ROOT,'unexpected GeneCoDy root')
 check(not DEST.exists() and not DEST.is_symlink() and not STAGE.exists() and not STAGE.is_symlink(),'destination or staging already exists; do not overwrite')
 before=git(ROOT);src_before=git(VG);(out/'git_before.json').write_text(json.dumps({'genecody':before,'source':src_before},indent=2)+'\n')
 recs,missing=plan();size=sum(s.stat().st_size for s,_,_ in recs)
 check(shutil.disk_usage(ROOT).free>size+512*1024**2,f'insufficient disk space; planned bytes {size}')
 shared=json.loads((PKG/'shared_data_sources.json').read_text())
 for r in [shared['RNA'],shared['E113'],*shared['HiC']]:
  f=Path(r['path']);check(f.is_file() and f.resolve().is_relative_to(Path('/data/data')),f'shared path missing or points into another repository: {f}')
  if 'bytes' in r:check(f.stat().st_size==r['bytes'],f'raw source size mismatch: {f}')
 # RNA/E113 full hash is also checked in the unchanged G04C2 preflight. No new raw scan.
 STAGE.parent.mkdir(parents=True,exist_ok=True);check(STAGE.parent.resolve()==STAGE.parent,'archive parent symlink');STAGE.mkdir();m={}
 for s,d,h in recs:
  m[d.as_posix()]=copy_verified(s,STAGE/d,h);print('COPIED',d,m[d.as_posix()]['bytes'],flush=True)
 fm=table(STAGE/'fh_manifest.tsv');cm=table(STAGE/'fast_higashi/manifests/cohort837.tsv')
 check(len(cm)==len(fm)==837 and [r['author_cell_id'] for r in cm]==[r['author_cell_id'] for r in fm],'cache cohort order mismatch')
 # Only this designated migration is permitted to change the GeneCoDy status.
 check(git(VG)==src_before,'source repo changed');check(git(ROOT)['head']==before['head'],'GeneCoDy HEAD changed')
 manifest={'status':'G04C2_R1_LOCAL_ARCHIVE_READY','historical_fit_commit':PIN,'source_note':'original cache/source bytes, not newly trained; historical scripts with old paths are evidence only','missing_optional':missing,'bytes':size,'files':m,'shared_data_note':'raw pairs size/existence only checked here; G02C pinned SHA retained; RNA/E113 hash checked by comparison; no external repo runtime input','publication':'local only; no add/commit/push'}
 (STAGE/'archive_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');verify(STAGE);check(not DEST.exists(),'archive collision');STAGE.rename(DEST)
 (out/'archive_manifest.json').write_bytes((DEST/'archive_manifest.json').read_bytes());(out/'git_after_install.json').write_text(json.dumps({'genecody':git(ROOT),'source':git(VG)},indent=2)+'\n')
 print('G04C2_R1_LOCAL_ARCHIVE_READY',len(m),size,flush=True)
if __name__=='__main__':
 if sys.argv[1]=='verify':verify(DEST);print('ARCHIVE_HASH_PASS')
 elif sys.argv[1]=='install':install(Path(sys.argv[2]))
 else:raise SystemExit('invalid mode')
