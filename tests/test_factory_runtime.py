import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import factory_runtime as f
class RuntimeTests(unittest.TestCase):
    def test_bad_id(self):
        with self.assertRaises(ValueError): f.workspace("../bad")
    def test_ref_integrity(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"file";p.write_text("one");r=f.file_ref(p);self.assertTrue(f.valid_ref(r));p.write_text("two");self.assertFalse(f.valid_ref(r))
if __name__=="__main__": unittest.main()
