import unittest,tempfile,json,csv,subprocess,statistics,hashlib
from pathlib import Path
from unittest.mock import patch
import install as a
P=Path(__file__).resolve().parent
class Tests(unittest.TestCase):
 def test_package_and_receipts(self):
    a.check_package();m=a.load(P/'evidence/cache_manifest.json');s=a.load(P/'evidence/summary.json');self.assertEqual(s['status'],'G05C1_R1_CONTIGUOUS_OBSERVATIONS_PASS');self.assertEqual(m['observations.h5'],{'bytes':s['cache_bytes'],'sha256':s['cache_sha256']})
    for n,r in m.items():
        if n!='observations.h5':a.verify(P/'evidence'/n,r['sha256'],r['bytes'])
    self.assertEqual(a.load(P/'evidence/protected_before.json'),a.load(P/'evidence/protected_after.json'));self.assertEqual(a.load(P/'source/protected.json'),a.load(P/'evidence/protected_before.json')['protected'])
 def test_hash_and_copy(self):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);f=p/'a';f.write_bytes(b'abc');r={'sha256':a.sha(f),'bytes':3};a.copy(f,p/'b',r);self.assertNotEqual(f.stat().st_ino,(p/'b').stat().st_ino)
        for h in ['a'*61,'0'*64]:
            with self.assertRaises(RuntimeError):a.verify(f,h)
        with self.assertRaises(RuntimeError):a.copy(f,p/'b',r)
 def test_tree(self):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);(p/'a').write_text('a');r=a.tree(p);(p/'archive_manifest.json').write_text('{}');a.check_tree(p,r);(p/'extra').write_text('x')
        with self.assertRaises(RuntimeError):a.check_tree(p,r)
        (p/'extra').unlink();(p/'sym').symlink_to(p/'a')
        with self.assertRaises(RuntimeError):a.check_tree(p,r)
 def test_paths(self):
    for n in ['../a','/a','a/../b','a//b','']:
        with self.assertRaises(RuntimeError):a.safe_rel(n)
 def test_external_status_and_audit(self):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);subprocess.run(['git','init','-q',str(p)],check=True);dest=p/'data/structural/raw_attribution_v1';stage=dest.with_name('.raw_attribution_v1_G05C1_R2_stage');dest.mkdir(parents=True);stage.mkdir();(dest/'old.py').write_text('old');(stage/'new.py').write_text('new');
        with patch.multiple(a,REPO=p,DEST=dest,STAGE=stage):
            self.assertEqual(a.status_external(),b'');a.reference_audit({'old.py':{}},{'new.py':{}});(p/'external.py').write_text('data/structural/raw_attribution_v1/old.py');self.assertNotEqual(a.status_external(),b'')
            with self.assertRaises(RuntimeError):a.reference_audit({'old.py':{}},{'new.py':{}})
 def test_actual_return_geometry_and_mass(self):
    def rows(n):
        with (P/'evidence'/n).open() as f:return list(csv.DictReader(f,delimiter='\t'))
    for w,n in [('500k',9756),('1Mb',6864)]:
        rr=rows(f'nodes_{w}.tsv');self.assertEqual(len(rr),n);self.assertTrue(all(len(json.loads(r['fragments_json']))==1 for r in rr));self.assertEqual(len(rows(f'backbone/edges_{w}.tsv')),n-24)
    rr=rows('cell_diagnostics.tsv');self.assertEqual(len({r['author_cell_id'] for r in rr}),621);self.assertEqual(sum(int(r['D']) for r in rr),143543810);self.assertTrue(all(sum(int(r[f'{c}_{w}_{k}_mass4']) for k in ('GG','GR','RR'))==4*int(r['D']) for r in rr for c in ('C1','C2') for w in (500000,1000000)))
    gg=rows('gene_marginal_regression.tsv');self.assertEqual(len(gg),2000);self.assertTrue(all(r[f'C{c}_Y']==r[f'C{c}_expected'] for r in gg for c in (1,2)))
if __name__=='__main__':unittest.main(verbosity=2)
