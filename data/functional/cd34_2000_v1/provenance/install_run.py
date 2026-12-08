#!/usr/bin/env python3
import json,subprocess,sys,shutil,traceback,zipfile,os
from pathlib import Path
from build_subgraph import sha,require,build
from archive_annotation import archive,PINS as APINS,GTF,TSV
P=Path(__file__).resolve().parent;ROOT=Path('/data/projects/VirtualGenome/GeneCoDy');WORK=Path('/data/projects/GeneCoDy_G04D3_R1_work');RET=Path('/data/projects/GeneCoDy_G04D3_R1_return.zip');REF=ROOT/'data/reference/GRCh38.p14/ensembl_113';FUN=ROOT/'data/functional/cd34_2000_v1';GRAPH=ROOT/'data/functional/hwg_unified_v1/graph.h5';GT=Path('/data/data/pipelines/hic_pipeline/references/GRCh38_ensembl113')/GTF;TS=Path('/data/data/pipelines/rna_h5ad_hg38/reference')/TSV;CS=REF.parent/'gencode_v48/chrom.sizes'
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def git():
    return [subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),subprocess.check_output(['git','-C',str(ROOT),'status','--porcelain=v1','-z','--untracked-files=all'],text=True).split('\0')[:-1]]
def verify_pins(out):
    pins={x['path']:x['expected'] for x in json.loads((P/'provenance/results_protected_before.json').read_text())};pins.update({str(GT):APINS[GTF],str(CS):APINS['chrom.sizes'],str(GRAPH.parent/'build.py'):'40111d31979441608e1390d16d70b7de11a6428720f1173414f320607c1cc5cf'})
    records=[]
    for p,h in pins.items():
        try:a=sha(p);err=None
        except OSError as e:a=None;err=str(e)
        records.append({'path':p,'expected':h,'actual':a,'error':err,'status':'PASS' if len(h)==64 and a==h else 'FAIL'})
    dump(out,records);require(all(r['status']=='PASS' for r in records),'protected files: '+str([r for r in records if r['status']!='PASS']))
def manifest(d):
    return {str(p.relative_to(d)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(d.rglob('*')) if p.is_file() and p.name!='archive_manifest.json'}
def main():
    require(not WORK.exists() and not RET.exists(),'existing work/return; no overwrite');WORK.mkdir();out=WORK/'evidence';out.mkdir();status='G04D3_R1_BLOCKED';err=None;installed=[]
    try:
        for line in (P/'SHA256SUMS').read_text().splitlines():h,n=line.split('  ',1);require(len(h)==64 and sha(P/n)==h,'bundle pin '+n)
        before=git();dump(out/'git_before.json',before);verify_pins(out/'protected_before.json')
        for t in [REF,FUN]:
            require(not t.exists() and not t.is_symlink() and t.parent.is_dir(),'destination exists or parent missing '+str(t));require(not any(q.is_symlink() for q in [t.parent,*t.parent.parents] if q!=Path('/')),'symlink ancestor '+str(t));require(WORK.stat().st_dev==t.parent.stat().st_dev,'different filesystem; no non-atomic installation')
        with (out/'tests.log').open('w') as f:subprocess.run([sys.executable,'-m','unittest','-v','test_install'],cwd=P,stdout=f,stderr=subprocess.STDOUT,check=True)
        sr=WORK/'reference';sf=WORK/'functional';sf.mkdir();genes=sf/'genes.tsv';shutil.copyfile(P/'accepted/balanced_98_2000.tsv',genes)
        ref=archive(GT,TS,CS,sr,genes);dump(out/'reference_manifest.json',ref)
        expected=json.loads((P/'expected_counts.json').read_text());actual=build(GRAPH,genes,sf/'graph.h5',expected);dump(out/'graph_counts.json',actual)
        for n in ['build_subgraph.py','expected_counts.json','TASK.md']:shutil.copyfile(P/n,sf/n)
        for n in ['accepted','selection_history','provenance']:shutil.copytree(P/n,sf/n,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        shutil.copyfile(P/'run.py',sf/'provenance/install_run.py');shutil.copyfile(P/'test_install.py',sf/'provenance/test_install.py')
        dump(sf/'manifest.json',{'status':'G04D3_GRAPH_VERIFIED','nodes':2000,'gene_list_sha256':sha(genes),'graph_sha256':sha(sf/'graph.h5'),'source_graph_sha256':sha(GRAPH),'annotation_path':str(REF.relative_to(ROOT)),'counts':actual,'node_order':'ascending stable Ensembl ID, genes.tsv row order','native_loops':'preserved; modeling usage not approved','selection':'G04D2-R1 balanced_98_2000; no re-selection','rna_node_state':'not defined in this task'})
        fm=manifest(sf);dump(sf/'archive_manifest.json',fm);rm=manifest(sr);dump(sr/'archive_manifest.json',rm);dump(out/'functional_manifest.json',json.loads((sf/'manifest.json').read_text()));dump(out/'functional_archive_manifest.json',fm)
        verify_pins(out/'protected_preinstall.json');require(git()==before,'preinstall Git changed')
        for src,dst in [(sr,REF),(sf,FUN)]:
            require(not dst.exists() and not dst.is_symlink(),'destination appeared '+str(dst));src.rename(dst);installed.append(str(dst));require(manifest(dst)==json.loads((dst/'archive_manifest.json').read_text()),'installed manifest '+str(dst))
        verify_pins(out/'protected_after.json');after=git();dump(out/'git_after.json',after);require(after[0]==before[0],'HEAD changed');new=set(after[1])-set(before[1]);require(not(set(before[1])-set(after[1])) and all(x.startswith('?? '+str(REF.relative_to(ROOT))+'/') or x.startswith('?? '+str(FUN.relative_to(ROOT))+'/') for x in new),'unexpected Git status delta');status='G04D3_FUNCTIONAL_NETWORK_PASS'
    except Exception as e:err=f'{type(e).__name__}: {e}';(out/'error.log').write_text(traceback.format_exc())
    dump(out/'summary.json',{'status':status,'installed':installed,'error':err,'nodes':2000 if status.endswith('_PASS') else None});(out/'cleanup_manifest.tsv').write_text('path\tcondition\n'+str(WORK)+'\tconfirmed receipt and acceptance\n'+str(RET)+'\tconfirmed receipt and acceptance\n')
    with (out/'SHA256SUMS').open('w') as f:
        for p in sorted(out.iterdir()):
            if p.name!='SHA256SUMS':f.write(f'{sha(p)}  {p.name}\n')
    with zipfile.ZipFile(RET,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(out.iterdir()):z.write(p,p.name)
    print(status, '2000 233632 265' if status.endswith('_PASS') else err,flush=True);print(RET,RET.stat().st_size,sha(RET));return 0 if status.endswith('_PASS') else 1
if __name__=='__main__':sys.exit(main())
