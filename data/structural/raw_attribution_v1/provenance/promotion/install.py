#!/usr/bin/env python3
"""Replace the obsolete archive only after verifying the new independent archive."""
import hashlib,json,os,re,shutil,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
REPO=Path('/data/projects/VirtualGenome/GeneCoDy')
WORK=Path('/data/projects/GeneCoDy_G05C1_R1_work')
DEST=REPO/'data/structural/raw_attribution_v1'
STAGE=DEST.with_name('.raw_attribution_v1_G05C1_R2_stage')
BACKUP=Path('/data/projects/GeneCoDy_G05C1_R2_retired_archive')
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
def load(p):return json.loads(p.read_text())
def safe_rel(n):
    p=Path(n);need(n and not p.is_absolute() and '..' not in p.parts and p.as_posix()==n,'unsafe relative path '+str(n));return p
def verify(p,h,size=None):
    need(isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h),'invalid SHA256 '+str(p))
    need(p.is_file() and not p.is_symlink() and p.resolve()==p.absolute(),'unsafe/missing file '+str(p))
    need(size is None or p.stat().st_size==size,'size mismatch '+str(p));a=sha(p);need(a==h,f'hash mismatch {p}: expected {h}, actual {a}')
def tree(root):
    need(root.is_dir() and root.resolve()==root.absolute(),'unsafe directory '+str(root));out={}
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(),'symlink '+str(p))
        need(p.is_file() or p.is_dir(),'special file '+str(p))
        if p.is_file():out[p.relative_to(root).as_posix()]={'bytes':p.stat().st_size,'sha256':sha(p)}
    return out
def check_tree(root,records,manifest='archive_manifest.json'):
    actual=tree(root);need(set(actual)==set(records)|{manifest},'archive closure mismatch '+str(root))
    for n,r in records.items():
        safe_rel(n);need(re.fullmatch('[0-9a-f]{64}',r['sha256']) and actual[n]==r,'archive record mismatch '+n)
    return actual[manifest]
def copy(src,dst,r):
    verify(src,r['sha256'],r['bytes']);dst.parent.mkdir(parents=True,exist_ok=True)
    need(not dst.exists() and not dst.is_symlink(),'existing destination '+str(dst));shutil.copyfile(src,dst);verify(dst,r['sha256'],r['bytes'])
def copy_local(src,dst):copy(src,dst,{'bytes':src.stat().st_size,'sha256':sha(src)})
def git(*args):return subprocess.check_output(['git','-C',str(REPO),*args],text=True).strip()
def protected():
    pins=load(P/'source/protected.json')
    for n,h in pins.items():verify(REPO/safe_rel(n),h)
    return pins
def check_package():
    listed={}
    for line in (P/'SHA256SUMS').read_text().splitlines():
        h,n=line.split('  ',1);safe_rel(n);need(n not in listed,'duplicate package pin');verify(P/n,h);listed[n]=h
    need(set(tree(P))==set(listed)|{'SHA256SUMS'},'package closure mismatch')
def status_external():
    # The only repo path authorized for replacement is DEST. Compare all other status entries before/after.
    return subprocess.check_output(['git','-C',str(REPO),'status','--porcelain=v1','-z','--untracked-files=all','--','.',':(exclude)data/structural/raw_attribution_v1',':(exclude)data/structural/.raw_attribution_v1_G05C1_R2_stage'],text=False)
def reference_audit(retired, retained):
    # Check tracked text outside the archive for literal references to removed paths or obsolete schema.
    # Old root remains at same path; a reference to an existing path must use the new schema.
    rel=DEST.relative_to(REPO).as_posix();paths=[rel+'/'+n for n in sorted(set(retired)-set(retained))]
    needles=[x.encode() for x in paths]+[b'GeneCoDy_G05B_signature_counts_v1',b'GeneCoDy_G05B_R1_signature_counts_v1']
    # Include untracked, nonignored paths, never scan raw binary caches.
    files=subprocess.check_output(['git','-C',str(REPO),'ls-files','-z','--cached','--others','--exclude-standard']).split(b'\0');hits=[]
    for raw in set(files):
        if not raw:continue
        n=os.fsdecode(raw);q=REPO/n
        if n.startswith(rel+'/') or n.startswith(STAGE.relative_to(REPO).as_posix()+'/') or not q.is_file() or q.is_symlink() or q.suffix.lower() not in {'.py','.sh','.md','.json','.yaml','.yml','.toml','.txt','.ipynb','.tsv'} or q.stat().st_size>8*1024*1024:continue
        data=q.read_bytes()
        for v in needles:
            if v in data:hits.append((n,v.decode()))
    need(not hits,'references to retired artifacts outside archive; stop and report '+str(hits[:50]))
