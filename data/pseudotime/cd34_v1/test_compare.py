import unittest,numpy as np
from compare import fh_pc,joint,scale,gap_stats,get_fh,root_ix,PKG,table,diffusion,dpt
class Tests(unittest.TestCase):
 def test_fh_mapping(self):
  r=sorted(table(PKG/'cohort.tsv'),key=lambda x:x['author_cell_id']);x=get_fh(r);self.assertEqual(x.shape,(837,64));self.assertTrue(np.allclose(x,get_fh(r[::-1])[::-1]))
 def test_scale(self):
  a=np.arange(20.).reshape(10,2);b=a*.01;z=joint(a,b,True);self.assertAlmostEqual(scale(z[:,:2]),1);self.assertAlmostEqual(scale(z[:,2:]),1);self.assertTrue(np.array_equal(joint(a,b,False),np.column_stack((a,b))))
 def test_pca(self):
  x=np.random.default_rng(4).normal(size=(40,10));p=fh_pc(x);self.assertEqual(p.shape,(40,2));self.assertTrue(np.allclose(p.mean(0),0))
 def test_gap(self):
  self.assertAlmostEqual(gap_stats(np.array([0,.1,.9,1]))['max_gap'],.8);self.assertEqual(sum(gap_stats(np.array([0,.1,.9,1]))['equal_width_10_counts']),4)
 def test_scanpy(self):
  import scanpy
  x=np.column_stack((np.linspace(0,1,60),np.sin(np.linspace(0,1,60))));o,_,nc=diffusion(x,10);self.assertEqual(nc,1);t=dpt(o,0);self.assertEqual(t[0],0);self.assertAlmostEqual(t.max(),1)
if __name__=='__main__':unittest.main()
