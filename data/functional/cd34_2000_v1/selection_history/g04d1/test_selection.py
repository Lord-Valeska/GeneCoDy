import unittest
import hashlib, json, re, tempfile
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from selection import tier,quotas,profile_greedy,graph_greedy,profiles,PINS,ROOT,verify_protected
class Tests(unittest.TestCase):
 def test_quota(self):
  g={(0,):np.arange(2),(1,):np.arange(7),(2,):np.arange(1)}
  self.assertEqual(quotas(g,5),{(0,):1,(1,):4,(2,):0})
  self.assertEqual(sum(quotas(g,10).values()),10)
 def test_ties(self):
  self.assertEqual(tier([1,1,1,1]).tolist(),[1]*4)
 def test_profile(self):
  s=np.array([[1,.8,.1],[.8,1,.1],[.1,.1,1.]])
  self.assertEqual(profile_greedy(s,2).tolist(),[0,2]);self.assertEqual(len(profile_greedy(s,0)),0)
 def test_graph(self):
  A=csr_matrix([[0,1,1,0],[1,0,0,0],[1,0,0,1],[0,0,1,0]])
  keys=[(0,),(0,),(1,),(1,)];self.assertEqual(graph_greedy(A,keys,{(0,):1,(1,):1}).tolist(),[0,2])
 def test_profiles(self):
  x=np.array([[1,0],[3,2],[0,4]]);d=np.array([10,30,40]);v=profiles(x,d,[np.array([0,1]),np.array([2])]);np.testing.assert_allclose(v,np.log1p(1e6*np.array([[.1,0],[.05,.1]])))
 def test_fixed_pins_and_contract_reference(self):
  self.assertEqual(len(PINS),7)
  for p,h in PINS.items():self.assertRegex(h,r'^[0-9a-f]{64}$',str(p))
  path=ROOT/'docs/GeneCoDy_Official_Pseudotime_Contract_v1.0.md'
  fixture=Path(__file__).resolve().parent/'reference_contract.md'
  self.assertEqual(hashlib.sha256(fixture.read_bytes()).hexdigest(),PINS[path])
 def test_protected_pass_and_mismatch(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a';b=Path(d)/'b';audit=Path(d)/'audit.json';a.write_bytes(b'one');b.write_bytes(b'two')
   h=hashlib.sha256(a.read_bytes()).hexdigest();hb=hashlib.sha256(b.read_bytes()).hexdigest()
   verify_protected({a:h,b:hb},audit)
   self.assertTrue(all(r['status']=='PASS' for r in json.loads(audit.read_text())))
   b.write_bytes(b'changed')
   with self.assertRaisesRegex(ValueError,'protected hashes'):verify_protected({a:h,b:hb},audit)
   rows=json.loads(audit.read_text());self.assertEqual([r['status'] for r in rows],['PASS','FAIL']);self.assertEqual(rows[1]['path'],str(b));self.assertEqual(rows[1]['expected'],hb);self.assertEqual(rows[1]['actual'],hashlib.sha256(b.read_bytes()).hexdigest())
 def test_protected_invalid_pin_and_missing_file(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a';b=Path(d)/'missing';audit=Path(d)/'audit.json';a.write_bytes(b'one')
   with self.assertRaisesRegex(ValueError,'protected hashes'):verify_protected({a:'a'*58,b:'b'*64},audit)
   rows=json.loads(audit.read_text());self.assertEqual(len(rows),2);self.assertFalse(rows[0]['valid_pin']);self.assertEqual(rows[0]['status'],'FAIL');self.assertIsNone(rows[1]['actual']);self.assertIsNotNone(rows[1]['error'])
if __name__=='__main__':unittest.main()
