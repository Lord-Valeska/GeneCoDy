#!/usr/bin/env python3
"""Future opt-in replay from archived 500kb sparse matrices; never invoked by G04C2-R1."""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PY='/data/envs/gjepa/bin/python'
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',required=True,type=Path);p.add_argument('--execute',action='store_true');a=p.parse_args()
 if not a.execute:raise SystemExit('Replay is not authorized without --execute; G04C2-R1 never calls this script')
 w=a.workspace.resolve();base=ROOT.resolve()
 if w.exists() or w.is_relative_to(base) or not w.is_relative_to(Path('/data/projects')):raise SystemExit('require fresh workspace outside archive under /data/projects')
 m=json.loads((ROOT/'archive_manifest.json').read_text())
 src=ROOT/'fast_higashi'
 # Only copy verified replay inputs, never original fit outputs or historical external-path scripts.
 paths=['src/run_fh.py','cache/hg38.chrom.sizes','manifests/cohort837.tsv']+[f'cache/fh_raw/chr{i}_sparse_adj.npy' for i in range(1,23)]
 paths += [k.removeprefix('fast_higashi/') for k in m['files'] if k.startswith('fast_higashi/sandbox/')]
 for rel in paths:
  q=src/rel;rec=m['files']['fast_higashi/'+rel]
  if q.is_symlink() or not q.is_file():raise RuntimeError(q)
  with q.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  if h!=rec['sha256']:raise RuntimeError('hash mismatch '+str(q))
 w.mkdir()
 for rel in paths:
  dst=w/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src/rel,dst)
 (w/'configs').mkdir();(w/'results').mkdir()
 subprocess.run([PY,str(w/'src/run_fh.py')],check=True,cwd=w)
if __name__=='__main__':main()
