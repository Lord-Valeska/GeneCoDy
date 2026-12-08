import unittest,tempfile
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from joint import *
from selection import sha
class TestJoint(unittest.TestCase):
 def graph(self):
    a=np.array([[0,1,0,0,1,0],[0,0,1,0,0,0],[1,0,0,1,1,1],[0,0,0,0,0,0],[1,1,1,0,0,1],[0,0,1,0,0,0]],dtype=np.int8)
    return {k:csr_matrix(a if k!='trrust' else a*(np.arange(6)[:,None]%2==0)) for k in LAYERS}
 def test_delta(self):
    g=self.graph();B=symmetric(g);s=np.array([0,1,3]);flag=np.isin(np.arange(6),s).astype(np.int32);inc=np.stack([b@flag for b in B]);old=counts(g,s)
    for r in s:
     a=np.flatnonzero(~flag.astype(bool));delta=deltas(B,inc,r,a)
     for j,v in enumerate(a):np.testing.assert_array_equal(old+delta[j],counts(g,np.r_[s[s!=r],v]))
 def test_refinement(self):
    g=self.graph();groups={(0,):np.arange(3),(1,):np.arange(3,6)};sim={k:np.ones((3,3),np.float32) for k in groups};s=np.array([0,3]);scale=np.ones(4)
    for m in ('union','balanced'):
     x,tr,d=refine(g,symmetric(g),groups,sim,s,scale,.98,m);self.assertEqual(len(x),2);self.assertEqual(d['final_coverage'],1.);self.assertGreater(d['final_objective'],d['initial_objective']);self.assertTrue(np.all(counts(g,x)[1:]>=counts(g,s)[1:]));self.assertEqual(sum(x<3),1)
     y,t,e=refine(g,symmetric(g),groups,sim,s,scale,.98,m);np.testing.assert_array_equal(x,y);self.assertEqual(tr,t)
 def test_hard_floor(self):
    # With one fixed node (3), moving 0 to 1 creates a new arc but loses profile coverage.
    a=np.zeros((4,4),np.int8);a[1,3]=1;g={k:csr_matrix(a) for k in LAYERS};groups={(0,):np.arange(3),(1,):np.array([3])};S=np.eye(3,dtype=np.float32);S[:,0]=1.;sim={(0,):S,(1,):np.ones((1,1),np.float32)};s=np.array([0,3]);B=symmetric(g)
    x,tr,d=refine(g,B,groups,sim,s,np.ones(4),.98,'union');np.testing.assert_array_equal(x,s);self.assertEqual(d['swaps'],0)
    x,tr,d=refine(g,B,groups,sim,s,np.ones(4),.5,'union');np.testing.assert_array_equal(x,[1,3]);self.assertEqual(d['swaps'],1)
 def test_objective(self):
    E=np.array([[10,2,4,0],[10,2,4,1]]);s=np.array([10,2,4,1]);np.testing.assert_array_equal(objective(E,s,'union'),[10,10]);self.assertGreater(objective(E,s,'balanced')[1],objective(E,s,'balanced')[0])
 def test_pins_and_contract(self):
    self.assertEqual(len(PINS),7);self.assertTrue(all(len(h)==64 and all(c in '0123456789abcdef' for c in h) for h in PINS.values()));self.assertEqual(sha(P/'reference_contract.md'),PINS[ROOT/'docs/GeneCoDy_Official_Pseudotime_Contract_v1.0.md'])
 def test_evidence(self):
    df,prof,groups,sim,by,sels=load_evidence();self.assertEqual(len(df),8170);self.assertEqual(len(sels),39);self.assertEqual(prof.shape,(8170,10))
 def test_scope_and_reference(self):
    self.assertEqual((SIZES,FLOORS,MODES),((2000,),(.98,),('balanced',)))
    r=json.loads((P/'local_reference_summary.json').read_text())
    self.assertEqual(len(r),1);self.assertEqual(r[0]['name'],'balanced_98_2000')
    x=pd.read_csv(P/'reference/balanced_98_2000.tsv',sep='\t');self.assertEqual(len(x),2000);self.assertTrue(x.gene_id.is_unique);self.assertEqual(list(x.gene_id),sorted(x.gene_id))
    with tempfile.TemporaryDirectory() as d:
     out=Path(d);x.to_csv(out/'balanced_98_2000.tsv',sep='\t',index=False);verify_selected_reference(out,r)
     x.iloc[::-1].to_csv(out/'balanced_98_2000.tsv',sep='\t',index=False)
     with self.assertRaises(Exception):verify_selected_reference(out,r)
     self.assertFalse(json.loads((out/'reference_check.json').read_text())['checks']['exact_ordered_gene_ids'])
if __name__=='__main__':unittest.main()