def main():
    check_package();s=load(P/'evidence/summary.json');m=load(P/'evidence/cache_manifest.json');a=load(P/'history/archive_pin.json');old_e=load(P/'history/accepted_cache_manifest.json')
    need(s['status']=='G05C1_R1_CONTIGUOUS_OBSERVATIONS_PASS' and s['cells']==621 and s['nuclear_rows']==143543810 and s['old_partition_exact_regression'] and s['gene_marginals_exact'],'accepted receipt')
    need((s['nodes500'],s['nodes1M'])==(9756,6864),'node counts');need(s['backbone']['500k']['edges']==9732 and s['backbone']['1Mb']['edges']==6840 and s['backbone']['coarse_projection_exact'],'backbone receipt')
    need(git('rev-parse','HEAD')==a['head'] and git('branch','--show-current')=='main','baseline mismatch');before=status_external();pins=protected()
    for q in (STAGE,BACKUP):need(not q.exists() and not q.is_symlink(),'existing stage/backup '+str(q))
    verify(DEST/'archive_manifest.json',a['archive_manifest']);old=load(DEST/'archive_manifest.json');need(len(old['files'])==687,'old archive count');check_tree(DEST,old['files'])
    spool=old_e['spool_files'];need(set(spool)=={f'{i:04d}.bin' for i in range(621)} and sum(r['bytes'] for r in spool.values())==8*143543810,'spool axis/mass')
    for n,r in spool.items():need(old['files']['raw_endpoints_v1/spool/'+n]==r,'spool record '+n)
    verify(WORK/'cache_manifest.json',sha(P/'evidence/cache_manifest.json'));need(m['observations.h5']=={'bytes':s['cache_bytes'],'sha256':s['cache_sha256']},'new HDF5 record')
    for n,r in m.items():
        safe_rel(n);verify(WORK/n,r['sha256'],r['bytes'])
        if n!='observations.h5':verify(P/'evidence'/n,r['sha256'],r['bytes'])
    # Real schema check prior to copying.
    import h5py
    with h5py.File(WORK/'observations.h5','r') as h:
        need(h.attrs['schema']=='GeneCoDy_G05C1_R1_contiguous_signature_counts_v1' and len(h['cell_ids'])==621 and len(h['cells'])==621 and h['signature_members'].shape==(9807,2) and h['parent500_to1000'].shape==(9756,) and int(h['accounting'][:,1].sum())==143543810,'new HDF5 schema/axes')
    need(shutil.disk_usage(DEST.parent).free>=3*1024**3,'need >=3 GiB free');need(DEST.stat().st_dev==BACKUP.parent.stat().st_dev,'backup must be same filesystem')
    STAGE.mkdir()
    for n,r in spool.items():copy(DEST/'raw_endpoints_v1/spool'/n,STAGE/'raw_endpoints_v1/spool'/n,r)
    # Retain only new active observations, not old geometry, old projection or old code.
    active={'observations.h5','nodes_500k.tsv','nodes_1Mb.tsv','atoms.tsv','signatures.tsv','parent.tsv','cell_axis.tsv'}|{n for n in m if n.startswith('backbone/')}
    for n in sorted(active):copy(WORK/n,STAGE/'observations_v1'/n,m[n])
    for n,r in tree(P/'source').items():copy(P/'source'/n,STAGE/'scripts'/n,r)
    for n in ['README.md','replay.py']:copy_local(P/n,STAGE/'scripts'/n)
    for n in ['summary.json','pooled_summary.json','cell_diagnostics.tsv','gene_marginal_regression.tsv','overlap_pair_bounds_C1.tsv','package_checks.json','protected_before.json','protected_after.json','cache_manifest.json','SHA256SUMS','exit_status.txt']:
        copy_local(P/'evidence'/n,STAGE/'provenance/accepted_G05C1_R1'/n)
    # Historical summaries and hashes only. No obsolete numerical node tables or executable code.
    for n in ['accepted_summary.json','accepted_cache_manifest.json','archive_pin.json','raw_manifest.json','pin_provenance.json','G05C1_R1_TASK_historical.txt','run.py.historical.txt','test_revision.py.historical.txt']:
        copy_local(P/'history'/n,STAGE/'provenance/historical_not_model_input'/n)
    copy_local(DEST/'archive_manifest.json',STAGE/'provenance/historical_not_model_input/G05B2_retired_archive_manifest.json')
    for n in ['TASK.md','install.py','test_install.py','SHA256SUMS']:copy_local(P/n,STAGE/'provenance/promotion'/n)
    info={'status':'ACTIVE_CONTIGUOUS_OBSERVATIONS_INSTALLED','partition':'contiguous_connected_components_of_fixed_grid_minus_gene_union','only_active_partition':True,'cells':621,'nuclear_rows':143543810,'nodes500':9756,'nodes1M':6864,'homolog_agnostic':True,'coordinate':'C1 nominal, C2 exact sensitivity, export unverified','endpoint_format':old['endpoint_format'],'normalization':'NOT_DEFINED','final_resolution':'NOT_SELECTED','model_topology':'NOT_DEFINED','contact_filtering':'NONE','backbone_separate':True,'not_final_structural_contract':True,'source_head':a['head'],'supersedes_manifest_sha256':a['archive_manifest'],'accepted_cache_manifest_sha256':sha(P/'evidence/cache_manifest.json'),'files':tree(STAGE)}
    (STAGE/'archive_manifest.json').write_text(json.dumps(info,indent=2,sort_keys=True)+'\n');r=check_tree(STAGE,info['files']);need(protected()==pins and git('rev-parse','HEAD')==a['head'] and status_external()==before,'external changes before promotion')
    reference_audit(old['files'],info['files']);check_tree(DEST,old['files']);verify(DEST/'archive_manifest.json',a['archive_manifest'])
    # All new files validated before moving old archive. Keep old backup until installed files verified.
    os.rename(DEST,BACKUP)
    try:os.rename(STAGE,DEST)
    except Exception:
        os.rename(BACKUP,DEST);raise
    try:
        need(check_tree(DEST,info['files'])==r,'installed manifest mismatch');need(protected()==pins and git('rev-parse','HEAD')==a['head'] and status_external()==before,'external changes after promotion')
        for n,v in spool.items():verify(DEST/'raw_endpoints_v1/spool'/n,v['sha256'],v['bytes'])
        need(not (DEST/'provenance/source/build_cache.py').exists(),'obsolete source survived')
    except Exception:
        # Restore old active archive; preserve new stage and all task data for investigation.
        os.rename(DEST,STAGE);os.rename(BACKUP,DEST);raise
    # User explicitly authorized deletion of old partition after verified replacement.
    verify(BACKUP/'archive_manifest.json',a['archive_manifest']);check_tree(BACKUP,old['files']);shutil.rmtree(BACKUP)
    need(not BACKUP.exists() and not STAGE.exists(),'retired/stage survived')
    print(json.dumps({'status':'G05C1_R2_CONTIGUOUS_REPLACEMENT_PASS','path':str(DEST),'files':len(info['files'])+1,'bytes':sum(x['bytes'] for x in info['files'].values())+r['bytes'],'manifest_sha256':r['sha256'],'new_observations_sha256':s['cache_sha256'],'spool_files':621,'spool_bytes':8*143543810,'retired_archive_deleted':True,'retired_files':len(old['files'])+1,'old_manifest_sha256':a['archive_manifest'],'protected':pins,'head':git('rev-parse','HEAD'),'git_status':git('status','--porcelain')},indent=2));print('G05C1_R2_CONTIGUOUS_REPLACEMENT_PASS 621 143543810 9756 6864')
if __name__=='__main__':main()
