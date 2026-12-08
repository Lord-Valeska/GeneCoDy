import json,tempfile,unittest
from pathlib import Path
from archive import copy_verified,verify,sha,regular
class ArchiveTests(unittest.TestCase):
 def test_copy_and_verify(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);s=p/'a';s.write_bytes(b'abc');d=p/'dest';d.mkdir();r=copy_verified(s,d/'x',sha(s));(d/'archive_manifest.json').write_text(json.dumps({'files':{'x':r}}));self.assertEqual(verify(d)['files']['x']['sha256'],sha(s));(d/'x').write_bytes(b'bad');self.assertRaises(RuntimeError,verify,d)
 def test_no_overwrite(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);s=p/'a';s.write_bytes(b'a');d=p/'b';d.write_bytes(b'b');self.assertRaises(RuntimeError,copy_verified,s,d);self.assertEqual(d.read_bytes(),b'b')
 def test_no_symlink(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);s=p/'a';s.write_bytes(b'a');d=p/'b';d.symlink_to(s);self.assertRaises(RuntimeError,regular,d)
 def test_hash_mismatch(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);s=p/'a';s.write_bytes(b'a');d=p/'b';self.assertRaises(RuntimeError,copy_verified,s,d,'wrong');self.assertFalse(d.exists())
if __name__=='__main__':unittest.main()
