"""Install descriptive candidate evidence locally, never approve a final coordinate."""
import json,sys,shutil,hashlib
from pathlib import Path
from archive import ROOT,git,check,copy_verified,verify,DEST
src=Path(sys.argv[1]);out=Path(sys.argv[2]);dest=ROOT/'data/pseudotime/g04c2_candidates_v1';stage=dest.with_name('.g04c2_candidates_v1_G04C2_R1_staging')
check(not dest.exists() and not dest.is_symlink() and not stage.exists() and not stage.is_symlink(),'candidate destination exists');summary=json.loads((src/'summary.json').read_text());check(summary['status']=='G04C2_EVIDENCE_RETURNED' and summary['cells']==621 and summary['scientific_coordinate_approved'] is False,'unexpected summary');verify(DEST)
before=git(ROOT);stage.mkdir();files={}
for n in ('primary.json','coordinates.tsv','topology_837.json','refits.json','summary.json'):files[n]=copy_verified(src/n,stage/n)
manifest={'status':'CANDIDATE_EVIDENCE_ONLY','archive':str(DEST),'archive_manifest_sha256':hashlib.sha256((DEST/'archive_manifest.json').read_bytes()).hexdigest(),'files':files}
(stage/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');check(git(ROOT)['head']==before['head'],'HEAD changed');stage.rename(dest);(out/'candidate_install.json').write_text(json.dumps({'path':str(dest),'manifest':manifest,'git_after':git(ROOT)},indent=2)+'\n');print('G04C2_R1_CANDIDATES_INSTALLED')
