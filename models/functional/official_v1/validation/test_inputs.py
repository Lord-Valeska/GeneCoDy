import unittest,tempfile
from unittest.mock import patch
from pathlib import Path
import h5py,numpy as np
from models.functional.official_v1 import inputs
class DecoderTest(unittest.TestCase):
    def test_exact_csr_and_sign(self):
        with tempfile.TemporaryDirectory() as d,patch.object(inputs,'N',3),patch.object(inputs,'E',4):
            p=Path(d)/'g.h5';ids=['a','b','c'];tf=[1,0,1]
            with h5py.File(p,'w') as f:
                f.attrs['schema']='GeneCoDy.HWG.induced.cd34.v1';f.attrs['orientation']='row/source -> column/target'
                for k,v in [('gene_id',ids),('feature_names',inputs.FEATURES)]:f.create_dataset(k,data=v,dtype=h5py.string_dtype())
                f['is_human_tf']=tf;f['indptr']=np.array([0,2,3,4],np.int64);f['indices']=np.array([0,2,2,1],np.int32);f['edge_features']=np.array([[0,0,0,0,0,1,1,-1],[0,0,0,0,0,1,0,0],[1,0,0,0,500,0,0,0],[1,0,0,0,500,0,0,0]],np.int16)
            s,j,e,c=inputs.decode_graph(p,ids,tf);np.testing.assert_array_equal(s,[0,0,1,2]);np.testing.assert_array_equal(j,[0,2,2,1]);self.assertEqual(c['native_loops']['repression'],1);self.assertEqual(c['all']['ppi'],2)
            with h5py.File(p,'r+') as f:f['edge_features'][0,5]=0
            with self.assertRaises(RuntimeError):inputs.decode_graph(p,ids,tf)
if __name__=='__main__':unittest.main()
