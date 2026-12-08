#!/usr/bin/env python3
from pathlib import Path
import hashlib,subprocess,sys,zipfile,json,traceback
P=Path(__file__).resolve().parent
WORK=Path('/data/projects/GeneCoDy_G04D2_R1_work'); ZIP=Path('/data/projects/GeneCoDy_G04D2_R1_return.zip'); PY='/data/envs/gjepa/bin/python'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 if sys.executable!=PY:raise RuntimeError('Run with '+PY)
 if WORK.exists() or ZIP.exists():raise RuntimeError('Existing task outputs; stop, no overwrite')
 for l in (P/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(maxsplit=1);
  if sha(P/n)!=h:raise ValueError('package hash: '+n)
 WORK.mkdir(); codes={}; error=None
 try:
  for label,args in [('tests',['-m','unittest','-v','test_joint']),('selection',['joint.py',str(WORK/'results')])]:
   with (WORK/(label+'.log')).open('w') as log:
    codes[label]=subprocess.run([PY,*args],cwd=P,stdout=log,stderr=subprocess.STDOUT).returncode
   if codes[label]!=0:break
 except Exception:
  error=traceback.format_exc()
 (WORK/'execution.json').write_text(json.dumps(dict(exit_codes=codes,error=error),indent=2)+'\n')
 (WORK/'cleanup_manifest.tsv').write_text('path\tcondition\n'+str(WORK)+'\tuser confirmed receipt and acceptance\n'+str(ZIP)+'\tuser confirmed receipt and acceptance\n')
 files=sorted(p for p in WORK.rglob('*') if p.is_file());(WORK/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(WORK)}\n' for p in files))
 with zipfile.ZipFile(ZIP,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(WORK.rglob('*')):
   if p.is_file():z.write(p,p.relative_to(WORK))
 print('RETURN',ZIP,ZIP.stat().st_size,sha(ZIP));ok=codes=={'tests':0,'selection':0} and error is None;print('G04D2_R1_EXECUTION_PASS' if ok else 'G04D2_R1_PARTIAL_OR_BLOCKED');return 0 if ok else 1
if __name__=='__main__':sys.exit(main())
